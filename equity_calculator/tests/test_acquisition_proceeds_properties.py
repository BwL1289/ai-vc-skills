"""Seeded properties of the acquisition proceeds scenario, and a brute-force oracle that shares no code with it.

Seeds are fixed (``random.Random``), as in ``test_waterfall_oracle.py``, so a failure names its seed and reruns the
same. The generator draws 0 to 5 series (each with a rank when there are two or more), 0 to 4 option lines, a headline
with debt and fees inside it, an escrow and a carve-out that leave the closing cash at or above 0, an earn-out on top of
the price or inside it with or without the founder's part (a percent or an amount), and a carve-out of either source;
every input runs under both escrow conventions. The properties: no payout falls as the headline rises; none falls from
one point to the next; the escrow at risk, the earn-out at stake and every carve-out cost are at or above 0, the costs
add up to the carve-out, and both shares of the price lie between 0% and 100%; each column adds up to its amount,
exactly and to the cent; the payouts after close are the same under both conventions; the other convention's at-close
payouts equal a separate run's; and each point's profile is one a brute force over every profile calls stable, with
the same payouts.
"""

from __future__ import annotations

import itertools
import random
from decimal import Decimal
from fractions import Fraction

import pytest
from equity_calculator.acquisition_proceeds import compute_acquisition_proceeds
from equity_calculator.schemas.equity_acquisition_proceeds import AcquisitionProceedsInput, AcquisitionProceedsResult

_SEED = 20261205
_INPUTS = 150
_SWEEP_INPUTS = 150
_SWEEP_STEPS = 25
_MAX_SERIES = 5
_MAX_LINES = 4
_CONVENTIONS = ("contingent_consideration", "pro_rata_withheld")
_POINTS = ("at_close", "none_earned", "part_earned", "at_most")
_MULTIPLES = ("0", "0.5", "1", "1", "1.5", "2")
_PARTICIPATIONS = ("none", "none", "full", "capped")
_CAP_HEADROOM = ("0", "1", "2")
_STRIKES = ("0.05", "0.25", "1", "2.5", "7")
_PARTS = ("25", "50", "33.3333")
_CENT = Decimal("0.01")
_ZERO = Fraction(0)
_ONE = Fraction(1)
_CHOICES = (False, True)
_SWEEP_SCALE = 10
_SWEEP_FLOOR = 1000

Profile = tuple[bool, ...]


def _random_series(rng: random.Random, count: int) -> list[dict[str, object]]:
    items = []
    for _ in range(count):
        multiple = rng.choice(_MULTIPLES)
        participation = rng.choice(_PARTICIPATIONS)
        item: dict[str, object] = {
            "shares": rng.randint(1, 2_000_000),
            "invested": str(rng.randint(1, 8_000_000)),
            "preference_multiple": multiple,
            "participation": participation,
        }
        if participation == "capped":
            item["cap_multiple"] = str(max(Decimal(multiple) + Decimal(rng.choice(_CAP_HEADROOM)), Decimal("0.5")))
        if count > 1:
            item["rank"] = rng.choice((1, 1, 2, 3))
        items.append(item)
    return items


