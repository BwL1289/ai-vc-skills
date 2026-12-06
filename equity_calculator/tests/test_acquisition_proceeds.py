"""The acquisition proceeds scenario: the worked examples to the cent, the option scan, the escrow conventions, the
carve-out's cost, every refusal, the bounds, the edge cases and the timing at the limits.

Every figure was worked by hand with exact fractions on the waterfall's own ``split_exit``; worked example XA reproduces
the NVCA model charter footnote's own figures. Pure checks:
no network, nothing written outside ``tmp_path``, no mocks but the one stubbed waterfall that shows a payout falling.
"""

from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from decimal import Decimal
from fractions import Fraction
from typing import Any

import pytest
from equity_calculator import acquisition_proceeds as module
from equity_calculator.acquisition_proceeds import (
    OptionsExitShape,
    ProceedsFellBetweenPoints,
    WaterfallRun,
    conversion_search,
    options_waterfall,
)
from equity_calculator.errors import EquityComputeError, NoConversionEquilibrium
from equity_calculator.layout_acquisition_proceeds import acquisition_proceeds_sheet
from equity_calculator.schemas.equity_acquisition_proceeds import (
    MAX_OPTION_LINES,
    MAX_SERIES,
    AcquisitionProceedsInput,
    AcquisitionProceedsResult,
    HolderProceeds,
)
from equity_calculator.schemas.equity_waterfall import PreferredClass
from equity_calculator.waterfall import default_pass_limit
from pydantic import ValidationError
from tests.support import WATERFALL_A, WATERFALL_B, WATERFALL_COMMON, waterfall
from tests.support_acquisition import (
    ACQUISITION_BARE,
    ACQUISITION_XA,
    ACQUISITION_XA_PRO_RATA,
    ACQUISITION_XB,
    acquisition_input,
    acquisition_proceeds,
    option,
    series,
)

_CONTINGENT = "contingent_consideration"
_PRO_RATA = "pro_rata_withheld"
_XB_PRO_RATA = {**ACQUISITION_XB, "escrow_allocation": _PRO_RATA}
_ONE_PASS = 1
_CHILD_TIMEOUT_S = 120
_WORST_CASE_SECONDS = 1.0
_SEEDS = 20


def _row(result: AcquisitionProceedsResult, holder: str, index: int | None = None) -> HolderProceeds:
    return next(row for row in result.holders if row.holder == holder and row.index == index)


def _column(result: AcquisitionProceedsResult, point: str) -> list[Fraction]:
    """Every holder row's exact payout at ``point``, in the rows' order."""
    field = {"at_close": "at_close", "none_earned": "none_earned", "part_earned": "part_earned", "at_most": "at_most"}
    values = []
    for row in result.holders:
        value = getattr(row, field[point])
        assert value is not None
        values.append(value.exact)
    return values


def _flag_sentence(result: AcquisitionProceedsResult, flag: str) -> str:
    sheet = acquisition_proceeds_sheet(result)
    return next(line.how for line in sheet.lines if line.key == f"flag_{flag}")


def _counting(monkeypatch: pytest.MonkeyPatch) -> list[Fraction]:
    """Count the waterfall runs ``compute`` makes, by the amount each splits."""
    amounts: list[Fraction] = []
    real = module.options_waterfall

    def counted(amount: Fraction, inputs: AcquisitionProceedsInput) -> WaterfallRun:
        amounts.append(amount)
        return real(amount, inputs)

    monkeypatch.setattr(module, "options_waterfall", counted)
    return amounts


# Success: the worked examples, exactly.


def test_xa_contingent_reproduces_the_nvca_footnote() -> None:
    result = acquisition_proceeds(**ACQUISITION_XA)
    founders, series_1 = _row(result, "founders"), _row(result, "series", 1)

    assert [row.holder for row in result.holders] == ["founders", "series"]
    assert (founders.at_close.exact, founders.at_most.exact) == (35, 50)
    assert (series_1.at_close.exact, series_1.at_most.exact) == (100, 100)
    assert (founders.escrow_at_risk.exact, series_1.escrow_at_risk.exact) == (15, 0)
    assert founders.at_close_other_convention is not None and series_1.at_close_other_convention is not None
    assert (founders.at_close_other_convention.exact, series_1.at_close_other_convention.exact) == (45, 90)
    assert result.summary.founders_share_of_headline_at_close.exact == Fraction(7, 30)
    assert result.summary.founders_share_of_most_price.exact == Fraction(1, 3)
    assert result.flags == (
        "escrow_borne_below_paid_preferences",
        "escrow_convention_changes_payouts",
        "no_option_lines_given",
    )
    assert [point.point for point in result.points] == ["at_close", "none_earned", "at_most"]


def test_xa_pro_rata_reproduces_the_nvca_footnote() -> None:
    result = acquisition_proceeds(**ACQUISITION_XA_PRO_RATA)
    founders, series_1 = _row(result, "founders"), _row(result, "series", 1)

    assert (founders.at_close.exact, series_1.at_close.exact) == (45, 90)
    assert (founders.at_most.exact, series_1.at_most.exact) == (50, 100)
    assert (founders.escrow_at_risk.exact, series_1.escrow_at_risk.exact) == (5, 10)
    assert founders.at_close_other_convention is not None and series_1.at_close_other_convention is not None
    assert (founders.at_close_other_convention.exact, series_1.at_close_other_convention.exact) == (35, 100)
    close = result.points[0]
    assert (close.common_per_share.exact, close.common_per_share_paid.exact) == (Fraction(1, 2), Fraction(9, 20))
    assert close.waterfall_amount.exact == 150 and close.pro_rata_factor.exact == Fraction(9, 10)
    assert result.flags == ("escrow_convention_changes_payouts", "no_option_lines_given")
    assert result.summary.founders_share_of_headline_at_close.rounded == Decimal("0.300000")


_XB_PAYOUTS = {
    "at_close": [17_250_000, 2_875_000, 10_000_000, 1_875_000],
    "none_earned": [20_250_000, 3_375_000, 10_000_000, 2_375_000],
    "part_earned": [25_875_000, 4_312_500, 10_000_000, 3_312_500],
    "at_most": [31_200_000, 5_200_000, 10_400_000, 4_200_000],
}


