"""``founder_split``: the founders' own split in whole shares, the fully diluted share with a reserve, vesting at a
month, a departure, and the equal split as an arithmetic baseline.

The three worked examples are made up and are worked by hand in exact fractions:

- Company FA: percents 50 / 30 / 20 inside a fully diluted target of 10,000,000 with a 10% reserve, so R =
  floor(10% · 10,000,000) = 1,000,000 and N = 9,000,000; at month 18 on 48 months with a 12-month cliff, founder 1 has
  4,500,000 · 18/48 = 1,687,500 vested; founder 3 left at month 15 and keeps 1,800,000 · 15/48 = 562,500.
- Company FB: points 3 / 3 / 2 / 1 over N = 10,000,000, so each point is 10,000,000/9 shares; the floors add up to
  9,999,999 and the share left over goes to founder 1, tied with founder 2 at a remainder of 1/3 and listed first.
  The reserve is 10,000,000 · (1/10)/(9/10) = 1,111,111 1/9, rounded down to 1,111,111.
- Company FC: share counts 4,000,000 / 3,000,000 / 1,000,000 with a reserve of 1,000,000 shares; founder 3's single
  trigger fires at the change of control at month 30, when 625,000 had vested, and adds 50% of the 375,000 unvested.
"""

from __future__ import annotations

import itertools
import random
import re
from decimal import Decimal
from fractions import Fraction
from typing import get_args

import pytest
from equity_calculator.exact import split_cents
from equity_calculator.founder_split import largest_remainder
from equity_calculator.schemas.equity_founder_split import (
    MAX_FOUNDERS,
    FounderSplitFlag,
    FounderSplitInput,
    FounderSplitResult,
)
from equity_calculator.schemas.equity_vesting import VestingInput
from equity_calculator.vesting import compute_vesting
from pydantic import ValidationError
from tests.support_founder_split import (
    DOUBLE,
    FOUNDER_SPLIT_FA,
    FOUNDER_SPLIT_FB,
    FOUNDER_SPLIT_FC,
    STANDARD,
    founder_split,
)

_SEED = 20261205
_RANDOM_CASES = 300

_STANDARD = STANDARD
_DOUBLE = DOUBLE


def _with(base: dict[str, object], **changes: object) -> dict[str, object]:
    return {**base, **changes}


def _refusal(fields: dict[str, object]) -> str:
    with pytest.raises(ValidationError) as caught:
        FounderSplitInput.model_validate(fields)
    return str(caught.value)


def _sole(shares: int = 1_000_000, **terms: object) -> dict[str, object]:
    """One founder holding all of ``shares`` founder stock, with ``terms`` as their vesting terms."""
    return {"founder_shares": shares, "founders": [{"percent": "100", **terms}]}


def _whole(result: FounderSplitResult) -> list[Fraction]:
    return [row.whole_shares.exact for row in result.founders]


# ---- the worked examples ----


def test_company_fa_is_worked_exactly() -> None:
    result = founder_split(**FOUNDER_SPLIT_FA)

    assert result.split_mode == "percent"
    assert result.founder_shares.exact == 9_000_000 and result.fully_diluted_shares.exact == 10_000_000
    assert result.reserve is not None
    assert result.reserve.shares.exact == 1_000_000 and result.reserve.exact_shares.exact == 1_000_000
    assert result.reserve.target is not None and result.reserve.target.exact == Fraction(1, 10)
    assert result.reserve.fully_diluted_fraction.exact == Fraction(1, 10)
    assert _whole(result) == [4_500_000, 2_700_000, 1_800_000]
    assert [row.agreed_fraction.exact for row in result.founders] == [Fraction(1, 2), Fraction(3, 10), Fraction(1, 5)]
    assert [row.whole_fraction.exact for row in result.founders] == [Fraction(1, 2), Fraction(3, 10), Fraction(1, 5)]
    assert [row.fully_diluted_fraction.exact for row in result.founders] == [
        Fraction(9, 20),
        Fraction(27, 100),
        Fraction(9, 50),
    ]
    assert [row.role for row in result.founders] == ["CEO", "CTO", None]
    equal = result.equal_split
    assert (equal.founders_counted, equal.fraction.exact, equal.shares.exact) == (3, Fraction(1, 3), 3_000_000)
    assert equal.fully_diluted_fraction.exact == Fraction(3, 10)

    first, second, third = result.vesting
    assert first.vested is not None and first.vested.exact == 1_687_500
    assert first.unvested is not None and first.unvested.exact == 2_812_500
    assert first.vested_fraction is not None and first.vested_fraction.exact == Fraction(3, 8)
    assert second.vested is not None and second.vested.exact == 1_012_500
    assert second.unvested is not None and second.unvested.exact == 1_687_500
    assert third.vested is not None and third.vested.exact == 562_500
    assert third.unvested is not None and third.unvested.exact == 0
    assert third.returned is not None and third.returned.exact == 1_237_500
    assert third.vested_fraction is not None and third.vested_fraction.exact == Fraction(5, 16)

    departure = result.departure
    assert departure is not None and departure.status == "worked" and departure.months_served == 15
    assert departure.kept is not None and departure.kept.exact == 562_500
    assert departure.returned is not None and departure.returned.exact == 1_237_500
    assert departure.kept_fully_diluted_fraction is not None
    assert departure.kept_fully_diluted_fraction.rounded == Decimal("0.056250")
    assert departure.returned_fully_diluted_fraction is not None
    assert departure.returned_fully_diluted_fraction.rounded == Decimal("0.123750")
    held, cancelled = departure.held, departure.cancelled
    assert held is not None and cancelled is not None
    assert [share.rounded for share in held.founders_fraction] == [
        Decimal("0.450000"),
        Decimal("0.270000"),
        Decimal("0.056250"),
    ]
    assert held.returned_fraction.rounded == Decimal("0.123750")
    assert held.reserve_fraction.rounded == Decimal("0.100000")
    assert held.reserve_with_returned_fraction.rounded == Decimal("0.223750")
    assert cancelled.total_shares.exact == 8_762_500
    assert [share.rounded for share in cancelled.founders_fraction] == [
        Decimal("0.513552"),
        Decimal("0.308131"),
        Decimal("0.064194"),
    ]
    assert cancelled.reserve_fraction.rounded == Decimal("0.114123")
    after = departure.shares_after
    assert after is not None and sum(share.exact for share in after) + 1_237_500 + 1_000_000 == 10_000_000
    assert result.flags == ()


def test_company_fb_breaks_the_tie_rounds_the_reserve_and_credits_time_before_the_split() -> None:
    result = founder_split(**FOUNDER_SPLIT_FB)

    assert result.split_mode == "weight"
    assert result.weight_total is not None and result.weight_total.exact == 9
    assert [row.exact_shares.exact for row in result.founders] == [
        Fraction(10_000_000, 3),
        Fraction(10_000_000, 3),
        Fraction(20_000_000, 9),
        Fraction(10_000_000, 9),
    ]
    assert _whole(result) == [3_333_334, 3_333_333, 2_222_222, 1_111_111]
    assert result.reserve is not None
    assert result.reserve.exact_shares.exact == Fraction(10_000_000, 9)
    assert result.reserve.shares.exact == 1_111_111
    assert result.fully_diluted_shares.exact == 11_111_111
    # It prints 10.0000% though it is just below: 9.9999991% to 7 places.
    assert result.reserve.fully_diluted_fraction.exact == Fraction(1_111_111, 11_111_111)
    assert result.reserve.fully_diluted_fraction.rounded == Decimal("0.100000")
    assert [row.fully_diluted_fraction.rounded for row in result.founders] == [
        Decimal("0.300000"),
        Decimal("0.300000"),
        Decimal("0.200000"),
        Decimal("0.100000"),
    ]
    equal = result.equal_split
    assert (equal.founders_counted, equal.shares.exact) == (4, 2_500_000)
    assert equal.fully_diluted_fraction.rounded == Decimal("0.225000")

    rows = result.vesting
    assert [row.vesting_month for row in rows[:3]] == [12, 12, 12]
    assert [row.vested.exact for row in rows[:3] if row.vested is not None] == [833_333, 833_333, 555_555]
    assert [row.vested_exact.exact for row in rows[:3] if row.vested_exact is not None] == [
        Fraction(3_333_334, 4),
        Fraction(3_333_333, 4),
        Fraction(2_222_222, 4),
    ]
    assert [row.unvested.exact for row in rows[:3] if row.unvested is not None] == [2_500_001, 2_500_000, 1_666_667]
    assert rows[1].returned is not None and rows[1].returned.exact == 0
    assert rows[3].status == "field_missing" and rows[3].missing == ("start_offset_months",)
    assert rows[3].vested is None and rows[3].vesting_month is None
    assert all(row.acceleration_fired is False for row in rows[:3])

    departure = result.departure
    assert departure is not None and departure.months_served == 30
    assert departure.kept is not None and departure.kept.exact == 2_083_333
    assert departure.returned is not None and departure.returned.exact == 1_250_000
    assert departure.held is not None and departure.cancelled is not None
    assert departure.held.reserve_with_returned_fraction.rounded == Decimal("0.212500")
    assert departure.cancelled.total_shares.exact == 9_861_111
    assert [share.rounded for share in departure.cancelled.founders_fraction] == [
        Decimal("0.338028"),
        Decimal("0.211268"),
        Decimal("0.225352"),
        Decimal("0.112676"),
    ]
    assert result.flags == (
        "weights_normalised",
        "split_rounded_to_whole_shares",
        "rounding_tie_broken_by_order",
        "reserve_rounded",
        "vesting_field_missing",
        "departure_after_as_of_month",
    )