def _random_fields(rng: random.Random) -> dict[str, object]:
    """One generated LOI and cap table (no escrow convention yet)."""
    classes = _random_series(rng, rng.randint(0, _MAX_SERIES))
    invested = sum(int(str(item["invested"])) for item in classes)
    headline = rng.randint(1_000, max(invested, 1_000) * rng.choice((1, 2, 4)))
    debt = rng.choice((0, rng.randint(0, headline // 5)))
    fees = rng.choice((0, rng.randint(0, headline // 10)))
    escrow = rng.choice((0, headline // 10))
    fields: dict[str, object] = {
        "headline_price": str(headline),
        "debt_repaid_at_close": str(debt),
        "transaction_fees": str(fees),
        "escrow_amount": str(escrow),
        "founder_shares": rng.randint(1, 5_000_000),
        "other_common_shares": rng.choice((0, rng.randint(1, 2_000_000))),
        "series": classes,
        "options": [
            {"shares": rng.randint(1, 1_000_000), "strike_price": rng.choice(_STRIKES)}
            for _ in range(rng.randint(0, _MAX_LINES))
        ],
        "outstanding_safes_and_notes": 0,
    }
    left = headline - debt - fees - escrow
    carve_out_from_price = 0
    if rng.random() < 0.5:
        source = rng.choice(("from_price", "on_top"))
        amount = rng.randint(1, max(headline // 20, 1))
        if source == "from_price":
            amount = min(amount, max(left - 1, 0))
            carve_out_from_price = amount
        if amount > 0:
            fields["carve_out_amount"] = str(amount)
            fields["carve_out_source"] = source
    left -= carve_out_from_price
    if rng.random() < 0.6:
        earn_out = rng.randint(2, headline)
        basis = "inside_price" if rng.random() < 0.4 and earn_out <= left else "on_top_of_price"
        fields["earn_out_max"] = str(earn_out)
        fields["earn_out_basis"] = basis
        roll = rng.random()
        if roll < 0.35:
            fields["earn_out_partial_percent"] = rng.choice(_PARTS)
        elif roll < 0.7:
            fields["earn_out_partial_amount"] = str(rng.randint(1, earn_out - 1))
    return fields


def _series_of(fields: dict[str, object]) -> list[dict[str, object]]:
    items = fields["series"]
    assert isinstance(items, list)
    return items


def _lines_of(fields: dict[str, object]) -> list[dict[str, object]]:
    items = fields["options"]
    assert isinstance(items, list)
    return items


def _with_convention(fields: dict[str, object], convention: str) -> dict[str, object]:
    if Decimal(str(fields["escrow_amount"])) > 0:
        return {**fields, "escrow_allocation": convention}
    return dict(fields)


def _generated() -> list[tuple[int, dict[str, object]]]:
    return [(_SEED + step, _random_fields(random.Random(_SEED + step))) for step in range(_INPUTS)]


_GENERATED = _generated()


def _compute(fields: dict[str, object]) -> AcquisitionProceedsResult:
    return compute_acquisition_proceeds(AcquisitionProceedsInput.model_validate(fields))


def _payout(result: AcquisitionProceedsResult, row: int, point: str) -> Fraction | None:
    value = getattr(result.holders[row], point)
    return None if value is None else value.exact


# No payout falls as the exit rises.


def _sweep_start(fields: dict[str, object]) -> int:
    """The smallest headline the refusals allow: what comes out of it at close, one more when the holders would then
    share nothing at all."""
    inputs = AcquisitionProceedsInput.model_validate(
        {**_with_convention(fields, _CONVENTIONS[0]), "headline_price": "1e15"}
    )
    taken = (
        inputs.debt_repaid_at_close
        + inputs.transaction_fees
        + inputs.carve_out_from_price
        + inputs.earn_out_inside_price
        + inputs.escrow_amount
    )
    start = int(taken)
    later = inputs.escrow_amount + (inputs.earn_out_max or 0)
    # A headline is above 0, and at the start the holders must share something at close or later.
    return start + 1 if start == 0 or later == 0 else start


@pytest.mark.parametrize("step", range(_SWEEP_INPUTS))
def test_no_payout_falls_as_the_headline_rises(step: int) -> None:
    seed, fields = _GENERATED[step]
    invested = sum(int(str(item["invested"])) for item in _series_of(fields))
    start = _sweep_start(fields)
    end = start + _SWEEP_SCALE * max(invested, start) + _SWEEP_FLOOR
    stride = (end - start) // (_SWEEP_STEPS - 1)
    for convention in _CONVENTIONS:
        previous: AcquisitionProceedsResult | None = None
        for index in range(_SWEEP_STEPS):
            result = _compute({**_with_convention(fields, convention), "headline_price": str(start + index * stride)})
            if previous is not None:
                for row in range(len(result.holders)):
                    for point in _POINTS:
                        before, after = _payout(previous, row, point), _payout(result, row, point)
                        if before is not None and after is not None:
                            assert after >= before, (seed, convention, index, row, point)
            previous = result


# Order between points, non-negative differences, the carve-out's cost, totals.


@pytest.mark.parametrize("convention", _CONVENTIONS)
def test_no_payout_falls_as_more_is_paid_and_every_column_adds_up(convention: str) -> None:
    seen = {"escrow": 0, "earn-out part": 0, "from-price carve-out": 0, "conversion change": 0, "options": 0}
    for seed, fields in _GENERATED:
        result = _compute(_with_convention(fields, convention))
        carve_out = result.uses.carve_out_from_price.exact
        for row in result.holders:
            payouts = [getattr(row, point).exact for point in _POINTS if getattr(row, point) is not None]
            assert payouts == sorted(payouts), (seed, row.holder, row.index)
            assert all(payout >= 0 for payout in payouts), seed
            assert row.escrow_at_risk.exact >= 0 and row.earn_out_at_stake.exact >= 0, seed
            for cost in (row.carve_out_cost_at_close, row.carve_out_cost_at_most):
                assert cost is None or cost.exact >= 0, seed
        if carve_out > 0:
            for field in ("carve_out_cost_at_close", "carve_out_cost_at_most"):
                assert sum((getattr(row, field).exact for row in result.holders), _ZERO) == carve_out, (seed, field)
        summary = result.summary
        assert _ZERO <= summary.founders_share_of_headline_at_close.exact <= _ONE, seed
        assert _ZERO <= summary.founders_share_of_most_price.exact <= _ONE, seed
        for point in result.points:
            column = [getattr(row, point.point) for row in result.holders]
            assert sum((value.exact for value in column), _ZERO) == point.amount_shared.exact == point.total.exact
            rounded_total = _round_cents(point.amount_shared.exact)
            assert sum((value.rounded for value in column), Decimal(0)) == rounded_total, (seed, point.point)
            assert all(value.rounded >= 0 for value in column), seed
        seen["escrow"] += result.uses.escrow_held.exact > 0
        seen["earn-out part"] += len(result.points) == len(_POINTS)
        seen["from-price carve-out"] += carve_out > 0
        seen["conversion change"] += "conversion_changes_between_points" in result.flags
        seen["options"] += bool(result.inputs.options)

    assert all(seen.values()), seen


def _round_cents(value: Fraction) -> Decimal:
    """A non-negative ``value`` rounded half up (away from zero) to the cent, by integers."""
    whole, rest = divmod(value * 100, 1)
    cents = int(whole) + (1 if rest >= Fraction(1, 2) else 0)
    return Decimal(cents).scaleb(-2).quantize(_CENT)


# The two conventions agree after close, and the other convention's figures are a separate run's.


def test_the_conventions_agree_after_close_and_each_names_the_others_close() -> None:
    checked = 0
    for seed, fields in _GENERATED:
        if Decimal(str(fields["escrow_amount"])) == 0:
            continue
        contingent = _compute(_with_convention(fields, _CONVENTIONS[0]))
        pro_rata = _compute(_with_convention(fields, _CONVENTIONS[1]))
        for left, right in zip(contingent.holders, pro_rata.holders, strict=True):
            for point in _POINTS[1:]:
                assert _value(left, point) == _value(right, point), (seed, point)
            assert left.at_close_other_convention is not None and right.at_close_other_convention is not None
            assert left.at_close_other_convention.exact == right.at_close.exact, seed
            assert right.at_close_other_convention.exact == left.at_close.exact, seed
        checked += 1

    assert checked > 0


def _value(row: object, point: str) -> Fraction | None:
    value = getattr(row, point)
    return None if value is None else value.exact


# An independent oracle: its own waterfall, its own option lines, every profile.


def _oracle_split(
    amount: Fraction, common: Fraction, classes: list[dict[str, object]], converts: Profile
) -> tuple[tuple[Fraction, ...], Fraction]:
    """Each series' take and the per-share part of the rest, for one profile, by walking the caps' breakpoints."""
    owed = [Fraction(str(item["preference_multiple"])) * Fraction(str(item["invested"])) for item in classes]
    paid = [_ZERO] * len(classes)
    left = amount
    for rank in sorted({int(str(item.get("rank", 1))) for item in classes}):
        staying = [i for i, item in enumerate(classes) if int(str(item.get("rank", 1))) == rank and not converts[i]]
        rank_owed = sum((owed[i] for i in staying), _ZERO)
        if rank_owed == 0:
            continue
        covered = min(_ONE, left / rank_owed)
        for i in staying:
            paid[i] = owed[i] * covered
        left -= rank_owed * covered
    takers = [i for i, item in enumerate(classes) if converts[i] or item["participation"] != "none"]
    shares = [Fraction(int(str(item["shares"]))) for item in classes]
    headroom = {
        i: Fraction(str(classes[i]["cap_multiple"])) * Fraction(str(classes[i]["invested"])) - paid[i]
        for i in takers
        if not converts[i] and "cap_multiple" in classes[i]
    }
    slope = common + sum((shares[i] for i in takers), _ZERO)
    fixed = _ZERO
    stopped: set[int] = set()
    for level, i in sorted((room / shares[i], i) for i, room in headroom.items()):
        if fixed + slope * level >= left:
            break
        fixed += headroom[i]
        slope -= shares[i]
        stopped.add(i)
    price = (left - fixed) / slope
    takes = list(paid)
    for i in takers:
        takes[i] += headroom[i] if i in stopped else shares[i] * price
    return tuple(takes), price


def _oracle_with_options(amount: Fraction, fields: dict[str, object], converts: Profile) -> tuple[Fraction, ...]:
    """Every holder's take for one profile: the count t of cheapest lines in the money is the one whose per-share part
    is above each of their strikes and at or below the next line's, checked for every t (not scanned)."""
    common = Fraction(int(str(fields["founder_shares"])) + int(str(fields["other_common_shares"])))
    classes = _series_of(fields)
    lines = [(Fraction(int(str(line["shares"]))), Fraction(str(line["strike_price"]))) for line in _lines_of(fields)]
    order = sorted(range(len(lines)), key=lambda j: (lines[j][1], j))
    for count in range(len(lines) + 1):
        inside = order[:count]
        strikes = sum((lines[j][0] * lines[j][1] for j in inside), _ZERO)
        option_shares = sum((lines[j][0] for j in inside), _ZERO)
        takes, price = _oracle_split(amount + strikes, common + option_shares, classes, converts)
        below = all(lines[j][1] < price for j in inside)
        next_out = count == len(lines) or lines[order[count]][1] >= price
        if below and next_out:
            founders = Fraction(int(str(fields["founder_shares"]))) * price
            other = Fraction(int(str(fields["other_common_shares"]))) * price
            paid_lines = tuple(lines[j][0] * (price - lines[j][1]) if j in inside else _ZERO for j in range(len(lines)))
            return (founders, other, *takes, *paid_lines)
    raise AssertionError("no consistent set of option lines in the money")


def _stable_profiles(
    amount: Fraction, fields: dict[str, object]
) -> tuple[dict[Profile, tuple[Fraction, ...]], set[Profile]]:
    count = len(_series_of(fields))
    table = {
        profile: _oracle_with_options(amount, fields, profile) for profile in itertools.product(_CHOICES, repeat=count)
    }

    def flipped(profile: Profile, index: int, choice: bool) -> Profile:
        return (*profile[:index], choice, *profile[index + 1 :])

    stable = {
        profile
        for profile in table
        if all(
            profile[i] == (table[flipped(profile, i, True)][2 + i] > table[flipped(profile, i, False)][2 + i])
            for i in range(count)
        )
    }
    return table, stable


def _full_vector(result: AcquisitionProceedsResult, point: str) -> tuple[Fraction, ...]:
    """Every holder's exact payout at ``point`` in the fixed order, the other common as 0 when its row is left out."""
    by_kind = {(row.holder, row.index): getattr(row, point).exact for row in result.holders}
    series = [by_kind[("series", n)] for n in range(1, len(result.inputs.series) + 1)]
    lines = [by_kind[("option_line", n)] for n in range(1, len(result.inputs.options) + 1)]
    return (by_kind[("founders", None)], by_kind.get(("other_common", None), _ZERO), *series, *lines)


@pytest.mark.parametrize("convention", _CONVENTIONS)
def test_each_points_profile_is_stable_by_brute_force_and_pays_the_oracles_figures(convention: str) -> None:
    for seed, fields in _GENERATED:
        given = _with_convention(fields, convention)
        result = _compute(given)
        for point in result.points:
            table, stable = _stable_profiles(point.waterfall_amount.exact, given)
            profile = point.series_converts
            assert profile in stable, (seed, point.point, profile, stable)
            factor = point.pro_rata_factor.exact
            assert _full_vector(result, point.point) == tuple(value * factor for value in table[profile]), (
                seed,
                point.point,
            )