def test_xb_contingent_every_figure(monkeypatch: pytest.MonkeyPatch) -> None:
    runs = _counting(monkeypatch)
    result = acquisition_proceeds(**ACQUISITION_XB)

    assert [(row.holder, row.index) for row in result.holders] == [
        ("founders", None),
        ("other_common", None),
        ("series", 1),
        ("option_line", 1),
    ]
    for point, payouts in _XB_PAYOUTS.items():
        assert _column(result, point) == payouts, point
    assert [point.common_per_share.exact for point in result.points] == [
        Fraction(23, 8),
        Fraction(27, 8),
        Fraction(69, 16),
        Fraction(26, 5),
    ]
    assert [point.amount_shared.exact for point in result.points] == [32_000_000, 36_000_000, 43_500_000, 51_000_000]
    assert [point.series_converts for point in result.points] == [(False,), (False,), (False,), (True,)]
    assert all(point.option_lines_moneyness == ("in_the_money",) for point in result.points)
    uses = result.uses
    assert (uses.closing_cash.exact, uses.net_proceeds_at_most.exact, uses.most_price.exact) == (
        32_000_000,
        51_000_000,
        55_000_000,
    )
    assert [row.escrow_at_risk.exact for row in result.holders] == [3_000_000, 500_000, 0, 500_000]
    assert [row.earn_out_at_stake.exact for row in result.holders] == [10_950_000, 1_825_000, 400_000, 1_825_000]
    earned = [row.earned_at_percent for row in result.holders]
    assert [value.exact for value in earned if value is not None] == [5_625_000, 937_500, 0, 937_500]
    assert result.summary.founders_share_of_headline_at_close.exact == Fraction(69, 160)
    assert result.summary.founders_share_of_most_price.exact == Fraction(156, 275)
    other = [row.at_close_other_convention for row in result.holders]
    assert [value.exact for value in other if value is not None] == [
        18_000_000,
        3_000_000,
        Fraction(80_000_000, 9),
        Fraction(19_000_000, 9),
    ]
    close_costs = [row.carve_out_cost_at_close for row in result.holders]
    most_costs = [row.carve_out_cost_at_most for row in result.holders]
    assert [value.exact for value in close_costs if value is not None] == [750_000, 125_000, 0, 125_000]
    assert [value.exact for value in most_costs if value is not None] == [600_000, 100_000, 200_000, 100_000]
    assert len(runs) == 6 and len(set(runs)) == 6
    assert result.flags == (
        "escrow_borne_below_paid_preferences",
        "escrow_convention_changes_payouts",
        "conversion_changes_between_points",
        "carve_out_comes_from_price",
    )


def test_xb_pro_rata_scales_the_close_and_leaves_the_later_points(monkeypatch: pytest.MonkeyPatch) -> None:
    runs = _counting(monkeypatch)
    result = acquisition_proceeds(**_XB_PRO_RATA)
    contingent = acquisition_proceeds(**ACQUISITION_XB)

    assert _column(result, "at_close") == [18_000_000, 3_000_000, Fraction(80_000_000, 9), Fraction(19_000_000, 9)]
    assert [row.at_close.rounded for row in result.holders] == [
        Decimal("18000000.00"),
        Decimal("3000000.00"),
        Decimal("8888888.89"),
        Decimal("2111111.11"),
    ]
    for point in ("none_earned", "part_earned", "at_most"):
        assert _column(result, point) == _column(contingent, point), point
    close = result.points[0]
    assert (close.common_per_share.exact, close.common_per_share_paid.exact) == (Fraction(27, 8), 3)
    other = [row.at_close_other_convention for row in result.holders]
    assert [value.exact for value in other if value is not None] == _column(contingent, "at_close")
    costs = [row.carve_out_cost_at_close for row in result.holders]
    assert [value.exact for value in costs if value is not None] == [
        Fraction(27_000_000, 37),
        Fraction(4_500_000, 37),
        Fraction(10_000_000, 333),
        Fraction(39_500_000, 333),
    ]
    assert [value.rounded for value in costs if value is not None] == [
        Decimal("729729.73"),
        Decimal("121621.62"),
        Decimal("30030.03"),
        Decimal("118618.62"),
    ]
    most_costs = [row.carve_out_cost_at_most for row in result.holders]
    assert [value.exact for value in most_costs if value is not None] == [600_000, 100_000, 200_000, 100_000]
    assert len(runs) == 12  # 6 for each of the two results
    assert result.flags == (
        "escrow_convention_changes_payouts",
        "conversion_changes_between_points",
        "carve_out_comes_from_price",
    )


def test_xb_with_the_founders_part_in_dollars_equals_the_percent() -> None:
    by_amount = {**ACQUISITION_XB, "earn_out_partial_amount": "7500000"}
    del by_amount["earn_out_partial_percent"]
    result = acquisition_proceeds(**by_amount)
    by_percent = acquisition_proceeds(**ACQUISITION_XB)

    for point in ("at_close", "none_earned", "part_earned", "at_most"):
        assert _column(result, point) == _column(by_percent, point), point
    assert result.points[2].earn_out_percent.exact == Fraction(1, 2)
    assert acquisition_proceeds_sheet(result).columns[2] == "$7,500,000 earned"
    assert acquisition_proceeds_sheet(by_percent).columns[2] == "50% earned"


# Arithmetic and rules.