def test_company_fc_fires_the_single_trigger_and_not_the_double_one() -> None:
    result = founder_split(**FOUNDER_SPLIT_FC)

    assert result.split_mode == "shares"
    assert result.reserve is not None and result.reserve.target is None and result.reserve.given_as == "shares"
    assert result.founder_shares.exact == 8_000_000 and result.fully_diluted_shares.exact == 9_000_000
    assert [row.agreed_fraction.exact for row in result.founders] == [Fraction(1, 2), Fraction(3, 8), Fraction(1, 8)]
    assert [row.fully_diluted_fraction.rounded for row in result.founders] == [
        Decimal("0.444444"),
        Decimal("0.333333"),
        Decimal("0.111111"),
    ]
    assert result.equal_split.shares.exact == Fraction(8_000_000, 3)
    assert result.equal_split.shares.rounded == Decimal("2666666.667")

    first, second, third = result.vesting
    assert first.vested is not None and first.vested.exact == 3_000_000 and first.acceleration_fired is False
    assert second.vested is not None and second.vested.exact == 2_062_500
    assert second.returned is not None and second.returned.exact == 937_500
    assert second.unvested is not None and second.unvested.exact == 0
    assert third.vested is not None and third.vested.exact == 937_500
    assert third.base_vested is not None and third.base_vested.exact == 750_000
    assert third.accelerated is not None and third.accelerated.exact == 187_500
    assert third.unvested is not None and third.unvested.exact == 62_500
    assert third.acceleration_fired is True and third.fired_month == 30

    departure = result.departure
    assert departure is not None and departure.months_served == 33 and departure.acceleration_fired is False
    assert departure.kept is not None and departure.kept.exact == 2_062_500
    assert departure.returned is not None and departure.returned.exact == 937_500
    assert departure.held is not None and departure.cancelled is not None
    assert departure.held.reserve_with_returned_fraction.rounded == Decimal("0.215278")
    assert [share.rounded for share in departure.cancelled.founders_fraction] == [
        Decimal("0.496124"),
        Decimal("0.255814"),
        Decimal("0.124031"),
    ]
    assert result.flags == ("vesting_terms_differ", "acceleration_fired")


def test_company_fc_with_the_departure_counting_fires_the_double_trigger_at_the_departure() -> None:
    result = founder_split(**_with(FOUNDER_SPLIT_FC, departure_counts_as_trigger=True))
    departure = result.departure

    assert departure is not None and departure.kept is not None and departure.returned is not None
    assert (departure.kept.exact, departure.returned.exact) == (3_000_000, 0)
    assert departure.acceleration_fired is True and departure.fired_month == 33
    assert result.vesting[1].vested is not None and result.vesting[1].vested.exact == 3_000_000
    assert result.flags == ("vesting_terms_differ", "acceleration_fired")


# ---- the share base ----


def test_one_founder_holds_all_the_founder_stock() -> None:
    result = founder_split(**_sole(1_000_000))

    assert _whole(result) == [1_000_000]
    assert result.equal_split.founders_counted == 1 and result.equal_split.fraction.exact == 1


def test_founder_stock_with_no_reserve_is_the_fully_diluted_shares() -> None:
    result = founder_split(founder_shares=10_000_000, founders=[{"percent": "60"}, {"percent": "40"}])

    assert result.reserve is None and result.fully_diluted_shares.exact == 10_000_000
    assert "no_reserve_given" in result.flags
    assert all(row.fully_diluted_fraction.exact == row.whole_fraction.exact for row in result.founders)


def test_a_reserve_of_zero_percent_inside_a_fully_diluted_target_is_given() -> None:
    result = founder_split(
        fully_diluted_shares=5_000_000,
        reserve_percent_of_fully_diluted="0",
        founders=[{"percent": "50"}, {"percent": "50"}],
    )

    assert result.reserve is not None and result.reserve.shares.exact == 0
    assert result.founder_shares.exact == 5_000_000
    assert "reserve_rounded" not in result.flags and "no_reserve_given" not in result.flags


def test_reserves_given_in_shares_are_used_as_given() -> None:
    beside = founder_split(**_with(_sole(8_000_000), reserve_shares=1_000_000))
    inside = founder_split(fully_diluted_shares=9_000_000, reserve_shares=1_000_000, founders=[{"percent": "100"}])
    counts = founder_split(
        reserve_shares=1_000_000, founders=[{"shares": 4_000_000}, {"shares": 3_000_000}, {"shares": 2_000_000}]
    )

    assert beside.fully_diluted_shares.exact == 9_000_000
    assert beside.reserve is not None and beside.reserve.fully_diluted_fraction.exact == Fraction(1, 9)
    assert beside.reserve.fully_diluted_fraction.rounded == Decimal("0.111111")
    assert "reserve_rounded" not in beside.flags
    assert inside.founder_shares.exact == 8_000_000
    assert counts.fully_diluted_shares.exact == 10_000_000
    assert [row.fully_diluted_fraction.exact for row in counts.founders] == [
        Fraction(2, 5),
        Fraction(3, 10),
        Fraction(1, 5),
    ]


def test_percents_of_the_whole_company_go_in_as_points() -> None:
    result = founder_split(
        fully_diluted_shares=10_000_000,
        reserve_percent_of_fully_diluted="10",
        founders=[{"weight": "45"}, {"weight": "27"}, {"weight": "18"}],
    )

    assert _whole(result) == [4_500_000, 2_700_000, 1_800_000]
    assert [row.fully_diluted_fraction.exact for row in result.founders] == [
        Fraction(9, 20),
        Fraction(27, 100),
        Fraction(9, 50),
    ]


# ---- vesting and the departure ----


def test_a_fully_vested_founder_keeps_everything_when_they_leave() -> None:
    result = founder_split(
        founder_shares=1_000_000,
        founders=[{"percent": "60", **_STANDARD}, {"percent": "40", "fully_vested": True}],
        as_of_month=10,
        departed_founder=2,
        departure_month=6,
    )
    row = result.vesting[1]
    departure = result.departure

    assert row.status == "fully_vested" and row.vested is not None and row.vested.exact == 400_000
    assert row.unvested is not None and row.returned is not None
    assert (row.unvested.exact, row.returned.exact) == (0, 0)
    assert departure is not None and departure.status == "fully_vested" and departure.months_served is None
    assert departure.departure_month == 6
    assert departure.kept is not None and departure.returned is not None
    assert (departure.kept.exact, departure.returned.exact) == (400_000, 0)
    assert "founder_fully_vested_at_issue" in result.flags


def test_a_single_trigger_matches_the_vesting_scenario() -> None:
    """48,000 shares, 50% single trigger at the change of control at month 24, asked at month 24: 24,000 on schedule
    and 12,000 accelerated, the vesting scenario's own example."""
    trigger = {**_STANDARD, "acceleration": "single_trigger", "acceleration_percent": "50"}
    result = founder_split(**_with(_sole(48_000, **trigger), as_of_month=24, change_of_control_month=24))
    row = result.vesting[0]

    assert row.vested is not None and row.vested.exact == 36_000
    assert row.base_vested is not None and row.base_vested.exact == 24_000
    assert row.accelerated is not None and row.accelerated.exact == 12_000
    assert row.acceleration_fired is True and row.fired_month == 24
    assert "acceleration_fired" in result.flags


