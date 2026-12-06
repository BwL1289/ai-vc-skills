"""``founder_split`` on the command line: the ``--founder`` reader, the scenario's flags, the printed report, the JSON
and the workbook sheet.

The command is read through the scenario's own flags (``tests.support_founder_split.founder_split_inputs``), as
``equity_calculator.__main__.run`` reads it; two tests run the command itself through ``run``.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pytest
from equity_calculator.__main__ import run
from equity_calculator.cli_founder_split import founder_number, parse_founder, parse_yes_no
from equity_calculator.layout_founder_split import founder_split_sheet
from equity_calculator.schemas.equity_founder_split import FounderSplitInput, FounderSplitResult
from equity_calculator.text import render_sheet
from equity_calculator.workbook import save_workbook
from openpyxl import load_workbook
from tests.support_founder_split import (
    FOUNDER_SPLIT_FA,
    FOUNDER_SPLIT_FA_ARGV,
    FOUNDER_SPLIT_FB,
    FOUNDER_SPLIT_FB_ARGV,
    FOUNDER_SPLIT_FC,
    FOUNDER_SPLIT_FC_ARGV,
    founder_split,
    founder_split_fields,
    founder_split_inputs,
)


def _report(fields: dict[str, object]) -> list[str]:
    return [line.rstrip() for line in render_sheet(founder_split_sheet(founder_split(**fields))).splitlines()]


def _refused(argv: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    with pytest.raises(SystemExit):
        founder_split_fields(argv)
    return capsys.readouterr().err


@pytest.mark.parametrize(
    ("fields", "argv"),
    [
        (FOUNDER_SPLIT_FA, FOUNDER_SPLIT_FA_ARGV),
        (FOUNDER_SPLIT_FB, FOUNDER_SPLIT_FB_ARGV),
        (FOUNDER_SPLIT_FC, FOUNDER_SPLIT_FC_ARGV),
    ],
    ids=["fa", "fb", "fc"],
)
async def test_the_command_works_each_example_as_the_tests_reader_does(
    fields: dict[str, object], argv: list[str]
) -> None:
    printed = await run(["founder_split", *argv, "--json"])

    assert printed == founder_split(**fields).model_dump_json(indent=2)


async def test_the_command_names_a_refused_founder_by_its_place_in_the_order_given() -> None:
    terms = "vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none"
    argv = [
        "founder_split",
        "--founder-shares",
        "1000",
        "--founder",
        f"percent=50 {terms}",
        "--founder",
        f"percent=50 weight=2 {terms}",
    ]

    with pytest.raises(SystemExit) as stopped:
        await run(argv)

    assert str(stopped.value) == "--founder #2: give exactly one of percent, weight, shares (got 2)"


@pytest.mark.parametrize(
    ("argv", "fields"),
    [
        (FOUNDER_SPLIT_FA_ARGV, FOUNDER_SPLIT_FA),
        (FOUNDER_SPLIT_FB_ARGV, FOUNDER_SPLIT_FB),
        (FOUNDER_SPLIT_FC_ARGV, FOUNDER_SPLIT_FC),
    ],
    ids=["fa", "fb", "fc"],
)
def test_each_worked_example_as_a_command_is_the_same_model(argv: list[str], fields: dict[str, object]) -> None:
    assert founder_split_inputs(argv) == FounderSplitInput.model_validate(fields)


def test_a_founder_reads_its_role_its_terms_and_the_bare_flag() -> None:
    assert parse_founder("Advisor-turned-founder: weight=1 fully-vested") == {
        "role": "Advisor-turned-founder",
        "weight": 1,
        "fully_vested": True,
    }
    assert parse_founder("shares=3,000,000 start-offset-months=-6") == {"shares": 3_000_000, "start_offset_months": -6}
    assert parse_founder(" CEO : percent=50%") == {"role": " CEO ", "percent": 50}


def test_a_role_before_an_empty_colon_goes_to_the_model_as_typed() -> None:
    assert parse_founder(": percent=100") == {"role": "", "percent": 100}
    with pytest.raises(ValueError, match="String should have at least 1 character"):
        founder_split_inputs(["--founder-shares", "1000", "--founder", ": percent=100"])


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        ("CEO: percent=50 equity=3", "unknown term 'equity=3'"),
        ("CEO: percent=50 percent=40", "'percent' is given twice"),
        ("percent=50 acceleration=sometimes", "must be one of none, single_trigger, double_trigger, got 'sometimes'"),
        ("percent=fifty", "must be a number, got 'fifty'"),
        ("fully-vested=yes", "unknown term 'fully-vested=yes'"),
    ],
)
def test_a_founder_s_bad_term_is_refused_naming_it(raw: str, message: str) -> None:
    with pytest.raises(argparse.ArgumentTypeError, match=message):
        parse_founder(raw)


def test_a_refused_term_names_the_founder_flag(capsys: pytest.CaptureFixture[str]) -> None:
    error = _refused(["--founder", "percent=100", "--founder", "CTO: score=9"], capsys)

    assert "argument --founder: unknown term 'score=9'" in error


def test_a_departed_founder_is_a_founder_s_number(capsys: pytest.CaptureFixture[str]) -> None:
    error = _refused(["--departed-founder", "x"], capsys)

    assert "must be a founder's number (1 for the first --founder), got 'x'" in error
    assert founder_number("2") == 2


def test_the_departure_trigger_answer_is_yes_or_no_and_left_off_when_unsaid(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert (parse_yes_no("yes"), parse_yes_no("no")) == (True, False)
    assert "departure_counts_as_trigger" not in founder_split_fields(FOUNDER_SPLIT_FA_ARGV)
    error = _refused(["--departure-counts-as-trigger", "maybe"], capsys)
    assert "must be one of yes, no, got 'maybe'" in error


def test_no_founder_given_is_the_model_s_refusal() -> None:
    with pytest.raises(ValueError, match="no_founders_given"):
        founder_split_inputs(["--founder-shares", "1000"])


def test_the_report_prints_company_fa_s_lines() -> None:
    printed = _report(FOUNDER_SPLIT_FA)
    expected = [
        "Founder 1 (CEO): whole shares",
        "4,500,000",
        "Founder 3: returned to the company (left at month 15)",
        "1,237,500",
        "Returned shares held: reserve with the returned shares added (if the board adds them to the pool)",
        "22.3750%",
        "Returned shares cancelled (FD - returned = 8,762,500): Founder 1 (CEO), of the shares left",
        "51.3552%",
    ]

    assert printed[0].startswith("The founders' split in whole shares and of the fully diluted shares")
    for words in expected:
        assert any(words in line for line in printed), words
    assert not any(line.strip().startswith("Flag") for line in printed)


def test_the_report_prints_company_fb_s_tie_reserve_and_missing_offset() -> None:
    printed = "\n".join(_report(FOUNDER_SPLIT_FB))

    for words in (
        "3,333,334",
        "3,333,333.333",
        "1,111,111.111",
        "floor(N·r/(1 - r))",
        "missing start_offset_months: the schedule, cliff and start month are always asked for, and nothing is filled "
        "in",
        "never fires: no change of control month given",
        "rounding_tie_broken_by_order",
        "departure_after_as_of_month",
        "Equal split (arithmetic baseline, not a recommendation): shares each",
    ):
        assert words in printed, words


def test_the_report_prints_company_fc_s_trigger_and_both_views() -> None:
    printed = "\n".join(_report(FOUNDER_SPLIT_FC))

    for words in (
        "at month 30 (company clock)",
        "Founder 3: vested by acceleration",
        "187,500",
        "Departure counts as the double trigger's termination",
        "2,666,666.667",
        "one of two views; the stock agreement and the board decide which applies",
        "Returned shares cancelled (FD - returned = 8,062,500)",
        "vesting_terms_differ",
    ):
        assert words in printed, words


def test_a_departure_not_worked_is_one_line_naming_the_missing_terms() -> None:
    fields = {
        "founder_shares": 1_000,
        "founders": [{"percent": "100", "vesting_months": 48, "cliff_months": 12}],
        "departed_founder": 1,
        "departure_month": 24,
    }
    printed = "\n".join(_report(fields))

    assert "Founder 1 leaves at month 24: not worked" in printed
    assert "missing start_offset_months" in printed
    assert "Returned shares held" not in printed


_FIRES_AT_THE_DEPARTURE: dict[str, object] = {
    "founder_shares": 48_000,
    "founders": [
        {
            "percent": "100",
            "vesting_months": 48,
            "cliff_months": 12,
            "start_offset_months": 0,
            "acceleration": "double_trigger",
            "acceleration_percent": "100",
        }
    ],
    "change_of_control_month": 20,
    "departed_founder": 1,
    "departure_month": 24,
    "departure_counts_as_trigger": True,
}


@pytest.mark.parametrize("month", [None, 12], ids=["no-month", "month-12"])
def test_the_departure_lines_show_the_shares_acceleration_added_when_only_the_departure_fires_it(
    month: int | None,
) -> None:
    """The row at month 12, or no row at all, shows no acceleration: the departure lines print 24,000 on schedule, then
    24,000 by acceleration, then the 48,000 kept as their sum, in the vesting rows' order."""
    fields = dict(_FIRES_AT_THE_DEPARTURE)
    if month is not None:
        fields["as_of_month"] = month
    printed = _report(fields)
    labels = (
        "Founder 1: vested on schedule, kept",
        "Founder 1: vested by acceleration, kept",
        "Founder 1: vested, kept",
    )
    on_schedule, by_acceleration, kept = (_line(printed, label) for label in labels)

    assert "24,000" in on_schedule and "0 before the cliff, else shares·min(s, T)/T, rounded down" in on_schedule
    assert "24,000" in by_acceleration and "part of the unvested when it fired" in by_acceleration
    assert "48,000" in kept and kept.endswith("on schedule + accelerated")
    assert printed.index(on_schedule) < printed.index(by_acceleration) < printed.index(kept)
    (flag,) = (line for line in printed if " acceleration_fired  " in line)
    assert "Their row or the departure lines show the shares it added" in flag