@pytest.mark.parametrize(
    ("source", "basis", "part", "amounts"),
    [
        ("from_price", "on_top_of_price", {"earn_out_partial_percent": "25"}, (670, 770, 870, 1170)),
        ("from_price", "inside_price", {"earn_out_partial_amount": "100"}, (270, 370, 470, 770)),
        ("on_top", "on_top_of_price", {"earn_out_partial_amount": "100"}, (750, 850, 950, 1250)),
        ("on_top", "inside_price", {"earn_out_partial_percent": "25"}, (350, 450, 550, 850)),
    ],
)
def test_the_closing_cash_and_the_points_for_each_carve_out_source_and_earn_out_basis(
    source: str, basis: str, part: dict[str, object], amounts: tuple[int, ...]
) -> None:
    fields = {
        **ACQUISITION_BARE,
        "debt_repaid_at_close": "100",
        "transaction_fees": "50",
        "escrow_amount": "100",
        "escrow_allocation": _CONTINGENT,
        "earn_out_max": "400",
        "earn_out_basis": basis,
        "carve_out_amount": "80",
        "carve_out_source": source,
        **part,
    }
    result = acquisition_proceeds(**fields)

    assert tuple(point.amount_shared.exact for point in result.points) == amounts
    assert result.uses.closing_cash.exact == amounts[0]
    assert tuple(point.total.exact for point in result.points) == amounts


def test_a_milestone_run_keeps_the_whole_earn_out_and_takes_the_total_paid_by_then_as_its_part() -> None:
    """An earn-out of $400 in two milestones of $200: the first milestone's run keeps earn_out_max at the whole $400 and
    gives the total paid by then as its part, so its part column re-applies the waterfall to the closing cash, the
    escrow and $200, and its at-most column to all $400, the second milestone; that column is the same whatever part a
    run gives."""
    fields = {
        **ACQUISITION_BARE,
        "escrow_amount": "100",
        "escrow_allocation": _CONTINGENT,
        "earn_out_max": "400",
        "earn_out_basis": "on_top_of_price",
    }
    first = acquisition_proceeds(**fields, earn_out_partial_amount="200", series=[series(100, "1000")])
    other = acquisition_proceeds(**fields, earn_out_partial_amount="100", series=[series(100, "1000")])

    assert tuple(point.amount_shared.exact for point in first.points) == (900, 1000, 1200, 1400)
    assert _column(first, "at_most") == _column(other, "at_most")
    statement = next(row.statement for row in first.assumptions if row.key == "earn_out_points")
    assert (
        "earn_out_max stays the whole earn-out and each run's part is the total paid once that milestone" in statement
    )
    assert "so the last milestone is the at-most column" in statement


def test_the_option_scan_brings_lines_in_cheapest_first_and_a_cheaper_line_can_push_a_dearer_one_out() -> None:
    one = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": "1900", "founder_shares": 900}, options=[option(100, "1")]
    )
    assert one.points[0].common_per_share.exact == 2
    assert _row(one, "option_line", 1).at_close.exact == 100

    two = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": "2000", "founder_shares": 1000},
        options=[option(1000, "1.50"), option(1000, "1.80")],
    )
    assert two.points[0].common_per_share.exact == Fraction(7, 4)
    assert (_row(two, "option_line", 1).at_close.exact, _row(two, "option_line", 2).at_close.exact) == (250, 0)
    assert two.points[0].option_lines_moneyness == ("in_the_money", "underwater")

    dear = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": "2000", "founder_shares": 1000}, options=[option(1000, "1.80")]
    )
    assert dear.points[0].common_per_share.exact == Fraction(19, 10)
    assert _row(dear, "option_line", 1).at_close.exact == 100


def test_a_strike_equal_to_the_per_share_part_is_at_the_money_takes_nothing_and_leaves_it_unchanged() -> None:
    result = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": "2000", "founder_shares": 1000}, options=[option(1000, "2")]
    )

    assert result.points[0].common_per_share.exact == 2
    assert result.points[0].option_lines_moneyness == ("at_the_money",)
    assert _row(result, "option_line", 1).at_close.exact == 0
    assert "options_not_in_the_money_at_close" in result.flags


def _escrowed(price: str, escrow: str, allocation: str, strike: str) -> AcquisitionProceedsResult:
    return acquisition_proceeds(
        **{
            **ACQUISITION_BARE,
            "headline_price": price,
            "escrow_amount": escrow,
            "escrow_allocation": allocation,
            "founder_shares": 900,
        },
        options=[option(100, strike)],
    )


def test_the_per_share_figures_at_the_pro_rata_close() -> None:
    pro_rata = _escrowed("1810", "181", _PRO_RATA, "1.90")
    close = pro_rata.points[0]
    assert (close.common_per_share.exact, close.common_per_share_paid.exact) == (2, Fraction(9, 5))
    assert close.option_lines_moneyness == ("in_the_money",)
    assert (_row(pro_rata, "option_line", 1).at_close.exact, _row(pro_rata, "founders").at_close.exact) == (9, 1620)

    contingent = _escrowed("1810", "181", _CONTINGENT, "1.90")
    line = _row(contingent, "option_line", 1)
    assert contingent.points[0].option_lines_moneyness == ("underwater",)
    assert (line.at_close.exact, line.none_earned.exact) == (0, 10)
    assert _row(contingent, "founders").at_close.exact == 1629
    assert "options_not_in_the_money_at_close" in contingent.flags

    strike_one = _escrowed("1900", "190", _PRO_RATA, "1")
    assert (_row(strike_one, "founders").at_close.exact, _row(strike_one, "option_line", 1).at_close.exact) == (
        1620,
        90,
    )
    other_way = _escrowed("1900", "190", _CONTINGENT, "1")
    assert (_row(other_way, "founders").at_close.exact, _row(other_way, "option_line", 1).at_close.exact) == (1629, 81)
    sentence = _flag_sentence(strike_one, "escrow_convention_changes_payouts")
    assert "set by the merger agreement, not the charter" in sentence and "charter's escrow provision" not in sentence


def test_the_option_flag_reads_the_waterfalls_per_share_figure_not_the_one_paid() -> None:
    result = _escrowed("2000", "200", _PRO_RATA, "2.10")
    close = result.points[0]

    assert (close.common_per_share.exact, close.common_per_share_paid.exact) == (
        Fraction(221, 100),
        Fraction(1989, 1000),
    )
    assert close.option_lines_moneyness == ("in_the_money",)
    assert "options_not_in_the_money_at_close" not in result.flags