@pytest.mark.parametrize(("counts", "kept"), [(True, 48_000), (False, 24_000)])
def test_a_double_trigger_at_the_departure_reads_the_founders_answer(counts: bool, kept: int) -> None:
    trigger = {**_STANDARD, **_DOUBLE}
    result = founder_split(
        **_with(
            _sole(48_000, **trigger),
            change_of_control_month=20,
            departed_founder=1,
            departure_month=24,
            departure_counts_as_trigger=counts,
        )
    )
    departure = result.departure

    assert departure is not None and departure.kept is not None and departure.returned is not None
    assert (departure.kept.exact, departure.returned.exact) == (kept, 48_000 - kept)
    assert departure.acceleration_fired is counts
    assert (departure.fired_month == 24) is counts
    assert ("acceleration_fired" in result.flags) is counts


@pytest.mark.parametrize("month", [None, 12], ids=["no-month", "month-12"])
def test_acceleration_that_fires_only_at_the_departure_shows_the_shares_it_added(month: int | None) -> None:
    """48,000 shares, a double trigger at 100%, a sale at month 20, leaving at month 24 with the departure counting: the
    departure keeps 24,000 on schedule and 24,000 by acceleration. Asked about at month 12, or at no month, the row has
    no acceleration to show, so the departure carries both parts."""
    fields = _with(
        _sole(48_000, **{**_STANDARD, **_DOUBLE}),
        change_of_control_month=20,
        departed_founder=1,
        departure_month=24,
        departure_counts_as_trigger=True,
    )
    if month is not None:
        fields["as_of_month"] = month
    result = founder_split(**fields)
    departure = result.departure

    assert departure is not None and departure.kept is not None and departure.kept.exact == 48_000
    assert departure.kept_on_schedule is not None and departure.kept_on_schedule.exact == 24_000
    assert departure.kept_by_acceleration is not None and departure.kept_by_acceleration.exact == 24_000
    assert departure.acceleration_fired is True and departure.fired_month == 24
    assert result.vesting[0].acceleration_fired is not True
    assert "acceleration_fired" in result.flags


def test_a_departure_with_no_acceleration_keeps_everything_on_schedule() -> None:
    result = founder_split(**FOUNDER_SPLIT_FA)
    departure = result.departure

    assert departure is not None and departure.kept_on_schedule is not None
    assert departure.kept_on_schedule.exact == 562_500
    assert departure.kept_by_acceleration is not None and departure.kept_by_acceleration.exact == 0


def test_a_departure_not_worked_has_no_parts_kept() -> None:
    result = founder_split(
        founder_shares=1_000,
        founders=[{"percent": "100", "vesting_months": 48, "cliff_months": 12}],
        departed_founder=1,
        departure_month=24,
    )
    departure = result.departure

    assert departure is not None and departure.status == "not_worked"
    assert departure.kept is None and departure.kept_on_schedule is None and departure.kept_by_acceleration is None


def test_a_change_of_control_after_the_month_asked_about_fires_nothing_there() -> None:
    trigger = {**_STANDARD, "acceleration": "single_trigger", "acceleration_percent": "100"}
    result = founder_split(**_with(_sole(48_000, **trigger), as_of_month=12, change_of_control_month=30))
    row = result.vesting[0]

    assert row.acceleration_fired is False and row.vested is not None and row.vested.exact == 12_000


def test_a_month_before_a_later_vesting_start_has_nothing_vested() -> None:
    terms = {**_STANDARD, "start_offset_months": 6}
    result = founder_split(**_with(_sole(48_000, **terms), as_of_month=3))
    row = result.vesting[0]

    assert row.vesting_month == 0 and row.vested is not None and row.vested.exact == 0


def test_an_acceleration_term_is_asked_for_only_when_a_figure_reads_it() -> None:
    terms = {"vesting_months": 48, "cliff_months": 12, "start_offset_months": 0}

    no_change = founder_split(**_with(_sole(1_111_111, **terms), as_of_month=24))
    at_month = founder_split(**_with(_sole(1_111_111, **terms), as_of_month=24, change_of_control_month=24))
    after_month = founder_split(**_with(_sole(1_111_111, **terms), as_of_month=12, change_of_control_month=24))
    left_before = founder_split(
        **_with(
            _sole(1_111_111, **terms),
            as_of_month=30,
            change_of_control_month=24,
            departed_founder=1,
            departure_month=20,
        )
    )

    assert no_change.vesting[0].status == "worked" and "acceleration_not_given" in no_change.flags
    assert at_month.vesting[0].status == "field_missing" and at_month.vesting[0].missing == ("acceleration",)
    assert "vesting_field_missing" in at_month.flags
    assert after_month.vesting[0].status == "worked" and "acceleration_not_given" in after_month.flags
    assert left_before.vesting[0].status == "worked"
    departure = left_before.departure
    assert departure is not None and departure.kept is not None and departure.kept.exact == 462_962


def test_a_month_past_the_schedule_is_fully_vested_and_the_clock_clamps() -> None:
    late = founder_split(**_with(_sole(48_000, **_STANDARD), as_of_month=60))
    clamped = founder_split(
        **_with(
            _sole(1_000, vesting_months=600, cliff_months=12, start_offset_months=-120, acceleration="none"),
            as_of_month=600,
        )
    )

    assert late.vesting[0].vested is not None and late.vesting[0].vested.exact == 48_000
    assert clamped.vesting[0].vesting_month == 600
    assert clamped.vesting[0].vested is not None and clamped.vesting[0].vested.exact == 1_000


def test_a_departure_with_no_start_offset_is_not_worked_and_names_it() -> None:
    result = founder_split(
        **_with(
            _sole(1_111_111, vesting_months=48, cliff_months=12, acceleration="none"),
            departed_founder=1,
            departure_month=24,
        )
    )
    departure = result.departure

    assert departure is not None and departure.status == "not_worked"
    assert departure.missing == ("start_offset_months",) and departure.months_served is None
    assert departure.kept is None and departure.held is None and departure.cancelled is None
    assert departure.shares_after is None and departure.acceleration_fired is None
    assert "departure_not_worked" in result.flags and "vesting_field_missing" in result.flags


@pytest.mark.parametrize(
    ("departed_terms", "partly"),
    [
        ({}, False),
        ({"vesting_months": 48}, True),
        ({"vesting_months": 48, "cliff_months": 12, "start_offset_months": 0}, True),
    ],
    ids=["no-terms", "schedule-only", "all-but-acceleration"],
)
def test_a_departure_not_worked_says_some_terms_are_missing_only_when_some_were_given(
    departed_terms: dict[str, object], partly: bool
) -> None:
    """vesting_field_missing says a founder gave some terms but not every one read. A departed founder who gave none
    is vesting_not_given's case, with departure_not_worked; one who gave some is vesting_field_missing's, even when
    their row is worked and only the departure reads the missing term (here the acceleration, a sale before they
    leave)."""
    result = founder_split(
        founder_shares=1_000,
        founders=[{"percent": "50", **_STANDARD}, {"percent": "50", **departed_terms}],
        change_of_control_month=5,
        departed_founder=2,
        departure_month=10,
    )

    assert result.departure is not None and result.departure.status == "not_worked"
    assert "departure_not_worked" in result.flags
    assert ("vesting_field_missing" in result.flags) is partly
    assert ("vesting_not_given" in result.flags) is not partly


def test_vesting_terms_that_differ_are_flagged_and_matching_ones_are_not() -> None:
    def flags(second: dict[str, object]) -> tuple[FounderSplitFlag, ...]:
        first = {**_STANDARD, **_DOUBLE}
        return founder_split(
            founder_shares=1_000_000, founders=[{"percent": "50", **first}, {"percent": "50", **second}]
        ).flags

    assert "vesting_terms_differ" in flags({**_STANDARD, **_DOUBLE, "cliff_months": 6})
    assert "vesting_terms_differ" in flags({**_STANDARD, **_DOUBLE, "acceleration_percent": "50"})
    assert "vesting_terms_differ" not in flags({**_STANDARD, **_DOUBLE, "acceleration_percent": "100.0"})