def test_a_departure_with_no_acceleration_prints_no_parts() -> None:
    printed = "\n".join(_report(FOUNDER_SPLIT_FA))

    assert "vested on schedule, kept" not in printed and "vested by acceleration, kept" not in printed
    assert "vested when they leave, rounded down" in printed


def test_a_trigger_answer_and_a_missing_month_say_so_when_the_departure_is_not_worked() -> None:
    """No start month and no month asked about: the input line says no figure reads the answer, and the missing-month
    flag says the departure is not worked either, never that it still is."""
    founder = {"percent": "100", "vesting_months": 48, "cliff_months": 12}
    founder |= {"acceleration": "double_trigger", "acceleration_percent": "100"}
    fields: dict[str, object] = {
        "founder_shares": 1_000,
        "founders": [founder],
        "change_of_control_month": 10,
        "departed_founder": 1,
        "departure_month": 20,
        "departure_counts_as_trigger": True,
    }
    printed = "\n".join(_report(fields))

    assert "given; not read: the departure is not worked, because a term it reads is missing" in printed
    assert "given, as the stock agreement says" not in printed
    assert "The departure is not worked either, because a term it reads is missing (departure_not_worked)" in printed
    assert "A departure is still worked" not in printed


def test_a_missing_month_beside_a_worked_departure_says_it_is_still_worked() -> None:
    printed = "\n".join(_report(_FIRES_AT_THE_DEPARTURE))

    assert "no month is asked about, so vested and unvested shares are not worked. A departure is still worked" in (
        printed
    )


