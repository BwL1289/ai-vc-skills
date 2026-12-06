"""``dilution_paths``: up to four funding paths side by side, worked by the round and waterfall code.

Company DP (``DILUTION_PATHS_DP``, made up) is worked by hand in exact fractions. Path 1, round 1: V = $8,000,000,
I = $2,000,000 and a 10% new pool in the pre-money, so the pool is worth $1,000,000 of the $10,000,000 post-money,
p = (8,000,000 - 1,000,000)/10,000,000 = 7/10, P = 10,000,000/7, N = 20,000,000/7, T = 100,000,000/7 and the founders
hold 8,000,000/T = 14/25. Round 2: p = 30,000,000/(100,000,000/7) = 21/10, N = 100,000,000/21, T = 400,000,000/21,
founders 21/50. Path 2: V = 20,000,000 - 5,000,000 = 15,000,000 with a 10% unissued-pool target, p = (V - t(V + I))/(FD
- U) = 13,000,000/9,000,000 = 13/9, P = 5,000,000/13, T = 180,000,000/13, founders 26/45.

Company DQ (``DILUTION_PATHS_DQ``): a $1,000,000 SAFE at a $10,000,000 post-money cap converts in a $4,000,000 round at
a $16,000,000 pre-money with a 10% unissued target: sigma = 1/10, C = FD/(1 - sigma) = 100,000,000/9, p = 14,000,000/
(91,000,000/9) = 18/13, the SAFE's cap price 9/10, its shares 10,000,000/9, and the founders hold 81/130.
"""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
from typing import get_args

import pytest
from equity_calculator.assumptions import UNVERIFIED
from equity_calculator.dilution_paths import compute_dilution_paths
from equity_calculator.errors import (
    ConversionDidNotSettle,
    NoConversionEquilibrium,
    PoolGrantsExceedPool,
    RoundHasNoPrice,
)
from equity_calculator.instrument_compare import compute_instrument_compare, option_b_note
from equity_calculator.layout_dilution_paths import dilution_paths_sheet
from equity_calculator.round import compute_round
from equity_calculator.schemas.equity_dilution_paths import (
    NO_SUCH_ROUND_TEXT,
    NOT_COMPUTED_TEXT,
    DilutionPathsFlag,
    DilutionPathsInput,
    DilutionPathsResult,
    PathResult,
)
from equity_calculator.schemas.equity_instrument_compare import InstrumentCompareInput
from equity_calculator.schemas.equity_round import RoundInput
from equity_calculator.schemas.equity_waterfall import WaterfallInput
from equity_calculator.text import render_sheet
from equity_calculator.waterfall import compute_waterfall
from pydantic import ValidationError
from tests.support_dilution_paths import DILUTION_PATHS_DP, DILUTION_PATHS_DQ, dilution_paths

_STANDARD = {"standard": True}
_TODAY = {"founder_shares": 8_000_000, "team_shares": 1_000_000, "unissued_pool_shares": 1_000_000}


def _with(base: dict[str, object] = DILUTION_PATHS_DP, **changes: object) -> dict[str, object]:
    return {**base, **changes}


def _round(**terms: object) -> dict[str, object]:
    """A path round: $2,000,000 at an $8,000,000 pre-money, standard terms, unless ``terms`` say otherwise."""
    return {"pre_money": "8000000", "investment": "2000000", "preference": _STANDARD, **terms}


def _paths(*paths: dict[str, object], **fields: object) -> DilutionPathsResult:
    """``paths`` on Company DP's cap table today, sold at $20M and $100M unless ``fields`` say otherwise."""
    return dilution_paths(**{**_TODAY, "exit_values": ["20000000", "100000000"], "paths": list(paths), **fields})


def _payouts(path: PathResult, place: int) -> list[tuple[str, int | None, Decimal]]:
    return [(row.group.kind, row.group.number, row.payout.rounded) for row in path.exits[place].payouts]


def _refusal(fields: dict[str, object]) -> ValidationError:
    with pytest.raises(ValidationError) as caught:
        DilutionPathsInput.model_validate(fields)
    return caught.value


def test_company_dp_path_one_matches_the_hand_working_to_the_fraction() -> None:
    path = dilution_paths(**DILUTION_PATHS_DP).paths[0]
    first, second = path.rounds

    assert path.status == "worked" and path.not_computed is None
    assert first.valuation_basis == "pre_money" and first.stated_post_money is None
    assert first.price_per_share.exact == Fraction(7, 10)
    assert first.new_pool_shares.exact == Fraction(10_000_000, 7)
    assert first.investor_shares.exact == Fraction(20_000_000, 7)
    assert first.total_shares.exact == Fraction(100_000_000, 7)
    assert first.founders_after.exact == Fraction(14, 25)
    assert first.founders_kept.exact == Fraction(7, 10)
    assert first.new_pool_share.exact == Fraction(1, 10)
    assert first.unissued_pool_share.exact == Fraction(17, 100)
    assert first.post_money_at_round_price.exact == 10_000_000
    assert second.price_per_share.exact == Fraction(21, 10)
    assert second.investor_shares.exact == Fraction(100_000_000, 21)
    assert second.total_shares.exact == Fraction(400_000_000, 21)
    assert second.founders_after.exact == Fraction(21, 50)
    assert second.founders_kept.exact == Fraction(3, 4)
    assert second.unissued_pool_share.exact == Fraction(51, 400)
    assert second.fully_diluted_before.exact == first.total_shares.exact
    assert path.founders_final is not None and path.founders_final.exact == Fraction(21, 50)
    assert path.final_stakes == second.stakes
    # Check: 80% x (1 - 20% - 10%) = 56%, the dilution scenario's rule.
    assert Fraction(4, 5) * (1 - Fraction(1, 5) - Fraction(1, 10)) == first.founders_after.exact


def test_company_dp_path_two_works_its_pre_money_from_the_post_money() -> None:
    (only,) = dilution_paths(**DILUTION_PATHS_DP).paths[1].rounds

    assert only.valuation_basis == "post_money"
    assert only.pre_money.exact == 15_000_000
    assert only.stated_post_money is not None and only.stated_post_money.exact == 20_000_000
    assert only.price_per_share.exact == Fraction(13, 9)
    assert only.new_pool_shares.exact == Fraction(5_000_000, 13)
    assert only.investor_shares.exact == Fraction(45_000_000, 13)
    assert only.total_shares.exact == Fraction(180_000_000, 13)
    assert only.founders_after.exact == Fraction(26, 45)
    assert only.unissued_pool_share.exact == Fraction(1, 10)
    assert only.new_pool_share.exact == Fraction(1, 36)
    assert only.investors_share.exact == Fraction(1, 4)
    assert only.pool_already_large_enough is False


