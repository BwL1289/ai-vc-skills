"""One to four priced term sheets on one cap table: made-up Companies TA and TB worked to the fraction and the cent,
who is paid as common at an exit, the pool basis, the stated-price check, every refusal, the edge cases, and seeded
property checks against the round, pool and deal-check scenarios.

Pure computation: no DB, no network, nothing written. The command line, the sheet and the workbook are
``test_term_sheet_compare_cli.py``.

Company TA (``tests.support_term_sheets.TERM_SHEETS_TA``), worked by hand. FD = 7M + 1M + 1M = 9M; FD - U = 8M.

- Sheet 1: p = (10.5M - 0.2 × 12.5M)/8M = $1.00, P = 0.2 × 12.5M - 1M = 1.5M, N = 2M, T = 12.5M; founders 7/12.5.
- Sheet 2: V = 13.25M - 2M = 11.25M, p = 11.25M/9M = $1.25, P = 0, N = 1.6M, T = 10.6M; founders 35/53.
- With the pool left out at $10M, sheet 2's participating series takes 2M + 1.6M × 5/6 and common 5/6 a share, so the
  founders get 17.5M/3; under sheet 1 the series is owed 2M either way, a tie, so it stays and common gets $1.00.

Company TB (``TERM_SHEETS_TB``): FD = 8M + 1M + 1M + 2M = 12M; the SAFE is on its cap under both sheets
(cap price 10M/15M), taking 3M shares; sheet 1 prices at 18M × 4/5 / 12M = $1.20, sheet 2 at
(25.5M - 0.12 × 37.5M)/(15M - 1M) = $1.50 with a 2M-share top-up.
"""

from __future__ import annotations

import decimal
import random
import time
from decimal import Decimal
from fractions import Fraction
from typing import Any

import pytest
from equity_calculator import term_sheet_compare as module
from equity_calculator.deal_check import compute_deal_check
from equity_calculator.errors import ConversionDidNotSettle, NoConversionEquilibrium, RoundHasNoPrice
from equity_calculator.pool import compute_pool
from equity_calculator.round import compute_round
from equity_calculator.schemas.equity_deal_check import DealCheckInput
from equity_calculator.schemas.equity_pool import PoolInput
from equity_calculator.schemas.equity_round import RoundInput
from equity_calculator.schemas.equity_term_sheet_compare import (
    MAX_SHEETS,
    ExitDifference,
    SheetExit,
    SheetHolderGroup,
    SheetOutcome,
    TermSheetCompareInput,
    TermSheetCompareResult,
)
from equity_calculator.term_sheet_groups import exact_decimal
from pydantic import ValidationError
from tests.support_term_sheets import (
    FULL_PARTICIPATION,
    STANDARD,
    TA_SHEET_1,
    TA_SHEET_2,
    TB_SAFE,
    TB_SEED,
    TB_SHEET_1,
    TERM_SHEETS_TA,
    TERM_SHEETS_TB,
    UNRANKED_SEED,
    rank_case,
    term_sheet_compare,
)

_M = 1_000_000
_FIRST, _SECOND, _THIRD = 0, 1, 2
_SAMPLES = 40
_SEED = 20261205


def _ta(**changes: object) -> dict[str, Any]:
    return {**TERM_SHEETS_TA, **changes}


def _tb(**changes: object) -> dict[str, Any]:
    return {**TERM_SHEETS_TB, **changes}


def _paid(item: SheetExit, group: SheetHolderGroup) -> Decimal:
    """``group``'s payout at one exit, as rounded to the cent."""
    return next(payout.payout.rounded for payout in item.payouts if payout.group == group)


def _exact_paid(item: SheetExit, group: SheetHolderGroup) -> Fraction:
    return next(payout.payout.exact for payout in item.payouts if payout.group == group)


def _ownership(outcome: SheetOutcome, group: SheetHolderGroup) -> Fraction:
    return next(stake.ownership.exact for stake in outcome.stakes if stake.group == group)


def _refusal(fields: dict[str, Any]) -> str:
    with pytest.raises(ValidationError) as refused:
        TermSheetCompareInput.model_validate(fields)
    return str(refused.value)


def _founders_difference(result: TermSheetCompareResult, exit_index: int) -> Fraction:
    (difference,) = result.differences
    return next(item.difference.exact for item in difference.exits[exit_index].payouts if item.group == "founders")


def _paid_difference(item: ExitDifference, group: SheetHolderGroup) -> Decimal:
    """``group``'s payout difference at one exit, as rounded to the cent."""
    return next(payout.difference.rounded for payout in item.payouts if payout.group == group)


# --- Company TA: the same raise, reference sheet 1 ------------------------------------------------------------------


def test_company_ta_prices_shares_and_ownership_match_the_hand_working() -> None:
    result = term_sheet_compare(**TERM_SHEETS_TA)
    first, second = result.sheets

    assert result.fully_diluted_shares.exact == 9 * _M
    assert result.groups == ("founders", "team", "option_pool", "new_money")
    assert first.valuation_basis == "pre_money" and second.valuation_basis == "post_money"
    assert second.pre_money.exact == Fraction(45, 4) * _M
    assert first.price_per_share.exact == 1 and second.price_per_share.exact == Fraction(5, 4)
    assert first.new_pool_shares.exact == Fraction(3, 2) * _M and second.new_pool_shares.exact == 0
    assert first.investor_shares.exact == 2 * _M and second.investor_shares.exact == Fraction(8, 5) * _M
    assert first.total_shares.exact == Fraction(25, 2) * _M and second.total_shares.exact == Fraction(53, 5) * _M
    assert first.effective_pre_money.exact == 8 * _M and second.effective_pre_money.exact == 10 * _M
    assert [line.value.rounded for line in first.pre_money_split] == [
        Decimal("8000000.00"),
        Decimal("1000000.00"),
        Decimal("1500000.00"),
        Decimal("0.00"),
    ]
    assert [line.value.rounded for line in second.pre_money_split] == [
        Decimal("10000000.00"),
        Decimal("1250000.00"),
        Decimal("0.00"),
        Decimal("0.00"),
    ]
    assert _ownership(first, "founders") == Fraction(14, 25) and _ownership(second, "founders") == Fraction(35, 53)
    assert _ownership(first, "option_pool") == Fraction(1, 5) and _ownership(second, "option_pool") == Fraction(5, 53)
    assert _ownership(second, "new_money") == Fraction(8, 53)


def test_company_ta_with_the_pool_left_out_pays_founders_and_team_only() -> None:
    result = term_sheet_compare(**TERM_SHEETS_TA)
    first, second = result.sheets
    at_ten, at_fifty = 0, 1

    assert [_paid(first.exits[at_ten], group) for group in result.groups] == [
        Decimal("7000000.00"),
        Decimal("1000000.00"),
        Decimal("0.00"),
        Decimal("2000000.00"),
    ]
    assert [_paid(second.exits[at_ten], group) for group in result.groups] == [
        Decimal("5833333.34"),
        Decimal("833333.33"),
        Decimal("0.00"),
        Decimal("3333333.33"),
    ]
    assert [_paid(item.exits[at_fifty], "founders") for item in result.sheets] == [Decimal("35000000.00")] * 2
    # Sheet 1's series is owed its $2M either way at $10M, a tie, so it stays; at $50M converting pays more.
    assert [item.converts for item in first.exits[at_ten].classes] == [False]
    assert [item.converts for item in first.exits[at_fifty].classes] == [True]
    assert [item.converts for item in second.exits[at_fifty].classes] == [False]
    assert _founders_difference(result, at_ten) == Fraction(-3_500_000, 3)
    assert _founders_difference(result, at_fifty) == 0
    (difference,) = result.differences
    assert difference.exits[at_ten].payouts[0].difference.rounded == Decimal("-1166666.67")
    assert [item.difference.rounded for item in difference.exits[at_ten].payouts] == [
        Decimal("-1166666.67"),
        Decimal("-166666.67"),
        Decimal("0.00"),
        Decimal("1333333.33"),
    ]
    assert result.flags == ("pool_in_pre_money_lowers_price", "stated_price_mismatch")
    assert first.flags == ("pool_in_pre_money_lowers_price",) and second.flags == ("stated_price_mismatch",)