_FOUR_YEARS = {"vesting_months": 48, "cliff_months": 12, "start_offset_months": 0}


def test_a_missing_month_with_no_departure_given_says_nothing_of_a_departure() -> None:
    founders = [{"percent": share, "acceleration": "none", **_FOUR_YEARS} for share in ("60", "40")]
    printed = _report({"founder_shares": 1_000, "founders": founders})
    (flag,) = (line for line in printed if " no_as_of_month_given " in line)

    assert flag.endswith("no month is asked about, so vested and unvested shares are not worked")
    assert "A departure is still worked" not in "\n".join(printed)


def test_partial_terms_with_no_month_and_no_departure_name_the_schedule_terms_as_always_asked_for() -> None:
    """No figure is asked for, yet the schedule, the cliff and the start month are still named missing: the row, the
    flag and the ``no_vesting_default`` assumption say they are always asked for, never that a figure reads them."""
    fields: dict[str, object] = {
        "founder_shares": 1_000,
        "founders": [{"percent": "50", "acceleration": "none", **_FOUR_YEARS}, {"percent": "50", "vesting_months": 48}],
    }
    row = founder_split(**fields).vesting[1]
    printed = _report(fields)
    joined = "\n".join(printed)

    assert row.status == "field_missing" and row.missing == ("cliff_months", "start_offset_months")
    assert _line(printed, "Founder 2: vesting terms").endswith(
        "not worked  missing cliff_months, start_offset_months: the schedule, cliff and start month are always asked "
        "for, and nothing is filled in"
    )
    assert (
        "vesting_field_missing  A founder gives some vesting terms but not every term asked for: the schedule, the "
        "cliff and the start month always, with or without a month asked about," in joined
    )
    assert (
        "has the schedule, the cliff or the start month named missing whenever one is left out, with or without a "
        "month asked about, and the acceleration term only when a figure reads it" in joined
    )
    assert "a figure reads it, and" not in joined and "a term no figure reads is not asked for" not in joined
    assert "figure here reads" not in _line(printed, "Founder 2: vesting terms")