def test_company_dp_exits_and_the_cent_split() -> None:
    first, second = dilution_paths(**DILUTION_PATHS_DP).paths

    assert _payouts(first, 0) == [
        ("founders", None, Decimal("5600000.00")),
        ("team", None, Decimal("700000.00")),
        ("option_pool", None, Decimal("1700000.00")),
        ("round_investors", 1, Decimal("2000000.00")),
        ("round_investors", 2, Decimal("10000000.00")),
    ]
    assert _payouts(first, 1) == [
        ("founders", None, Decimal("42000000.00")),
        ("team", None, Decimal("5250000.00")),
        ("option_pool", None, Decimal("12750000.00")),
        ("round_investors", 1, Decimal("15000000.00")),
        ("round_investors", 2, Decimal("25000000.00")),
    ]
    # The founders' and the team's cents end in .555 and .444: the one leftover cent goes to the larger remainder.
    assert _payouts(second, 0) == [
        ("founders", None, Decimal("11555555.56")),
        ("team", None, Decimal("1444444.44")),
        ("option_pool", None, Decimal("2000000.00")),
        ("round_investors", 1, Decimal("5000000.00")),
    ]
    assert _payouts(second, 1) == [
        ("founders", None, Decimal("57777777.78")),
        ("team", None, Decimal("7222222.22")),
        ("option_pool", None, Decimal("10000000.00")),
        ("round_investors", 1, Decimal("25000000.00")),
    ]
    assert second.exits[0].founders_payout.exact == Fraction(104_000_000, 9)
    assert first.exits[0].preferences_paid.rounded == Decimal("12000000.00")
    assert first.exits[1].preferences_paid.rounded == Decimal("0.00")
    assert first.exits[0].founders_payout == first.exits[0].payouts[0].payout


def test_the_summary_copies_full_rows_and_differences_are_exact_rounded_once() -> None:
    result = dilution_paths(**DILUTION_PATHS_DP)
    summary = result.summary
    first, second = result.paths

    cash = summary.cash_raised
    assert [cell.value.rounded for cell in cash if cell.value] == [Decimal("12000000.00"), Decimal("5000000.00")]
    assert cash[0].difference_from_first is None
    assert cash[1].difference_from_first is not None and cash[1].difference_from_first.rounded == Decimal("-7000000.00")
    points = summary.founders_ownership
    assert [point.point for point in points] == ["today", "after_round", "after_round", "final"]
    assert [point.round for point in points] == [None, 1, 2, None]
    assert all(cell.value is not None and cell.value.exact == Fraction(4, 5) for cell in points[0].cells)
    assert points[2].cells[1].value is None and points[2].cells[1].note == NO_SUCH_ROUND_TEXT
    assert points[1].cells[1].value == second.rounds[0].founders_after
    final = points[3].cells
    assert final[0].value == first.founders_final and final[0].difference_from_first is None
    assert final[1].difference_from_first is not None
    assert final[1].difference_from_first.exact == Fraction(71, 450)
    assert final[1].difference_from_first.rounded == Decimal("0.157778")
    differences = [point.cells[1].difference_from_first for point in summary.founders_payouts]
    assert [item.exact for item in differences if item] == [Fraction(53_600_000, 9), Fraction(142_000_000, 9)]
    assert [item.rounded for item in differences if item] == [Decimal("5955555.56"), Decimal("15777777.78")]
    assert summary.founders_payouts[0].cells[0].value == first.exits[0].founders_payout


def test_cash_raised_counts_each_path_s_own_money_and_not_today_s_instruments() -> None:
    existing = {"kind": "safe", "purchase_amount": "500000", "valuation_cap": "8000000"}
    own_note = {
        "kind": "note",
        "principal": "300000",
        "interest_rate_percent": "8",
        "compounding": "simple",
        "months_outstanding": 12,
    }
    own_safe = {"kind": "safe", "purchase_amount": "200000", "valuation_cap": "9000000"}
    result = _paths(
        {"rounds": [_round(instruments=[own_safe, own_note])]},
        {"rounds": [_round()], "unconverted_instruments": [{"kind": "note", "amount": "400000"}]},
        existing_instruments=[existing],
    )

    first, second = result.summary.cash_raised
    # $2,000,000 + the SAFE's $200,000 + the note's $300,000 principal (not the $324,000 it converts).
    assert first.value is not None and first.value.rounded == Decimal("2500000.00")
    assert second.value is not None and second.value.rounded == Decimal("2400000.00")
    assert second.difference_from_first is not None and second.difference_from_first.rounded == Decimal("-100000.00")
    converting = result.paths[0].rounds[0].conversions[2].conversion.converting_amount
    assert converting.rounded == Decimal("324000.00")

    dq = dilution_paths(**DILUTION_PATHS_DQ).summary.cash_raised
    assert [cell.value.rounded for cell in dq if cell.value] == [Decimal("5000000.00"), Decimal("1000000.00")]
    assert dq[1].difference_from_first is not None and dq[1].difference_from_first.rounded == Decimal("-4000000.00")


def test_company_dq_safe_converts_at_its_cap_in_the_later_round() -> None:
    path = dilution_paths(**DILUTION_PATHS_DQ).paths[0]
    (only,) = path.rounds
    (conversion,) = only.conversions

    assert conversion.source == "path" and conversion.number == 1
    assert conversion.conversion.basis == "cap"
    assert conversion.conversion.conversion_price.exact == Fraction(9, 10)
    assert conversion.conversion.shares.exact == Fraction(10_000_000, 9)
    assert only.price_per_share.exact == Fraction(18, 13)
    assert only.new_pool_shares.exact == Fraction(4_000_000, 9)
    assert only.investor_shares.exact == Fraction(26_000_000, 9)
    assert only.total_shares.exact == Fraction(130_000_000, 9)
    # C = T - P - N, YC's Company Capitalization: FD/(1 - sigma) with sigma = 1/10.
    capitalization = only.total_shares.exact - only.new_pool_shares.exact - only.investor_shares.exact
    assert capitalization == Fraction(100_000_000, 9) == only.fully_diluted_before.exact / (1 - Fraction(1, 10))
    assert only.post_money_at_round_price.exact == 20_000_000
    assert only.founders_after.exact == Fraction(81, 130)
    assert only.founders_kept.exact == Fraction(9, 13)
    assert only.new_pool_share.exact == Fraction(2, 65)
    stakes = {(row.group.kind, row.group.number): row.ownership.exact for row in only.stakes}
    assert stakes == {
        ("founders", None): Fraction(81, 130),
        ("option_pool", None): Fraction(13, 130),
        ("round_conversions", 1): Fraction(10, 130),
        ("round_investors", 1): Fraction(26, 130),
    }
    assert path.flags == ("pool_grants_not_given", "conversions_bought_by_pre_money")


