"""``equity_calculator term_sheet_compare``: the ``--sheet`` reader, the flags, the report, ``--json``, the Term sheets
workbook sheet read back, refusals by flag name, and a report that never picks a sheet.

No DB, no network. ``_run`` goes through ``tests.support_term_sheets.run_term_sheet_compare``, which runs
``equity_calculator.__main__.run`` itself. The only files written are workbooks under pytest's temporary directory.
The worked values are Companies TA and TB from ``test_term_sheet_compare.py``.
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.cli_term_sheet_compare import parse_sheet
from equity_calculator.layout_term_sheet_compare import _flag_words, term_sheet_compare_sheet
from equity_calculator.schemas import equity_term_sheet_compare as schema
from equity_calculator.schemas.equity_term_sheet_compare import TermSheetFlag
from equity_calculator.text import render_sheet
from equity_calculator.workbook import save_workbook
from openpyxl import load_workbook
from tests.support_term_sheets import (
    SCENARIO,
    TA_SHEET_1,
    TA_SHEET_2,
    TERM_SHEETS_TA,
    TERM_SHEETS_TA_ARGV,
    TERM_SHEETS_TB,
    TERM_SHEETS_TB_ARGV,
    rank_case,
    run_term_sheet_compare,
    term_sheet_compare,
    term_sheet_compare_parser,
)

_ARGPARSE_EXIT = 2
_PICKING_WORDS = ("better", "worse", "recommend", "should", "choose", "pick", "we suggest")
# The assumption rows this scenario writes itself (the round's and the waterfall's are inherited, and the waterfall's
# own key is convert_when_strictly_better).
_OWN_ROWS = frozenset(
    {
        "pool_timing",
        "post_money_rule",
        "effective_pre_money",
        "comparison_rule",
        "same_closing",
        "series_terms",
        "series_rank",
        "standard_preference",
        "pool_at_exit",
        "granted_options_at_exit",
        "target_pool_basis",
        "control_terms",
        "terms_not_modelled",
        "stated_price_rule",
        "difference_rule",
        "money_split",
    }
)


def _run(argv: list[str], as_json: bool = False) -> str:
    return run_term_sheet_compare(argv, as_json)


def _refused(argv: list[str]) -> str:
    with pytest.raises(SystemExit) as stopped:
        _run(argv)
    assert isinstance(stopped.value.code, str)
    return stopped.value.code


def _without(argv: list[str], flag: str) -> list[str]:
    """``argv`` with every ``flag`` and its value taken out."""
    kept, skip = [], False
    for item in argv:
        if skip:
            skip = False
            continue
        if item == flag:
            skip = True
            continue
        kept.append(item)
    return kept


def test_a_sheet_argument_splits_its_own_terms_from_its_series_terms() -> None:
    parsed = parse_sheet(
        "pre-money=10,500,000 investment=$2,000,000 target-pool-percent=20% pool-timing=pre_money "
        "target-pool-basis=unissued_and_granted stated-price-per-share=1.00 preference-multiple=1 participation=full "
        "rank=2"
    )

    assert parsed == {
        "pre_money": Decimal("10500000"),
        "investment": Decimal("2000000"),
        "target_pool_percent": Decimal("20"),
        "pool_timing": "pre_money",
        "target_pool_basis": "unissued_and_granted",
        "stated_price_per_share": Decimal("1.00"),
        "preference": {"preference_multiple": Decimal("1"), "participation": "full", "rank": 2},
    }
    assert str(parsed["stated_price_per_share"]) == "1.00"
    assert parse_sheet("post-money=5000000 investment=1000000 standard")["preference"] == {"standard": True}


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        ("pre-money=8000000 board=2", "unknown term 'board=2'"),
        ("pre-money=8000000 pre-money=9000000", "'pre-money' is given twice"),
        ("pre-money=8000000 pool-timing=later", "must be one of pre_money, post_money, got 'later'"),
        ("pre-money=8000000 target-pool-basis=all", "must be one of unissued, unissued_and_granted, got 'all'"),
    ],
)
def test_a_bad_sheet_term_is_refused_naming_the_term(raw: str, message: str) -> None:
    with pytest.raises(argparse.ArgumentTypeError) as refused:
        parse_sheet(raw)
    assert message in str(refused.value)


def test_the_command_line_and_the_model_give_the_same_result() -> None:
    for argv, fields in ((TERM_SHEETS_TA_ARGV, TERM_SHEETS_TA), (TERM_SHEETS_TB_ARGV, TERM_SHEETS_TB)):
        printed = json.loads(_run(argv, as_json=True))
        assert printed == json.loads(term_sheet_compare(**fields).model_dump_json())


def test_the_report_opens_with_the_summary_and_a_difference_column() -> None:
    lines = _run(TERM_SHEETS_TA_ARGV).splitlines()

    assert lines[0].startswith("Priced term sheets side by side on your cap table")
    assert re.split(r"\s{2,}", lines[1].strip())[:4] == ["Line", "Sheet 1", "Sheet 2", "Sheet 2 - Sheet 1"]
    assert lines[2].startswith("  Summary: price per share")
    founders = next(line for line in lines if line.startswith("  Summary, exit $10,000,000.00: founders' payout"))
    assert "$7,000,000.00" in founders and "$5,833,333.34" in founders and "$-1,166,666.67" in founders


def test_a_payout_difference_between_different_raises_reads_not_compared() -> None:
    report = _run([*TERM_SHEETS_TB_ARGV, "--reference-sheet", "1"])
    founders = next(line for line in report.splitlines() if line.startswith("  Exit $20,000,000.00: founders"))

    assert "not compared" in founders
    ownership = next(line for line in report.splitlines() if line.startswith("  Ownership after: founders"))
    assert "-8.0000%" in ownership


def test_every_flag_prints_with_its_plain_words() -> None:
    for argv, fields in ((TERM_SHEETS_TA_ARGV, TERM_SHEETS_TA), (TERM_SHEETS_TB_ARGV, TERM_SHEETS_TB)):
        report = _run(argv)
        printed = [line.split()[1] for line in report.splitlines() if line.startswith("  Flag ")]
        assert tuple(printed) == term_sheet_compare(**fields).flags


def test_a_sheet_flag_names_the_sheets_it_holds_on() -> None:
    report = _run(TERM_SHEETS_TB_ARGV)

    assert "Sheet 2: the new pool is made inside the pre-money" in report
    assert "Sheets 1 and 2: the SAFE and note shares come out of the pre-money" in report


# Each case: the Seed's rank, each sheet's rank (``None``: not given), and the flag's printed line.
_UNRANKED_WORDS = {
    "the-new-series": (2, (None,), "Sheet 1: a rank was not given for the new series, and a series given no rank"),
    "an-existing-series": (None, (2,), "Sheet 1: a rank was not given for existing series 1, and a series given no"),
    "both": (None, (None,), "Sheet 1: a rank was not given for the new series and existing series 1, and a series"),
    "one-sheets-new-series": (
        None,
        (None, 1),
        "Sheets 1 and 2: a rank was not given for the new series on sheet 1 and existing series 1, and a series",
    ),
    "the-new-series-on-one-sheet": (1, (2, None), "Sheet 2: a rank was not given for the new series, and a series"),
}


@pytest.mark.parametrize(("seed_rank", "sheet_ranks", "words"), _UNRANKED_WORDS.values(), ids=_UNRANKED_WORDS.keys())
def test_the_rank_flag_names_each_series_given_no_rank(
    seed_rank: int | None, sheet_ranks: tuple[int | None, ...], words: str
) -> None:
    result = term_sheet_compare(**rank_case(seed_rank, *sheet_ranks))
    line = _flag_words("seniority_assumed_pari_passu", result)

    assert line.startswith(words)
    assert (
        "taken as rank 1: paid first, side by side (pari passu) with every other rank-1 class and ahead of any " in line
    )
    assert "class given a later rank" in line
    assert line in render_sheet(term_sheet_compare_sheet(result))


def test_the_rank_flag_words_name_either_series_where_the_flag_holds_on_no_sheet() -> None:
    line = _flag_words("seniority_assumed_pari_passu", term_sheet_compare(**TERM_SHEETS_TA))

    assert line.startswith("a rank was not given for the new series or an existing series, and a series given no rank")


def test_every_assumption_prints_with_its_setting_statement_and_source() -> None:
    report = _run(TERM_SHEETS_TB_ARGV)
    assumptions = term_sheet_compare(**TERM_SHEETS_TB).assumptions

    _, printed = report.split("\nAssumptions:\n")
    expected = [
        f"  - {item.key} = {item.setting}: {item.statement} Source: {item.source}"
        + ("" if item.source.endswith('."') else ".")
        for item in assumptions
    ]
    assert printed.splitlines() == expected


def test_deal_checks_two_rows_are_quoted_word_for_word() -> None:
    from equity_calculator.deal_check import compute_deal_check
    from equity_calculator.schemas.equity_deal_check import DealCheckInput

    deal = compute_deal_check(
        DealCheckInput(
            investment=Decimal("2000000"),
            pre_money=Decimal("10500000"),
            fully_diluted_shares=9_000_000,
            unissued_pool_shares=1_000_000,
        )
    )
    theirs = {row.key: row for row in deal.assumptions}
    mine = {
        row.key: row for row in term_sheet_compare(**{**TERM_SHEETS_TA, "sheets": [TA_SHEET_1, TA_SHEET_1]}).assumptions
    }

    assert mine["effective_pre_money"] == theirs["effective_pre_money"]
    assert mine["post_money_rule"] == theirs["post_money_rule"]
    with_post = {row.key: row for row in term_sheet_compare(**TERM_SHEETS_TA).assumptions}["post_money_rule"]
    assert with_post.statement == theirs["post_money_rule"].statement + (
        " A sheet that states a post-money has the pre-money V = post-money - investment."
    )


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (
            lambda argv: [item for item in argv if item != "--sheet" and "investment=" not in item],
            "no_term_sheet_given: ",
        ),
        (lambda argv: _without(argv, "--exit"), "--exit is empty: give at least one exit"),
        (lambda argv: _without(argv, "--pool-at-exit"), "--pool-at-exit is needed: as_common"),
        (
            lambda argv: [*argv, "--granted-options-at-exit", "exercised"],
            "--granted-options-at-exit is given, but --granted-option-shares is 0",
        ),
        (
            lambda argv: _without(argv, "--reference-sheet") + ["--reference-sheet", "3"],
            "--reference-sheet is 3, but only 2",
        ),
        (
            lambda argv: [*argv, "--sheet", "pre-money=8000000 post-money=9000000 investment=1000000 standard"],
            "--sheet #3: give exactly one of pre-money, post-money (got 2)",
        ),
        (
            lambda argv: [*argv, "--sheet", "pre-money=8000000 investment=1000000"],
            "--sheet #3 preference: give standard",
        ),
    ],
    ids=["R1", "R2", "R13", "R14b", "R11", "R3", "no-series-terms"],
)
def test_a_refused_input_names_its_flag(change: Callable[[list[str]], list[str]], message: str) -> None:
    assert message in _refused(change(list(TERM_SHEETS_TA_ARGV)))


def test_a_missing_pool_basis_names_the_sheet_and_the_term() -> None:
    argv = [
        "--founder-shares",
        "7000000",
        "--team-common-shares",
        "0",
        "--granted-option-shares",
        "1000000",
        "--granted-options-at-exit",
        "left_out",
        "--unissued-pool-shares",
        "1000000",
        "--sheet",
        "post-money=13250000 investment=2000000 standard",
        "--sheet",
        "pre-money=10500000 investment=2000000 target-pool-percent=20 pool-timing=pre_money standard",
        "--exit",
        "10000000",
        "--pool-at-exit",
        "left_out",
    ]

    assert _refused(argv).startswith("sheet 2 needs target-pool-basis: the cap table has granted options")
    granted_without_answer = _without(argv, "--granted-options-at-exit")
    assert "--granted-options-at-exit is needed with granted options" in _refused(granted_without_answer)


def test_a_round_with_no_price_exits_with_its_reason() -> None:
    argv = [
        *_without(TERM_SHEETS_TA_ARGV, "--reference-sheet"),
        "--existing-safe",
        "2000000 discount-percent=20",
        "--sheet",
        "post-money=4000000 investment=2000000 standard",
    ]

    assert _refused(argv).startswith("sheet 3: the SAFEs and notes converting off their cap take the whole pre-money")


def test_argparse_refuses_a_bad_flag_value_and_the_help_lists_every_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        _run([*TERM_SHEETS_TA_ARGV, "--pool-at-exit", "sometimes"])
    assert stopped.value.code == _ARGPARSE_EXIT

    with pytest.raises(SystemExit) as helped:
        term_sheet_compare_parser().parse_args([SCENARIO, "--help"])
    assert helped.value.code == 0
    out = capsys.readouterr().out
    for flag in (
        "--sheet",
        "--team-common-shares",
        "--granted-option-shares",
        "--granted-options-at-exit",
        "--reference-sheet",
    ):
        assert flag in out


def test_the_report_never_picks_a_sheet() -> None:
    texts = [_run(argv).lower().split("\nassumptions:\n")[0] for argv in (TERM_SHEETS_TA_ARGV, TERM_SHEETS_TB_ARGV)]
    result = term_sheet_compare(**TERM_SHEETS_TB)
    texts += [_flag_words(flag, result).lower() for flag in get_args(TermSheetFlag)]
    texts += [value.lower() for name, value in vars(schema).items() if name.startswith("_") and isinstance(value, str)]
    variants = (
        TERM_SHEETS_TA,
        TERM_SHEETS_TB,
        {
            **TERM_SHEETS_TA,
            "team_common_shares": 0,
            "granted_option_shares": 1_000_000,
            "granted_options_at_exit": "left_out",
            "sheets": [{**TA_SHEET_1, "target_pool_basis": "unissued"}, TA_SHEET_2],
        },
    )
    for fields in variants:
        texts += [row.statement.lower() for row in term_sheet_compare(**fields).assumptions if row.key in _OWN_ROWS]

    assert len(texts) > 30
    for text in texts:
        for word in _PICKING_WORDS:
            assert re.search(rf"\b{word}\b", text) is None, (word, text[:80])


def test_the_sheet_has_a_column_per_sheet_and_per_difference_and_a_value_for_each() -> None:
    sheet = term_sheet_compare_sheet(
        term_sheet_compare(**{**TERM_SHEETS_TA, "sheets": [TA_SHEET_1, TA_SHEET_2, TA_SHEET_1, TA_SHEET_2]})
    )

    assert sheet.title == "Term sheets"
    assert sheet.columns == (
        "Sheet 1",
        "Sheet 2",
        "Sheet 3",
        "Sheet 4",
        "Sheet 2 - Sheet 1",
        "Sheet 3 - Sheet 1",
        "Sheet 4 - Sheet 1",
    )
    assert all(len(line.values) == len(sheet.columns) for line in sheet.lines)
    assert len({line.key for line in sheet.lines}) == len(sheet.lines)


def test_the_workbook_saves_every_line_and_each_exits_payouts_add_up(tmp_path: Path) -> None:
    target = tmp_path / "term-sheets.xlsx"
    result = term_sheet_compare(**TERM_SHEETS_TB)
    sheet = term_sheet_compare_sheet(result)
    save_workbook(target, (sheet,))

    page = load_workbook(target)["Term sheets"]
    rows = list(page.iter_rows(values_only=True))
    labels = [row[0] for row in rows if row[0]]
    assert [line.label for line in sheet.lines] == labels[1 : len(sheet.lines) + 1]
    for column in (1, 2):
        for amount in ("20,000,000.00", "100,000,000.00"):
            cells = [
                row[column]
                for row in rows
                if isinstance(row[0], str)
                and row[0].startswith(f"Exit ${amount}: ")
                and row[0].removeprefix(f"Exit ${amount}: ")
                in {"founders", "team", "option pool", "existing investors", "SAFE and note holders", "new money"}
            ]
            assert len(cells) == len(result.groups)
            total = sum(Decimal(str(cell)).quantize(Decimal("0.01")) for cell in cells)
            assert total == Decimal(amount.replace(",", ""))