@pytest.mark.parametrize(
    ("terms", "why"),
    [
        (
            {"vesting_months": 48, "cliff_months": 12},
            "missing start_offset_months, acceleration: the schedule, cliff and start month are always asked for, a "
            "figure here reads the acceleration term, and nothing is filled in",
        ),
        (_FOUR_YEARS, "missing acceleration: a figure here reads the acceleration term, and nothing is filled in"),
    ],
    ids=["schedule-and-acceleration", "acceleration-only"],
)
def test_a_missing_acceleration_term_a_sale_reads_is_named_as_read_by_a_figure(
    terms: dict[str, object], why: str
) -> None:
    printed = _report(
        {
            "founder_shares": 1_000,
            "founders": [{"percent": "100", **terms}],
            "as_of_month": 24,
            "change_of_control_month": 12,
        }
    )

    assert _line(printed, "Founder 1: vesting terms").endswith(f"not worked  {why}")


def test_an_acceleration_term_unread_with_no_month_asked_says_so_even_with_a_change_of_control() -> None:
    """A change of control is given but no month is asked about: the flag never says no change of control falls."""
    printed = "\n".join(
        _report(
            {
                "founder_shares": 1_000,
                "founders": [{"percent": "60", **_FOUR_YEARS}, {"percent": "40", **_FOUR_YEARS}],
                "change_of_control_month": 12,
            }
        )
    )

    assert "no figure here reads one: no month is asked about and no departure reads it. Give it" in printed
    assert "no change of control falls" not in printed


def test_an_acceleration_term_unread_before_the_change_of_control_names_the_month_asked() -> None:
    printed = "\n".join(
        _report(
            {
                "founder_shares": 1_000,
                "founders": [{"percent": "100", **_FOUR_YEARS}],
                "as_of_month": 6,
                "change_of_control_month": 12,
            }
        )
    )

    assert (
        "no figure here reads one: no change of control falls at or before the month asked about or their departure"
    ) in printed