def test_company_dq_exits_with_the_pool_left_out() -> None:
    path = dilution_paths(**DILUTION_PATHS_DQ).paths[0]

    assert _payouts(path, 0) == [
        ("founders", None, Decimal("5000000.00")),
        ("option_pool", None, Decimal("0.00")),
        ("round_conversions", 1, Decimal("1000000.00")),
        ("round_investors", 1, Decimal("4000000.00")),
    ]
    assert _payouts(path, 1) == [
        ("founders", None, Decimal("34615384.62")),
        ("option_pool", None, Decimal("0.00")),
        ("round_conversions", 1, Decimal("4273504.27")),
        ("round_investors", 1, Decimal("11111111.11")),
    ]
    contrast = dilution_paths(**{**DILUTION_PATHS_DQ, "pool_at_exit": "as_common"}).paths[0]
    assert contrast.exits[0].founders_payout.exact == Fraction(202_500_000, 47)
    assert contrast.exits[0].founders_payout.rounded == Decimal("4308510.64")
    assert contrast.exits[1].founders_payout.exact == Fraction(405_000_000, 13)
    assert contrast.exits[1].founders_payout.rounded == Decimal("31153846.15")


def test_a_pool_at_exit_left_out_is_read_as_common_and_marked_not_given() -> None:
    """A call without ``pool_at_exit`` counted the unissued pool as common at every exit and said nothing: the
    assumption row read the same as when the founder chose ``as_common``. It now says it was not given, in the row and
    in the report, and is marked unverified; the payouts are those of ``as_common``."""
    assert "pool_at_exit" not in DILUTION_PATHS_DP
    defaulted = dilution_paths(**DILUTION_PATHS_DP)
    chosen = dilution_paths(**{**DILUTION_PATHS_DP, "pool_at_exit": "as_common"})
    (left_out_row,) = (row for row in defaulted.assumptions if row.key == "pool_at_exit")
    (given_row,) = (row for row in chosen.assumptions if row.key == "pool_at_exit")

    assert not defaulted.inputs.pool_at_exit_given() and chosen.inputs.pool_at_exit_given()
    assert left_out_row.setting == "the pool takes part as common (not given: read as as_common)"
    assert left_out_row.source == UNVERIFIED
    assert given_row.setting == "the pool takes part as common" and given_row.source == "method"
    assert [exit_.founders_payout for exit_ in defaulted.paths[0].exits] == [
        exit_.founders_payout for exit_ in chosen.paths[0].exits
    ]
    # The report's label is in the code's form, as the assumption row is: "read as as common" read like a typo.
    assert "as common (not given: read as as_common)" in render_sheet(dilution_paths_sheet(defaulted))
    assert "read as as common" not in render_sheet(dilution_paths_sheet(defaulted))
    assert (
        "not given" not in render_sheet(dilution_paths_sheet(chosen)).split("Pool at an exit", 1)[1].split("\n", 1)[0]
    )


def test_a_safe_only_path_returns_not_computed() -> None:
    result = dilution_paths(**DILUTION_PATHS_DQ)
    path = result.paths[1]

    assert path.status == "not_computed"
    assert path.not_computed == "not computed: set at the next priced round" == NOT_COMPUTED_TEXT
    assert path.exits == () and path.final_stakes == () and path.founders_final is None and path.rounds == ()
    assert path.flags == ("safe_only_path",)
    final = result.summary.founders_ownership[-1].cells[1]
    assert final.value is None and final.note == NOT_COMPUTED_TEXT and final.difference_from_first is None
    for point in result.summary.founders_payouts:
        cell = point.cells[1]
        assert cell.value is None and cell.note == NOT_COMPUTED_TEXT and cell.difference_from_first is None
    (row,) = path.unconverted_instruments
    assert row.kind == "safe" and row.amount.rounded == Decimal("1000000.00") and row.status == NOT_COMPUTED_TEXT
    assert row.valuation_cap is not None and row.valuation_cap.rounded == Decimal("10000000.00")
    assert row.discount is None
    assert result.flags == ("safe_only_path", "pool_grants_not_given", "conversions_bought_by_pre_money")


def test_safes_after_the_last_round_show_each_round_and_no_final_or_exits() -> None:
    later = {"kind": "safe", "amount": "1000000", "valuation_cap": "10000000"}
    result = _paths(
        {"rounds": [_round()]},
        {"rounds": [_round(investment="1000000")], "unconverted_instruments": [later]},
    )
    first, second = result.paths

    assert first.founders_final is not None and first.founders_final.exact == Fraction(16, 25)
    assert second.status == "not_computed_after_last_round" and second.not_computed == NOT_COMPUTED_TEXT
    assert second.rounds[0].founders_after.exact == Fraction(32, 45)
    assert second.founders_final is None and second.final_stakes == () and second.exits == ()
    after, final = result.summary.founders_ownership[1:]
    assert after.cells[1].value is not None and after.cells[1].value.exact == Fraction(32, 45)
    assert after.cells[1].difference_from_first is None
    assert final.cells[1].note == NOT_COMPUTED_TEXT and final.cells[1].difference_from_first is None
    assert all(point.cells[1].difference_from_first is None for point in result.summary.founders_payouts)
    cash = result.summary.cash_raised[1]
    assert cash.value is not None and cash.value.rounded == Decimal("2000000.00")
    assert cash.difference_from_first is not None and cash.difference_from_first.rounded == Decimal("0.00")
    assert second.flags == ("instruments_after_last_round",)


def test_two_paths_reproduce_instrument_compare_s_next_round_mode() -> None:
    """Option A is a priced round now and then the next round; option B the next round with the note converting."""
    existing = {"kind": "safe", "purchase_amount": "500000", "valuation_cap": "8000000"}
    compare = InstrumentCompareInput.model_validate(
        {
            **_TODAY,
            "existing_instruments": [existing],
            "investment": "2000000",
            "priced_pre_money": "8000000",
            "priced_target_pool_percent": "10",
            "priced_preference": _STANDARD,
            "note_valuation_cap": "9000000",
            "note_discount_percent": "20",
            "note_interest_rate_percent": "8",
            "note_compounding": "simple",
            "note_months_to_conversion": 12,
            "next_rounds": [
                {
                    "pre_money": "30000000",
                    "investment": "10000000",
                    "target_pool_percent": "12",
                    "preference": _STANDARD,
                }
            ],
            "exit_amounts": ["20000000", "100000000"],
        }
    )
    note = option_b_note(compare).model_dump(mode="json")
    target = {"pool_definition": "unissued_pool_target"}
    next_round = {"pre_money": "30000000", "investment": "10000000", "pool_percent": "12", **target}
    result = _paths(
        {"rounds": [_round(pool_percent="10", **target), {**next_round, "preference": _STANDARD}]},
        {"rounds": [{**next_round, "preference": _STANDARD, "instruments": [note]}]},
        existing_instruments=[existing],
    )
    compared = compute_instrument_compare(compare).next_rounds[0]
    founders = next(row for row in compared.stakes if row.group == "founders")
    path_a, path_b = result.paths

    assert path_a.founders_final is not None and path_b.founders_final is not None
    assert (path_a.founders_final.exact, path_b.founders_final.exact) == (Fraction(91, 225), Fraction(54, 131))
    assert (founders.priced.exact, founders.note.exact) == (path_a.founders_final.exact, path_b.founders_final.exact)
    assert [item.founders_payout.exact for item in path_a.exits] == [
        Fraction(364_000_000, 69),
        Fraction(364_000_000, 9),
    ]
    assert [item.founders_payout.exact for item in path_b.exits] == [
        Fraction(2_822_400_000, 547),
        Fraction(5_400_000_000, 131),
    ]
    for exit_row, path_a_exit, path_b_exit in zip(compared.exits, path_a.exits, path_b.exits, strict=True):
        payout = next(row for row in exit_row.payouts if row.group == "founders")
        assert (payout.priced.exact, payout.note.exact) == (
            path_a_exit.founders_payout.exact,
            path_b_exit.founders_payout.exact,
        )