def test_company_ta_differences_against_sheet_1() -> None:
    (difference,) = term_sheet_compare(**TERM_SHEETS_TA).differences

    assert (difference.index, difference.reference) == (2, 1)
    assert difference.pre_money.exact == Fraction(3, 4) * _M
    assert difference.price_per_share.exact == Fraction(1, 4)
    assert difference.effective_pre_money.exact == 2 * _M
    assert difference.investment.exact == 0
    assert difference.ownership[0].difference.exact == Fraction(133, 1325)
    assert difference.payouts_compared and difference.not_compared_reason is None


def test_company_ta_with_the_pool_paid_as_common_gives_the_first_drafts_cents() -> None:
    result = term_sheet_compare(**_ta(pool_at_exit="as_common"))
    first, second = result.sheets

    assert [_paid(first.exits[0], group) for group in result.groups] == [
        Decimal("5333333.33"),
        Decimal("761904.76"),
        Decimal("1904761.91"),
        Decimal("2000000.00"),
    ]
    assert [_paid(second.exits[0], group) for group in result.groups] == [
        Decimal("5283018.87"),
        Decimal("754716.98"),
        Decimal("754716.98"),
        Decimal("3207547.17"),
    ]
    assert [_paid(second.exits[1], group) for group in result.groups] == [
        Decimal("31698113.21"),
        Decimal("4528301.89"),
        Decimal("4528301.88"),
        Decimal("9245283.02"),
    ]
    assert _exact_paid(first.exits[0], "founders") == Fraction(112 * _M, 21)
    assert _founders_difference(result, 0) == Fraction(-8 * _M, 159)
    assert _founders_difference(result, 1) == Fraction(196 * _M, 53)
    (difference,) = result.differences
    pool_at_fifty = next(item for item in difference.exits[1].payouts if item.group == "option_pool")
    assert pool_at_fifty.difference.exact == Fraction(-290 * _M, 53)
    assert pool_at_fifty.difference.rounded == Decimal("-5471698.11")
    assert result.flags == ("different_pools_paid_at_exit", "pool_in_pre_money_lowers_price", "stated_price_mismatch")


def test_company_ta_stated_prices_are_checked_at_two_places_at_least() -> None:
    first, second = term_sheet_compare(**TERM_SHEETS_TA).sheets

    assert first.price_check is not None and first.price_check.verdict == "consistent"
    check = second.price_check
    assert check is not None
    assert (check.verdict, check.within_rounding, check.rounded_down, check.compared_places) == (
        "mismatch",
        False,
        False,
        2,
    )
    assert check.stated.rounded == Decimal("1.20") and check.difference.exact == Fraction(1, 20)
    assert check.implied_pre_money_shares.exact == Fraction(9_375_000)
    assert check.pre_money_shares.exact == 9 * _M
    assert check.pre_money_shares_difference.exact == 375_000


def test_the_summary_copies_each_sheets_full_rows() -> None:
    result = term_sheet_compare(**TERM_SHEETS_TA)

    for summary, outcome in zip(result.summary.sheets, result.sheets, strict=True):
        assert summary.index == outcome.index
        assert summary.price_per_share == outcome.price_per_share
        assert summary.effective_pre_money == outcome.effective_pre_money
        assert summary.founders_ownership == outcome.stakes[0].ownership
        assert [item.payout for item in summary.founders_payouts] == [item.payouts[0].payout for item in outcome.exits]


# --- Company TB: a SAFE, an existing series, different raises ---------------------------------------------------------


def test_company_tb_converts_the_safe_on_its_cap_under_both_sheets() -> None:
    result = term_sheet_compare(**TERM_SHEETS_TB)
    first, second = result.sheets

    assert result.fully_diluted_shares.exact == 12 * _M
    assert result.groups == (
        "founders",
        "team",
        "option_pool",
        "existing_investors",
        "safe_and_note_holders",
        "new_money",
    )
    assert second.pre_money.exact == Fraction(51, 2) * _M
    for outcome in result.sheets:
        (row,) = outcome.conversions
        assert row.basis == "cap" and row.conversion_price.exact == Fraction(2, 3)
        assert row.shares.exact == 3 * _M
        assert outcome.company_capitalization.exact == 15 * _M
    assert first.price_per_share.exact == Fraction(6, 5) and second.price_per_share.exact == Fraction(3, 2)
    assert first.new_pool_shares.exact == 0 and second.new_pool_shares.exact == 2 * _M
    assert first.total_shares.exact == 20 * _M and second.total_shares.exact == 25 * _M
    assert (
        first.post_money_at_round_price.exact == 24 * _M
        and second.post_money_at_round_price.exact == Fraction(75, 2) * _M
    )
    assert [line.value.exact for line in first.pre_money_split] == [
        Fraction(66, 5) * _M,
        Fraction(6, 5) * _M,
        0,
        Fraction(18, 5) * _M,
    ]
    assert [line.value.exact for line in second.pre_money_split] == [
        Fraction(33, 2) * _M,
        Fraction(3, 2) * _M,
        3 * _M,
        Fraction(9, 2) * _M,
    ]
    assert [stake.ownership.exact for stake in first.stakes] == [
        Fraction(2, 5),
        Fraction(1, 20),
        Fraction(1, 20),
        Fraction(1, 10),
        Fraction(3, 20),
        Fraction(1, 4),
    ]
    assert [stake.ownership.exact for stake in second.stakes] == [
        Fraction(8, 25),
        Fraction(1, 25),
        Fraction(3, 25),
        Fraction(2, 25),
        Fraction(3, 25),
        Fraction(8, 25),
    ]
    assert second.price_check is not None and second.price_check.verdict == "consistent"


def test_company_tb_exits_pay_each_group_and_record_each_classes_choice() -> None:
    result = term_sheet_compare(**TERM_SHEETS_TB)
    first, second = result.sheets

    assert [_paid(first.exits[0], group) for group in result.groups] == [
        Decimal("7384615.39"),
        Decimal("923076.92"),
        Decimal("923076.92"),
        Decimal("2000000.00"),
        Decimal("2769230.77"),
        Decimal("6000000.00"),
    ]
    assert [_paid(second.exits[0], group) for group in result.groups] == [
        Decimal("2666666.67"),
        Decimal("333333.33"),
        Decimal("1000000.00"),
        Decimal("2000000.00"),
        Decimal("2000000.00"),
        Decimal("12000000.00"),
    ]
    assert [_paid(first.exits[1], group) for group in result.groups] == [
        Decimal(f"{value}000000.00") for value in (40, 5, 5, 10, 15, 25)
    ]
    assert [_paid(second.exits[1], group) for group in result.groups] == [
        Decimal(f"{value}000000.00") for value in (32, 4, 12, 8, 12, 32)
    ]
    assert [item.label for item in first.exits[0].classes] == ["existing series 1", "SAFE 1", "new money"]
    assert [item.converts for item in first.exits[0].classes] == [False, True, False]
    assert [item.converts for item in second.exits[0].classes] == [False, False, False]
    assert all(item.converts for outcome in result.sheets for item in outcome.exits[1].classes)
    assert second.exits[0].preferences_paid.exact == 16 * _M


