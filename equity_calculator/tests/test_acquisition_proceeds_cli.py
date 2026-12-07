"""The acquisition proceeds command line: its flags, its ``--option`` reader, its refusals and its workbook.

Each command runs through ``equity_calculator.__main__.run`` itself: the parsed flags (``None`` dropped) go to the
model, and a refusal is worded by ``__main__._input_error``, which names each flag and each item's term instead of a
model field. Pure: no network, nothing written outside ``tmp_path``.
"""

from __future__ import annotations

import argparse
import json
import shlex
from decimal import Decimal
from pathlib import Path

import pytest
from equity_calculator.__main__ import _INPUT_MODELS, run
from equity_calculator.acquisition_proceeds import compute_acquisition_proceeds
from equity_calculator.cli_acquisition_proceeds import parse_option_line
from equity_calculator.layout_acquisition_proceeds import acquisition_proceeds_sheet
from equity_calculator.schemas.equity_acquisition_proceeds import AcquisitionProceedsInput
from equity_calculator.text import render_sheet
from openpyxl import load_workbook
from tests.support_acquisition import ACQUISITION_XA, ACQUISITION_XB, XA_COMMAND, XB_COMMAND

_SCENARIO = "acquisition_proceeds"
_ARGPARSE_EXIT = 2
_BARE = [
    _SCENARIO,
    "--headline-price",
    "1000",
    "--debt-repaid-at-close",
    "0",
    "--transaction-fees",
    "0",
    "--escrow-amount",
    "0",
    "--founder-shares",
    "100",
    "--other-common-shares",
    "0",
    "--outstanding-safes-and-notes",
    "0",
]


async def validated(argv: list[str]) -> AcquisitionProceedsInput:
    """``argv`` run through the command with ``--json``: the inputs its result echoes. A refusal raises ``SystemExit``
    with its message."""
    printed = await run([*argv, "--json"])
    return AcquisitionProceedsInput.model_validate(json.loads(printed)["inputs"])


async def _refusal(argv: list[str]) -> str:
    with pytest.raises(SystemExit) as caught:
        await validated(argv)
    return str(caught.value)


def test_the_command_registers_the_scenario_s_own_model() -> None:
    assert _INPUT_MODELS[_SCENARIO] is AcquisitionProceedsInput


@pytest.mark.parametrize(
    ("command", "fields"), [(XA_COMMAND, ACQUISITION_XA), (XB_COMMAND, ACQUISITION_XB)], ids=["xa", "xb"]
)
async def test_the_json_the_command_prints_is_the_result_model(command: str, fields: dict[str, object]) -> None:
    printed = await run([*shlex.split(command)[1:], "--json"])

    assert printed == compute_acquisition_proceeds(AcquisitionProceedsInput.model_validate(fields)).model_dump_json(
        indent=2
    )


@pytest.mark.parametrize(
    ("command", "fields"), [(XA_COMMAND, ACQUISITION_XA), (XB_COMMAND, ACQUISITION_XB)], ids=["xa", "xb"]
)
async def test_each_worked_example_runs_as_typed_and_reads_as_its_json(command: str, fields: dict[str, object]) -> None:
    inputs = await validated(shlex.split(command)[1:])

    assert inputs == AcquisitionProceedsInput.model_validate(fields)
    report = render_sheet(acquisition_proceeds_sheet(compute_acquisition_proceeds(inputs)))
    assert report.startswith("What each holder takes home from an acquisition LOI")


async def test_worked_example_2_prints_its_summary_and_flags() -> None:
    report = (await run(shlex.split(XB_COMMAND)[1:])).splitlines()

    founders = next(line for line in report if line.lstrip().startswith("Founders take home"))
    for figure in ("$17,250,000.00", "$20,250,000.00", "$25,875,000.00", "$31,200,000.00"):
        assert figure in founders
    assert any("50% earned" in line for line in report[:2])
    flagged = [line.split()[1] for line in report if line.lstrip().startswith("Flag ")]
    assert flagged == [
        "escrow_borne_below_paid_preferences",
        "escrow_convention_changes_payouts",
        "conversion_changes_between_points",
        "carve_out_comes_from_price",
    ]


async def test_an_input_left_out_is_never_called_read_as_none() -> None:
    """A label left out changes no figure, and a part of the earn-out left out is not a part of 0: no column is worked
    for one."""
    report = await run(
        [
            *_BARE,
            *("--escrow-amount", "100", "--escrow-allocation", "pro_rata_withheld"),
            *("--earn-out-max", "100", "--earn-out-basis", "on_top_of_price", "--option", "shares=10 strike-price=1"),
        ]
    )
    lines = report.splitlines()

    assert "read as none" not in report
    for label in ("Escrow released after", "Consideration form", "Option treatment"):
        line = next(line for line in lines if line.lstrip().startswith(label))
        assert line.endswith("not given (a label; changes no figure)"), label
    part = next(line for line in lines if "own expected part of the earn-out" in line)
    assert part.endswith("not given: no column is worked for a part; the calculator never picks one")


