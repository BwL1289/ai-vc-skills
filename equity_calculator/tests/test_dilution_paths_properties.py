"""Seeded property tests of ``dilution_paths``, plus its worst cases timed in a child process.

Random paths check what must hold for every path: the founders keep the dilution scenario's 1 - n - p per round when
nothing converts and the new pool is counted in the pre-money (P1), a new pool is exactly its share after the round
(P2), an unissued-pool target holds or is already met (P3), a path's first round is the round or pool scenario's
round (P4), ownership adds to exactly 1 and payouts to the exit (P5), no class gains by switching at an exit (P6), and
with standard terms the founders' take-home never falls as the exit rises (P7). No new dependency: ``random.Random``
with fixed seeds, so a failure names its seed and reruns the same.
"""

from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from fractions import Fraction

from equity_calculator.dilution import compute_dilution
from equity_calculator.dilution_paths import _work_path
from equity_calculator.errors import EquityComputeError
from equity_calculator.holder_groups import ExitShape
from equity_calculator.pool import compute_pool
from equity_calculator.round import compute_round
from equity_calculator.schemas.equity_dilution import DilutionInput
from equity_calculator.schemas.equity_dilution_paths import DilutionPathsInput, DilutionPathsResult
from equity_calculator.schemas.equity_pool import PoolInput
from equity_calculator.schemas.equity_round import RoundInput
from equity_calculator.waterfall import conversion_profile, converting_pays_more, default_pass_limit
from pydantic import ValidationError
from tests.support_dilution_paths import dilution_paths

_SEED = 20261205
_CASES = 40
# At least this many random cases must be accepted and worked, so a property is never checked on nothing.
_MIN_CHECKED = 25
_STANDARD = {"standard": True}
_ONE = Fraction(1)
_HOLDER_PERCENT = "50"
_CHILD_TIMEOUT_S = 120
# The repository's one-second bound for a worst case (the round scenario's too). Each shape took about 0.08 s on a
# shared development box running at a load of 18; no CI time is known yet, so the bound is far above 3x that.
_WORST_CASE_SECONDS = 1.0


def _today(rng: random.Random) -> dict[str, object]:
    return {
        "founder_shares": rng.randrange(1_000_000, 10_000_000),
        "team_shares": rng.randrange(0, 2_000_000),
        "unissued_pool_shares": rng.randrange(0, 2_000_000),
    }


def _money(rng: random.Random, low: int, high: int) -> str:
    return str(rng.randrange(low, high) * 1000)


def _instruments(rng: random.Random) -> list[dict[str, object]]:
    """Up to two SAFEs or notes, each with a cap, a discount or both, small beside the round."""
    items: list[dict[str, object]] = []
    for _ in range(rng.randrange(0, 3)):
        terms: dict[str, object] = {}
        if rng.random() < 0.7:
            terms["valuation_cap"] = _money(rng, 8_000, 40_000)
        if "valuation_cap" not in terms or rng.random() < 0.4:
            terms["discount_percent"] = str(rng.randrange(5, 30))
        if rng.random() < 0.5:
            items.append({"kind": "safe", "purchase_amount": _money(rng, 100, 800), **terms})
        else:
            months = rng.randrange(0, 13)
            items.append(
                {
                    "kind": "note",
                    "principal": _money(rng, 100, 800),
                    "interest_rate_percent": str(rng.randrange(0, 10)),
                    "compounding": rng.choice(["simple", "annual", "monthly"]),
                    "months_outstanding": months,
                    **terms,
                }
            )
    return items


def _run(fields: dict[str, object]) -> DilutionPathsResult | None:
    """The scenario on ``fields``, or ``None`` when the model refuses them or the round has no answer."""
    try:
        return dilution_paths(**fields)
    except (ValidationError, EquityComputeError):
        return None