def test_company_tb_flags_the_different_raises_and_each_sheets_facts() -> None:
    result = term_sheet_compare(**TERM_SHEETS_TB)
    first, second = result.sheets

    assert result.flags == (
        "amounts_differ",
        "different_pools_paid_at_exit",
        "pool_in_pre_money_lowers_price",
        "conversions_bought_by_pre_money",
        "converted_below_sheet_price",
        "seniority_assumed_pari_passu",
    )
    assert first.flags == (
        "conversions_bought_by_pre_money",
        "converted_below_sheet_price",
        "seniority_assumed_pari_passu",
    )
    assert second.flags == (
        "pool_in_pre_money_lowers_price",
        "conversions_bought_by_pre_money",
        "converted_below_sheet_price",
        "seniority_assumed_pari_passu",
    )


def test_with_three_sheets_only_a_sheet_raising_another_amount_withholds_its_payout_differences() -> None:
    third = {"pre_money": "10000000", "investment": "3000000", "preference": STANDARD}
    result = term_sheet_compare(**_ta(sheets=[TA_SHEET_1, TA_SHEET_2, third]))
    same, other = result.differences

    assert "amounts_differ" in result.flags
    assert (same.index, same.payouts_compared, same.not_compared_reason) == (2, True, None)
    assert [_paid_difference(item, "founders") for item in same.exits] == [Decimal("-1166666.67"), Decimal("0.00")]
    assert (other.index, other.payouts_compared, other.not_compared_reason) == (3, False, "amounts_differ")
    assert other.exits == ()


def test_company_tb_with_the_pool_left_out() -> None:
    result = term_sheet_compare(**_tb(pool_at_exit="left_out"))
    first, second = result.sheets

    assert [_paid(item.exits[0], "founders") for item in result.sheets] == [
        Decimal("8000000.00"),
        Decimal("3555555.56"),
    ]
    assert [_paid(item.exits[1], "founders") for item in result.sheets] == [
        Decimal("42105263.16"),
        Decimal("36363636.36"),
    ]
    assert first.exits[0].classes[0].converts is False
    assert "different_pools_paid_at_exit" not in result.flags


def test_a_reference_that_raises_another_amount_withholds_payout_differences_only() -> None:
    (difference,) = term_sheet_compare(**_tb(reference_sheet=1)).differences

    assert not difference.payouts_compared and difference.exits == ()
    assert difference.not_compared_reason == "amounts_differ"
    assert difference.price_per_share.exact == Fraction(3, 10)
    assert difference.ownership[0].difference.exact == Fraction(8, 25) - Fraction(2, 5)
    assert difference.investment.exact == 6 * _M


def test_one_sheet_is_worked_alone_with_nothing_set_beside_it() -> None:
    result = term_sheet_compare(**_ta(sheets=[TA_SHEET_2], reference_sheet=None))

    assert result.flags == ("one_sheet_only", "stated_price_mismatch")
    assert result.differences == () and result.reference_sheet is None
    assert len(result.summary.sheets) == 1 and result.summary.sheets[0].index == 1


# --- Refusals, each by its exact words ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"sheets": []},
            "no_term_sheet_given: give at least one term sheet in sheets (its pre_money or post_money, investment and "
            "preference, as the sheet states them), numbered in the founder's order",
        ),
        (
            {"exit_amounts": []},
            "exit_amounts is empty: give at least one exit, what the company sells for after the round, from the "
            "founder",
        ),
        (
            {"reference_sheet": None, "sheets": [TA_SHEET_1], "pool_at_exit": None},
            "pool_at_exit is needed: as_common (every unissued pool share, each sheet's top-up included, is paid at an "
            "exit as if granted and exercised) or left_out (the unissued pool takes nothing), from the founder; it is "
            "never assumed, because it moves every payout wherever an unissued pool is left",
        ),
        (
            {"team_common_shares": 0, "granted_option_shares": 1_000_000},
            "granted_options_at_exit is needed with granted options: exercised (the team's granted options are paid at "
            "an exit as common) or left_out (they take nothing, as unexercised options take nothing), as the founder "
            "says; it is never assumed",
        ),
        (
            {"granted_options_at_exit": "exercised"},
            "granted_options_at_exit is given, but granted_option_shares is 0: there are no granted options for it to "
            "apply to",
        ),
        (
            {"sheets": [TA_SHEET_1]},
            "reference_sheet needs at least two sheets: with one sheet there is nothing to set beside it",
        ),
        (
            {"reference_sheet": 3},
            "reference_sheet is 3, but only 2 sheets are given: name a sheet by its number, 1 for the first",
        ),
        (
            {
                "team_common_shares": 0,
                "granted_option_shares": 1_000_000,
                "granted_options_at_exit": "left_out",
                "sheets": [TA_SHEET_2, TA_SHEET_1],
            },
            "sheet 2 needs target_pool_basis: the cap table has granted options, so say whether the sheet's pool "
            "percent counts the unissued pool alone (unissued) or the granted options too (unissued_and_granted), as "
            "the sheet words it; it is never assumed",
        ),
        (
            {"existing_series": [{"shares": 1_000_000, "invested": "1000000", "participation": "none"}]},
            "an existing series in existing_series gives preference_multiple and participation (that series' own "
            "terms, from the founder): they are never assumed",
        ),
        (
            {
                "existing_instruments": [
                    {"kind": "note", "principal": "500000", "interest_rate_percent": "6", "months_outstanding": 12}
                ]
            },
            "an existing note in existing_instruments gives compounding (simple, annual or monthly): it is never "
            "assumed",
        ),
        (
            {
                "existing_instruments": [
                    {"kind": "safe", "purchase_amount": "5000000", "valuation_cap": "10000000"},
                    {"kind": "safe", "purchase_amount": "5000000", "valuation_cap": "10000000"},
                ]
            },
            "the capped SAFEs' purchase_amount / valuation_cap add up to 100.0000%: at their caps they would own the "
            "whole company",
        ),
    ],
    ids=["R1", "R2", "R13", "R14a", "R14b", "R10", "R11", "R16", "R7", "R8", "R9"],
)
def test_the_input_refuses_by_name(changes: dict[str, object], message: str) -> None:
    assert message in _refusal(_ta(**changes))