def test_a_departure_before_the_vesting_start_with_no_cliff_is_flagged_as_before_the_cliff_or_the_start() -> None:
    """Cliff 0, vesting starting 6 months after the split and a departure at month 3: no cliff is left unreached, so
    the flag names the vesting start too."""
    late = {"percent": "40", "vesting_months": 48, "cliff_months": 0, "start_offset_months": 6, "acceleration": "none"}
    printed = _report(
        {
            "founder_shares": 1_000,
            "founders": [{"percent": "60", "acceleration": "none", **_FOUR_YEARS}, late],
            "departed_founder": 2,
            "departure_month": 3,
        }
    )

    flags = "\n".join(line for line in printed if "departure_before_cliff" in line)
    assert flags.endswith(
        "The departed founder leaves before their cliff or their vesting start and keeps nothing, so all of their "
        "shares return to the company"
    )
    assert "before reaching their cliff" not in "\n".join(printed)


def test_the_tie_flag_says_the_order_decided_which_tied_founders_got_the_shares_left_over() -> None:
    printed = "\n".join(_report({"founder_shares": 10, "founders": [{"weight": "1"}] * 4}))

    assert (
        "founders tied for the shares left over after rounding down, and the order the founders are listed in decided "
        "which of the tied founders got them: those listed first"
    ) in printed
    assert "got it" not in printed


def test_a_sole_founder_returning_everything_leaves_no_cancelled_view() -> None:
    fields = {
        "founder_shares": 1_000,
        "founders": [{"percent": "100", "vesting_months": 48, "cliff_months": 12, "start_offset_months": 0}],
        "departed_founder": 1,
        "departure_month": 6,
    }

    assert any("Returned shares cancelled: no shares remain" in line for line in _report(fields))


def test_the_json_round_trips_into_the_result() -> None:
    result = founder_split(**FOUNDER_SPLIT_FC)

    assert FounderSplitResult.model_validate_json(result.model_dump_json(indent=2)) == result


def test_the_workbook_sheet_totals_the_founder_stock_and_fd_with_live_sums(tmp_path: Path) -> None:
    path = tmp_path / "split.xlsx"
    sheet = founder_split_sheet(founder_split(**FOUNDER_SPLIT_FB))

    save_workbook(path, [sheet])

    book = load_workbook(path)
    assert book.sheetnames == ["Founder split"]
    cells = {row[0].value: row[1].value for row in book["Founder split"].iter_rows() if row[0].value}
    assert str(cells["Founder stock (N)"]).startswith("=SUM(")
    assert str(cells["Fully diluted shares (FD)"]).startswith("=SUM(")
    assert cells["Founder 1 (CEO): whole shares"] == 3_333_334


def _line(printed: list[str], label: str) -> str:
    """The one printed line whose label is ``label`` (the label is followed by the padding before the value, so
    "vested on schedule" never matches "vested on schedule, kept")."""
    (line,) = (line for line in printed if line.strip().startswith(f"{label} "))
    return line


_BEFORE_START = {"vesting_months": 48, "cliff_months": 12, "start_offset_months": 8}
# A founder whose points round to no whole share, with a double trigger, leaving after the sale with the founders'
# answer given: the answer is asked for (their share is above 0) but no figure reads it.
_ZERO_SHARE_DOUBLE_TRIGGER: dict[str, object] = {
    "founder_shares": 10,
    "founders": [
        {"weight": "1", **_FOUR_YEARS, "acceleration": "double_trigger", "acceleration_percent": "100"},
        {"weight": "999999", **_FOUR_YEARS, "acceleration": "none"},
    ],
    "as_of_month": 24,
    "change_of_control_month": 12,
    "departed_founder": 1,
    "departure_month": 18,
    "departure_counts_as_trigger": True,
}