def test_a_post_money_round_with_a_post_money_pool_is_read_before_the_pool_and_flagged() -> None:
    round_terms = {
        "post_money": "20000000",
        "investment": "5000000",
        "pool_percent": "10",
        "pool_definition": "new_pool_share",
        "pool_timing": "post_money",
        "preference": _STANDARD,
    }
    path = _paths({"rounds": [round_terms]}).paths[0]
    (only,) = path.rounds

    assert only.founders_after.exact == Fraction(27, 50)
    assert only.investors_share.exact == Fraction(9, 40)
    assert only.post_money_at_round_price.exact == Fraction(200_000_000, 9)
    assert only.price_per_share.exact == Fraction(3, 2)
    assert "post_money_read_before_pool" in path.flags and "pool_in_post_money_dilutes_investor" in path.flags


def test_pool_timing_not_given_is_read_as_pre_money_and_said_so() -> None:
    result = dilution_paths(**DILUTION_PATHS_DP)
    first = result.paths[0].rounds[0]
    (timing,) = (row for row in result.assumptions if row.key == "pool_timing")

    assert first.founders_after.exact == Fraction(14, 25)
    assert first.pool_timing == "pre_money" and first.pool_timing_given is False
    assert timing.setting.startswith("path 1 round 1 pre_money (not given: read as pre_money)")
    # Path 1's round 2 makes no pool, so it has no timing to give and is not marked as read as pre_money.
    assert timing.setting.count("not given: read as pre_money") == 2
    timed = _paths({"rounds": [_round(pool_percent="10", pool_definition="new_pool_share", pool_timing="post_money")]})
    (only,) = timed.paths[0].rounds
    assert only.founders_after.exact == Fraction(72, 125)
    assert only.pool_timing_given is True


def test_a_round_with_no_pool_says_no_pool_and_is_never_marked_as_timing_not_given() -> None:
    """A round that makes no pool has no timing to give: the sheet and the pool_timing row say "no pool" there, so
    nobody is asked where a pool that does not exist is counted. A round with a pool still says its timing was not
    given, and a timing the founder gives is shown as given, pool or not."""
    no_pool = _round()
    pooled = _round(pool_percent="10", pool_definition="new_pool_share")
    result = _paths({"name": "Seed", "rounds": [no_pool]}, {"name": "Seed with pool", "rounds": [pooled]})
    (timing,) = (row for row in result.assumptions if row.key == "pool_timing")
    lines = render_sheet(dilution_paths_sheet(result)).splitlines()
    (line,) = (text for text in lines if "Round 1: pool counted in the" in text)

    assert timing.setting == "path 1 round 1 no pool, path 2 round 1 pre_money (not given: read as pre_money)"
    assert line.split("Round 1: pool counted in the", 1)[1].split()[:2] == ["no", "pool"]
    assert line.count("not given: read as pre_money") == 1
    assert '"no pool"' in timing.statement
    given = _paths({"rounds": [_round(pool_timing="post_money")]})
    (given_timing,) = (row for row in given.assumptions if row.key == "pool_timing")
    assert given_timing.setting == "path 1 round 1 post_money"


def test_pool_already_large_enough_is_none_without_an_unissued_target() -> None:
    first, second = dilution_paths(**DILUTION_PATHS_DP).paths[0].rounds

    assert first.pool_already_large_enough is None
    assert second.pool_already_large_enough is None


def test_an_approximate_stub_is_flagged() -> None:
    note = {
        "kind": "note",
        "principal": "1000000",
        "interest_rate_percent": "8",
        "compounding": "annual",
        "months_outstanding": 18,
    }
    round_terms = {"pre_money": "16000000", "investment": "4000000", "preference": _STANDARD}
    approximate = _paths({"rounds": [{**round_terms, "instruments": [note]}]}).paths[0]
    exact = _paths({"rounds": [{**round_terms, "instruments": [{**note, "stub_rule": "simple"}]}]}).paths[0]

    assert approximate.rounds[0].conversions[0].conversion.interest_approximate is True
    assert "note_interest_approximate" in approximate.flags and "note_interest_converts" in approximate.flags
    assert exact.rounds[0].conversions[0].conversion.interest_approximate is False
    assert "note_interest_approximate" not in exact.flags


def test_existing_safes_convert_in_each_path_s_first_round() -> None:
    safe = {"kind": "safe", "purchase_amount": "500000", "valuation_cap": "8000000"}
    result = _paths({"rounds": [_round()]}, {"rounds": []}, existing_instruments=[safe])
    oracle = compute_round(
        RoundInput.model_validate(
            {"fully_diluted_shares": 10_000_000, "pre_money": "8000000", "investment": "2000000", "instruments": [safe]}
        )
    )
    (conversion,) = result.paths[0].rounds[0].conversions

    assert conversion.source == "existing" and conversion.number == 1
    assert conversion.conversion == oracle.conversions[0]
    assert result.paths[0].rounds[0].price_per_share == oracle.price_per_share
    assert result.paths[0].rounds[0].investor_shares == oracle.investor_shares
    assert result.paths[1].status == "not_computed"
    assert result.paths[1].flags == ("existing_instruments_not_converted",)


def test_an_existing_note_is_aged_by_months_after_today() -> None:
    note = {
        "kind": "note",
        "principal": "500000",
        "interest_rate_percent": "8",
        "compounding": "simple",
        "months_outstanding": 6,
    }
    result = _paths({"rounds": [_round(months_after_today=12)]}, existing_instruments=[note])
    oracle = compute_round(
        RoundInput.model_validate(
            {
                "fully_diluted_shares": 10_000_000,
                "pre_money": "8000000",
                "investment": "2000000",
                "instruments": [{**note, "months_outstanding": 18}],
            }
        )
    )

    assert result.paths[0].rounds[0].conversions[0].conversion == oracle.conversions[0]
    assert oracle.conversions[0].converting_amount.rounded == Decimal("560000.00")


