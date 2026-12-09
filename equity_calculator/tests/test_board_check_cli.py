"""The board check's command line: its flags, their readers (terms quoted as a shell quotes), its refusals and its
workbook.

Each command runs through ``equity_calculator.__main__.run`` itself, so a refusal is worded by ``_input_error``, which
names each flag and each item's term instead of a model field. Pure: no network, nothing written outside ``tmp_path``.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

import pytest
from equity_calculator.__main__ import _INPUT_MODELS, run
from equity_calculator.board_check import compute_board_check
from equity_calculator.cli_board_check import parse_holder_group, parse_seat
from equity_calculator.layout_board_check import board_check_sheet
from equity_calculator.schemas.equity_board_check import BoardCheckInput
from equity_calculator.text import render_sheet
from openpyxl import load_workbook
from tests.support import BOARD_KS, BOARD_KS_ARGV

_SCENARIO = "board_check"
_ONE_SEAT = [_SCENARIO, "--board-size", "3", "--seat", 'CEO Director: designated-by="the CEO"']


async def _refusal(argv: list[str]) -> str:
    with pytest.raises(SystemExit) as caught:
        await run(argv)
    return str(caught.value)


def test_the_command_registers_the_scenario_s_own_model() -> None:
    assert _INPUT_MODELS[_SCENARIO] is BoardCheckInput


async def test_company_ks_from_the_flags_is_company_ks_from_the_tool() -> None:
    printed = await run([*BOARD_KS_ARGV, "--json"])
    inputs = BoardCheckInput.model_validate(BOARD_KS)

    assert BoardCheckInput.model_validate(json.loads(printed)["inputs"]) == inputs
    assert printed == compute_board_check(inputs).model_dump_json(indent=2)
    assert await run(BOARD_KS_ARGV) == render_sheet(board_check_sheet(compute_board_check(inputs)))


def test_each_reader_takes_a_label_before_the_first_colon_then_quoted_terms() -> None:
    assert parse_seat('Preferred Director 1: designated-by="Series A investors" threshold-percent=12.5%') == {
        "label": "Preferred Director 1",
        "designated_by": "Series A investors",
        "threshold_percent": Decimal("12.5"),
    }
    assert parse_seat("Common Director: designated-by=Founders") == {
        "label": "Common Director",
        "designated_by": "Founders",
    }
    assert parse_seat(
        'Seed Director: designated-by="Seed investors" threshold-shares=1,000,000'
        ' threshold-class="Series Seed Preferred" threshold-class="Series A Preferred"'
    ) == {
        "label": "Seed Director",
        "designated_by": "Seed investors",
        "threshold_shares": 1_000_000,
        "threshold_class": ["Series Seed Preferred", "Series A Preferred"],
    }
    assert (
        parse_seat('A: designated-by=x threshold-shares=5 threshold-class="Series A Preferred"')["threshold_class"]
        == "Series A Preferred"
    )
    group = parse_holder_group(
        "Series A investors: as-converted-shares=2,600,000 holding=\"Series A Preferred=2,400,000\" holding='Common=1'"
    )
    assert group == {
        "label": "Series A investors",
        "as_converted_shares": 2_600_000,
        "shares_by_class": [
            {"share_class": "Series A Preferred", "shares": 2_400_000},
            {"share_class": "Common", "shares": 1},
        ],
    }


@pytest.mark.parametrize(
    ("reader", "raw", "words"),
    [
        (parse_seat, 'designated-by="the CEO"', "starts with a label and a colon"),
        (parse_seat, 'CEO Director: designated-by="the CEO', "quote a term's words as a shell does"),
        (parse_seat, "CEO Director: designated-by=x seat-count=2", "unknown term"),
        (parse_seat, "CEO Director: designated-by=x designated-by=y", "is given twice"),
        (parse_seat, "A: designated-by=x threshold-shares=1.5", "whole"),
        (parse_holder_group, "Founders: as-converted-shares=5 holding=Common", "a holding is 'CLASS=SHARES'"),
        (parse_holder_group, 'Founders: as-converted-shares=5 holding="Common=lots"', "whole"),
    ],
)
def test_a_malformed_term_is_refused_naming_it(
    reader: Callable[[str], dict[str, object]], raw: str, words: str
) -> None:
    with pytest.raises(argparse.ArgumentTypeError) as caught:
        reader(raw)

    assert words in str(caught.value)


@pytest.mark.parametrize(
    ("extra", "words"),
    [
        (["--seat", 'A: designated-by="x" threshold-percent=101'], "no holding is more than 100%"),
        (
            [
                "--seat",
                "A: designated-by=x",
                "--seat",
                "B: designated-by=y",
                "--seat",
                "C: designated-by=z",
                "--seat",
                "D: designated-by=w",
            ],
            "there are 5 seat lines for a board of 3 directors",
        ),
        (["--quorum-override", "4"], "more than the board's 3 directors"),
        (["--holder-group", 'Founders: as-converted-shares=-5 holding="Common=5"'], "--holder-group #1"),
        (["--seat", "B: designated-by=Investors threshold-percent=5"], "is not a holder group given"),
        (
            [
                "--seat",
                "B: designated-by=Investors threshold-percent=5",
                "--holder-group",
                'Investors: as-converted-shares=500,000 holding="Series Seed Preferred=500,000"',
            ],
            "give --outstanding-as-converted-shares as the cap table states it",
        ),
        (
            [
                "--seat",
                'B: designated-by=Investors threshold-shares=5 threshold-class=Common threshold-class="Common"',
                "--holder-group",
                'Investors: as-converted-shares=5 holding="Common=5"',
            ],
            "lists a class twice",
        ),
    ],
)
async def test_an_impossible_board_is_refused_naming_its_flag(extra: list[str], words: str) -> None:
    assert words in await _refusal([*_ONE_SEAT, *extra])


async def test_the_board_size_is_required() -> None:
    with pytest.raises(SystemExit):
        await run([_SCENARIO, "--seat", "CEO Director: designated-by=x"])


async def test_the_workbook_writes_the_board_check_sheet(tmp_path: Path) -> None:
    path = tmp_path / "board.xlsx"
    await run([*BOARD_KS_ARGV, "--xlsx", str(path)])
    sheet = load_workbook(path)["Board check"]
    labels = [row[0].value for row in sheet.iter_rows()]

    assert "Seat 2 (Preferred Director 2): holding - threshold, shares" in labels
    assert "Consents for board action without a meeting" in labels