@pytest.mark.parametrize(
    ("sheet", "message"),
    [
        (
            {"pre_money": "10000000", "post_money": "12000000", "investment": "2000000", "preference": STANDARD},
            "give exactly one of pre_money, post_money (got 2)",
        ),
        (
            {"investment": "2000000", "preference": STANDARD, "stated_price_per_share": "1.00"},
            "give exactly one of pre_money, post_money (got 0): a sheet that states only a price per share, with no "
            "valuation, cannot be run here yet; give the valuation the sheet states",
        ),
        (
            {"post_money": "2000000", "investment": "2000000", "preference": STANDARD},
            "post_money must be above investment (the pre-money would be zero or less)",
        ),
        (
            {"pre_money": "8000000", "investment": "2000000", "target_pool_percent": "10", "preference": STANDARD},
            "target_pool_percent needs pool_timing: pre_money (the new pool is made inside the valuation, before the "
            "money) or post_money (topped up after the money), as the term sheet says; it is never assumed",
        ),
        (
            {
                "pre_money": "8000000",
                "investment": "2000000",
                "target_pool_percent": "80",
                "pool_timing": "pre_money",
                "preference": STANDARD,
            },
            "target_pool_percent must be below pre_money / (pre_money + investment) = 80.0000%: a larger pool leaves "
            "no positive share price",
        ),
        (
            {
                "post_money": "10000000",
                "investment": "3200000",
                "target_pool_percent": "68",
                "pool_timing": "pre_money",
                "preference": STANDARD,
            },
            "target_pool_percent must be below (post_money - investment) / post_money = 68.0000%: a larger pool "
            "leaves no positive share price",
        ),
        (
            {"pre_money": "8000000", "investment": "2000000", "pool_timing": "pre_money", "preference": STANDARD},
            "pool_timing is given, but this sheet sets no pool target (target_pool_percent is missing or 0): with no "
            "top-up the timing changes nothing; leave it out, or give the sheet's target",
        ),
        (
            {
                "pre_money": "8000000",
                "investment": "2000000",
                "target_pool_percent": "0",
                "pool_timing": "post_money",
                "preference": STANDARD,
            },
            "pool_timing is given, but this sheet sets no pool target (target_pool_percent is missing or 0): with no "
            "top-up the timing changes nothing; leave it out, or give the sheet's target",
        ),
        (
            {"pre_money": "8000000", "investment": "2000000", "target_pool_basis": "unissued", "preference": STANDARD},
            "target_pool_basis is given, but this sheet sets no pool target (target_pool_percent is missing or 0): "
            "leave it out, or give the sheet's target",
        ),
    ],
    ids=["R3-both", "R3-neither", "R4", "R5", "R6a", "R6b", "R15", "R15-zero", "R17"],
)
def test_a_sheet_refuses_by_name(sheet: dict[str, object], message: str) -> None:
    assert message in _refusal(_ta(sheets=[TA_SHEET_1, sheet]))


def test_pydantics_own_bounds_refuse_a_fifth_sheet_a_seventh_exit_and_a_control_term() -> None:
    assert "at most 4 items" in _refusal(_ta(sheets=[TA_SHEET_1] * (MAX_SHEETS + 1)))
    assert "at most 6 items" in _refusal(_ta(exit_amounts=["1000000"] * 7))
    assert "Extra inputs are not permitted" in _refusal(
        _ta(sheets=[{**TA_SHEET_1, "board": "2 investor seats"}, TA_SHEET_2])
    )
    assert "less than or equal to 4" in _refusal(_ta(reference_sheet=5))


def test_a_sheet_with_no_price_is_refused_naming_it() -> None:
    discount_safe = {"kind": "safe", "purchase_amount": "2000000", "discount_percent": "20"}
    sheets = [
        {"pre_money": "20000000", "investment": "2000000", "preference": STANDARD},
        {**TA_SHEET_2, "post_money": "4000000"},
    ]
    inputs = TermSheetCompareInput.model_validate(_ta(existing_instruments=[discount_safe], sheets=sheets))

    with pytest.raises(RoundHasNoPrice) as refused:
        module.compute_term_sheet_compare(inputs)
    assert str(refused.value) == (
        "sheet 2: the SAFEs and notes converting off their cap take the whole pre-money valuation: no positive price"
    )