def test_vesting_with_no_month_asked_about_is_flagged_and_the_departure_still_worked() -> None:
    result = founder_split(
        founder_shares=1_000_000,
        founders=[{"percent": "50", **_STANDARD}, {"percent": "50", **_STANDARD}],
        departed_founder=2,
        departure_month=24,
    )

    assert "no_as_of_month_given" in result.flags
    assert all(row.vested is None and row.status == "worked" for row in result.vesting)
    assert result.departure is not None and result.departure.kept is not None
    assert result.departure.kept.exact == 250_000


def test_departure_before_cliff_needs_months_below_the_cliff_and_nothing_kept() -> None:
    before = founder_split(**_with(_sole(1_000, **_STANDARD), departed_founder=1, departure_month=6))
    single = {**_STANDARD, "acceleration": "single_trigger", "acceleration_percent": "100"}
    fired_first = founder_split(
        **_with(_sole(1_000, **single), departed_founder=1, departure_month=6, change_of_control_month=3)
    )
    one_share = founder_split(**_with(_sole(1, **_STANDARD), departed_founder=1, departure_month=12))
    no_cliff = founder_split(
        **_with(_sole(1_000, **{**_STANDARD, "cliff_months": 0}), departed_founder=1, departure_month=0)
    )

    assert "departure_before_cliff" in before.flags
    assert fired_first.departure is not None and fired_first.departure.kept is not None
    assert fired_first.departure.kept.exact == 1_000 and "departure_before_cliff" not in fired_first.flags
    assert one_share.departure is not None and one_share.departure.kept is not None
    assert one_share.departure.kept.exact == 0 and "departure_before_cliff" not in one_share.flags
    assert "departure_before_cliff" not in no_cliff.flags


def test_a_departure_before_a_later_vesting_start_vests_nothing() -> None:
    single = {**_STANDARD, "start_offset_months": 6, "acceleration": "single_trigger", "acceleration_percent": "100"}
    result = founder_split(
        **_with(_sole(1_000_000, **single), departed_founder=1, departure_month=3, change_of_control_month=4)
    )
    departure = result.departure

    assert departure is not None and departure.months_served == -3
    assert departure.kept is not None and departure.returned is not None
    assert (departure.kept.exact, departure.returned.exact) == (0, 1_000_000)
    assert departure.acceleration_fired is False
    assert "departure_before_cliff" in result.flags and "acceleration_fired" not in result.flags


@pytest.mark.parametrize("kind", ["single_trigger", "double_trigger"])
def test_the_upper_clamp_never_fires_a_trigger_the_company_months_rule_out(kind: str) -> None:
    terms = {
        "vesting_months": 600,
        "cliff_months": 12,
        "start_offset_months": -120,
        "acceleration": kind,
        "acceleration_percent": "100",
    }
    result = founder_split(
        **_with(
            _sole(1_000, **terms),
            as_of_month=600,
            change_of_control_month=600,
            departed_founder=1,
            departure_month=480,
            departure_counts_as_trigger=True,
        )
    )
    departure = result.departure

    assert result.vesting[0].acceleration_fired is False
    assert departure is not None and departure.acceleration_fired is False
    assert departure.kept is not None and departure.kept.exact == 1_000


def test_the_fired_month_is_the_company_month() -> None:
    single = {**_STANDARD, "start_offset_months": 6, "acceleration": "single_trigger", "acceleration_percent": "100"}
    result = founder_split(**_with(_sole(1_000, **single), as_of_month=10, change_of_control_month=3))

    assert result.vesting[0].fired_month == 3


def test_a_departed_founder_with_no_whole_share_keeps_and_returns_nothing() -> None:
    result = founder_split(
        founder_shares=2,
        founders=[{"weight": "1", **_STANDARD}, {"weight": "1", **_STANDARD}, {"weight": "1", **_STANDARD}],
        departed_founder=3,
        departure_month=12,
    )
    departure = result.departure

    assert departure is not None and departure.status == "no_shares"
    assert departure.kept is not None and departure.returned is not None
    assert (departure.kept.exact, departure.returned.exact) == (0, 0)


def test_the_cancelled_view_is_none_when_no_shares_remain() -> None:
    result = founder_split(**_with(_sole(1_000, **_STANDARD), departed_founder=1, departure_month=6))
    departure = result.departure

    assert departure is not None and departure.returned is not None and departure.returned.exact == 1_000
    assert departure.cancelled is None and departure.held is not None


@pytest.mark.parametrize(("month", "kept"), [(0, 0), (12, 250), (48, 1_000), (60, 1_000)])
def test_a_departure_at_months_served_zero_at_the_cliff_and_past_the_end(month: int, kept: int) -> None:
    result = founder_split(**_with(_sole(1_000, **_STANDARD), departed_founder=1, departure_month=month))
    departure = result.departure

    assert departure is not None and departure.kept is not None and departure.returned is not None
    assert (departure.kept.exact, departure.returned.exact) == (kept, 1_000 - kept)


def test_a_change_of_control_before_a_later_vesting_start_clamps_to_zero_and_vests_a_share() -> None:
    single = {**_STANDARD, "start_offset_months": 6, "acceleration": "single_trigger", "acceleration_percent": "25"}
    result = founder_split(**_with(_sole(1_000, **single), as_of_month=8, change_of_control_month=2))
    row = result.vesting[0]

    assert row.vested is not None and row.vested.exact == 250 and row.fired_month == 2


# ---- refusals ----


@pytest.mark.parametrize(
    ("founder", "message"),
    [
        ({}, "give exactly one of percent, weight, shares (got 0)"),
        ({"percent": "50", "weight": "1"}, "give exactly one of percent, weight, shares (got 2)"),
        ({"percent": "100", "vesting_months": 12, "cliff_months": 13}, "cliff_months must be at most vesting_months"),
        (
            {"percent": "100", "fully_vested": True, "cliff_months": 0},
            "fully_vested is a founder's word that the stock vests at issue: leave vesting_months, cliff_months, "
            "start_offset_months, acceleration and acceleration_percent off",
        ),
        (
            {"percent": "100", "acceleration": "none", "acceleration_percent": "50"},
            "acceleration_percent goes with acceleration single_trigger or double_trigger",
        ),
        (
            {"percent": "100", "acceleration": "single_trigger"},
            "acceleration single_trigger needs acceleration_percent",
        ),
    ],
)
def test_each_founder_refusal_reads_as_written(founder: dict[str, object], message: str) -> None:
    assert message in _refusal({"founder_shares": 1_000, "founders": [founder]})


_TRIGGER_MISSING = (
    "departure_trigger_missing: founder 1 has a double trigger and leaves at month 24, at or after the change of "
    "control at month 20, so what they keep depends on whether this departure counts as the termination their double "
    "trigger needs: give departure_counts_as_trigger true or false, as that founder's stock agreement says; it is "
    "never assumed"
)