def test_p1_the_founders_keep_the_dilution_scenario_s_1_minus_n_minus_p() -> None:
    rng = random.Random(_SEED)
    checked = 0
    for case in range(_CASES):
        rounds = []
        for _ in range(rng.randrange(1, 5)):
            pool = rng.choice(["0", str(rng.randrange(1, 15))])
            rounds.append(
                {"pre_money": _money(rng, 4_000, 60_000), "investment": _money(rng, 500, 12_000), "pool_percent": pool}
            )
        path_rounds = [
            {
                **item,
                "preference": _STANDARD,
                **({"pool_definition": "new_pool_share"} if item["pool_percent"] != "0" else {}),
            }
            for item in rounds
        ]
        result = _run({**_today(rng), "paths": [{"rounds": path_rounds}], "exit_values": ["1"]})
        if result is None:
            continue
        oracle = compute_dilution(DilutionInput.model_validate({"holder_percent": _HOLDER_PERCENT, "rounds": rounds}))
        worked = result.paths[0].rounds
        assert [item.founders_kept.exact for item in worked] == [row.kept.exact for row in oracle.rows], case
        stake = result.stakes_today[0].ownership.exact
        for item in worked:
            stake *= item.founders_kept.exact
        assert stake == worked[-1].founders_after.exact, case
        checked += 1
    assert checked >= _MIN_CHECKED


def _pool_case(rng: random.Random, definition: str) -> tuple[dict[str, object], list[dict[str, object]]]:
    rounds = []
    for index in range(rng.randrange(1, 4)):
        terms: dict[str, object] = {
            "pre_money": _money(rng, 6_000, 60_000),
            "investment": _money(rng, 500, 8_000),
            "pool_percent": str(rng.randrange(1, 20)),
            "pool_definition": definition,
            "pool_timing": rng.choice(["pre_money", "post_money"]),
            "preference": _STANDARD,
        }
        if index > 0:
            terms["instruments"] = _instruments(rng)
        rounds.append(terms)
    return {**_today(rng), "existing_instruments": _instruments(rng)}, rounds


def test_p2_a_new_pool_is_exactly_its_share_after_the_round() -> None:
    rng = random.Random(_SEED + 2)
    checked = 0
    for case in range(_CASES):
        today, rounds = _pool_case(rng, "new_pool_share")
        months = [{**item, "months_after_today": 12 * (index + 1)} for index, item in enumerate(rounds)]
        result = _run({**today, "paths": [{"rounds": months}], "exit_values": ["1"]})
        if result is None:
            continue
        for item in result.paths[0].rounds:
            assert item.new_pool_shares.exact / item.total_shares.exact == item.pool_percent.exact, case
            assert item.new_pool_share.exact == item.pool_percent.exact, case
        checked += 1
    assert checked >= _MIN_CHECKED


def test_p3_an_unissued_target_holds_or_is_already_met() -> None:
    rng = random.Random(_SEED + 3)
    checked = 0
    for case in range(_CASES):
        today, rounds = _pool_case(rng, "unissued_pool_target")
        months = [{**item, "months_after_today": 12 * (index + 1)} for index, item in enumerate(rounds)]
        result = _run({**today, "paths": [{"rounds": months}], "exit_values": ["1"]})
        if result is None:
            continue
        for item in result.paths[0].rounds:
            target = item.pool_percent.exact
            if item.new_pool_shares.exact > 0:
                assert item.unissued_pool_share.exact == target, case
                assert item.pool_already_large_enough is False, case
            else:
                assert item.pool_already_large_enough is True, case
                assert item.unissued_pool_before.exact / item.total_shares.exact >= target, case
        checked += 1
    assert checked >= _MIN_CHECKED


def test_p4_a_path_s_first_round_is_the_round_or_pool_scenario_s() -> None:
    rng = random.Random(_SEED + 4)
    checked = 0
    for case in range(_CASES):
        today = _today(rng)
        definition = rng.choice(["new_pool_share", "unissued_pool_target"])
        terms: dict[str, object] = {
            "pre_money": _money(rng, 6_000, 60_000),
            "investment": _money(rng, 500, 8_000),
            "pool_percent": str(rng.randrange(1, 20)),
            "pool_definition": definition,
            "pool_timing": rng.choice(["pre_money", "post_money"]),
            "preference": _STANDARD,
            "instruments": _instruments(rng),
        }
        result = _run({**today, "paths": [{"rounds": [terms]}], "exit_values": ["1"]})
        if result is None:
            continue
        founders, team, unissued_today = (
            int(str(today[name])) for name in ("founder_shares", "team_shares", "unissued_pool_shares")
        )
        fully_diluted = founders + team + unissued_today
        unissued = unissued_today if definition == "unissued_pool_target" else 0
        common = {
            "fully_diluted_shares": fully_diluted,
            "unissued_pool_shares": unissued,
            "pre_money": terms["pre_money"],
            "investment": terms["investment"],
            "target_pool_percent": terms["pool_percent"],
            "pool_timing": terms["pool_timing"],
        }
        worked = result.paths[0].rounds[0]
        try:
            if terms["instruments"]:
                oracle = compute_round(RoundInput.model_validate({**common, "instruments": terms["instruments"]}))
                expected = (oracle.price_per_share, oracle.new_pool_shares, oracle.investor_shares)
                assert tuple(row.conversion for row in worked.conversions) == oracle.conversions, case
            else:
                pool = compute_pool(PoolInput.model_validate(common))
                table = pool.pool_in_pre_money if terms["pool_timing"] == "pre_money" else pool.pool_in_post_money
                expected = (table.price_per_share, table.new_pool_shares, table.investor_shares)
        except (ValidationError, EquityComputeError):
            continue
        assert (worked.price_per_share, worked.new_pool_shares, worked.investor_shares) == expected, case
        checked += 1
    assert checked >= _MIN_CHECKED