def test_a_conversion_that_does_not_settle_is_refused_naming_the_sheet(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    real = module.work_round

    def unsettled(shape: Any, label: str) -> Any:
        calls.append(label)
        if len(calls) == 2:
            raise ConversionDidNotSettle("which SAFEs and notes convert at their cap still changed after 2 passes")
        return real(shape, label)

    monkeypatch.setattr(module, "work_round", unsettled)
    with pytest.raises(ConversionDidNotSettle) as refused:
        term_sheet_compare(**TERM_SHEETS_TA)
    assert str(refused.value) == "sheet 2: which SAFEs and notes convert at their cap still changed after 2 passes"


def test_an_exit_with_no_stable_choice_is_refused_naming_the_sheet_and_the_exit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unstable(*_: object) -> Any:
        raise NoConversionEquilibrium("no stable choice of which preferred classes convert was found in 2 passes")

    monkeypatch.setattr(module, "split_by_group", unstable)
    with pytest.raises(NoConversionEquilibrium) as refused:
        term_sheet_compare(**TERM_SHEETS_TA)
    assert str(refused.value).startswith("sheet 1, exit $10,000,000: no stable choice")


# --- Empty and edge cases -------------------------------------------------------------------------------------------


def _plain(**changes: object) -> dict[str, Any]:
    """A cap table of 10,000,000 founder shares only, with one plain sheet, exits and the pool left out."""
    fields: dict[str, Any] = {
        "founder_shares": 10_000_000,
        "team_common_shares": 0,
        "granted_option_shares": 0,
        "unissued_pool_shares": 0,
        "sheets": [{"pre_money": "8000000", "investment": "2000000", "preference": STANDARD}],
        "exit_amounts": ["10000000"],
        "pool_at_exit": "left_out",
    }
    return {**fields, **changes}


def test_e1_no_instrument_and_no_target_prices_at_v_over_fd_and_raises_no_pool_flag() -> None:
    result = term_sheet_compare(**_ta(sheets=[TA_SHEET_2, TA_SHEET_2], reference_sheet=None))

    for outcome in result.sheets:
        assert outcome.price_per_share.exact == Fraction(45, 4) * _M / (9 * _M)
        assert outcome.new_pool_shares.exact == 0
        assert not {"pool_already_large_enough", "pool_in_pre_money_lowers_price"} & set(outcome.flags)


def test_e2_a_zero_target_behaves_as_none_and_needs_no_timing() -> None:
    zero = term_sheet_compare(
        **_plain(
            sheets=[
                {"pre_money": "8000000", "investment": "2000000", "target_pool_percent": "0", "preference": STANDARD}
            ]
        )
    )
    none = term_sheet_compare(**_plain())

    assert zero.sheets[0].price_per_share == none.sheets[0].price_per_share
    assert zero.sheets[0].target_pool is not None and zero.sheets[0].target_pool.exact == 0
    assert none.sheets[0].target_pool is None
    assert zero.sheets[0].flags == none.sheets[0].flags == ()


def test_e3_no_unissued_pool_and_no_top_up_shows_no_pool_group() -> None:
    assert term_sheet_compare(**_plain()).groups == ("founders", "new_money")


def test_e4_a_target_today_s_pool_already_meets_makes_no_new_pool() -> None:
    sheet = {
        "pre_money": "8000000",
        "investment": "2000000",
        "target_pool_percent": "10",
        "pool_timing": "pre_money",
        "preference": STANDARD,
    }
    result = term_sheet_compare(**_plain(founder_shares=8_000_000, unissued_pool_shares=2_000_000, sheets=[sheet]))

    assert result.sheets[0].new_pool_shares.exact == 0
    assert result.sheets[0].flags == ("pool_already_large_enough",)
    assert result.sheets[0].price_per_share.exact == Fraction(4, 5)


def test_e5_a_stated_post_money_with_the_pool_after_the_money_comes_to_more_than_it() -> None:
    sheet = {
        "post_money": "10000000",
        "investment": "8000000",
        "target_pool_percent": "25",
        "pool_timing": "post_money",
        "preference": STANDARD,
    }
    outcome = term_sheet_compare(**_plain(sheets=[sheet])).sheets[0]

    assert outcome.flags == ("pool_in_post_money_dilutes_investor", "post_money_excludes_pool_top_up")
    price, pool = outcome.price_per_share.exact, outcome.new_pool_shares.exact
    assert outcome.post_money_at_round_price.exact == outcome.post_money.exact + pool * price


def test_e6_e7_an_exit_of_zero_and_one_below_the_preferences() -> None:
    result = term_sheet_compare(**_tb(exit_amounts=["0", "5000000"]))
    second = result.sheets[_SECOND]

    for outcome in result.sheets:
        assert all(payout.payout.exact == 0 for payout in outcome.exits[0].payouts)
    low = second.exits[1]
    assert sum(payout.payout.rounded for payout in low.payouts) == Decimal("5000000.00")
    assert _exact_paid(low, "founders") == 0 and _exact_paid(low, "option_pool") == 0
    # Every class is rank 1 under sheet 2: $5M is shared pro rata to what each is owed (2M, 2M and 12M).
    assert [item.payout.exact for item in low.classes] == [625_000, 625_000, 3_750_000]


def test_e8_e9_exits_are_kept_as_given_repeated_and_out_of_order() -> None:
    result = term_sheet_compare(**_ta(exit_amounts=["50000000", "10000000", "50000000"]))

    for outcome in result.sheets:
        assert [item.exit_amount.exact for item in outcome.exits] == [50 * _M, 10 * _M, 50 * _M]
        assert outcome.exits[0] == outcome.exits[2]


def test_e10_a_reference_in_the_middle_gives_the_others_in_order() -> None:
    result = term_sheet_compare(**_ta(sheets=[TA_SHEET_1, TA_SHEET_2, TA_SHEET_1], reference_sheet=2))

    assert [(item.index, item.reference) for item in result.differences] == [(1, 2), (3, 2)]


def _price_case(pre_money: str, stated: str) -> Any:
    sheet = {"pre_money": pre_money, "investment": "2000000", "preference": STANDARD, "stated_price_per_share": stated}
    outcome = term_sheet_compare(**_plain(sheets=[sheet])).sheets[0]
    assert outcome.price_check is not None
    return outcome


@pytest.mark.parametrize(
    ("pre_money", "stated", "verdict", "cut", "places"),
    [
        ("12459000", "1.24", "mismatch", True, 2),
        ("12459000", "1.25", "consistent", False, 2),
        ("12500000", "1", "mismatch", False, 2),
        ("14900000", "1", "mismatch", False, 2),
        ("15449000", "1.5", "mismatch", False, 2),
        ("12449000", "1.2", "mismatch", False, 2),
        ("12449000", "1.24", "consistent", True, 2),
        ("12449000", "1.2449", "consistent", True, 4),
        ("33333333.33", "3.3333333", "consistent", True, 7),
        ("33333333.33", "3.3333334", "mismatch", False, 7),
    ],
)
def test_e12_e13_a_stated_price_is_compared_at_its_places_and_at_least_two(
    pre_money: str, stated: str, verdict: str, cut: bool, places: int
) -> None:
    outcome = _price_case(pre_money, stated)
    check = outcome.price_check

    assert (check.verdict, check.rounded_down, check.compared_places) == (verdict, cut, places)
    assert ("stated_price_mismatch" in outcome.flags) is (verdict == "mismatch")
    assert ("stated_price_rounded_down" in outcome.flags) is (verdict == "mismatch" and cut)


def test_e12_a_json_number_reaches_the_check_as_its_shortest_text() -> None:
    sheet = {"pre_money": "12449000", "investment": "2000000", "preference": STANDARD, "stated_price_per_share": 1.2}
    check = term_sheet_compare(**_plain(sheets=[sheet])).sheets[0].price_check

    assert check is not None and check.verdict == "mismatch" and check.stated.exact == Fraction(6, 5)


def test_e12_a_stated_1_against_the_ta_sheet_2_price_implies_more_pre_money_shares() -> None:
    sheet = {**TA_SHEET_2, "stated_price_per_share": "1"}
    check = term_sheet_compare(**_ta(sheets=[TA_SHEET_1, sheet])).sheets[_SECOND].price_check

    assert check is not None and check.verdict == "mismatch"
    assert check.implied_pre_money_shares.exact == Fraction(45, 4) * _M
    assert check.pre_money_shares.exact == 9 * _M


def test_e26_a_difference_finer_than_six_places_shows_at_the_stated_places() -> None:
    sheet = {**TA_SHEET_2, "stated_price_per_share": "1.2500004"}
    check = term_sheet_compare(**_ta(sheets=[TA_SHEET_1, sheet])).sheets[_SECOND].price_check

    assert check is not None and check.verdict == "mismatch" and check.compared_places == 7
    assert check.difference.rounded == Decimal("-0.0000004")


def test_e15_a_capped_participating_preference_stops_at_its_cap() -> None:
    capped = {**TA_SHEET_2, "preference": {"preference_multiple": "1", "participation": "capped", "cap_multiple": "2"}}
    outcome = term_sheet_compare(**_ta(sheets=[TA_SHEET_1, capped], exit_amounts=["20000000"])).sheets[_SECOND]

    (series,) = outcome.exits[0].classes
    assert series.payout.exact == 4 * _M and series.converts is False
    assert _exact_paid(outcome.exits[0], "founders") == 14 * _M


def test_e16_a_senior_new_series_is_paid_ahead_and_no_rank_is_assumed() -> None:
    junior_seed = {**TB_SEED, "rank": 2}
    senior = {**TB_SHEET_1, "preference": {"standard": True, "rank": 1}}
    outcome = term_sheet_compare(
        **_tb(existing_series=[junior_seed], sheets=[senior], exit_amounts=["5000000"])
    ).sheets[0]

    seed = outcome.exits[0].classes[0]
    assert seed.label == "existing series 1" and seed.payout.exact == 0
    assert "seniority_assumed_pari_passu" not in outcome.flags


# ``rank_case``: one rank given and the other not. The class given no rank is rank 1, paid first; with both at rank 1
# the seed and the new money share the $4M exit pro rata to what each is owed ($2M and $4M).
_RANK_CASES = {
    "seed-rank-2-sheet-none": (2, None, Decimal("0.00"), Decimal("4000000.00"), True),
    "seed-none-sheet-rank-2": (None, 2, Decimal("2000000.00"), Decimal("2000000.00"), True),
    "seed-none-sheet-none": (None, None, Decimal("1333333.33"), Decimal("2666666.67"), True),
    "seed-rank-1-sheet-rank-1": (1, 1, Decimal("1333333.33"), Decimal("2666666.67"), False),
}


@pytest.mark.parametrize(
    ("seed_rank", "sheet_rank", "seed_paid", "new_money_paid", "flagged"), _RANK_CASES.values(), ids=_RANK_CASES.keys()
)
def test_e16b_a_rank_given_on_one_side_only_pays_the_unranked_class_first(
    seed_rank: int | None, sheet_rank: int | None, seed_paid: Decimal, new_money_paid: Decimal, flagged: bool
) -> None:
    outcome = term_sheet_compare(**rank_case(seed_rank, sheet_rank)).sheets[0]

    seed, new_money = outcome.exits[0].classes
    assert (seed.label, new_money.label) == ("existing series 1", "new money")
    assert (seed.payout.rounded, new_money.payout.rounded) == (seed_paid, new_money_paid)
    assert ("seniority_assumed_pari_passu" in outcome.flags) is flagged


def test_e16c_the_unranked_existing_series_are_numbered_from_one() -> None:
    inputs = TermSheetCompareInput.model_validate(
        _tb(existing_series=[UNRANKED_SEED, TB_SEED, UNRANKED_SEED], existing_instruments=[])
    )

    assert inputs.unranked_series == (1, 3)


def test_e17_a_sheet_below_an_existing_series_price_is_flagged_as_a_down_round() -> None:
    low = {"pre_money": "6000000", "investment": "2000000", "preference": {"standard": True, "rank": 1}}
    outcome = term_sheet_compare(**_tb(existing_instruments=[], sheets=[low])).sheets[0]

    assert outcome.price_per_share.exact == Fraction(1, 2)
    assert "price_below_existing_series_price" in outcome.flags


def test_e18_an_mfn_safe_with_no_terms_converts_at_each_sheets_price() -> None:
    mfn = {"kind": "safe", "purchase_amount": "500000", "mfn": True}
    result = term_sheet_compare(**_ta(existing_instruments=[mfn]))

    for outcome in result.sheets:
        (row,) = outcome.conversions
        assert row.basis == "round_price" and row.conversion_price.exact == outcome.price_per_share.exact


def test_e19_a_dated_note_converts_the_same_amount_under_every_sheet() -> None:
    note = {
        "kind": "note",
        "principal": "500000",
        "interest_rate_percent": "8",
        "compounding": "simple",
        "issue_date": "2025-01-01",
        "conversion_date": "2026-01-01",
        "valuation_cap": "8000000",
    }
    result = term_sheet_compare(**_ta(existing_instruments=[note]))

    amounts = {outcome.conversions[0].converting_amount.exact for outcome in result.sheets}
    assert amounts == {Fraction(540_000)}
    assert all("note_interest_converts" in outcome.flags for outcome in result.sheets)
    assert [item.label for item in result.sheets[0].exits[0].classes] == ["note 1", "new money"]


def test_e20_a_post_money_less_a_tiny_investment_stays_exact_whatever_the_decimal_context() -> None:
    sheet = {"post_money": "9999999999999999.99", "investment": "0.000000000000001", "preference": STANDARD}
    fields = _plain(sheets=[sheet])
    expected = Fraction(Decimal("9999999999999999.99")) - Fraction(Decimal("0.000000000000001"))

    with decimal.localcontext() as context:
        context.prec = 5
        context.rounding = decimal.ROUND_FLOOR
        squeezed = term_sheet_compare(**fields)
    plain = term_sheet_compare(**fields)

    assert squeezed.sheets[0].pre_money.exact == expected == plain.sheets[0].pre_money.exact
    assert squeezed == plain
    assert exact_decimal(expected) == Decimal("9999999999999999.989999999999999")


def test_e21_the_worst_case_finishes_in_under_a_second() -> None:
    series = [{**TB_SEED, "rank": rank} for rank in range(1, 7)]
    instruments = [
        {"kind": "safe", "purchase_amount": "250000", "valuation_cap": f"{cap}000000"} for cap in (10, 12, 15, 20)
    ]
    sheet = {
        "pre_money": "40000000",
        "investment": "10000000",
        "target_pool_percent": "10",
        "pool_timing": "pre_money",
        "preference": {"preference_multiple": "1", "participation": "capped", "cap_multiple": "3", "rank": 1},
    }
    fields = _tb(
        existing_series=series,
        existing_instruments=instruments,
        sheets=[sheet] * MAX_SHEETS,
        exit_amounts=[f"{amount}000000" for amount in (5, 20, 40, 80, 150, 400)],
        reference_sheet=1,
    )

    started = time.perf_counter()
    result = term_sheet_compare(**fields)
    elapsed = time.perf_counter() - started

    assert len(result.sheets) == MAX_SHEETS and len(result.sheets[0].exits[0].classes) == 11
    assert elapsed < 1.0, elapsed


def test_e22_an_instrument_off_its_cap_under_one_sheet_and_on_it_under_another() -> None:
    safe = {**TB_SAFE, "valuation_cap": "20000000"}
    result = term_sheet_compare(**_tb(existing_instruments=[safe]))
    first, second = result.sheets
    (row_1,), (row_2,) = first.conversions, second.conversions

    assert row_1.basis == "round_price" and row_1.cap_price is not None and row_1.cap_price.exact == Fraction(40, 27)
    assert first.price_per_share.exact == Fraction(4, 3) and row_1.shares.exact == Fraction(3, 2) * _M
    assert "converted_below_sheet_price" not in first.flags
    assert row_2.basis == "cap" and row_2.conversion_price.exact == Fraction(3, 2)
    assert second.price_per_share.exact == Fraction(63, 37)
    assert second.company_capitalization.exact == Fraction(40 * _M, 3)
    assert row_2.shares.exact == Fraction(4 * _M, 3)
    assert second.new_pool_shares.exact == Fraction(23 * _M, 14) and second.investor_shares.exact == Fraction(
        148 * _M, 21
    )
    assert "converted_below_sheet_price" in second.flags


def test_e23_a_pool_after_the_money_past_v_over_v_plus_i_is_not_refused() -> None:
    sheet = {
        "pre_money": "2000000",
        "investment": "8000000",
        "target_pool_percent": "25",
        "pool_timing": "post_money",
        "preference": STANDARD,
    }
    outcome = term_sheet_compare(**_plain(sheets=[sheet])).sheets[0]

    assert outcome.price_per_share.exact == Fraction(1, 5)
    assert outcome.investor_shares.exact == 40 * _M
    assert outcome.new_pool_shares.exact == Fraction(50 * _M, 3)
    assert outcome.total_shares.exact == Fraction(200 * _M, 3)
    assert _ownership(outcome, "option_pool") == Fraction(1, 4)
    assert outcome.flags == ("pool_in_post_money_dilutes_investor",)


def _ta_with_options(**changes: object) -> dict[str, Any]:
    """Company TA with the team's 1,000,000 as granted options rather than issued common."""
    sheet_1 = {**TA_SHEET_1, "target_pool_basis": changes.pop("basis", "unissued")}
    return _ta(team_common_shares=0, granted_option_shares=1_000_000, sheets=[sheet_1, TA_SHEET_2], **changes)


def test_e24_a_pool_percent_that_counts_granted_options() -> None:
    counted = term_sheet_compare(**_ta_with_options(basis="unissued_and_granted", granted_options_at_exit="exercised"))
    unissued = term_sheet_compare(**_ta_with_options(granted_options_at_exit="exercised"))
    first = counted.sheets[_FIRST]

    assert unissued.sheets[_FIRST].price_per_share.exact == 1
    assert first.price_per_share.exact == Fraction(8, 7)
    assert first.new_pool_shares.exact == 187_500 and first.investor_shares.exact == 1_750_000
    assert first.total_shares.exact == 10_937_500
    assert _ownership(first, "founders") == Fraction(16, 25)
    assert first.effective_pre_money.exact == Fraction(64 * _M, 7)
    assert [line.value.rounded for line in first.pre_money_split] == [
        Decimal("9142857.14"),
        Decimal("1142857.14"),
        Decimal("214285.72"),
        Decimal("0.00"),
    ]
    check = first.price_check
    assert check is not None and check.verdict == "mismatch"
    assert check.implied_pre_money_shares.exact == 10_500_000 and check.pre_money_shares.exact == 9_187_500


def test_e25_granted_options_left_out_leave_the_founders_alone_as_common() -> None:
    result = term_sheet_compare(**_ta_with_options(granted_options_at_exit="left_out"))
    first, second = result.sheets

    assert _founders_difference(result, 0) == Fraction(-490 * _M, 387)
    assert _founders_difference(result, 1) == Fraction(70 * _M, 387)
    assert result.differences[0].exits[0].payouts[0].difference.rounded == Decimal("-1266149.87")
    assert result.differences[0].exits[1].payouts[0].difference.rounded == Decimal("180878.55")
    assert [_paid(first.exits[index], "founders") for index in (0, 1)] == [
        Decimal("7777777.78"),
        Decimal("38888888.89"),
    ]
    assert [_paid(second.exits[index], "founders") for index in (0, 1)] == [
        Decimal("6511627.91"),
        Decimal("39069767.44"),
    ]
    assert all(item.exits[0].classes[0].converts is (item.index == 1) for item in result.sheets)
    # The team still owns its options in the ownership lines, and is paid nothing for them.
    assert _ownership(first, "team") == Fraction(2, 25) and _exact_paid(first.exits[0], "team") == 0


def test_e27_exercised_options_pay_as_issued_common_does() -> None:
    options = term_sheet_compare(**_ta_with_options(granted_options_at_exit="exercised"))
    common = term_sheet_compare(**TERM_SHEETS_TA)

    for left, right in zip(options.sheets, common.sheets, strict=True):
        assert [item.payouts for item in left.exits] == [item.payouts for item in right.exits]
    assert _founders_difference(options, 0) == Fraction(-3_500_000, 3)


@pytest.mark.parametrize("basis", ["unissued", "unissued_and_granted"])
def test_e28_with_no_granted_options_the_pool_basis_changes_nothing(basis: str) -> None:
    given = term_sheet_compare(**_ta(sheets=[{**TA_SHEET_1, "target_pool_basis": basis}, TA_SHEET_2]))
    plain = term_sheet_compare(**TERM_SHEETS_TA)

    assert given.sheets[0].model_dump(exclude={"target_pool_basis"}) == plain.sheets[0].model_dump(
        exclude={"target_pool_basis"}
    )
    assert given.sheets[0].target_pool_basis == basis


# --- Properties on seeded random inputs the model accepts ------------------------------------------------------------


def _random_sheet(rng: random.Random, granted: int) -> dict[str, Any]:
    pre_money = rng.randrange(4, 60) * _M
    investment = rng.randrange(1, 4 * pre_money // _M // 3 + 2) * _M // 2 + 250_000
    sheet: dict[str, Any] = {"investment": str(investment)}
    if rng.random() < 0.5:
        sheet["pre_money"] = str(pre_money)
    else:
        sheet["post_money"] = str(pre_money + investment)
    if rng.random() < 0.6:
        sheet["target_pool_percent"] = str(rng.randrange(1, 21))
        sheet["pool_timing"] = rng.choice(["pre_money", "post_money"])
        if granted:
            sheet["target_pool_basis"] = rng.choice(["unissued", "unissued_and_granted"])
    if rng.random() < 0.3:
        sheet["preference"] = {
            "preference_multiple": rng.choice(["1", "1.5", "2"]),
            "participation": rng.choice(["none", "full"]),
        }
    else:
        sheet["preference"] = STANDARD
    if rng.random() < 0.3:
        sheet["stated_price_per_share"] = f"{rng.randrange(50, 400) / 100:.2f}"
    return sheet


def _random_inputs(rng: random.Random) -> dict[str, Any]:
    """A cap table, one to four sheets and exits the model accepts, with small capped SAFEs so every round prices."""
    granted = rng.choice([0, rng.randrange(1, 1_500_000)])
    fields: dict[str, Any] = {
        "founder_shares": rng.randrange(2_000_000, 9_000_000),
        "team_common_shares": rng.choice([0, rng.randrange(1, 1_500_000)]),
        "granted_option_shares": granted,
        "unissued_pool_shares": rng.choice([0, rng.randrange(1, 2_500_000)]),
        "existing_series": [
            {
                "shares": rng.randrange(500_000, 3_000_000),
                "invested": str(rng.randrange(1, 5) * _M),
                "preference_multiple": "1",
                "participation": "none",
            }
            for _ in range(rng.randrange(0, 3))
        ],
        "existing_instruments": [
            {
                "kind": "safe",
                "purchase_amount": str(rng.randrange(1, 5) * 50_000),
                "valuation_cap": str(rng.randrange(4, 30) * _M),
                **({"discount_percent": "20"} if rng.random() < 0.4 else {}),
            }
            for _ in range(rng.randrange(0, 3))
        ],
        "sheets": [_random_sheet(rng, granted) for _ in range(rng.randrange(1, MAX_SHEETS + 1))],
        "exit_amounts": [str(rng.randrange(0, 200) * 500_000) for _ in range(rng.randrange(1, 4))],
        "pool_at_exit": rng.choice(["as_common", "left_out"]),
    }
    if granted:
        fields["granted_options_at_exit"] = rng.choice(["exercised", "left_out"])
    return fields


def _samples() -> list[dict[str, Any]]:
    rng = random.Random(_SEED)
    samples: list[dict[str, Any]] = []
    while len(samples) < _SAMPLES:
        fields = _random_inputs(rng)
        try:
            term_sheet_compare(**fields)
        except (ValidationError, RoundHasNoPrice):
            continue
        samples.append(fields)
    return samples


_PROPERTY_SAMPLES = _samples()


def _sheet_view(outcome: SheetOutcome) -> tuple[object, ...]:
    """A sheet's own figures with the groups it gives no share dropped: what must not depend on the other sheets."""
    held = {stake.group for stake in outcome.stakes if stake.shares.exact != 0}
    return (
        outcome.price_per_share,
        outcome.new_pool_shares,
        outcome.total_shares,
        tuple(stake for stake in outcome.stakes if stake.group in held),
        tuple(
            (item.exit_amount, tuple(payout for payout in item.payouts if payout.group in held), item.classes)
            for item in outcome.exits
        ),
        outcome.price_check,
        outcome.flags,
    )


@pytest.mark.parametrize("fields", _PROPERTY_SAMPLES)
def test_p1_each_sheet_is_the_same_permuted_or_alone(fields: dict[str, Any]) -> None:
    together = term_sheet_compare(**fields)
    reversed_sheets = term_sheet_compare(**{**fields, "sheets": fields["sheets"][::-1]})

    for outcome, mirrored in zip(together.sheets, reversed_sheets.sheets[::-1], strict=True):
        assert _sheet_view(outcome) == _sheet_view(mirrored)
        alone = term_sheet_compare(**{**fields, "sheets": [fields["sheets"][outcome.index - 1]]})
        assert _sheet_view(outcome) == _sheet_view(alone.sheets[0])


@pytest.mark.parametrize("fields", _PROPERTY_SAMPLES)
def test_p2_p3_p4_each_sheet_agrees_with_the_round_pool_and_deal_check_scenarios(fields: dict[str, Any]) -> None:
    result = term_sheet_compare(**fields)
    inputs = result.inputs
    fully_diluted = int(result.fully_diluted_shares.exact)
    unissued = inputs.unissued_pool_shares
    for sheet, outcome in zip(inputs.sheets, result.sheets, strict=True):
        if inputs.granted_option_shares and sheet.target_pool_basis == "unissued_and_granted":
            continue
        pre_money = exact_decimal(outcome.pre_money.exact)
        target = sheet.target_pool_percent if sheet.has_target and sheet.target_pool_percent is not None else Decimal(0)
        timing = sheet.pool_timing or "pre_money"
        holders_share = outcome.pre_money.exact / outcome.post_money.exact
        fits = Fraction(target) / 100 < holders_share
        if inputs.existing_instruments and fits:
            round_result = compute_round(
                RoundInput(
                    fully_diluted_shares=fully_diluted,
                    unissued_pool_shares=unissued,
                    pre_money=pre_money,
                    investment=sheet.investment,
                    target_pool_percent=target,
                    pool_timing=timing,
                    instruments=inputs.existing_instruments,
                )
            )
            assert round_result.price_per_share == outcome.price_per_share
            assert round_result.company_capitalization == outcome.company_capitalization
            assert round_result.new_pool_shares == outcome.new_pool_shares
            assert round_result.investor_shares == outcome.investor_shares
            assert round_result.conversions == outcome.conversions
        if not inputs.existing_instruments and sheet.has_target and fits:
            pool = compute_pool(
                PoolInput(
                    fully_diluted_shares=fully_diluted,
                    unissued_pool_shares=unissued,
                    pre_money=pre_money,
                    investment=sheet.investment,
                    target_pool_percent=target,
                    pool_timing=timing,
                )
            )
            table = pool.pool_in_pre_money if timing == "pre_money" else pool.pool_in_post_money
            assert table.price_per_share.exact == outcome.price_per_share.exact
            assert table.new_pool_shares.exact == outcome.new_pool_shares.exact
            assert table.investor_shares.exact == outcome.investor_shares.exact
            assert table.total_shares.exact == outcome.total_shares.exact
            assert table.effective_pre_money.exact == outcome.effective_pre_money.exact
        if not inputs.existing_instruments and not sheet.has_target:
            deal = compute_deal_check(
                DealCheckInput(
                    investment=sheet.investment,
                    pre_money=pre_money,
                    fully_diluted_shares=fully_diluted,
                    unissued_pool_shares=unissued,
                )
            )
            assert deal.path == "plain"
            assert deal.price_per_share is not None and deal.price_per_share.exact == outcome.price_per_share.exact
            assert deal.effective_pre_money.exact == outcome.effective_pre_money.exact


@pytest.mark.parametrize("fields", _PROPERTY_SAMPLES)
def test_p5_a_post_money_sheet_equals_the_same_sheet_given_its_pre_money(fields: dict[str, Any]) -> None:
    result = term_sheet_compare(**fields)
    as_pre = [
        {
            **{key: value for key, value in sheet.items() if key != "post_money"},
            "pre_money": str(exact_decimal(outcome.pre_money.exact)),
        }
        for sheet, outcome in zip(fields["sheets"], result.sheets, strict=True)
    ]
    restated = term_sheet_compare(**{**fields, "sheets": as_pre})

    for outcome, again in zip(result.sheets, restated.sheets, strict=True):
        assert outcome.model_dump(exclude={"valuation_basis", "flags"}) == again.model_dump(
            exclude={"valuation_basis", "flags"}
        )
        assert set(outcome.flags) - {"post_money_excludes_pool_top_up"} == set(again.flags)


@pytest.mark.parametrize("fields", _PROPERTY_SAMPLES)
def test_p6_payouts_stakes_and_the_pre_money_split_add_up(fields: dict[str, Any]) -> None:
    for outcome in term_sheet_compare(**fields).sheets:
        for item in outcome.exits:
            assert sum(payout.payout.rounded for payout in item.payouts) == item.exit_amount.rounded
            assert sum(payout.payout.exact for payout in item.payouts) == item.exit_amount.exact
        assert sum(stake.ownership.exact for stake in outcome.stakes) == 1
        assert sum(line.value.rounded for line in outcome.pre_money_split) == outcome.pre_money.rounded
        assert sum(line.value.exact for line in outcome.pre_money_split) == outcome.pre_money.exact


@pytest.mark.parametrize("fields", _PROPERTY_SAMPLES)
def test_p7_differences_turn_over_exactly_when_the_reference_does(fields: dict[str, Any]) -> None:
    first = {key: value for key, value in fields["sheets"][0].items() if key != "stated_price_per_share"}
    valuation = "pre_money" if "pre_money" in first else "post_money"
    second = {**first, valuation: str(Decimal(first[valuation]) + _M), "preference": FULL_PARTICIPATION}
    sheets = [first, second]
    one = term_sheet_compare(**{**fields, "sheets": sheets, "reference_sheet": 1})
    two = term_sheet_compare(**{**fields, "sheets": sheets, "reference_sheet": 2})
    (forward,), (backward,) = one.differences, two.differences

    assert forward.payouts_compared and backward.payouts_compared
    for name in ("pre_money", "price_per_share", "effective_pre_money", "post_money", "investment"):
        assert getattr(forward, name).exact == -getattr(backward, name).exact, name
    assert [item.difference.exact for item in forward.ownership] == [
        -item.difference.exact for item in backward.ownership
    ]
    for mine, theirs in zip(forward.exits, backward.exits, strict=True):
        assert [item.difference.exact for item in mine.payouts] == [-item.difference.exact for item in theirs.payouts]


@pytest.mark.parametrize("fields", _PROPERTY_SAMPLES)
def test_p8_a_topped_up_pool_holds_exactly_its_target_on_its_basis(fields: dict[str, Any]) -> None:
    result = term_sheet_compare(**fields)
    unissued, granted = result.inputs.unissued_pool_shares, result.inputs.granted_option_shares
    for sheet, outcome in zip(result.inputs.sheets, result.sheets, strict=True):
        if outcome.new_pool_shares.exact == 0 or sheet.target_pool_percent is None:
            continue
        counted = unissued + (granted if sheet.target_pool_basis == "unissued_and_granted" else 0)
        target = Fraction(sheet.target_pool_percent) / 100
        assert (counted + outcome.new_pool_shares.exact) / outcome.total_shares.exact == target


def test_the_property_samples_reach_every_kind_of_sheet() -> None:
    """The seeded samples hold post-money sheets, both timings, both bases, SAFEs and several sheets at once."""
    sheets = [sheet for fields in _PROPERTY_SAMPLES for sheet in fields["sheets"]]

    assert any("post_money" in sheet for sheet in sheets) and any("pre_money" in sheet for sheet in sheets)
    assert {sheet.get("pool_timing") for sheet in sheets} >= {"pre_money", "post_money"}
    assert {sheet.get("target_pool_basis") for sheet in sheets} >= {"unissued", "unissued_and_granted"}
    assert any(fields["existing_instruments"] for fields in _PROPERTY_SAMPLES)
    assert any(len(fields["sheets"]) > 2 for fields in _PROPERTY_SAMPLES)