def test_a_no_raise_path_is_today_s_table_at_each_exit() -> None:
    series = {"shares": 2_000_000, "invested": "3000000", "preference_multiple": "1", "participation": "none"}
    result = _paths({}, existing_series=[series], exit_values=["2500000", "40000000"])
    path = result.paths[0]

    # At $2,500,000 the series' $3,000,000 preference takes the whole sale: today's founders take home nothing.
    assert path.status == "no_raise" and path.flags == ("no_raise_path", "founders_paid_nothing")
    assert path.final_stakes == result.stakes_today and path.rounds == ()
    assert path.founders_final is not None and path.founders_final.exact == Fraction(2, 3)
    for place, amount in enumerate(("2500000", "40000000")):
        oracle = compute_waterfall(
            WaterfallInput.model_validate({"exit_amount": amount, "common_shares": 10_000_000, "classes": [series]})
        )
        payouts = path.exits[place].payouts
        assert payouts[-1].group.kind == "existing_series" and payouts[-1].payout.exact == oracle.rows[0].payout.exact
        common = sum((row.payout.exact for row in payouts[:-1]), Fraction(0))
        assert common == oracle.common_payout.exact
        assert path.exits[place].founders_payout.exact == oracle.common_per_share.exact * 8_000_000


def test_both_pool_definitions_are_labelled_and_both_shares_shown() -> None:
    new_pool = _round(pool_percent="10", pool_definition="new_pool_share")
    target = _round(pool_percent="10", pool_definition="unissued_pool_target", pool_granted_before_round=0)
    first, second = _paths({"rounds": [new_pool]}, {"rounds": [target]}).paths

    assert first.rounds[0].pool_definition == "new_pool_share"
    assert first.rounds[0].new_pool_share.exact == Fraction(1, 10)
    assert first.rounds[0].unissued_pool_share.exact == Fraction(17, 100)
    assert second.rounds[0].pool_definition == "unissued_pool_target"
    assert second.rounds[0].unissued_pool_share.exact == Fraction(1, 10)
    assert second.rounds[0].new_pool_share.exact == second.rounds[0].new_pool_shares.exact / (
        second.rounds[0].total_shares.exact
    )
    assert second.rounds[0].pool_already_large_enough is False


def test_an_unissued_target_already_met_adds_no_pool_and_is_flagged() -> None:
    rounds = [
        _round(pool_percent="10", pool_definition="new_pool_share"),
        {
            "pre_money": "30000000",
            "investment": "10000000",
            "pool_percent": "10",
            "pool_definition": "unissued_pool_target",
            "preference": _STANDARD,
        },
    ]
    path = _paths({"rounds": rounds}).paths[0]
    second = path.rounds[1]

    assert second.new_pool_shares.exact == 0
    assert second.pool_already_large_enough is True
    assert second.unissued_pool_share.exact == Fraction(51, 400)
    assert "pool_already_large_enough" in path.flags and "pool_grants_not_given" in path.flags


def test_pool_granted_before_round_moves_shares_to_the_team_before_pricing() -> None:
    target = {"pool_percent": "10", "pool_definition": "unissued_pool_target"}
    plain, granted = _paths(
        {"rounds": [_round(**target)]}, {"rounds": [_round(**target, pool_granted_before_round=600_000)]}
    ).paths
    plain_round, granted_round = plain.rounds[0], granted.rounds[0]

    assert granted_round.fully_diluted_before == plain_round.fully_diluted_before
    assert granted_round.unissued_pool_before.exact == 400_000
    assert granted_round.new_pool_shares.exact > plain_round.new_pool_shares.exact
    team = next(row for row in granted_round.stakes if row.group.kind == "team")
    assert team.shares.exact == 1_600_000
    assert granted_round.pool_granted_before_round is not None
    assert granted_round.pool_granted_before_round.exact == 600_000


def test_pool_grants_not_given_is_flagged_on_any_round_with_an_unissued_target_and_a_pool_carried_in() -> None:
    target = {"pool_percent": "10", "pool_definition": "unissued_pool_target"}
    plain, granted, new_pool, no_pool = _paths(
        {"rounds": [_round(**target)]},
        {"rounds": [_round(**target, pool_granted_before_round=600_000)]},
        {"rounds": [_round(pool_percent="10", pool_definition="new_pool_share")]},
        {"rounds": [_round(pool_definition="unissued_pool_target")]},
    ).paths

    assert plain.rounds[0].founders_after.exact == Fraction(28, 45)
    assert "pool_grants_not_given" in plain.flags
    assert granted.rounds[0].founders_after.exact == Fraction(7, 12)
    assert "pool_grants_not_given" not in granted.flags
    assert "pool_grants_not_given" not in new_pool.flags and "pool_grants_not_given" not in no_pool.flags
    empty_pool = _paths({"rounds": [_round(**target)]}, unissued_pool_shares=0).paths[0]
    assert "pool_grants_not_given" not in empty_pool.flags


def test_post_money_pool_timing_flags_and_shows_both_post_moneys() -> None:
    timed = _round(pool_percent="10", pool_definition="new_pool_share", pool_timing="post_money")
    path = _paths({"rounds": [timed]}).paths[0]
    (only,) = path.rounds

    assert path.flags == ("pool_in_post_money_dilutes_investor",)
    assert only.pre_money.exact + only.investment.exact == 10_000_000
    assert only.post_money_at_round_price.exact > 10_000_000
    assert only.stated_post_money is None


def test_down_round_and_below_existing_series_price_flags_with_no_anti_dilution() -> None:
    series = {"shares": 1_000_000, "invested": "2000000", "preference_multiple": "1", "participation": "none"}
    rounds = [_round(), {"pre_money": "4000000", "investment": "2000000", "preference": _STANDARD}]
    result = _paths({"rounds": rounds}, existing_series=[series])
    path = result.paths[0]

    # Round 1 prices at $8,000,000 / 11,000,000 shares, below the series' $2 a share; round 2 below round 1.
    assert path.rounds[0].price_per_share.exact == Fraction(8, 11)
    assert path.rounds[1].price_per_share.exact < path.rounds[0].price_per_share.exact
    assert "down_round" in path.flags and "below_existing_series_price" in path.flags
    assert any(row.key == "conversion_one_to_one" for row in result.assumptions)


def test_founders_paid_nothing_when_the_preferences_take_the_exit() -> None:
    rounds = [_round(), {"pre_money": "30000000", "investment": "10000000", "preference": _STANDARD}]
    path = _paths({"rounds": rounds}, exit_values=["9000000", "100000000"]).paths[0]

    assert path.exits[0].founders_payout.exact == 0
    assert path.exits[0].preferences_paid.rounded == Decimal("9000000.00")
    assert path.exits[1].founders_payout.exact > 0
    assert "founders_paid_nothing" in path.flags