@pytest.mark.parametrize("fields", [ACQUISITION_XB, _XB_PRO_RATA])
def test_net_exercise_and_cash_out_give_identical_results(fields: dict[str, object]) -> None:
    cash_out = acquisition_proceeds(**fields).model_dump()
    net = acquisition_proceeds(**{**fields, "option_treatment": "net_exercise"}).model_dump()

    assert net["inputs"].pop("option_treatment") == "net_exercise"
    assert cash_out["inputs"].pop("option_treatment") == "cash_out"
    net_rows, cash_rows = net.pop("assumptions"), cash_out.pop("assumptions")
    assert net == cash_out
    differing = [left["key"] for left, right in zip(net_rows, cash_rows, strict=True) if left != right]
    assert differing == ["option_treatment"]


def test_the_strike_add_back_never_reaches_a_preference() -> None:
    result = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": "5000", "founder_shares": 1000},
        series=[series(1000, "5000")],
        options=[option(100, "0.01")],
    )

    assert _row(result, "series", 1).at_close.exact == 5000
    assert _row(result, "option_line", 1).at_close.exact == 0
    assert result.points[0].common_per_share.exact == 0
    assert result.points[0].option_lines_moneyness == ("underwater",)


def test_a_carve_out_on_top_changes_no_payout_and_one_from_the_price_costs_exactly_itself() -> None:
    without = {key: value for key, value in ACQUISITION_XB.items() if not key.startswith("carve_out")}
    on_top = acquisition_proceeds(**{**ACQUISITION_XB, "carve_out_source": "on_top"})
    none = acquisition_proceeds(**without)

    for point in ("at_close", "none_earned", "part_earned", "at_most"):
        assert _column(on_top, point) == _column(none, point), point
    assert on_top.carve_out_paid is not None and on_top.carve_out_paid.exact == 1_000_000
    assert on_top.uses.carve_out_on_top.exact == 1_000_000 and "carve_out_paid_by_buyer" in on_top.flags
    from_price = acquisition_proceeds(**ACQUISITION_XB)
    assert from_price.uses.closing_cash.exact == none.uses.closing_cash.exact - 1_000_000
    for field in ("carve_out_cost_at_close", "carve_out_cost_at_most"):
        costs = [getattr(row, field) for row in from_price.holders]
        assert sum((cost.exact for cost in costs), Fraction(0)) == 1_000_000, field


@pytest.mark.parametrize(
    ("price", "invested", "carve_out", "costs"),
    [
        ("20000000", "30000000", "2000000", [0, 0, 2_000_000]),
        ("31000000", "30000000", "4000000", [Fraction(6_000_000, 7), Fraction(1_000_000, 7), 3_000_000]),
        ("40000000", "10000000", "2000000", [Fraction(12_000_000, 7), Fraction(2_000_000, 7), 0]),
    ],
    ids=["the-series-bears-it", "both-bear-it", "the-common-bears-it"],
)
def test_who_bears_a_carve_out_from_the_price_depends_on_where_the_price_sits(
    price: str, invested: str, carve_out: str, costs: list[Fraction | int]
) -> None:
    result = acquisition_proceeds(
        **{
            **ACQUISITION_BARE,
            "headline_price": price,
            "founder_shares": 6_000_000,
            "other_common_shares": 1_000_000,
            "carve_out_amount": carve_out,
            "carve_out_source": "from_price",
        },
        series=[series(2_000_000, invested)],
    )
    close = [row.carve_out_cost_at_close for row in result.holders]

    assert [cost.exact for cost in close if cost is not None] == costs
    sentence = _flag_sentence(result, "carve_out_comes_from_price")
    assert "most" not in sentence.split("in the at-most column")[0].replace("most the", "")
    founders_cost = result.holders[0].carve_out_cost_at_close
    assert founders_cost is not None and f"the founders bear ${founders_cost.rounded:,f} of it at close" in sentence


def test_an_earn_out_inside_the_price_lowers_the_closing_cash_by_itself() -> None:
    inside = {
        **ACQUISITION_XB,
        "earn_out_basis": "inside_price",
        "earn_out_partial_percent": "50",
    }
    result = acquisition_proceeds(**inside)

    assert result.uses.closing_cash.exact == 32_000_000 - 15_000_000
    assert result.uses.net_proceeds_at_most.exact == 40_000_000 - 2_000_000 - 1_000_000 - 1_000_000
    assert result.uses.price_less_earn_out_inside.exact == 25_000_000
    assert "headline_counts_earn_out" in result.flags
    assert "the price without it is $25,000,000.00" in _flag_sentence(result, "headline_counts_earn_out")


def test_the_founders_share_of_the_most_price_never_passes_the_whole() -> None:
    fields = {
        **ACQUISITION_BARE,
        "headline_price": "10000000",
        "escrow_amount": "1000000",
        "escrow_allocation": _CONTINGENT,
        "founder_shares": 1000,
        "earn_out_max": "20000000",
        "earn_out_basis": "on_top_of_price",
    }
    on_top = acquisition_proceeds(**fields)
    assert on_top.holders[0].at_most.exact == 30_000_000 and on_top.uses.most_price.exact == 30_000_000
    assert on_top.summary.founders_share_of_most_price.exact == 1

    inside = acquisition_proceeds(**{**fields, "earn_out_max": "4000000", "earn_out_basis": "inside_price"})
    assert inside.uses.most_price.exact == 10_000_000
    assert inside.summary.founders_share_of_most_price.exact == 1


def _random_series(rng: random.Random, count: int) -> list[dict[str, object]]:
    items = []
    for _ in range(count):
        participation = rng.choice(["none", "none", "full", "capped"])
        multiple = rng.choice(["0", "1", "1", "1.5", "2"])
        terms: dict[str, object] = {"preference_multiple": multiple, "participation": participation}
        if participation == "capped":
            terms["cap_multiple"] = rng.choice([cap for cap in ("2", "3") if Decimal(cap) >= Decimal(multiple)])
        items.append(
            series(
                rng.choice([100, 200, 400]), rng.choice(["100", "300", "500"]), rank=rng.choice([1, 1, 2, 3]), **terms
            )
        )
    return items


