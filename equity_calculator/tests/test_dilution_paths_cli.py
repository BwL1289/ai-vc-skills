"""The ``dilution_paths`` command line: its nested flags become the same model the MCP tool takes, and every refusal
names the flag item typed.

``run_dilution_paths`` (``tests.support_dilution_paths``) runs a command through ``equity_calculator.__main__.run``,
refusal printing included.
"""

from __future__ import annotations

import json
import shlex
from pathlib import Path

import pytest
from equity_calculator.__main__ import _build_parser
from equity_calculator.dilution_paths import compute_dilution_paths
from equity_calculator.layout_dilution_paths import dilution_paths_sheet
from equity_calculator.schemas.equity_dilution_paths import NOT_COMPUTED_TEXT, DilutionPathsInput
from equity_calculator.text import render_sheet
from equity_calculator.workbook import save_workbook
from openpyxl import load_workbook
from tests.support_dilution_paths import (
    DILUTION_PATHS_DP,
    DILUTION_PATHS_DP_COMMAND,
    DILUTION_PATHS_DQ,
    parser,
    run_dilution_paths,
)

_TODAY = "dilution_paths --founder-shares 8000000 --team-shares 1000000 --unissued-pool-shares 1000000"
_ROUND = "pre-money=8000000 investment=2000000 standard"


def _run(command: str) -> str:
    return run_dilution_paths(shlex.split(command))


def _refused(command: str) -> str:
    with pytest.raises(SystemExit) as caught:
        _run(command)
    return str(caught.value)


def _inputs(command: str) -> dict[str, object]:
    return json.loads(_run(f"{command} --json"))["inputs"]


def test_t_cli_1_the_flags_give_the_same_input_as_the_mcp_tool() -> None:
    printed = _inputs(DILUTION_PATHS_DP_COMMAND.removeprefix("equity_calculator "))

    assert printed == json.loads(DilutionPathsInput.model_validate(DILUTION_PATHS_DP).model_dump_json())


def test_company_dq_s_flags_give_its_input_too() -> None:
    command = (
        "dilution_paths --founder-shares 9000000 --team-shares 0 --unissued-pool-shares 1000000 "
        "--pool-at-exit left_out "
        '--path "SAFE now, A next year" --path "SAFE alone" '
        '--path-round "path=1 months-after-today=12 pre-money=16000000 investment=4000000 pool-percent=10 '
        'pool-definition=unissued_pool_target standard" '
        '--path-safe "1000000 path=1 round=1 valuation-cap=10000000" '
        '--path-safe "1000000 path=2 unconverted valuation-cap=10000000" '
        "--exit 10000000 --exit 50000000"
    )

    assert _inputs(command) == json.loads(DilutionPathsInput.model_validate(DILUTION_PATHS_DQ).model_dump_json())


def test_rounds_attach_to_their_path_in_order_and_instruments_to_their_round_in_order() -> None:
    command = (
        f'{_TODAY} --path A --path B --path-round "path=2 {_ROUND}" --path-round "path=1 {_ROUND}" '
        f'--path-round "path=2 pre-money=30000000 investment=10000000 standard" '
        '--path-note "300000 path=2 round=2 interest-rate-percent=8 compounding=simple months-outstanding=6" '
        '--path-safe "200000 path=2 round=2 valuation-cap=40000000" --exit 50000000'
    )
    paths = _inputs(command)["paths"]

    assert isinstance(paths, list)
    assert [len(path["rounds"]) for path in paths] == [1, 2]
    second = paths[1]["rounds"][1]
    assert second["pre_money"] == "30000000"
    assert [item["kind"] for item in second["instruments"]] == ["note", "safe"]


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        (f'--path-round "path=3 {_ROUND}"', "--path-round #1: there is no --path #3 (only 2 were given)"),
        (
            f'--path-round "path=1 {_ROUND}" --path-safe "100000 path=1 valuation-cap=5000000"',
            "--path-safe #1: give round=R (the path's priced round it converts in) or unconverted (raised after the "
            "path's last priced round), not both and not neither",
        ),
        (
            f'--path-round "path=1 {_ROUND}" --path-safe "100000 path=1 round=1 unconverted"',
            "--path-safe #1: give round=R",
        ),
        (
            f'--path-round "path=1 {_ROUND}" --path-safe "100000 path=1 round=2 valuation-cap=5000000"',
            "--path-safe #1: path 1 has no round 2 (1 --path-round items name it)",
        ),
        (
            '--path-note "100000 path=1 unconverted interest-rate-percent=8"',
            "--path-note #1: interest-rate-percent is not taken with unconverted: a SAFE or note no priced round "
            "converts is listed by its amount, valuation-cap and discount-percent only",
        ),
        ('--path-safe "100000 path=1 unconverted mfn"', "--path-safe #1: mfn is not taken with unconverted"),
    ],
    ids=["no such path", "neither", "both", "past the rounds", "note term with unconverted", "mfn with unconverted"],
)
def test_the_shape_refusals_name_the_item(extra: str, message: str) -> None:
    assert message in _refused(f"{_TODAY} --path A --path B {extra} --exit 1000000")