async def test_the_json_is_the_result_model() -> None:
    printed = await run([*shlex.split(XA_COMMAND)[1:], "--json"])

    assert '"scenario": "acquisition_proceeds"' in printed
    assert '"founders_share_of_headline_at_close"' in printed


async def test_a_field_refusal_is_placed_under_its_flag() -> None:
    message = await _refusal(
        [*_BARE, "--escrow-amount", "10", "--escrow-allocation", "contingent_consideration", "--escrow-months", "121"]
    )

    assert message == "--escrow-months: Input should be less than or equal to 120"


@pytest.mark.parametrize(
    ("extra", "expected"),
    [
        (
            [
                "--series",
                "shares=100 invested=100 preference-multiple=1 participation=none rank=1",
                "--series",
                "shares=100 invested=100 participation=none rank=2",
            ],
            "--series #2 gives preference-multiple and participation (its own terms, from the founder): they are never "
            "assumed",
        ),
        (
            [
                "--series",
                "shares=100 invested=100 preference-multiple=1 participation=none rank=1",
                "--series",
                "shares=100 invested=100 preference-multiple=1 participation=none",
            ],
            "series_rank_missing: --series #2 gives no rank; when more than one is given, each needs its rank from the "
            "charter (1 is paid first, equal ranks are paid side by side): seniority is never assumed",
        ),
        (
            ["--escrow-amount", "10"],
            "escrow_allocation_missing: give --escrow-allocation, contingent_consideration (the escrow is paid out "
            "after the closing cash",
        ),
        (["--option-treatment", "cash_out"], "--option-treatment goes with --option"),
        (
            [
                "--earn-out-max",
                "100",
                "--earn-out-basis",
                "on_top_of_price",
                "--earn-out-partial-percent",
                "50",
                "--earn-out-partial-amount",
                "10",
            ],
            "give --earn-out-partial-percent or --earn-out-partial-amount, not both: the founder's own expectation is "
            "one figure",
        ),
        (
            ["--debt-repaid-at-close", "900", "--transaction-fees", "200"],
            "debt_and_fees_exceed_price: --debt-repaid-at-close plus --transaction-fees ($1,100) is more than "
            "--headline-price ($1,000): nothing is left for the holders; check the LOI's figures, or whether its price "
            "is already net of debt: then give --debt-repaid-at-close 0",
        ),
        (
            ["--outstanding-safes-and-notes", "3"],
            "safes_or_notes_outstanding: 3 SAFE(s) or note(s) are still outstanding",
        ),
    ],
    ids=[
        "series_terms_missing",
        "series_rank_missing",
        "escrow_allocation_missing",
        "option_treatment_alone",
        "earn_out_partial_twice",
        "debt_and_fees_exceed_price",
        "safes_or_notes_outstanding",
    ],
)
async def test_a_model_refusal_names_flags_and_terms(extra: list[str], expected: str) -> None:
    assert (await _refusal([*_BARE, *extra])).startswith(expected)


async def test_an_unknown_option_term_is_named(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as caught:
        await validated([*_BARE, "--option", "shares=1 strike=1"])

    assert caught.value.code == _ARGPARSE_EXIT
    error = capsys.readouterr().err
    assert "unknown term 'strike=1'" in error and "shares=, strike-price=" in error


def test_the_option_reader_takes_whole_shares_and_a_dollar_strike() -> None:
    assert parse_option_line("shares=1,000,000 strike-price=$1.25") == {
        "shares": 1_000_000,
        "strike_price": Decimal("1.25"),
    }
    with pytest.raises(argparse.ArgumentTypeError, match="'shares' is given twice"):
        parse_option_line("shares=1 shares=2")


async def test_a_choice_flag_refuses_a_word_it_does_not_list(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        await validated([*_BARE, "--escrow-amount", "10", "--escrow-allocation", "half"])

    assert "invalid choice: 'half'" in capsys.readouterr().err


async def test_the_workbook_has_one_sheet_whose_totals_are_live_sums(tmp_path: Path) -> None:
    path = tmp_path / "acquisition.xlsx"
    await run([*shlex.split(XB_COMMAND)[1:], "--xlsx", str(path)])

    workbook = load_workbook(path)
    assert workbook.sheetnames == ["Acquisition proceeds"]
    rows = list(workbook["Acquisition proceeds"].iter_rows(values_only=True))
    total = next(row for row in rows if row[0] == "Total paid to the holders")
    assert all(isinstance(cell, str) and cell.startswith("=SUM(") for cell in total[1:5])