@pytest.mark.parametrize("seed", range(_SEEDS))
def test_with_nothing_taken_out_the_at_most_column_is_the_waterfall_scenarios_own(seed: int) -> None:
    rng = random.Random(31_000 + seed)
    count = rng.randint(1, 4)
    classes = _random_series(rng, count)
    if count == 1:
        classes[0].pop("rank")
    price = str(rng.choice([150, 600, 1500, 4000]))
    founders, other = rng.choice([100, 300]), rng.choice([0, 100])
    result = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": price, "founder_shares": founders, "other_common_shares": other},
        series=classes,
    )
    plain = waterfall(price, *classes, common_shares=founders + other)

    assert [row.payout.exact for row in plain.rows] == [
        _row(result, "series", n).at_most.exact for n in range(1, count + 1)
    ]
    common = _row(result, "founders").at_most.exact + (_row(result, "other_common").at_most.exact if other else 0)
    assert common == plain.common_payout.exact
    assert result.points[-1].series_converts == tuple(row.converts for row in plain.rows)


@pytest.mark.parametrize(("ranks", "payouts"), [((1, 1), [3_000_000, 9_000_000]), ((2, 1), [0, 12_000_000])])
def test_two_series_are_paid_by_their_ranks(ranks: tuple[int, int], payouts: list[int]) -> None:
    result = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": "12000000", "founder_shares": 6_000_000},
        series=[series(1_000_000, "5000000", rank=ranks[0]), series(1_000_000, "15000000", rank=ranks[1])],
    )

    assert [_row(result, "series", n).at_close.exact for n in (1, 2)] == payouts


def test_two_series_with_no_rank_are_refused_naming_the_first() -> None:
    with pytest.raises(ValidationError, match=r"series_rank_missing: series #1 gives no rank"):
        acquisition_input(**ACQUISITION_BARE, series=[series(1_000_000, "5000000"), series(1_000_000, "15000000")])


# Refusals: one test per refusal, each named by its code or, with none, by the field it names.


_REFUSALS: list[tuple[str, dict[str, object], tuple[str, ...]]] = [
    (
        "safes_or_notes_outstanding",
        {"outstanding_safes_and_notes": 2},
        (
            "safes_or_notes_outstanding: 2 SAFE(s) or note(s) are still outstanding",
            "a question for the company's lawyer",
        ),
    ),
    (
        "debt_and_fees_exceed_price",
        {"debt_repaid_at_close": "800.50", "transaction_fees": "300"},
        (
            "debt_and_fees_exceed_price: debt_repaid_at_close plus transaction_fees ($1,100.50) is more than "
            "headline_price ($1,000)",
            "then give debt_repaid_at_close 0",
        ),
    ),
    ("escrow_months_alone", {"escrow_months": 12}, ("escrow_months goes with an escrow_amount above 0",)),
    (
        "escrow_allocation_missing",
        {"escrow_amount": "100"},
        ("escrow_allocation_missing: give escrow_allocation, contingent_consideration",),
    ),
    (
        "escrow_allocation_alone",
        {"escrow_allocation": _CONTINGENT},
        ("escrow_allocation goes with an escrow_amount above 0",),
    ),
    (
        "earn_out_basis_missing",
        {"earn_out_max": "100"},
        ("earn_out_basis_missing: give earn_out_basis, on_top_of_price or inside_price",),
    ),
    ("earn_out_basis_alone", {"earn_out_basis": "inside_price"}, ("earn_out_basis goes with earn_out_max",)),
    (
        "earn_out_partial_alone",
        {"earn_out_partial_percent": "50", "earn_out_partial_amount": "10"},
        ("earn_out_partial_percent goes with earn_out_max: there is no earn-out to earn part of",),
    ),
    (
        "carve_out_source_missing",
        {"carve_out_amount": "10"},
        ("carve_out_source_missing: give carve_out_source, from_price (paid out of the price before any holder)",),
    ),
    ("carve_out_source_alone", {"carve_out_source": "on_top"}, ("carve_out_source goes with carve_out_amount",)),
    ("option_treatment_alone", {"option_treatment": "cash_out"}, ("option_treatment goes with options",)),
    (
        "series_terms_missing",
        {"series": [{"shares": 100, "invested": "100", "participation": "none"}]},
        ("series #1 gives preference_multiple and participation (its own terms, from the founder)",),
    ),
    (
        "deductions_exceed_price",
        {
            "escrow_amount": "500",
            "escrow_allocation": _CONTINGENT,
            "debt_repaid_at_close": "300",
            "carve_out_amount": "250",
            "carve_out_source": "from_price",
        },
        (
            "deductions_exceed_price: the amounts taken from headline_price at close (debt $300, fees $0, escrow $500, "
            "carve-out $250) add up to $1,050, more than the price $1,000",
            "then give debt_repaid_at_close 0",
        ),
    ),
    (
        "nothing_for_holders",
        {
            "debt_repaid_at_close": "600",
            "transaction_fees": "200",
            "carve_out_amount": "200",
            "carve_out_source": "from_price",
        },
        ("nothing_for_holders: after the debt, fees and carve-out the holders share nothing at close or later",),
    ),
    (
        "earn_out_partial_twice",
        {
            "earn_out_max": "100",
            "earn_out_basis": "on_top_of_price",
            "earn_out_partial_percent": "50",
            "earn_out_partial_amount": "10",
        },
        ("give earn_out_partial_percent or earn_out_partial_amount, not both",),
    ),
    (
        "earn_out_partial_amount_not_below_max",
        {"earn_out_max": "100", "earn_out_basis": "on_top_of_price", "earn_out_partial_amount": "100"},
        ("earn_out_partial_amount_not_below_max: earn_out_partial_amount ($100) is not below earn_out_max ($100)",),
    ),
    (
        "series_rank_missing",
        {"series": [series(100, "100", rank=1), series(100, "100")]},
        ("series_rank_missing: series #2 gives no rank", "seniority is never assumed"),
    ),
]


