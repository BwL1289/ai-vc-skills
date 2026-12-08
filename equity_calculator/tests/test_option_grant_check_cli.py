"""The option grant check's command line: its flags, their readers, its refusals, its workbook, and the longest price
an input takes shown exactly through the report, ``--json``, the workbook and the MCP tool.

Each command runs through ``equity_calculator.__main__.run`` itself, so a refusal is worded by ``_input_error``, which
names each flag and each item's term instead of a model field. Pure: no network, nothing written outside ``tmp_path``.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import pytest
from equity_calculator.__main__ import _INPUT_MODELS, run
from equity_calculator.cli_option_grant_check import parse_grant, parse_priced_round, parse_valuation
from equity_calculator.layout_option_grant_check import option_grant_check_sheet
from equity_calculator.option_grant_check import compute_option_grant_check
from equity_calculator.schemas.equity_option_grant_check import OptionGrantCheckInput
from equity_calculator.text import render_sheet
from openpyxl import load_workbook
from tests.support import OPTION_GRANT_OG, OPTION_GRANT_OG_ARGV

_SCENARIO = "option_grant_check"
_ARGPARSE_EXIT = 2
_ONE_GRANT = [_SCENARIO, "--grant", "Engineer 1: grant-date=2025-06-02 shares=10000 exercise-price=0.42 kind=option"]
# The longest decimal an input takes: 28 significant digits, the last at the 42nd place (a nonzero value is at least
# 1e-15). A price one 42nd-place step below it is below it, and every figure beside the flag says so.
_FINEST_VALUE = "0.000000000000001234567890123456789012345678"
_FINEST_PRICE = "0.000000000000001234567890123456789012345677"
_FINEST_DIFFERENCE = "$-0.000000000000000000000000000000000000000001"
_FINEST_PLACES = 42
# A price cell's own format, "$"#,##0.000000, has 7 zeros: the finest price's cell shows more places than that.
_PRICE_FORMAT_ZEROS = 7
_FINEST = {
    "valuations": [{"effective_date": "2025-03-15", "value_per_share": _FINEST_VALUE}],
    "grants": [
        {
            "grant_date": "2025-06-02",
            "holder_label": "Engineer 1",
            "shares": 10,
            "exercise_price": _FINEST_PRICE,
            "kind": "option",
        }
    ],
}


async def _refusal(argv: list[str]) -> str:
    with pytest.raises(SystemExit) as caught:
        await run(argv)
    return str(caught.value)


def test_the_command_registers_the_scenario_s_own_model() -> None:
    assert _INPUT_MODELS[_SCENARIO] is OptionGrantCheckInput


async def test_company_og_from_the_flags_is_company_og_from_the_tool() -> None:
    printed = await run([*OPTION_GRANT_OG_ARGV, "--json"])
    inputs = OptionGrantCheckInput.model_validate(OPTION_GRANT_OG)

    assert OptionGrantCheckInput.model_validate(json.loads(printed)["inputs"]) == inputs
    assert printed == compute_option_grant_check(inputs).model_dump_json(indent=2)
    assert await run(OPTION_GRANT_OG_ARGV) == render_sheet(option_grant_check_sheet(compute_option_grant_check(inputs)))


def test_each_reader_takes_a_label_before_the_first_colon_then_terms() -> None:
    assert parse_valuation("409A by provider: effective-date=2025-03-15 value-per-share=0.42") == {
        "label": "409A by provider",
        "effective_date": date(2025, 3, 15),
        "value_per_share": Decimal("0.42"),
    }
    assert "label" not in parse_valuation("effective-date=2025-03-15 value-per-share=0.42")
    assert parse_priced_round("Series A: closing-date=2026-05-01")["label"] == "Series A"
    grant = parse_grant("Ops lead: grant-date=2025-06-02 shares=1,000 exercise-price=$0.42 kind=restricted_stock")
    assert grant["holder_label"] == "Ops lead" and grant["shares"] == 1000 and grant["kind"] == "restricted_stock"


@pytest.mark.parametrize(
    ("raw", "words"),
    [
        ("Engineer 1: grant-date=2025-02-30 shares=1 exercise-price=1 kind=option", "a real date written YYYY-MM-DD"),
        ("Engineer 1: grant-date=2025-6-2 shares=1 exercise-price=1 kind=option", "a date written YYYY-MM-DD"),
        ("Engineer 1: grant-date=2025-06-02 shares=1.5 exercise-price=1 kind=option", "whole"),
        ("Engineer 1: grant-date=2025-06-02 shares=1 exercise-price=1 kind=warrant", "must be one of option"),
        ("Engineer 1: grant-date=2025-06-02 shares=1 exercise-price=1 kind=option strike=1", "unknown term"),
        ("Engineer 1: grant-date=2025-06-02 grant-date=2025-06-03", "is given twice"),
    ],
)
def test_a_malformed_term_is_refused_naming_it(raw: str, words: str) -> None:
    with pytest.raises(argparse.ArgumentTypeError) as caught:
        parse_grant(raw)

    assert words in str(caught.value)


@pytest.mark.parametrize(
    ("extra", "words"),
    [
        (["--grant", "grant-date=2025-06-02 shares=1 exercise-price=1 kind=option"], "--grant #2 holder-label"),
        (["--grant", "Ops: grant-date=2025-06-02 shares=1 exercise-price=-1 kind=option"], "--grant #2 exercise-price"),
        (["--priced-round", "closing-date=2025-09-01"], "--priced-round #1 label"),
        (["--valuation", "effective-date=2025-03-15 value-per-share=0"], "--valuation #1 value-per-share"),
        (
            ["--grant", "Ops: grant-date=2025-06-02 shares=1 exercise-price=1 kind=option vesting-start=2036-01-01"],
            "more than 120 months",
        ),
        (
            [
                "--valuation",
                "effective-date=2025-03-15 value-per-share=0.42",
                "--valuation",
                "effective-date=2025-03-15 value-per-share=0.50",
            ],
            "valuation 1 and valuation 2 have the same effective-date",
        ),
    ],
)
async def test_a_refusal_names_the_flag_and_the_item(extra: list[str], words: str) -> None:
    assert words in await _refusal([*_ONE_GRANT, *extra])


async def test_a_grant_is_required() -> None:
    message = await _refusal([_SCENARIO, "--valuation", "effective-date=2025-03-15 value-per-share=0.42"])

    assert "grant" in message


async def test_the_workbook_holds_every_line_and_the_dates_as_text(tmp_path: Path) -> None:
    path = tmp_path / "grants.xlsx"
    report = await run([*OPTION_GRANT_OG_ARGV, "--xlsx", str(path)])
    sheet = load_workbook(path)["Option grant check"]
    labels = [cell.value for cell in sheet["A"] if cell.value]
    lines = option_grant_check_sheet(compute_option_grant_check(OptionGrantCheckInput.model_validate(OPTION_GRANT_OG)))

    assert report.endswith(f"Workbook: {path}")
    assert all(line.label in labels for line in lines.lines)
    assert "2026-03-15" in [cell.value for row in sheet.iter_rows() for cell in row]


async def test_the_longest_price_an_input_takes_is_shown_exactly_in_every_output(tmp_path: Path) -> None:
    """The report, ``--json``, the workbook and the MCP tool each show the value, the price and their difference to
    every place given, so the flag sits beside a negative difference wherever the founder reads it."""
    argv = [_SCENARIO, "--inputs", json.dumps(_FINEST)]
    printed = await run(argv)
    result = json.loads(await run([*argv, "--json"]))
    (grant,) = result["grants"]
    path = tmp_path / "finest.xlsx"
    await run([*argv, "--xlsx", str(path)])
    cells = {row[0].value: row[1] for row in load_workbook(path)["Option grant check"].iter_rows()}

    assert f"${_FINEST_VALUE}  given" in printed and f"${_FINEST_PRICE}  given" in printed
    assert f"{_FINEST_DIFFERENCE}  below 0 is flagged" in printed
    assert grant["flags"] == ["exercise_price_below_valuation"]
    for figure in (grant["value_per_share"], grant["price_minus_value"]):
        assert Fraction(Decimal(figure["rounded"])) == Fraction(figure["exact"])
    assert Fraction(grant["price_minus_value"]["exact"]) == Fraction(-1, 10**_FINEST_PLACES)
    difference = cells["Grant 1 (Engineer 1, option): price - value per share"]
    assert difference.value < 0 and difference.number_format.count("0") > _PRICE_FORMAT_ZEROS

    memory = pytest.importorskip("mcp.shared.memory")
    mcp_server = pytest.importorskip("equity_calculator.mcp_server")
    async with memory.create_connected_server_and_client_session(mcp_server.build_server()._mcp_server) as session:
        answer = await session.call_tool(f"equity_{_SCENARIO}", {"inputs": _FINEST})
    assert answer.isError is False
    assert json.loads(answer.content[0].text)["grants"] == result["grants"]