@pytest.mark.parametrize(
    ("fields", "message"),
    [
        (
            {"founder_shares": 1_000},
            "no_founders_given: the split is worked founder by founder, so give each founder (a percent, points or a "
            "share count, and their vesting terms), from the founders",
        ),
        (
            {"founder_shares": 1_000, "founders": [{"percent": "50"}, {"weight": "1"}]},
            "split_modes_mixed: give every founder a percent, every founder points (weight), or every founder a share "
            "count (shares), never a mix",
        ),
        (
            {"founder_shares": 1_000, "founders": [{"weight": "0"}, {"weight": "0"}]},
            "weights_all_zero: every founder's points (weight) are 0, so there is nothing to split: give each "
            "founder's points, at least one above 0",
        ),
        (
            {"founders": [{"shares": 0}]},
            "shares_all_zero: every founder's share count is 0, so there is no founder stock: give each founder's "
            "shares, at least one above 0",
        ),
        (
            {"founder_shares": 1_000, "founders": [{"shares": 10}]},
            "share_total_not_needed: the founders' share counts add up to the founder stock, so leave founder_shares "
            "and fully_diluted_shares off; give an option-pool reserve, if any, as reserve_shares or "
            "reserve_percent_of_fully_diluted",
        ),
        ({"founders": [{"percent": "100"}]}, "give exactly one of founder_shares, fully_diluted_shares (got 0)"),
        (
            {"founder_shares": 1, "fully_diluted_shares": 2, "founders": [{"percent": "100"}]},
            "give exactly one of founder_shares, fully_diluted_shares (got 2)",
        ),
        (
            {
                "founder_shares": 1_000,
                "reserve_shares": 10,
                "reserve_percent_of_fully_diluted": "10",
                "founders": [{"percent": "100"}],
            },
            "reserve_given_twice: give the option-pool reserve once, as reserve_shares or as "
            "reserve_percent_of_fully_diluted, never both",
        ),
        (
            {"fully_diluted_shares": 1_000, "founders": [{"percent": "100"}]},
            "reserve_missing: fully_diluted_shares needs the option-pool reserve, as reserve_percent_of_fully_diluted "
            "(a percent of the fully diluted shares) or as reserve_shares (0 for none), to know how many shares the "
            "founders get; none is assumed",
        ),
        (
            {"fully_diluted_shares": 1_000, "reserve_shares": 1_000, "founders": [{"percent": "100"}]},
            "reserve_not_below_fully_diluted: reserve_shares (1,000) must be below fully_diluted_shares (1,000), so "
            "the founders hold at least one share",
        ),
        (
            {"founder_shares": 1_000, "founders": [{"percent": "100"}], "departed_founder": 1},
            "departure_incomplete: give departed_founder and departure_month (the month they leave, in months from "
            "the split) together",
        ),
        (
            {"founder_shares": 1_000, "founders": [{"percent": "100"}], "departed_founder": 2, "departure_month": 3},
            "departed_founder_unknown: departed_founder 2 names a founder past the last of the 1 given",
        ),
        (
            {"founder_shares": 1_000, "founders": [{"percent": "100"}], "departure_counts_as_trigger": True},
            "departure_trigger_without_departure: departure_counts_as_trigger goes with departed_founder and "
            "departure_month",
        ),
        (
            {
                **_sole(48_000, **{**_STANDARD, **_DOUBLE}),
                "change_of_control_month": 20,
                "departed_founder": 1,
                "departure_month": 24,
            },
            _TRIGGER_MISSING,
        ),
    ],
)
def test_each_input_refusal_reads_as_written(fields: dict[str, object], message: str) -> None:
    assert message in _refusal(fields)


@pytest.mark.parametrize(
    ("percents", "printed"),
    [(["33.33", "33.33", "33.33"], "99.99"), (["50", "50.01"], "100.01"), (["50", "30.0", "19.99"], "99.99")],
)
def test_percents_that_miss_100_print_their_sum_with_the_places_typed(percents: list[str], printed: str) -> None:
    message = _refusal({"founder_shares": 1_000, "founders": [{"percent": value} for value in percents]})

    assert (
        f"percents_do_not_add_to_100: the founders' percents add up to {printed}, not 100: give percents of the "
        "founder stock that add up to exactly 100, or give each founder points (weight) instead, which are normalised "
        "(1, 1, 1 for three equal founders). Percents of the whole company, with the reserve counted in them, go in "
        "as points, with the reserve as reserve_percent_of_fully_diluted"
    ) in message


def test_shares_past_the_calculators_bounds_are_refused() -> None:
    founders = [{"shares": 10**15} for _ in range(MAX_FOUNDERS)]
    beside = {"founder_shares": 10**16 - 10, "reserve_shares": 10, "founders": [{"percent": "100"}]}

    assert "shares_past_bounds: the founder stock and the reserve add up to 1e16 or more" in _refusal(
        {"founders": founders}
    )
    assert "shares_past_bounds" in _refusal(beside)


def test_a_double_trigger_with_no_change_of_control_by_the_departure_needs_no_answer() -> None:
    before = founder_split(
        **_with(
            _sole(48_000, **{**_STANDARD, **_DOUBLE}),
            change_of_control_month=30,
            departed_founder=1,
            departure_month=24,
        )
    )
    not_given = founder_split(
        **_with(
            _sole(48_000, vesting_months=48, cliff_months=12, start_offset_months=0),
            departed_founder=1,
            departure_month=24,
            change_of_control_month=20,
        )
    )

    assert before.departure is not None and before.departure.status == "worked"
    assert not_given.departure is not None and not_given.departure.status == "not_worked"
    assert not_given.departure.missing == ("acceleration",)


def test_an_answer_no_figure_reads_is_accepted_and_marked_not_read() -> None:
    result = founder_split(
        **_with(_sole(48_000, **_STANDARD), departed_founder=1, departure_month=24, departure_counts_as_trigger=True)
    )
    (row,) = (row for row in result.assumptions if row.key == "departure_trigger")

    assert row.setting == "not read (given: yes)"


@pytest.mark.parametrize(
    ("fields", "fragment"),
    [
        ({"founder_shares": 1_000, "founders": [{"percent": "-1"}]}, "greater than or equal to 0"),
        ({"founder_shares": 1_000, "founders": [{"weight": "-1"}]}, "greater than or equal to 0"),
        ({"founders": [{"shares": -1}]}, "greater than or equal to 0"),
        ({**_sole(1_000), "reserve_shares": -1}, "greater than or equal to 0"),
        ({"founder_shares": 1_000, "founders": [{"percent": "100.0001"}]}, "less than or equal to 100"),
        ({**_sole(1_000), "reserve_percent_of_fully_diluted": "100"}, "less than 100"),
        (
            {"founder_shares": 1_000, "founders": [{"weight": "1"}] * (MAX_FOUNDERS + 1)},
            "Tuple should have at most 10 items after validation, not 11",
        ),
        (_sole(1_000, start_offset_months=121), "less than or equal to 120"),
        (_sole(1_000, start_offset_months=-121), "greater than or equal to -120"),
        ({**_sole(1_000), "as_of_month": 601}, "less than or equal to 600"),
        ({**_sole(1_000), "departed_founder": 0, "departure_month": 1}, "greater than or equal to 1"),
        ({"founder_shares": 1_000, "founders": [{"percent": "100"}], "factors": {"idea": 1}}, "Extra inputs"),
    ],
)
def test_field_bounds_keep_pydantics_own_words(fields: dict[str, object], fragment: str) -> None:
    assert fragment in _refusal(fields)


@pytest.mark.parametrize(
    ("role", "message"),
    [
        ("", "String should have at least 1 character"),
        ("   ", "a founder's role is empty: give it in a few words (CEO)"),
        ("=CEO", "a founder's role starts with a letter or a digit, got '='"),
        ("CEO: CTO", "a founder's role holds only letters, digits, spaces and . , & / ( ) ' - + #, got ':'"),
        ("x" * 41, "String should have at most 40 characters"),
    ],
)
def test_role_labels_are_refused_in_their_own_words(role: str, message: str) -> None:
    assert message in _refusal({"founder_shares": 1_000, "founders": [{"role": role, "percent": "100"}]})


def test_a_role_keeps_its_words_without_the_outer_spaces() -> None:
    result = founder_split(founder_shares=1_000, founders=[{"role": " Head of product ", "percent": "100"}])

    assert result.founders[0].role == "Head of product"


# ---- empty and zero ----


def test_a_founder_with_no_points_gets_no_stock_and_is_left_out_of_the_equal_split() -> None:
    result = founder_split(
        founder_shares=900,
        founders=[{"weight": "1", **_STANDARD}, {"weight": "1", **_STANDARD}, {"weight": "0", **_STANDARD}],
        as_of_month=12,
    )
    row = result.vesting[2]

    assert _whole(result) == [450, 450, 0]
    assert row.status == "no_shares" and row.vested is not None and row.vested.exact == 0
    assert row.vested_fraction is None
    assert "founder_gets_no_stock" in result.flags
    assert result.equal_split.founders_counted == 2 and result.equal_split.fraction.rounded == Decimal("0.500000")


@pytest.mark.parametrize(
    "founders",
    [
        [{"percent": "100"}, {"percent": "0"}],
        [{"shares": 1_000}, {"shares": 0}],
    ],
)
def test_a_percent_or_a_share_count_of_zero_gets_no_stock(founders: list[dict[str, object]]) -> None:
    fields: dict[str, object] = {"founders": founders}
    if "percent" in founders[0]:
        fields["founder_shares"] = 1_000
    result = founder_split(**fields)

    assert _whole(result) == [1_000, 0]
    assert "founder_gets_no_stock" in result.flags and result.equal_split.founders_counted == 1