def test_an_unknown_term_is_refused_by_the_flag_s_reader(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        parser().parse_args(shlex.split(f'{_TODAY} --path A --path-round "path=1 {_ROUND} sweet-terms=1"'))
    assert "unknown term 'sweet-terms=1'" in capsys.readouterr().err


def test_a_round_refusal_names_the_path_round_item_and_its_terms() -> None:
    message = _refused(
        f'{_TODAY} --path A --path B --path-round "path=1 {_ROUND}" '
        f'--path-round "path=2 {_ROUND} post-money=9000000" --exit 1000000'
    )

    assert message == "--path-round #2: give exactly one of pre-money, post-money (got 2)"


def test_an_instrument_refusal_names_the_path_safe_item_and_its_term() -> None:
    message = _refused(
        f'{_TODAY} --path A --path-round "path=1 {_ROUND}" '
        '--path-safe "100000 path=1 round=1 valuation-cap=50000" --exit 1000000'
    )

    assert message == (
        "--path-safe #1: purchase-amount must be below valuation-cap (the SAFE would own the whole company)"
    )


def test_a_post_money_pool_bound_names_its_terms_as_typed() -> None:
    message = _refused(
        f'{_TODAY} --path A --path-round "path=1 post-money=10000000 investment=2000000 pool-percent=80 '
        'pool-definition=new_pool_share standard" --exit 1000000'
    )

    assert message.startswith(
        "--path-round #1: pool-percent must be below (post-money - investment) / ((post-money - investment) + "
        "investment) = 80.0000%"
    )


def test_a_path_refusal_is_printed_at_the_path() -> None:
    message = _refused(
        f'{_TODAY} --path A --path-round "path=1 {_ROUND} months-after-today=12" '
        f'--path-round "path=1 {_ROUND} months-after-today=6" --exit 1000000'
    )

    assert message == (
        "--path #1: rounds item 2: months-after-today (6) is before the round before it (12); give the rounds in order"
    )


def test_a_whole_input_refusal_names_the_path_and_its_round_with_no_flag_number() -> None:
    message = _refused(
        f'{_TODAY} --existing-note "100000 interest-rate-percent=8 compounding=simple months-outstanding=3" '
        f'--path A --path-round "path=1 {_ROUND}" --exit 1000000'
    )

    assert message.startswith(
        "--path item 1 rounds item 1 needs months-after-today: an existing note converts in it, and its interest "
        "runs from today to that round (never assumed)"
    )
    grants = _refused(
        f'{_TODAY} --path A --path B --path-round "path=1 {_ROUND}" '
        f'--path-round "path=2 {_ROUND} pool-granted-before-round=1200000" --exit 1000000'
    )
    assert grants.startswith(
        "--path item 2 rounds item 1: pool-granted-before-round (1200000) is more than --unissued-pool-shares (1000000)"
    )


def test_no_path_and_no_exit_are_refused_by_their_flags() -> None:
    assert _refused(f"{_TODAY} --exit 1000000").startswith("--path is empty: give at least one funding path")
    assert _refused(f'{_TODAY} --path A --path-round "path=1 {_ROUND}"').startswith(
        "--exit is empty: give at least one exit value"
    )


def test_a_compute_refusal_prints_its_message() -> None:
    message = _refused(
        f'{_TODAY} --path A --path-round "path=1 {_ROUND}" '
        '--path-round "path=1 pre-money=30000000 investment=10000000 standard pool-granted-before-round=1500000" '
        "--exit 1000000"
    )

    assert message.startswith("path 1 (A), round 2: pool_granted_before_round (1500000 shares) is more than")


def test_the_report_leads_with_the_summary_and_prints_not_computed_in_the_safe_only_column() -> None:
    lines = _run(
        f'{_TODAY} --path "Seed then A" --path "SAFE alone" --path-round "path=1 {_ROUND}" '
        '--path-safe "1000000 path=2 unconverted valuation-cap=10000000" --exit 20000000'
    ).splitlines()

    assert lines[0].startswith("Funding paths side by side")
    assert "Path 1: Seed then A" in lines[1] and "Path 2: SAFE alone" in lines[1]
    assert lines[2].lstrip().startswith("Summary: cash raised")
    final = next(line for line in lines if line.lstrip().startswith("Summary, final: founders"))
    assert NOT_COMPUTED_TEXT in final
    take_home = next(line for line in lines if line.lstrip().startswith("Summary, exit $20,000,000.00"))
    assert NOT_COMPUTED_TEXT in take_home
    assert any(line.lstrip().startswith("Flag") and "safe_only_path" in line for line in lines)


def test_every_assumption_prints_with_its_source() -> None:
    report = _run(DILUTION_PATHS_DP_COMMAND.removeprefix("equity_calculator "))
    assumptions = report.split("\nAssumptions:\n", 1)[1].splitlines()
    result = compute_dilution_paths(DilutionPathsInput.model_validate(DILUTION_PATHS_DP))

    assert len(assumptions) == len(result.assumptions)
    for line, row in zip(assumptions, result.assumptions, strict=True):
        assert line.startswith(f"  - {row.key} = {row.setting}: ") and " Source: " in line


def test_the_report_words_each_series_participation_and_each_line_s_meaning_in_full() -> None:
    """An existing series' terms read as a round's series' do (a cap shown with its multiple), and the pool definition
    and the pool at an exit say what each of their settings means."""
    terms = {"preference_multiple": "1", "rank": 2}
    fields = {
        **DILUTION_PATHS_DP,
        "existing_series": [
            {"shares": 1_000_000, "invested": "1000000", "participation": "capped", "cap_multiple": "2", **terms},
            {"shares": 500_000, "invested": "500000", "participation": "full", **terms},
            {"shares": 500_000, "invested": "500000", "participation": "none", **terms},
        ],
        "pool_at_exit": "left_out",
    }
    result = compute_dilution_paths(DilutionPathsInput.model_validate(fields))
    report = render_sheet(dilution_paths_sheet(result))

    assert "1x of $1,000,000 invested, participating up to 2x, rank 2" in report
    assert "1x of $500,000 invested, full participation, rank 2" in report
    assert "1x of $500,000 invested, non-participating, rank 2" in report
    assert "unissued_pool_target: the whole unissued pool's share after the round" in report
    assert "as common: the unissued pool counted as granted and exercised; left out: it takes nothing" in report


def test_the_workbook_holds_a_dilution_paths_sheet(tmp_path: Path) -> None:
    result = compute_dilution_paths(DilutionPathsInput.model_validate(DILUTION_PATHS_DQ))
    target = tmp_path / "paths.xlsx"

    save_workbook(target, [dilution_paths_sheet(result)])

    assert "Dilution paths" in load_workbook(target).sheetnames


def test_the_help_lists_every_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        parser().parse_args(["dilution_paths", "--help"])
    text = capsys.readouterr().out

    for flag in ("--path", "--path-round", "--path-safe", "--path-note", "--exit", "--pool-at-exit"):
        assert flag in text, flag


def test_the_command_s_help_lists_the_scenario_with_its_summary(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        _build_parser().parse_args(["--help"])
    text = " ".join(capsys.readouterr().out.split())

    assert "dilution_paths" in text
    assert "Funding paths side by side: your ownership after each round and your take-home at each exit" in text