def test_a_participating_series_matches_the_waterfall_scenario() -> None:
    terms = {"preference_multiple": "1", "participation": "full"}
    path = _paths({"rounds": [_round(preference=terms)]}, exit_values=["6000000"]).paths[0]
    (only,) = path.rounds
    oracle = compute_waterfall(
        WaterfallInput.model_validate(
            {
                "exit_amount": "6000000",
                "common_shares": 10_000_000,
                "classes": [
                    {"shares": 2_500_000, "invested": "2000000", "preference_multiple": "1", "participation": "full"}
                ],
            }
        )
    )

    assert only.investor_shares.exact == 2_500_000
    assert path.exits[0].payouts[-1].payout.exact == oracle.rows[0].payout.exact
    assert "participating_series" in path.flags


def test_flags_come_in_literal_order_and_the_result_s_are_the_union_of_the_paths() -> None:
    result = dilution_paths(**DILUTION_PATHS_DQ)
    order = list(get_args(DilutionPathsFlag))

    for path in result.paths:
        assert list(path.flags) == sorted(path.flags, key=order.index)
    union = {flag for path in result.paths for flag in path.flags}
    assert list(result.flags) == [flag for flag in order if flag in union]


def test_assumptions_reuse_the_round_and_waterfall_rows_and_label_each_pool_definition() -> None:
    keys = [row.key for row in dilution_paths(**DILUTION_PATHS_DP).assumptions]

    assert keys[:4] == ["converted_shares_in_pre_money", "tie_rule", "fractional_shares", "search"]
    assert "exit_is_shared_amount" in keys and "best_response_search" in keys
    assert "money_split" in keys and keys.count("money_split") == 1 and keys.count("pool_timing") == 1
    for key in (
        "pool_new_pool_share",
        "pool_unissued_target",
        "valuation_from_post_money",
        "standard_preference",
        "same_exit_whatever_raised",
        "difference_rounding",
    ):
        assert key in keys, key
    assert "note_interest" not in keys and "not_computed" not in keys
    dq = [row.key for row in dilution_paths(**DILUTION_PATHS_DQ).assumptions]
    for key in (
        "pool_unissued_target",
        "instruments_convert_in_their_round",
        "not_computed",
        "standard_preference",
        "difference_rounding",
        "safe_price_rule",
    ):
        assert key in dq, key
    assert "same_exit_whatever_raised" not in dq and "pool_new_pool_share" not in dq


def test_every_path_s_payouts_add_up_to_each_exit_to_the_cent() -> None:
    for fields in (DILUTION_PATHS_DP, DILUTION_PATHS_DQ):
        for path in dilution_paths(**fields).paths:
            for item in path.exits:
                assert sum((row.payout.exact for row in item.payouts), Fraction(0)) == item.exit_value.exact
                assert sum(row.payout.rounded for row in item.payouts) == item.exit_value.rounded


def test_an_exit_of_zero_pays_everyone_nothing() -> None:
    path = _paths({"rounds": [_round()]}, exit_values=["0"]).paths[0]

    assert all(row.payout.exact == 0 for row in path.exits[0].payouts)
    assert "founders_paid_nothing" not in path.flags


_PATH_ROUND = ("paths", 0, "rounds", 0)
_PATH = ("paths", 0)
_NOTE = {"kind": "note", "principal": "100000", "interest_rate_percent": "8", "compounding": "simple"}


def _one_round(**terms: object) -> dict[str, object]:
    return _with(paths=[{"rounds": [{**_round(), **terms}]}])


# Tested on its own below, with its own message.
_ROUND_NOTE_NO_COMPOUNDING = "a round's note with compounding null"
_VALIDATION_CASES: list[tuple[str, dict[str, object], tuple[int | str, ...], str]] = [
    ("no paths", _with(paths=[]), (), "paths is empty: give at least one funding path (up to 4)"),
    ("no exit values", _with(exit_values=[]), (), "exit_values is empty: give at least one exit value"),
    (
        "an exit value repeated",
        _with(exit_values=["20000000", "20000000.0"]),
        (),
        "exit_values gives 20000000.0 more than once",
    ),
    (
        "an existing series with no terms",
        _with(existing_series=[{"shares": 100, "invested": "100"}]),
        (),
        "an existing series in existing_series gives preference_multiple and participation",
    ),
    (
        "an existing note given by dates",
        _with(
            existing_instruments=[
                {**_NOTE, "issue_date": "2026-01-01", "conversion_date": "2026-06-01"},
            ]
        ),
        (),
        "an existing note in existing_instruments gives months_outstanding as of today, not dates",
    ),
    (
        "an existing note with no compounding",
        _with(
            existing_instruments=[
                {"kind": "note", "principal": "100000", "interest_rate_percent": "8", "months_outstanding": 3}
            ]
        ),
        (),
        "an existing note in existing_instruments gives compounding (simple, annual or monthly), as every note here",
    ),
    (_ROUND_NOTE_NO_COMPOUNDING, _one_round(instruments=[{**_NOTE, "compounding": None}]), _PATH_ROUND, ""),
    (
        "an existing note converting in a round with no months",
        _with(existing_instruments=[{**_NOTE, "months_outstanding": 3}]),
        (),
        "paths item 1 rounds item 1 needs months_after_today: an existing note converts in it",
    ),
    (
        "an existing note over 600 months at its round",
        _with(
            existing_instruments=[{**_NOTE, "months_outstanding": 590}],
            paths=[{"rounds": [{**_round(), "months_after_today": 11}]}],
        ),
        (),
        "paths item 1 rounds item 1: an existing note's months_outstanding plus this round's months_after_today is "
        "over 600 months",
    ),
    (
        "rounds out of order",
        _with(paths=[{"rounds": [{**_round(), "months_after_today": 12}, {**_round(), "months_after_today": 6}]}]),
        _PATH,
        "rounds item 2: months_after_today (6) is before the round before it (12); give the rounds in order",
    ),
    (
        "a path name repeated",
        _with(paths=[{"name": "Seed", "rounds": [_round()]}, {"name": " seed ", "rounds": [_round()]}]),
        (),
        "paths item 2's name repeats paths item 1's ('seed'): give each path its own name, or leave it out",
    ),
    (
        "capped SAFEs over the whole company, today's and a round's",
        _with(
            existing_instruments=[{"kind": "safe", "purchase_amount": "600000", "valuation_cap": "1000000"}],
            paths=[
                {
                    "rounds": [
                        {
                            **_round(),
                            "instruments": [{"kind": "safe", "purchase_amount": "500000", "valuation_cap": "1000000"}],
                        }
                    ]
                }
            ],
        ),
        (),
        "paths item 1 rounds item 1: the capped SAFEs' purchase_amount / valuation_cap add up to 110.0000%",
    ),
    (
        "grants over the unissued pool",
        _one_round(pool_granted_before_round=1_200_000),
        (),
        "paths item 1 rounds item 1: pool_granted_before_round (1200000) is more than unissued_pool_shares (1000000)",
    ),
    (
        "both pre-money and post-money",
        _one_round(post_money="9000000"),
        _PATH_ROUND,
        "give exactly one of pre_money, post_money (got 2)",
    ),
    (
        "post-money not above the investment",
        _one_round(pre_money=None, post_money="2000000"),
        _PATH_ROUND,
        "post_money must be above investment (the pre-money would be zero or less)",
    ),
    (
        "a pool with no definition",
        _one_round(pool_percent="10"),
        _PATH_ROUND,
        "pool_definition is needed with a pool_percent above 0: new_pool_share",
    ),
    (
        "a pool leaving no share price",
        _one_round(pool_percent="80", pool_definition="new_pool_share"),
        _PATH_ROUND,
        "pool_percent must be below pre_money / (pre_money + investment) = 80.0000%: a larger pool leaves no positive "
        "share price",
    ),
    (
        "a pool leaving no share price, post-money",
        _one_round(pre_money=None, post_money="10000000", pool_percent="80", pool_definition="new_pool_share"),
        _PATH_ROUND,
        "pool_percent must be below (post_money - investment) / ((post_money - investment) + investment) = 80.0000%",
    ),
    (
        "a round's capped SAFEs over the whole company",
        _one_round(
            instruments=[
                {"kind": "safe", "purchase_amount": "600000", "valuation_cap": "1000000"},
                {"kind": "safe", "purchase_amount": "500000", "valuation_cap": "1000000"},
            ]
        ),
        _PATH_ROUND,
        "the capped SAFEs' purchase_amount / valuation_cap add up to 110.0000%",
    ),
    (
        "a round's note older than the time since the round before",
        _one_round(months_after_today=12, instruments=[{**_NOTE, "months_outstanding": 24}]),
        _PATH,
        "rounds item 1 instruments item 1: a note's months_outstanding (24) is more than the 12 months since today: a "
        "round's own SAFEs and notes are raised after the round before it",
    ),
]