@pytest.mark.parametrize(
    ("fields", "words"), [(fields, words) for _, fields, words in _REFUSALS], ids=[r[0] for r in _REFUSALS]
)
def test_each_refusal_names_its_reason(fields: dict[str, object], words: tuple[str, ...]) -> None:
    with pytest.raises(ValidationError) as caught:
        acquisition_input(**{**ACQUISITION_BARE, **fields})
    message = str(caught.value)

    for text in words:
        assert text in message, text


def test_deductions_exceed_price_names_an_earn_out_inside_the_price_and_no_debt_hint_without_debt() -> None:
    with pytest.raises(ValidationError) as caught:
        acquisition_input(**{**ACQUISITION_BARE, "earn_out_max": "1200", "earn_out_basis": "inside_price"})
    message = str(caught.value)

    assert "earn-out inside the price $1,200) add up to $1,200, more than the price $1,000" in message
    assert "net of debt" not in message


def test_debt_and_fees_exceed_price_fires_only_above_the_price_and_before_deductions_exceed_price() -> None:
    with pytest.raises(ValidationError, match="debt_and_fees_exceed_price") as caught:
        acquisition_input(**{**ACQUISITION_BARE, "debt_repaid_at_close": "1000", "transaction_fees": "0.01"})
    assert "deductions_exceed_price" not in str(caught.value)
    # Debt plus fees exactly at the price, with an earn-out on top, is flagged (nothing_paid_at_close), not refused.
    acquisition_input(
        **{
            **ACQUISITION_BARE,
            "debt_repaid_at_close": "800",
            "transaction_fees": "200",
            "earn_out_max": "50",
            "earn_out_basis": "on_top_of_price",
        }
    )


def test_earn_out_partial_amount_not_below_max_refuses_the_maximum_and_takes_one_just_below() -> None:
    fields = {**ACQUISITION_BARE, "earn_out_max": "100", "earn_out_basis": "on_top_of_price"}
    with pytest.raises(ValidationError, match="earn_out_partial_amount_not_below_max"):
        acquisition_input(**fields, earn_out_partial_amount="100")
    assert acquisition_input(**fields, earn_out_partial_amount="99.99").earn_out_partial_amount == Decimal("99.99")


def test_a_single_series_needs_no_rank_but_still_states_its_terms() -> None:
    assert acquisition_input(**ACQUISITION_BARE, series=[series(100, "100")]).series[0].rank == 1
    with pytest.raises(ValidationError, match=r"series #1 gives preference_multiple and participation"):
        acquisition_input(**ACQUISITION_BARE, series=[{"shares": 100, "invested": "100", "preference_multiple": "1"}])


# Bounds.


@pytest.mark.parametrize(
    ("fields", "words"),
    [
        ({"escrow_amount": "1", "escrow_allocation": _CONTINGENT, "escrow_months": 0}, "greater than or equal to 1"),
        ({"escrow_amount": "1", "escrow_allocation": _CONTINGENT, "escrow_months": 121}, "less than or equal to 120"),
        (
            {"earn_out_max": "10", "earn_out_basis": "on_top_of_price", "earn_out_partial_percent": "0"},
            "greater than 0",
        ),
        (
            {"earn_out_max": "10", "earn_out_basis": "on_top_of_price", "earn_out_partial_percent": "100"},
            "less than 100",
        ),
        ({"earn_out_max": "10", "earn_out_basis": "on_top_of_price", "earn_out_partial_amount": "0"}, "greater than 0"),
        ({"options": [option(10, "0")]}, "greater than 0"),
        ({"founder_shares": 0}, "greater than 0"),
        ({"outstanding_safes_and_notes": -1}, "greater than or equal to 0"),
        ({"outstanding_safes_and_notes": 51}, "less than or equal to 50"),
        ({"series": [series(1, "1", rank=1)] * (MAX_SERIES + 1)}, "at most 12 items"),
        ({"options": [option(1, "1")] * (MAX_OPTION_LINES + 1)}, "at most 10 items"),
        ({"headline_price": "0"}, "greater than 0"),
        ({"debt_repaid_at_close": "-1"}, "greater than or equal to 0"),
    ],
)
def test_each_bound_is_refused(fields: dict[str, object], words: str) -> None:
    with pytest.raises(ValidationError, match=words):
        acquisition_input(**{**ACQUISITION_BARE, **fields})


_STRICT = {
    "escrow_months": {"escrow_amount": "1", "escrow_allocation": _CONTINGENT},
    "founder_shares": {},
    "other_common_shares": {},
    "outstanding_safes_and_notes": {},
}


@pytest.mark.parametrize("field", sorted(_STRICT))
@pytest.mark.parametrize("value", [True, 12.0, "12"], ids=["bool", "float", "numeric-string"])
def test_a_strict_field_refuses_a_bool_a_float_and_a_numeric_string(field: str, value: object) -> None:
    with pytest.raises(ValidationError):
        acquisition_input(**{**ACQUISITION_BARE, **_STRICT[field], field: value})


@pytest.mark.parametrize("value", [True, 10.0, "10"], ids=["bool", "float", "numeric-string"])
def test_an_option_lines_share_count_is_strict(value: object) -> None:
    with pytest.raises(ValidationError):
        acquisition_input(**ACQUISITION_BARE, options=[{"shares": value, "strike_price": "1"}])


# Empty and edge cases.


def test_all_common_with_nothing_taken_out_pays_every_point_the_same() -> None:
    result = acquisition_proceeds(**{**ACQUISITION_BARE, "founder_shares": 300, "other_common_shares": 100})

    assert _column(result, "at_close") == [750, 250]
    assert _column(result, "none_earned") == _column(result, "at_most") == _column(result, "at_close")
    assert result.flags == ("no_series_given", "no_option_lines_given")
    assert len(result.points) == 3