@pytest.mark.parametrize(
    ("terms", "counts", "kept", "fired"),
    [
        ({"acceleration": "single_trigger", "acceleration_percent": "50"}, None, "250", "at month 3 (company clock)"),
        ({"acceleration": "double_trigger", "acceleration_percent": "100"}, True, "500", "at month 5 (company clock)"),
    ],
)
def test_a_departure_before_the_vesting_start_names_the_acceleration_behind_what_is_kept(
    terms: dict[str, object], counts: bool | None, kept: str, fired: str
) -> None:
    fields: dict[str, object] = {
        "founders": [
            {"shares": 500, **_BEFORE_START, **terms},
            {"shares": 500, **_BEFORE_START, "acceleration": "none"},
        ],
        "change_of_control_month": 3,
        "departed_founder": 1,
        "departure_month": 5,
    }
    if counts is not None:
        fields["departure_counts_as_trigger"] = counts
    printed = _report(fields)
    header = _line(printed, "Founder 1 leaves at month 5: shares held")

    assert "leaves before their vesting starts; nothing vests on schedule" in header
    assert f"the shares kept come from acceleration that fired {fired}" in header
    assert "nothing has vested" not in header
    assert _line(printed, "Founder 1: vested on schedule, kept").endswith(f" 0  {_ON_SCHEDULE}")
    assert _line(printed, "Founder 1: vested by acceleration, kept").endswith(
        f" {kept}  part of the unvested when it fired"
    )
    assert _line(printed, "Founder 1: vested, kept").endswith(f" {kept}  on schedule + accelerated")


def test_a_departure_before_the_vesting_start_with_nothing_kept_says_nothing_has_vested() -> None:
    printed = _report(
        {
            "founders": [{"shares": 500, **_BEFORE_START, "acceleration": "none"}],
            "departed_founder": 1,
            "departure_month": 5,
        }
    )

    assert _line(printed, "Founder 1 leaves at month 5: shares held").endswith(
        "-3 months served on their vesting clock: leaves before their vesting starts; nothing has vested"
    )


_ON_SCHEDULE = "0 before the cliff, else shares·min(s, T)/T, rounded down"
_HALF_SINGLE = {"acceleration": "single_trigger", "acceleration_percent": "50"}
_FULL_DOUBLE = {"acceleration": "double_trigger", "acceleration_percent": "100"}
_SCHEDULE = {"vesting_months": 48, "cliff_months": 12}


@pytest.mark.parametrize(
    ("fields", "name", "month", "parts"),
    [
        (FOUNDER_SPLIT_FC, "Founder 3", 36, ("750,000", "187,500", "937,500")),
        (
            {
                "founder_shares": 1_000,
                "founders": [
                    {"percent": "50", **_SCHEDULE, "start_offset_months": 12, **_HALF_SINGLE},
                    {"percent": "50", **_SCHEDULE, "start_offset_months": 0, "acceleration": "none"},
                ],
                "as_of_month": 8,
                "change_of_control_month": 6,
            },
            "Founder 1",
            8,
            ("0", "250", "250"),
        ),
        (
            {
                "founder_shares": 1_000,
                "founders": [
                    {"percent": "50", **_SCHEDULE, "start_offset_months": 0, **_FULL_DOUBLE},
                    {"percent": "50", **_SCHEDULE, "start_offset_months": 0, "acceleration": "none"},
                ],
                "as_of_month": 30,
                "change_of_control_month": 20,
                "departed_founder": 1,
                "departure_month": 24,
                "departure_counts_as_trigger": True,
            },
            "Founder 1",
            30,
            ("250", "250", "500"),
        ),
    ],
    ids=["fc-single-trigger", "trigger-before-the-vesting-start", "double-trigger-at-the-departure"],
)
def test_a_vested_total_with_acceleration_is_on_schedule_plus_accelerated(
    fields: dict[str, object], name: str, month: int, parts: tuple[str, str, str]
) -> None:
    """When acceleration fired, the vested total is not the on-schedule formula's: Company FC's founder 3 has 937,500
    vested at month 36, where the formula gives 750,000. The on-schedule part prints first with the formula, then the
    part acceleration added, then the total as their sum, in the vesting scenario's order."""
    on_schedule, accelerated, vested = parts
    printed = _report(fields)
    lines = (
        _line(printed, f"{name}: vested on schedule"),
        _line(printed, f"{name}: vested by acceleration"),
        _line(printed, f"{name}: vested at month {month}"),
    )

    assert lines[0].endswith(f" {on_schedule}  {_ON_SCHEDULE}")
    assert lines[1].endswith(f" {accelerated}  part of the unvested when it fired")
    assert lines[2].endswith(f" {vested}  on schedule + accelerated")
    assert [printed.index(line) for line in lines] == sorted(printed.index(line) for line in lines)