@pytest.mark.parametrize(
    ("changes", "location", "message"),
    [case[1:] for case in _VALIDATION_CASES if case[0] != _ROUND_NOTE_NO_COMPOUNDING],
    ids=[case[0] for case in _VALIDATION_CASES if case[0] != _ROUND_NOTE_NO_COMPOUNDING],
)
def test_validation_errors(changes: dict[str, object], location: tuple[int | str, ...], message: str) -> None:
    error = _refusal(changes)
    (failure,) = error.errors(include_url=False)

    assert failure["loc"] == location
    assert message in failure["msg"]


def test_a_round_note_with_no_compounding_is_refused_at_its_round() -> None:
    """A note left without ``compounding`` reads the model's default; only a note naming it is taken."""
    note = {"kind": "note", "principal": "100000", "interest_rate_percent": "8", "months_outstanding": 3}
    (failure,) = _refusal(_one_round(instruments=[note])).errors(include_url=False)

    assert failure["loc"] == _PATH_ROUND
    assert (
        "instruments item 1 is a note with no compounding (simple, annual or monthly): it is never assumed"
        in (failure["msg"])
    )


def test_a_round_s_own_note_may_be_as_old_as_the_time_since_the_round_before() -> None:
    accepted = DilutionPathsInput.model_validate(
        _one_round(months_after_today=12, instruments=[{**_NOTE, "months_outstanding": 12}])
    )
    dated = {**_NOTE, "issue_date": "2020-01-01", "conversion_date": "2026-01-01"}
    later = DilutionPathsInput.model_validate(_one_round(months_after_today=12, instruments=[dated]))
    second = _with(
        paths=[
            {
                "rounds": [
                    {**_round(), "months_after_today": 6},
                    {**_round(), "months_after_today": 18, "instruments": [{**_NOTE, "months_outstanding": 13}]},
                ]
            }
        ]
    )

    assert accepted.paths[0].rounds[0].instruments[0].kind == "note"
    assert later.paths[0].rounds[0].instruments[0].kind == "note"
    (failure,) = _refusal(second).errors(include_url=False)
    assert "the 12 months since rounds item 1" in failure["msg"]


def test_the_pool_bound_is_not_applied_to_a_pool_in_the_post_money() -> None:
    today = {"founder_shares": 10_000_000, "team_shares": 0, "unissued_pool_shares": 0, "exit_values": ["1"]}
    terms = {
        "pre_money": "1000000",
        "investment": "4000000",
        "pool_percent": "25",
        "pool_definition": "new_pool_share",
        "preference": _STANDARD,
    }
    (only,) = dilution_paths(**today, paths=[{"rounds": [{**terms, "pool_timing": "post_money"}]}]).paths[0].rounds

    assert only.price_per_share.exact == Fraction(1, 10)
    assert only.new_pool_share.exact == Fraction(1, 4)
    (failure,) = _refusal({**today, "paths": [{"rounds": [terms]}]}).errors(include_url=False)
    assert "= 20.0000%: a larger pool leaves no positive share price" in failure["msg"]


def test_the_class_cap_is_checked_only_where_exits_are_worked() -> None:
    series = [{"shares": 100_000, "invested": "100000", "preference_multiple": "1", "participation": "none"}] * 6
    instrument = {"kind": "safe", "purchase_amount": "1000", "valuation_cap": "100000000"}
    twelve = [{**_round(), "instruments": [instrument] * 4}, _round(pre_money="20000000")]
    thirteen = [twelve[0], {**twelve[1], "instruments": [instrument]}]
    later = [{"kind": "safe", "amount": "1000"}]

    accepted = DilutionPathsInput.model_validate(_with(existing_series=series, paths=[{"rounds": twelve}]))
    assert accepted.preferred_classes(accepted.paths[0]) == 12
    (failure,) = _refusal(_with(existing_series=series, paths=[{"rounds": thirteen}])).errors(include_url=False)
    assert "paths item 1 has 13 preferred classes at its exits" in failure["msg"]
    assert "the exit waterfall takes at most 12" in failure["msg"]
    skipped = dilution_paths(
        **_with(existing_series=series, paths=[{"rounds": thirteen, "unconverted_instruments": later}])
    )
    assert skipped.paths[0].status == "not_computed_after_last_round" and skipped.paths[0].preferred_classes == 13


def test_an_unconverted_note_is_listed_by_its_principal_alone() -> None:
    listed = {"kind": "note", "amount": "250000"}

    accepted = DilutionPathsInput.model_validate(_with(paths=[{"unconverted_instruments": [listed]}]))
    assert accepted.paths[0].unconverted_instruments[0].amount == Decimal("250000")
    error = _refusal(_with(paths=[{"unconverted_instruments": [{**listed, "interest_rate_percent": "8"}]}]))
    assert "Extra inputs are not permitted" in str(error)