def test_a_closing_cash_of_zero_is_flagged_not_refused() -> None:
    escrowed = acquisition_proceeds(
        **{
            **ACQUISITION_BARE,
            "headline_price": "100",
            "escrow_amount": "100",
            "escrow_allocation": _CONTINGENT,
            "earn_out_max": "50",
            "earn_out_basis": "on_top_of_price",
        }
    )
    assert "nothing_paid_at_close" in escrowed.flags and _column(escrowed, "at_close") == [0]

    debt_and_fees = acquisition_proceeds(
        **{
            **ACQUISITION_BARE,
            "headline_price": "10000000",
            "debt_repaid_at_close": "8000000",
            "transaction_fees": "2000000",
            "earn_out_max": "5000000",
            "earn_out_basis": "on_top_of_price",
            "founder_shares": 800,
            "other_common_shares": 200,
        }
    )
    assert debt_and_fees.uses.closing_cash.exact == 0
    assert "nothing_paid_at_close" in debt_and_fees.flags
    assert _column(debt_and_fees, "at_most") == [4_000_000, 1_000_000]


def test_closing_cash_below_the_preferences_flags_the_common_in_the_conventions_words() -> None:
    base = {**ACQUISITION_BARE, "headline_price": "150", "escrow_amount": "15", "escrow_allocation": _CONTINGENT}
    contingent = acquisition_proceeds(**base, series=[series(100, "140")])
    founders = _row(contingent, "founders")
    assert (founders.at_close.exact, founders.none_earned.exact) == (0, 10)
    assert "common_paid_nothing_at_close" in contingent.flags
    assert "share only in what the escrow's release adds past the preferences" in _flag_sentence(
        contingent, "common_paid_nothing_at_close"
    )

    pro_rata = acquisition_proceeds(
        **{**base, "escrow_allocation": _PRO_RATA, "earn_out_max": "200", "earn_out_basis": "on_top_of_price"},
        series=[series(100, "200")],
    )
    founders = _row(pro_rata, "founders")
    assert (founders.at_close.exact, founders.none_earned.exact, founders.at_most.exact) == (0, 0, 150)
    assert _flag_sentence(pro_rata, "common_paid_nothing_at_close").endswith("; only the earn-out can pay them")

    below_all = acquisition_proceeds(**base, series=[series(100, "200")])
    assert {"common_paid_nothing_at_close", "common_paid_nothing_at_most"} <= set(below_all.flags)


@pytest.mark.parametrize(
    ("held_back", "opening"),
    [
        ({}, "At this price the preferences take everything"),
        (
            {"escrow_amount": "15", "escrow_allocation": _CONTINGENT},
            "Even with the escrow released, the preferences take everything",
        ),
        (
            {"earn_out_max": "50", "earn_out_basis": "on_top_of_price"},
            "Even with the whole earn-out earned, the preferences take everything",
        ),
        (
            {
                "escrow_amount": "15",
                "escrow_allocation": _CONTINGENT,
                "earn_out_max": "50",
                "earn_out_basis": "on_top_of_price",
            },
            "Even with the escrow released and the whole earn-out earned, the preferences take everything",
        ),
    ],
    ids=["neither", "escrow", "earn-out", "both"],
)
def test_the_common_paid_nothing_at_most_sentence_names_only_what_the_loi_holds_back(
    held_back: dict[str, object], opening: str
) -> None:
    result = acquisition_proceeds(
        **{**ACQUISITION_BARE, "headline_price": "150", **held_back}, series=[series(100, "500")]
    )

    assert "common_paid_nothing_at_most" in result.flags
    assert (
        _flag_sentence(result, "common_paid_nothing_at_most") == f"{opening}: the founders take nothing from this LOI"
    )


def test_the_escrow_flags_look_at_every_holder() -> None:
    base = {**ACQUISITION_BARE, "headline_price": "150", "escrow_amount": "15", "escrow_allocation": _CONTINGENT}
    two = [series(100, "100", rank=1), series(100, "100", rank=2)]
    result = acquisition_proceeds(**base, series=two)

    assert [_row(result, "series", 1).at_close.exact, _row(result, "series", 1).none_earned.exact] == [100, 100]
    assert [_row(result, "series", 2).at_close.exact, _row(result, "series", 2).none_earned.exact] == [35, 50]
    assert [_row(result, "founders").at_close.exact, _row(result, "founders").none_earned.exact] == [0, 0]
    borne = _flag_sentence(result, "escrow_borne_below_paid_preferences")
    assert "pays series 1's preference in full" in borne and "all of the loss falls on series 2," in borne
    changes = _flag_sentence(result, "escrow_convention_changes_payouts")
    assert "would differ for series 1 and series 2 (" in changes and "the founders would take" not in changes
    other = [row.at_close_other_convention for row in result.holders]
    assert [value.exact for value in other if value is not None] == [0, 90, 45]


def test_a_series_paid_nothing_is_not_listed_as_paid_in_full() -> None:
    base = {**ACQUISITION_BARE, "headline_price": "150", "escrow_amount": "15", "escrow_allocation": _CONTINGENT}
    result = acquisition_proceeds(**base, series=[series(100, "200", rank=1), series(100, "100", rank=2)])

    assert [_row(result, "series", 1).at_close.exact, _row(result, "series", 1).none_earned.exact] == [135, 150]
    assert [_row(result, "series", 2).at_close.exact, _row(result, "series", 2).none_earned.exact] == [0, 0]
    assert _row(result, "series", 2).escrow_at_risk.exact == 0
    assert "escrow_borne_below_paid_preferences" not in result.flags


def test_option_lines_underwater_at_close_and_in_the_money_at_most() -> None:
    result = acquisition_proceeds(
        **{
            **ACQUISITION_BARE,
            "headline_price": "1500",
            "founder_shares": 1000,
            "earn_out_max": "1500",
            "earn_out_basis": "on_top_of_price",
        },
        options=[option(100, "2")],
    )

    assert result.points[0].option_lines_moneyness == ("underwater",)
    assert result.points[-1].option_lines_moneyness == ("in_the_money",)
    assert "options_not_in_the_money_at_close" in result.flags
    assert "options_not_in_the_money_at_most" not in result.flags
    assert "at or below the strike of option line 1: it is at the money or underwater" in _flag_sentence(
        result, "options_not_in_the_money_at_close"
    )