def test_the_equal_split_counts_a_founder_whose_share_rounds_to_no_whole_share() -> None:
    """The equal split counts the founders whose agreed share is above 0, whole shares or not: three equal founders
    over 2 shares get 1, 1 and 0 whole shares and all three are counted, so its setting names that count, never "the
    founders with stock"."""
    result = founder_split(founder_shares=2, founders=[{"weight": "1"}, {"weight": "1"}, {"weight": "1"}])
    (baseline,) = (row for row in result.assumptions if row.key == "equal_baseline")

    assert _whole(result) == [1, 1, 0]
    assert "founder_rounded_to_zero_shares" in result.flags
    assert result.equal_split.founders_counted == 3
    assert baseline.setting == "1/n each, n the founders with a share above 0; N/n exact shares"


# ---- edge cases ----


def test_three_equal_founders_tie_for_the_last_share() -> None:
    result = founder_split(founder_shares=10_000_000, founders=[{"weight": "1"}] * 3)

    assert _whole(result) == [3_333_334, 3_333_333, 3_333_333]
    assert "rounding_tie_broken_by_order" in result.flags
    assert result.equal_split.shares.exact == Fraction(10_000_000, 3)


def test_four_equal_founders_over_ten_shares_give_the_two_listed_first_a_share_each() -> None:
    """Two shares are left over among four tied founders, so the order decides more than one share."""
    result = founder_split(founder_shares=10, founders=[{"weight": "1"}] * 4)

    assert _whole(result) == [3, 3, 2, 2]
    assert "rounding_tie_broken_by_order" in result.flags


def test_three_equal_founders_over_two_shares_leave_one_with_none() -> None:
    result = founder_split(founder_shares=2, founders=[{"weight": "1"}] * 3)

    assert _whole(result) == [1, 1, 0]
    assert "founder_rounded_to_zero_shares" in result.flags and "rounding_tie_broken_by_order" in result.flags


def test_unequal_remainders_break_no_tie() -> None:
    result = founder_split(founder_shares=1_000_001, founders=[{"weight": "2"}, {"weight": "1"}, {"weight": "1"}])

    assert _whole(result) == [500_001, 250_000, 250_000]
    assert "rounding_tie_broken_by_order" not in result.flags
    assert result.equal_split.shares.exact == Fraction(1_000_001, 3)


def test_the_largest_founder_stock_is_worked_exactly() -> None:
    stock = 10**16 - 1
    result = founder_split(founder_shares=stock, founders=[{"weight": value} for value in ("3", "3", "2", "1")])

    assert sum(_whole(result)) == stock


def test_largest_remainder_sums_to_the_total_and_ties_go_to_the_earlier_part() -> None:
    parts = [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3)]

    assert largest_remainder(parts, 1) == ((1, 0, 0), True)
    assert largest_remainder([Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)], 1) == ((1, 0, 0), False)
    assert largest_remainder([Fraction(5, 2), Fraction(3, 2)], 4) == ((3, 1), True)
    assert largest_remainder([Fraction(7, 4), Fraction(9, 4)], 4) == ((2, 2), False)
    assert largest_remainder([Fraction(2), Fraction(3)], 5) == ((2, 3), False)


def test_largest_remainder_flags_a_tie_only_at_the_cutoff() -> None:
    """A tie above the cutoff (both parts get a unit) or below it (neither does) is no tie at the cutoff."""
    above = [Fraction(9, 10), Fraction(9, 10), Fraction(1, 10), Fraction(1, 10)]
    assert largest_remainder(above, 2) == ((1, 1, 0, 0), False)
    below = [Fraction(4, 5), Fraction(1, 10), Fraction(1, 10)]
    assert largest_remainder(below, 1) == ((1, 0, 0), False)


@pytest.mark.parametrize(("parts", "total"), [([Fraction(-1)], 0), ([Fraction(1, 2)], 2), ([Fraction(3, 2)], 0)])
def test_largest_remainder_refuses_parts_it_cannot_split(parts: list[Fraction], total: int) -> None:
    with pytest.raises(ValueError):
        largest_remainder(parts, total)


def test_largest_remainder_splits_cents_as_split_cents_does() -> None:
    """``exact.split_cents`` can delegate to it unchanged: the same floors, leftover and tie rule."""
    rng = random.Random(_SEED)
    for _ in range(_RANDOM_CASES):
        parts = [Fraction(rng.randint(0, 10**6), rng.randint(1, 997)) for _ in range(rng.randint(1, 6))]
        cents = [part * 100 for part in parts]
        total = split_cents(parts)
        assert largest_remainder(cents, sum(total)).whole == total


# ---- properties ----


def _random_founders(rng: random.Random, count: int) -> list[dict[str, object]]:
    founders: list[dict[str, object]] = []
    for _ in range(count):
        kind = rng.choice(("none", "single_trigger", "double_trigger"))
        schedule = rng.randint(1, 60)
        founder: dict[str, object] = {
            "weight": str(rng.randint(0, 9)),
            "vesting_months": schedule,
            "cliff_months": rng.randint(0, schedule),
            "start_offset_months": rng.randint(-12, 12),
            "acceleration": kind,
        }
        if kind != "none":
            founder["acceleration_percent"] = str(rng.randint(1, 100))
        founders.append(founder)
    if all(founder["weight"] == "0" for founder in founders):
        founders[0]["weight"] = "1"
    return founders


def test_whole_shares_add_up_and_differ_from_the_exact_split_by_under_one_share() -> None:
    """The whole shares add up to the founder stock, and each is the floor of its exact share or one more."""
    rng = random.Random(_SEED)
    for _ in range(_RANDOM_CASES):
        stock = rng.randint(1, 10**9)
        founders = [{"weight": str(rng.randint(0, 50))} for _ in range(rng.randint(1, MAX_FOUNDERS))]
        if all(founder["weight"] == "0" for founder in founders):
            founders[0]["weight"] = "1"
        result = founder_split(founder_shares=stock, founders=founders)
        assert sum(_whole(result)) == stock
        for row in result.founders:
            floor = row.exact_shares.exact.numerator // row.exact_shares.exact.denominator
            assert row.whole_shares.exact in (floor, floor + 1)