@pytest.mark.parametrize(
    "changes",
    [
        {"paths": [{"rounds": []}] * 5},
        {"paths": [{"rounds": [_round()] * 7}]},
        {
            "paths": [
                {"rounds": [{**_round(), "instruments": [{"kind": "safe", "purchase_amount": "1", "mfn": True}] * 5}]}
            ]
        },
        {"paths": [{"unconverted_instruments": [{"kind": "safe", "amount": "1"}] * 5}]},
        {"existing_instruments": [{"kind": "safe", "purchase_amount": "1", "mfn": True}] * 5},
        {"exit_values": [str(value) for value in range(1, 8)]},
    ],
    ids=["five paths", "seven rounds", "five round instruments", "five unconverted", "five existing", "seven exits"],
)
def test_the_list_caps_are_pydantic_s(changes: dict[str, object]) -> None:
    assert "at most" in str(_refusal({**DILUTION_PATHS_DP, **changes}))


def test_a_probability_a_missing_team_and_a_formula_like_name_are_refused() -> None:
    probability = _refusal(_with(paths=[{"rounds": [_round()], "probability_percent": "40"}]))
    assert "Extra inputs are not permitted" in str(probability)
    no_team = dict(DILUTION_PATHS_DP)
    del no_team["team_shares"]
    assert "team_shares" in str(_refusal(no_team))
    formula = _refusal(_with(paths=[{"name": "=1+1", "rounds": [_round()]}]))
    assert "a path's name starts with a letter or a digit, got '='" in str(formula)


def test_a_round_with_no_positive_price_names_its_path_and_round() -> None:
    note = {**_NOTE, "principal": "5000000", "interest_rate_percent": "0", "months_outstanding": 0}
    fields = _with(
        paths=[
            {"name": "Seed then A", "rounds": [_round()]},
            {
                "name": "One bigger round",
                "rounds": [
                    {
                        "pre_money": "1000000",
                        "investment": "1000000",
                        "preference": _STANDARD,
                        "instruments": [{**note, "discount_percent": "20"}],
                    }
                ],
            },
        ]
    )

    with pytest.raises(RoundHasNoPrice) as caught:
        dilution_paths(**fields)
    assert str(caught.value).startswith("path 2 (One bigger round), round 1: ")


def test_grants_over_the_carried_pool_in_a_later_round_are_refused() -> None:
    rounds = [_round(), _round(pre_money="30000000", pool_granted_before_round=1_500_000)]

    with pytest.raises(PoolGrantsExceedPool) as caught:
        _paths({"rounds": rounds})
    assert str(caught.value) == (
        "path 1, round 2: pool_granted_before_round (1500000 shares) is more than the unissued pool before the round "
        "(1000000.000 shares): only the unissued pool can be granted"
    )


def test_a_conversion_search_that_does_not_settle_is_relabelled(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_: object, **__: object) -> object:
        raise ConversionDidNotSettle("the search did not settle")

    monkeypatch.setattr("equity_calculator.holder_groups.settle", refuse)
    with pytest.raises(ConversionDidNotSettle) as caught:
        dilution_paths(**DILUTION_PATHS_DP)
    assert str(caught.value) == "path 1 (Seed then A), round 1: the search did not settle"


def test_an_exit_search_that_does_not_settle_is_relabelled(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_: object, **__: object) -> object:
        raise NoConversionEquilibrium("no stable choice")

    monkeypatch.setattr("equity_calculator.dilution_paths.conversion_profile", refuse)
    with pytest.raises(NoConversionEquilibrium) as caught:
        dilution_paths(**DILUTION_PATHS_DP)
    assert str(caught.value) == "path 1 (Seed then A), exit 20000000: no stable choice"


def test_every_path_not_computed_shows_the_text_everywhere_and_the_waterfall_rows_still_print() -> None:
    later = {"kind": "safe", "amount": "1000000", "valuation_cap": "10000000"}
    result = _paths({"unconverted_instruments": [later]}, {"rounds": [_round()], "unconverted_instruments": [later]})

    for point in result.summary.founders_payouts:
        assert all(cell.note == NOT_COMPUTED_TEXT and cell.value is None for cell in point.cells)
    keys = [row.key for row in result.assumptions]
    assert "exit_is_shared_amount" in keys and "not_computed" in keys


def test_a_single_path_shows_no_difference_and_no_difference_rounding_row() -> None:
    single = _paths({"rounds": [_round()]})

    assert all(cell.difference_from_first is None for cell in single.summary.cash_raised)
    assert "difference_rounding" not in [row.key for row in single.assumptions]
    pair = _paths({"rounds": [_round()]}, {"rounds": [_round()]})
    assert "difference_rounding" in [row.key for row in pair.assumptions]


def test_a_path_of_six_rounds_with_no_pools_dilutes_round_by_round() -> None:
    rounds = [_round(pre_money=str(8_000_000 * 2**index)) for index in range(6)]
    path = _paths({"rounds": rounds}).paths[0]

    assert len(path.rounds) == 6
    for before, after in zip(path.rounds, path.rounds[1:], strict=False):
        assert after.fully_diluted_before == before.total_shares
        assert after.founders_before == before.founders_after
    stake = Fraction(4, 5)
    for item in path.rounds:
        stake *= item.founders_kept.exact
    assert path.founders_final is not None and stake == path.founders_final.exact


def test_dated_notes_in_a_round_an_mfn_safe_and_a_pool_definition_with_no_pool_are_accepted() -> None:
    dated = {**_NOTE, "issue_date": "2025-01-15", "conversion_date": "2026-03-01"}
    mfn = {"kind": "safe", "purchase_amount": "100000", "mfn": True}
    path = _paths({"rounds": [_round(instruments=[dated, mfn], pool_definition="new_pool_share")]}).paths[0]
    (only,) = path.rounds

    assert len(only.conversions) == 2 and only.pool_definition == "new_pool_share"
    assert only.pool_percent.exact == 0 and only.new_pool_shares.exact == 0
    assert "mfn_safe_on_given_terms" in path.flags


def test_a_discount_that_beats_its_cap_is_flagged() -> None:
    safe = {"kind": "safe", "purchase_amount": "100000", "valuation_cap": "100000000", "discount_percent": "20"}
    path = _paths({"rounds": [_round(instruments=[safe])]}).paths[0]

    assert path.rounds[0].conversions[0].conversion.basis == "discount"
    assert "discount_beat_cap" in path.flags


def test_the_result_validates_back_from_its_own_json() -> None:
    result = dilution_paths(**DILUTION_PATHS_DQ)

    assert DilutionPathsResult.model_validate_json(result.model_dump_json()) == result
    assert compute_dilution_paths(result.inputs) == result