def test_a_series_that_stays_at_close_and_converts_at_most_is_flagged() -> None:
    result = acquisition_proceeds(**ACQUISITION_XB)

    assert "conversion_changes_between_points" in result.flags
    assert _flag_sentence(result, "conversion_changes_between_points").startswith(
        "Series 1 stays at one point and converts at another"
    )


def test_sub_cent_inputs_add_up_to_each_columns_amount_rounded_to_the_cent() -> None:
    result = acquisition_proceeds(
        **{
            **ACQUISITION_BARE,
            "headline_price": "1000000.01",
            "escrow_amount": "100000.005",
            "escrow_allocation": _CONTINGENT,
            "earn_out_max": "250000.07",
            "earn_out_basis": "on_top_of_price",
            "earn_out_partial_percent": "33.3333",
            "founder_shares": 300,
            "other_common_shares": 100,
        },
        series=[series(100, "100000.03")],
        options=[option(50, "0.37")],
    )

    for index, point in enumerate(result.points):
        field = point.point
        rounded = [getattr(row, field).rounded for row in result.holders]
        assert sum(rounded, Decimal(0)) == point.total.rounded, field
        assert point.total.exact == point.amount_shared.exact
        assert index < len(result.points)
    cent = Decimal("0.01")
    for row in result.holders:
        assert abs(row.escrow_at_risk.rounded - (row.none_earned.rounded - row.at_close.rounded)) <= 2 * cent
        assert abs(row.earn_out_at_stake.rounded - (row.at_most.rounded - row.none_earned.rounded)) <= 2 * cent


def test_the_search_stops_at_its_pass_limit_with_the_waterfalls_error() -> None:
    classes = (PreferredClass.model_validate(WATERFALL_A), PreferredClass.model_validate(WATERFALL_B))
    shape = OptionsExitShape(Fraction(50_000_000), Fraction(WATERFALL_COMMON), classes, ())

    assert conversion_search(shape, default_pass_limit(shape)) == ((True, False), 2)
    with pytest.raises(NoConversionEquilibrium, match="no stable choice") as caught:
        conversion_search(shape, _ONE_PASS)
    assert isinstance(caught.value, EquityComputeError)


def test_a_payout_that_falls_between_points_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """No real input is known to reach it, so the waterfall is stubbed to pay the founders less once the escrow is
    released than at close."""
    real = module.options_waterfall

    def falling(amount: Fraction, inputs: AcquisitionProceedsInput) -> WaterfallRun:
        run = real(amount, inputs)
        if amount == 150:
            return WaterfallRun(
                run.amount,
                (Fraction(0), *run.payouts[1:]),
                run.price,
                run.converts,
                run.passes,
                run.preferences_paid,
                run.moneyness,
            )
        return run

    monkeypatch.setattr(module, "options_waterfall", falling)
    with pytest.raises(ProceedsFellBetweenPoints) as caught:
        acquisition_proceeds(**ACQUISITION_XA)

    message = str(caught.value)
    assert message.startswith("proceeds_fell_between_points:")
    assert "lower founders' payout from at close to escrow released, none earned" in message
    assert isinstance(caught.value, EquityComputeError)


def test_the_waterfall_function_pays_every_holder_and_the_payouts_add_up() -> None:
    inputs = acquisition_input(**ACQUISITION_XB)
    run = options_waterfall(Fraction(36_000_000), inputs)

    assert sum(run.payouts, Fraction(0)) == 36_000_000
    assert run.payouts == (20_250_000, 3_375_000, 10_000_000, 2_375_000)
    assert run.price == Fraction(27, 8) and run.converts == (False,) and run.passes == 1


# The largest run: 12 series of every participation and 10 option lines, both conventions, a part of the earn-out and a
# carve-out from the price, so each result runs 6 waterfalls; validate, compute, report and workbook in a child.
_CHILD_CODE = """
import json, time
from equity_calculator.acquisition_proceeds import compute_acquisition_proceeds
from equity_calculator.layout_acquisition_proceeds import acquisition_proceeds_sheet
from equity_calculator.schemas.equity_acquisition_proceeds import AcquisitionProceedsInput
from equity_calculator.text import render_sheet
from equity_calculator.workbook import build_workbook

parts = ["none", "full", "capped"]
series = []
for index in range(12):
    item = {"shares": [100000, 200000, 400000][index % 3], "invested": ["1000000", "2000000", "5000000"][index % 3],
            "preference_multiple": "1", "participation": parts[index % 3], "rank": 1 + index % 4}
    if parts[index % 3] == "capped":
        item["cap_multiple"] = "2"
    series.append(item)
fields = {
    "headline_price": "60000000", "debt_repaid_at_close": "2000000", "transaction_fees": "1000000",
    "escrow_amount": "6000000", "earn_out_max": "20000000", "earn_out_basis": "on_top_of_price",
    "earn_out_partial_percent": "40", "carve_out_amount": "2000000", "carve_out_source": "from_price",
    "founder_shares": 3000000, "other_common_shares": 1000000, "series": series,
    "options": [{"shares": 50000 * (index + 1), "strike_price": str((index + 1) / 4)} for index in range(10)],
    "outstanding_safes_and_notes": 0,
}
seconds = {}
for allocation in ("contingent_consideration", "pro_rata_withheld"):
    started = time.perf_counter()
    result = compute_acquisition_proceeds(AcquisitionProceedsInput.model_validate({**fields,
                                                                                  "escrow_allocation": allocation}))
    computed = time.perf_counter()
    sheet = acquisition_proceeds_sheet(result)
    render_sheet(sheet)
    build_workbook([sheet])
    seconds[allocation] = [computed - started, time.perf_counter() - computed, len(result.holders)]
print(json.dumps(seconds))
"""


def test_the_largest_run_computes_and_reports_within_a_second_under_each_convention() -> None:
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

    report: dict[str, Any] = json.loads(finished.stdout)
    for allocation, (compute_seconds, report_seconds, rows) in report.items():
        assert rows == 2 + MAX_SERIES + MAX_OPTION_LINES, allocation
        assert compute_seconds < _WORST_CASE_SECONDS, (allocation, compute_seconds)
        assert report_seconds < _WORST_CASE_SECONDS, (allocation, report_seconds)