def test_a_vested_total_with_no_acceleration_keeps_the_on_schedule_formula_and_no_parts() -> None:
    printed = _report(FOUNDER_SPLIT_FC)

    assert _line(printed, "Founder 1 (CEO): vested at month 36").endswith(f" 3,000,000  {_ON_SCHEDULE}")
    assert not any(line.strip().startswith("Founder 1 (CEO): vested on schedule") for line in printed)
    assert not any(line.strip().startswith("Founder 1 (CEO): vested by acceleration") for line in printed)


def test_the_departure_header_labels_its_value_as_the_shares_held() -> None:
    printed = _report(FOUNDER_SPLIT_FA)

    assert " 1,800,000  company clock; 15 months served" in _line(printed, "Founder 3 leaves at month 15: shares held")


def test_a_departure_after_the_month_asked_that_is_not_worked_says_so_in_its_flag() -> None:
    printed = "\n".join(
        _report(
            {
                "founder_shares": 1_000,
                "founders": [{"percent": "100", "vesting_months": 48, "cliff_months": 12, "start_offset_months": 0}],
                "as_of_month": 12,
                "change_of_control_month": 20,
                "departed_founder": 1,
                "departure_month": 30,
            }
        )
    )

    assert "the departure itself is not worked, because a term it reads is missing (departure_not_worked)" in printed
    assert "the departure lines show what returns when they leave" not in printed
    assert "acceleration_not_given" not in printed
    worked = "\n".join(_report({**FOUNDER_SPLIT_FB}))
    assert "the departure lines show what returns when they leave" in worked


def test_a_trigger_that_can_never_fire_says_so() -> None:
    fc = _report(FOUNDER_SPLIT_FC)
    left_before = _report(
        {
            "founders": [
                {
                    "shares": 1_000,
                    "vesting_months": 48,
                    "cliff_months": 12,
                    "start_offset_months": 0,
                    "acceleration": "single_trigger",
                    "acceleration_percent": "50",
                }
            ],
            "as_of_month": 36,
            "change_of_control_month": 30,
            "departed_founder": 1,
            "departure_month": 24,
        }
    )

    assert _line(fc, "Founder 2 (CTO): acceleration fired").endswith(
        "never fires: the founders say this departure does not count"
    )
    # Founder 1 has not left: a sale alone never fires a double trigger, so the row says what else it needs.
    assert _line(fc, "Founder 1 (CEO): acceleration fired").endswith(
        "not by month 36: a double trigger also needs a departure the founders say counts"
    )
    assert _line(left_before, "Founder 1: acceleration fired").endswith(
        "never fires: they left before the change of control"
    )


def test_a_single_trigger_after_the_month_asked_about_says_only_not_by_that_month() -> None:
    """A single trigger needs nothing but the sale, so a sale after the month asked about is the whole reason it has
    not fired; the double trigger's extra clause is never added to it."""
    later_sale = _report(
        {
            "founders": [
                {
                    "shares": 1_000,
                    "vesting_months": 48,
                    "cliff_months": 12,
                    "start_offset_months": 0,
                    "acceleration": "single_trigger",
                    "acceleration_percent": "50",
                }
            ],
            "as_of_month": 24,
            "change_of_control_month": 30,
        }
    )

    assert _line(later_sale, "Founder 1: acceleration fired").endswith("not by month 24")
    assert "double trigger" not in _line(later_sale, "Founder 1: acceleration fired")