def test_scaling_every_weight_changes_no_share_fraction_or_flag() -> None:
    """Scaling every founder's points by one factor changes no share, fraction, flag or equal split."""
    rng = random.Random(_SEED)
    for _ in range(_RANDOM_CASES // 3):
        weights = [rng.randint(1, 99) for _ in range(rng.randint(1, 5))]
        factor = Decimal(rng.choice(("3", "0.5", "1.25", "1000", "0.001")))
        stock = rng.randint(1, 10**8)
        plain = founder_split(founder_shares=stock, founders=[{"weight": str(weight)} for weight in weights])
        scaled = founder_split(founder_shares=stock, founders=[{"weight": str(weight * factor)} for weight in weights])
        for one, other in zip(plain.founders, scaled.founders, strict=True):
            assert one.agreed_fraction == other.agreed_fraction and one.whole_shares == other.whole_shares
            assert one.fully_diluted_fraction == other.fully_diluted_fraction
        assert plain.flags == scaled.flags and plain.equal_split == scaled.equal_split


def test_percents_and_the_same_numbers_as_points_give_the_same_shares() -> None:
    """Percents and the same numbers given as points give the same whole shares."""
    for percents in (["50", "30", "20"], ["33.34", "33.33", "33.33"], ["100"], ["12.5", "87.5"]):
        as_percent = founder_split(founder_shares=7_777_777, founders=[{"percent": value} for value in percents])
        as_points = founder_split(founder_shares=7_777_777, founders=[{"weight": value} for value in percents])
        assert _whole(as_percent) == _whole(as_points)


def test_permuting_founders_with_no_tie_permutes_their_rows() -> None:
    """With no tie at the cutoff, reordering the founders reorders their rows and changes nothing else."""
    rng = random.Random(_SEED)
    checked = 0
    for _ in range(_RANDOM_CASES):
        weights = [str(rng.randint(1, 30)) for _ in range(rng.randint(2, 5))]
        stock = rng.randint(1, 10**7)
        result = founder_split(founder_shares=stock, founders=[{"weight": weight} for weight in weights])
        if "rounding_tie_broken_by_order" in result.flags:
            continue
        order = list(range(len(weights)))
        rng.shuffle(order)
        shuffled = founder_split(founder_shares=stock, founders=[{"weight": weights[index]} for index in order])
        for position, index in enumerate(order):
            one, other = result.founders[index], shuffled.founders[position]
            for name in ("agreed_fraction", "exact_shares", "whole_shares", "whole_fraction", "fully_diluted_fraction"):
                assert getattr(one, name) == getattr(other, name)
        assert result.equal_split == shuffled.equal_split and result.founder_shares == shuffled.founder_shares
        checked += 1
    assert checked > _RANDOM_CASES // 2


def test_vesting_rows_add_up_and_never_fall_without_a_departure() -> None:
    """Over random plans and months: vested, unvested and returned add up to each founder's whole shares, and the
    shares vested on schedule and by acceleration add up to the vested shares; vested shares never fall without a
    departure; what the departure keeps and returns adds up, and so do the shares after it; and a reserve given as
    a percent rounds down to less than one share below its exact value."""
    rng = random.Random(_SEED)
    for _ in range(_RANDOM_CASES // 3):
        founders = _random_founders(rng, rng.randint(1, 5))
        departed = rng.randint(1, len(founders))
        departure = rng.randint(0, 80)
        change = rng.choice((None, rng.randint(0, 80)))
        reserve = rng.choice((None, str(rng.randint(0, 30))))
        stock = rng.randint(1, 10**7)
        before: dict[int, Fraction] = {}
        for month in range(0, 90, 11):
            fields: dict[str, object] = {
                "founder_shares": stock,
                "founders": founders,
                "as_of_month": month,
                "change_of_control_month": change,
                "departed_founder": departed,
                "departure_month": departure,
                "departure_counts_as_trigger": rng.choice((True, False)),
                "reserve_percent_of_fully_diluted": reserve,
            }
            result = founder_split(**fields)
            whole = _whole(result)
            for row, shares in zip(result.vesting, whole, strict=True):
                if row.vested is None or row.unvested is None or row.returned is None:
                    continue
                assert row.vested.exact + row.unvested.exact + row.returned.exact == shares
                assert row.base_vested is not None and row.accelerated is not None
                assert row.base_vested.exact + row.accelerated.exact == row.vested.exact
                assert row.accelerated.exact >= 0
                assert row.vested.exact <= shares
                if row.index != departed and row.status == "worked":
                    assert row.vested.exact >= before.get(row.index, Fraction(0))
                    before[row.index] = row.vested.exact
            gone = result.departure
            assert gone is not None and gone.kept is not None and gone.returned is not None
            assert gone.kept.exact + gone.returned.exact == whole[departed - 1]
            assert gone.kept_on_schedule is not None and gone.kept_by_acceleration is not None
            assert gone.kept_on_schedule.exact + gone.kept_by_acceleration.exact == gone.kept.exact
            assert gone.kept_by_acceleration.exact >= 0
            assert gone.acceleration_fired or gone.kept_by_acceleration.exact == 0
            after = gone.shares_after
            assert after is not None
            assert all(after[index].exact == whole[index] for index in range(len(whole)) if index != departed - 1)
            total = result.fully_diluted_shares.exact
            reserve_shares = result.reserve.shares.exact if result.reserve is not None else 0
            assert sum(share.exact for share in after) + gone.returned.exact + reserve_shares == total
            if gone.cancelled is not None:
                left = sum(share.exact for share in gone.cancelled.founders_fraction)
                assert left + gone.cancelled.reserve_fraction.exact == 1
            if reserve is not None:
                share = Fraction(Decimal(reserve)) / 100
                assert reserve_shares <= stock * share / (1 - share) < reserve_shares + 1


def test_a_reserve_percent_of_a_fully_diluted_target_rounds_down_inside_it() -> None:
    """Inside a fully diluted target, the founder stock and the reserve add up to it, and a reserve given as a percent
    rounds down to less than one share below its exact value."""
    rng = random.Random(_SEED)
    for _ in range(_RANDOM_CASES):
        total = rng.randint(1, 10**9)
        percent = Decimal(rng.randint(0, 9999)) / 100
        result = founder_split(
            fully_diluted_shares=total, reserve_percent_of_fully_diluted=str(percent), founders=[{"percent": "100"}]
        )
        reserve = result.reserve.shares.exact if result.reserve is not None else 0
        assert result.founder_shares.exact + reserve == total
        assert reserve <= Fraction(percent) / 100 * total < reserve + 1


def test_share_counts_give_the_same_whole_shares_as_the_same_points() -> None:
    """Share counts give the same whole shares as the same numbers given as points."""
    rng = random.Random(_SEED)
    for _ in range(_RANDOM_CASES // 3):
        counts = [rng.randint(0, 10**6) for _ in range(rng.randint(1, 6))]
        if sum(counts) == 0:
            counts[0] = 1
        as_counts = founder_split(founders=[{"shares": count} for count in counts])
        as_points = founder_split(founder_shares=sum(counts), founders=[{"weight": str(count)} for count in counts])
        assert _whole(as_counts) == _whole(as_points)


_GRID = list(
    itertools.product(
        range(-8, 9, 4),
        (None, 0, 3, 6, 9),
        (0, 3, 6, 9),
        range(0, 12, 3),
        ("single_trigger", "double_trigger"),
        (True, False),
    )
)


@pytest.mark.parametrize("trigger", ["single_trigger", "double_trigger"])
def test_the_vesting_scenario_fires_exactly_when_the_company_months_say(trigger: str) -> None:
    """Over a grid of offsets, departures, changes of control and months, ``compute_vesting``'s own decision under
    this mapping is the company-clock decision, in each row and in the departure."""
    for offset, departure, change, month, kind, counts in _GRID:
        if kind != trigger:
            continue
        terms = {
            "vesting_months": 12,
            "cliff_months": 3,
            "start_offset_months": offset,
            "acceleration": kind,
            "acceleration_percent": "50",
        }
        fields: dict[str, object] = {**_sole(1_200, **terms), "as_of_month": month, "change_of_control_month": change}
        if departure is not None:
            fields.update(departed_founder=1, departure_month=departure, departure_counts_as_trigger=counts)
        result = founder_split(**fields)
        row = result.vesting[0]
        assert row.acceleration_fired is (row.fired_month is not None), (offset, departure, change, month, kind)
        expected = _company_fires(kind, change, month, departure, counts)
        assert row.fired_month == expected, (offset, departure, change, month, kind, counts)
        gone = result.departure
        if gone is not None and departure is not None:
            assert gone.acceleration_fired is (gone.fired_month is not None)
            assert gone.fired_month == _company_fires(kind, change, departure, departure, counts)


def _company_fires(kind: str, change: int, month: int, departure: int | None, counts: bool) -> int | None:
    """The company-clock rule, written out separately: a single trigger at c when c <= m and the founder was still in
    service then; a double trigger at t when t <= m, c <= t and the founders say the departure counts."""
    left = departure is not None and departure <= month
    if kind == "single_trigger":
        return change if change <= month and (not left or (departure is not None and departure >= change)) else None
    return departure if left and departure is not None and change <= departure and counts else None


def test_the_old_mapping_would_fire_triggers_the_company_months_rule_out() -> None:
    """Passing the trigger whenever c <= m and letting ``compute_vesting`` decide on clamped months fires a single
    trigger for a founder who left before the change of control when both months clamp to 0."""
    old = compute_vesting(
        VestingInput(
            grant_shares=1_200,
            total_months=12,
            cliff_months=3,
            month=0,
            termination_month=0,
            acceleration="single_trigger",
            acceleration_percent=Decimal(50),
            change_of_control_month=0,
        )
    )
    result = founder_split(
        **_sole(
            1_200,
            vesting_months=12,
            cliff_months=3,
            start_offset_months=8,
            acceleration="single_trigger",
            acceleration_percent="50",
        ),
        as_of_month=6,
        change_of_control_month=6,
        departed_founder=1,
        departure_month=3,
    )

    assert old.acceleration_fired is True
    assert result.vesting[0].acceleration_fired is False and result.vesting[0].vested is not None
    assert result.vesting[0].vested.exact == 0


# ---- flags and assumptions ----


def test_flags_come_in_the_order_the_literal_lists_them() -> None:
    order = list(get_args(FounderSplitFlag))
    for fields in (FOUNDER_SPLIT_FA, FOUNDER_SPLIT_FB, FOUNDER_SPLIT_FC):
        flags = founder_split(**fields).flags
        assert list(flags) == sorted(flags, key=order.index)


def test_the_assumptions_name_the_split_and_reuse_the_vesting_scenarios_acceleration_rows() -> None:
    from equity_calculator.assumptions_holder import vesting_assumptions

    result = founder_split(**FOUNDER_SPLIT_FC)
    keys = [row.key for row in result.assumptions]
    vesting = vesting_assumptions(
        VestingInput(
            grant_shares=1,
            month=0,
            acceleration="double_trigger",
            acceleration_percent=Decimal(100),
            change_of_control_month=0,
        )
    )
    shared = {row.key: row for row in vesting if row.key in ("acceleration_base", "acceleration_order")}
    vesting_window = next(row for row in vesting if row.key == "double_trigger_window")
    (window,) = (row for row in result.assumptions if row.key == "double_trigger_window")

    assert keys[:3] == ["split_mode", "no_scoring", "share_total"] and keys[-1] == "legal_and_tax"
    assert "whole_shares" not in keys
    for key, row in shared.items():
        assert row in result.assumptions, key
    # Company FC's CTO leaves after the sale and the founders say it does not count, so the trigger does not fire: the
    # vesting scenario's "any termination at or after the change of control" would contradict the result.
    assert window != vesting_window and window.source == vesting_window.source
    assert window.setting == "a departure at or after the change of control that the founders say counts"
    assert "(departure_trigger)" in window.statement and "a departure they say does not count" in window.statement
    assert keys.index("double_trigger_window") == keys.index("acceleration_order") + 1
    assert {"departure_rule", "departure_trigger", "returned_shares", "change_of_control"} <= set(keys)
    fa_keys = [row.key for row in founder_split(**FOUNDER_SPLIT_FA).assumptions]
    assert "whole_shares" in fa_keys and "acceleration_base" not in fa_keys and "departure_trigger" not in fa_keys
    reserve = next(row for row in founder_split(**FOUNDER_SPLIT_FB).assumptions if row.key == "reserve_rule")
    assert reserve.setting == "as a percent of FD: floor(N·r/(1 - r))" and reserve.source.startswith("unverified")


def test_no_assumption_or_flag_calls_a_split_fair_or_recommends_one() -> None:
    for fields in (FOUNDER_SPLIT_FA, FOUNDER_SPLIT_FB, FOUNDER_SPLIT_FC):
        result = founder_split(**fields)
        text = " ".join(f"{row.setting} {row.statement}" for row in result.assumptions).lower()
        assert "fair" not in text and "should" not in text
        assert "never a recommendation" in text


def test_the_result_round_trips_through_json() -> None:
    result = founder_split(**FOUNDER_SPLIT_FB)

    assert FounderSplitResult.model_validate_json(result.model_dump_json()) == result


def test_the_inputs_are_strict() -> None:
    assert "Input should be a valid integer" in _refusal({"founder_shares": "1000", "founders": [{"percent": "100"}]})
    assert "Input should be a valid boolean" in _refusal(
        {"founder_shares": 1_000, "founders": [{"percent": "100", "fully_vested": 1}]}
    )
    assert re.search("valid integer", _refusal({**_sole(1_000), "as_of_month": 1.0}))


def _trigger_row(result: FounderSplitResult) -> str | None:
    rows = [row.setting for row in result.assumptions if row.key == "departure_trigger"]
    return rows[0] if rows else None


def test_a_departed_founder_with_no_stock_needs_no_trigger_answer_and_none_is_printed() -> None:
    """A founder at 0% with a double trigger and a sale before their departure: the input asks for no answer, and the
    result prints none, never a "no" the founders did not give."""
    result = founder_split(
        founder_shares=1_000,
        founders=[{"percent": "0", **_STANDARD, **_DOUBLE}, {"percent": "100", **_STANDARD}],
        change_of_control_month=10,
        departed_founder=1,
        departure_month=20,
    )

    assert result.departure is not None and result.departure.status == "no_shares"
    assert _trigger_row(result) is None


def test_a_share_that_rounds_to_no_whole_share_is_asked_for_its_trigger_answer_and_marked_not_read() -> None:
    """The input tests the agreed share, so a founder whose points round to no whole share is still asked; the answer
    then changes no figure, and the result says it is not read."""
    fields: dict[str, object] = {
        "founder_shares": 10,
        "founders": [{"weight": "1", **_STANDARD, **_DOUBLE}, {"weight": "1000", **_STANDARD}],
        "change_of_control_month": 10,
        "departed_founder": 1,
        "departure_month": 20,
    }

    assert "departure_trigger_missing" in _refusal(fields)
    result = founder_split(**fields, departure_counts_as_trigger=True)
    assert result.founders[0].whole_shares.exact == 0
    assert result.departure is not None and result.departure.status == "no_shares"
    assert _trigger_row(result) == "not read (given: yes)"


def test_a_trigger_answer_is_marked_not_read_when_the_departure_is_not_worked() -> None:
    """The departed founder holds a whole share, but their start month is missing, so the departure is not worked and
    no figure reads the founders' answer."""
    terms = {"vesting_months": 48, "cliff_months": 12, **_DOUBLE}
    result = founder_split(
        **_with(
            _sole(1_000, **terms),
            change_of_control_month=10,
            departed_founder=1,
            departure_month=20,
            departure_counts_as_trigger=True,
        )
    )

    assert result.departure is not None and result.departure.status == "not_worked"
    assert result.departure.missing == ("start_offset_months",)
    assert _trigger_row(result) == "not read (given: yes)"


def test_a_trigger_answer_a_figure_reads_is_quoted_as_given() -> None:
    fields = _with(
        _sole(48_000, **{**_STANDARD, **_DOUBLE}),
        change_of_control_month=20,
        departed_founder=1,
        departure_month=24,
    )

    assert _trigger_row(founder_split(**fields, departure_counts_as_trigger=True)) == "yes"
    assert _trigger_row(founder_split(**fields, departure_counts_as_trigger=False)) == "no"


def test_the_departure_rule_says_acceleration_can_vest_shares_before_the_vesting_start() -> None:
    result = founder_split(**FOUNDER_SPLIT_FA)
    (rule,) = (row for row in result.assumptions if row.key == "departure_rule")

    assert "nothing vests on schedule before the vesting start, though acceleration that fires still adds its part" in (
        rule.statement
    )


def test_the_no_scoring_row_states_the_scope_and_promises_nothing() -> None:
    (row,) = (row for row in founder_split(**FOUNDER_SPLIT_FA).assumptions if row.key == "no_scoring")

    assert row.statement == "The split is the founders' own; no factor (role, time, capital, idea) is scored."


def test_the_vesting_rule_cites_the_schedule_s_shape_and_quotes_no_typical_schedule() -> None:
    (row,) = (row for row in founder_split(**FOUNDER_SPLIT_FA).assumptions if row.key == "vesting_rule")

    assert "for the shape only" in row.source and "never for a schedule length, a cliff length or a default" in (
        row.source
    )
    assert "4 years" not in row.source and "1-year cliff" not in row.source


def test_a_departure_that_reads_a_missing_acceleration_term_raises_no_acceleration_not_given_for_that_founder() -> None:
    """The departed founder's row at the month asked about reads no acceleration term, but their departure after the
    sale does and is not worked: the flag that says no figure reads the term is left off for them."""
    sole = founder_split(
        **_with(
            _sole(1_000, vesting_months=48, cliff_months=12, start_offset_months=0),
            as_of_month=12,
            change_of_control_month=20,
            departed_founder=1,
            departure_month=30,
        )
    )
    beside = founder_split(
        founder_shares=1_000,
        founders=[
            {"percent": "50", "vesting_months": 48, "cliff_months": 12, "start_offset_months": 0},
            {"percent": "50", "vesting_months": 48, "cliff_months": 12, "start_offset_months": 0},
        ],
        as_of_month=12,
        change_of_control_month=20,
        departed_founder=2,
        departure_month=30,
    )

    assert sole.vesting[0].status == "worked"
    assert sole.departure is not None and sole.departure.missing == ("acceleration",)
    assert "acceleration_not_given" not in sole.flags
    assert {"departure_not_worked", "departure_after_as_of_month"} <= set(sole.flags)
    assert "acceleration_not_given" in beside.flags