def _random_paths(rng: random.Random, standard: bool) -> dict[str, object]:
    """Two or three paths of up to three rounds each, on a random cap table with up to two existing series."""
    series = [
        {
            "shares": rng.randrange(200_000, 2_000_000),
            "invested": _money(rng, 200, 3_000),
            "preference_multiple": "1",
            "participation": "none" if standard else rng.choice(["none", "full"]),
        }
        for _ in range(rng.randrange(0, 3))
    ]
    paths = []
    for _ in range(rng.randrange(2, 4)):
        rounds = []
        for index in range(rng.randrange(0, 4)):
            preference = (
                _STANDARD
                if standard or rng.random() < 0.5
                else {
                    "preference_multiple": rng.choice(["1", "1.5", "2"]),
                    "participation": rng.choice(["none", "full"]),
                }
            )
            rounds.append(
                {
                    "pre_money": _money(rng, 6_000, 80_000),
                    "investment": _money(rng, 500, 15_000),
                    "preference": preference,
                    "months_after_today": 12 * (index + 1),
                    "instruments": _instruments(rng) if index > 0 else [],
                }
            )
        paths.append({"rounds": rounds})
    exits = sorted({rng.randrange(0, 400) * 500_000 for _ in range(6)})
    return {
        **_today(rng),
        "existing_series": series,
        "paths": paths,
        "exit_values": [str(value) for value in exits],
        "pool_at_exit": rng.choice(["as_common", "left_out"]),
    }


def test_p5_ownership_adds_to_one_and_payouts_to_the_exit() -> None:
    rng = random.Random(_SEED + 5)
    checked = 0
    for case in range(_CASES):
        result = _run(_random_paths(rng, standard=False))
        if result is None:
            continue
        assert sum((row.ownership.exact for row in result.stakes_today), Fraction(0)) == _ONE, case
        for path in result.paths:
            for item in path.rounds:
                assert sum((row.ownership.exact for row in item.stakes), Fraction(0)) == _ONE, case
            for sale in path.exits:
                assert sum((row.payout.exact for row in sale.payouts), Fraction(0)) == sale.exit_value.exact, case
                assert sum(row.payout.rounded for row in sale.payouts) == sale.exit_value.rounded, case
        checked += 1
    assert checked >= _MIN_CHECKED


def test_p6_no_class_gains_by_switching_at_an_exit() -> None:
    rng = random.Random(_SEED + 6)
    checked = 0
    for case in range(_CASES):
        fields = _random_paths(rng, standard=False)
        result = _run(fields)
        if result is None:
            continue
        inputs = DilutionPathsInput.model_validate(fields)
        for number, path in enumerate(inputs.paths, start=1):
            if result.paths[number - 1].status not in ("worked", "no_raise"):
                continue
            table = _work_path(inputs, number, path).table
            pool = table.pool if inputs.pool_at_exit == "as_common" else Fraction(0)
            classes = tuple(item.terms for item in table.classes)
            for amount in inputs.exit_values:
                shape = ExitShape(amount, table.founders + table.team + pool, classes)
                converts, _ = conversion_profile(shape, default_pass_limit(shape))
                for index, choice in enumerate(converts):
                    # A class converts exactly when converting pays it strictly more, the others held fixed.
                    assert converting_pays_more(shape, converts, index) == choice, case
        checked += 1
    assert checked >= _MIN_CHECKED