@pytest.mark.parametrize(
    ("fields", "how"),
    [
        (FOUNDER_SPLIT_FC, "given, as the stock agreement says"),
        (
            {
                "founder_shares": 1_000,
                "founders": [{"percent": "100", "vesting_months": 48, "cliff_months": 12, "start_offset_months": 0}],
                "departed_founder": 1,
                "departure_month": 24,
                "departure_counts_as_trigger": True,
            },
            "given; not read: the departed founder has no double trigger",
        ),
        (
            {
                "founder_shares": 1_000,
                "founders": [
                    {
                        "percent": "100",
                        "vesting_months": 48,
                        "cliff_months": 12,
                        "start_offset_months": 0,
                        "acceleration": "double_trigger",
                        "acceleration_percent": "100",
                    }
                ],
                "change_of_control_month": 30,
                "departed_founder": 1,
                "departure_month": 24,
                "departure_counts_as_trigger": False,
            },
            "given; not read: no change of control falls at or before the departure",
        ),
        (
            _ZERO_SHARE_DOUBLE_TRIGGER,
            "given; not read: the departed founder holds no whole share",
        ),
    ],
)
def test_the_trigger_answer_s_input_line_says_when_no_figure_reads_it(fields: dict[str, object], how: str) -> None:
    assert _line(_report(fields), "Departure counts as the double trigger's termination").endswith(how)


def test_a_departed_founder_who_left_before_the_sale_is_flagged_for_their_departure_not_the_month_asked() -> None:
    """The month asked is 24 and the change of control falls at 15, but founder 2 (no acceleration term) left at 10:
    their departure, not the month asked, is why no figure reads the term, and a sale is already in the run."""
    printed = _report(
        {
            "founder_shares": 1_000_000,
            "founders": [
                {"percent": "50", **_FOUR_YEARS, "acceleration": "none"},
                {"percent": "50", **_FOUR_YEARS},
            ],
            "as_of_month": 24,
            "change_of_control_month": 15,
            "departed_founder": 2,
            "departure_month": 10,
        }
    )

    assert _line(printed, "Founder 2: acceleration fired").endswith(
        " no  acceleration not given; the change of control falls after their departure"
    )
    (flag,) = (line for line in printed if " acceleration_not_given " in line)
    assert flag.endswith(
        " acceleration_not_given  The departed founder's vesting is worked without an acceleration term: the change "
        "of control falls after their departure, so no figure here reads one. Give it (none, single_trigger or "
        "double_trigger) before working a sale that falls before they leave"
    )
    assert "no change of control falls at or before the month asked about" not in "\n".join(printed)


def test_a_fully_vested_founder_s_terms_and_departure_name_no_vesting_clock() -> None:
    printed = _report(
        {
            "founder_shares": 1_000_000,
            "founders": [
                {"role": "CEO", "percent": "60", **_FOUR_YEARS, "acceleration": "none"},
                {"role": "Advisor", "percent": "40", "fully_vested": True},
            ],
            "as_of_month": 24,
            "departed_founder": 2,
            "departure_month": 18,
        }
    )

    assert _line(printed, "Founder 2 (Advisor): vesting terms").endswith(" fully vested at issue  given")
    assert _line(printed, "Founder 2 (Advisor) leaves at month 18: shares held").endswith(
        " 400,000  company clock; fully vested at issue, so no vesting clock"
    )


def test_a_founder_with_no_whole_share_has_terms_that_vest_nothing() -> None:
    printed = _report(_ZERO_SHARE_DOUBLE_TRIGGER)

    assert _line(printed, "Founder 1: whole shares").endswith(" 0  largest remainder; ties to the founder listed first")
    assert _line(printed, "Founder 1: vesting terms").endswith(" no shares  no whole share, so nothing vests")
    assert _line(printed, "Departure counts as the double trigger's termination").endswith(
        " yes  given; not read: the departed founder holds no whole share"
    )