def test_p7_with_standard_terms_the_founders_take_home_never_falls_as_the_exit_rises() -> None:
    rng = random.Random(_SEED + 7)
    checked = 0
    for case in range(_CASES):
        result = _run(_random_paths(rng, standard=True))
        if result is None:
            continue
        for path in result.paths:
            paid = [sale.founders_payout.exact for sale in path.exits]
            assert paid == sorted(paid), case
        checked += 1
    assert checked >= _MIN_CHECKED


_CHILD_CODE = """
import json
import time
from equity_calculator.dilution_paths import compute_dilution_paths
from equity_calculator.layout_dilution_paths import dilution_paths_sheet
from equity_calculator.schemas.equity_dilution_paths import DilutionPathsInput
from equity_calculator.text import render_sheet
from equity_calculator.workbook import build_workbook

standard = {"standard": True}
participating = {"preference_multiple": "1", "participation": "full"}
series = {"shares": 300000, "invested": "900000", "preference_multiple": "1", "participation": "none"}
safe = {"kind": "safe", "purchase_amount": "250000", "valuation_cap": "30000000", "discount_percent": "15"}
note = {"kind": "note", "principal": "250000", "interest_rate_percent": "7", "compounding": "annual",
        "months_outstanding": 7, "valuation_cap": "28000000", "discount_percent": "20"}


def round_(index, instruments=()):
    return {"pre_money": str(10_000_000 * 2 ** index), "investment": str(3_000_000 * 2 ** index),
            "pool_percent": "8", "pool_definition": "unissued_pool_target",
            "preference": standard if index % 2 else participating,
            "months_after_today": 12 * (index + 1), "instruments": list(instruments)}


exits = [str(value) for value in (1_000_000, 5_000_000, 20_000_000, 80_000_000, 300_000_000, 1_000_000_000)]
today = {"founder_shares": 8_000_000, "team_shares": 1_000_000, "unissued_pool_shares": 1_000_000}
shapes = {
    "4 paths of 6 rounds, 6 existing series": {
        **today, "existing_series": [series] * 6, "exit_values": exits,
        "paths": [{"rounds": [round_(index) for index in range(6)]}] * 4,
    },
    "4 paths of 2 rounds with 4 instruments each, 2 existing series": {
        **today, "existing_series": [series] * 2, "exit_values": exits,
        "paths": [{"rounds": [round_(0, [safe, note, safe, note]), round_(1, [note, safe, note, safe])]}] * 4,
    },
    "4 paths of 1 round settling 8 instruments, 3 existing series": {
        **today, "existing_series": [series] * 3, "exit_values": exits,
        "existing_instruments": [safe, note, safe, note],
        "paths": [{"rounds": [round_(0, [note, safe, note, safe])]}] * 4,
    },
}
timings = {}
classes = {}
for name, fields in shapes.items():
    started = time.perf_counter()
    inputs = DilutionPathsInput.model_validate(fields)
    result = compute_dilution_paths(inputs)
    sheet = dilution_paths_sheet(result)
    render_sheet(sheet)
    build_workbook([sheet])
    timings[name] = time.perf_counter() - started
    classes[name] = [path.preferred_classes for path in result.paths]
print(json.dumps({"timings": timings, "classes": classes}))
"""


def test_the_worst_cases_compute_within_their_bound() -> None:
    """Twelve classes in every path and six exits, in three shapes: each stage under its bound, in a child."""
    environment = {**os.environ, "PYTHONPATH": os.pathsep.join(path for path in sys.path if path)}
    finished = subprocess.run(
        [sys.executable, "-c", _CHILD_CODE],
        capture_output=True,
        text=True,
        env=environment,
        timeout=_CHILD_TIMEOUT_S,
        check=False,
    )
    assert finished.returncode == 0, finished.stderr

    report = json.loads(finished.stdout)
    assert all(counts == [12, 12, 12, 12] for counts in report["classes"].values()), report["classes"]
    for stage, seconds in report["timings"].items():
        assert seconds < _WORST_CASE_SECONDS, (stage, seconds)


def test_the_seeded_cases_rerun_the_same() -> None:
    """A failure names its seed; the same seed draws the same cases."""
    first = _random_paths(random.Random(_SEED), standard=False)
    again = _random_paths(random.Random(_SEED), standard=False)

    assert first == again
