"""``equity_calculator.reproduce`` and ``--inputs``: a tool call written as the command line that prints its result.

Every calculator skill ends its answer with a Check it yourself part built from these commands, so each must print the
figures the tool returned: the same report, and with ``--json`` the tool's own text. No network; one test runs the
commands through a real POSIX shell in child processes, writing nothing but the workbook under pytest's temporary
directory.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from urllib.parse import unquote

import pytest
from equity_calculator import __version__
from equity_calculator.__main__ import _INPUT_MODELS, _SERVER_COMMAND, _build_parser, run
from equity_calculator.layout import sheet_for
from equity_calculator.reproduce import (
    INSTALL,
    NOT_IN_PLAYGROUND,
    PLAYGROUND,
    PLAYGROUND_TABS,
    check_it_yourself,
    command_for,
    given_paths,
    inputs_json,
    playground_tab_for,
)
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import ScenarioInput
from equity_calculator.text import render_sheet
from openpyxl import load_workbook
from tests.support import (
    BOARD_KS,
    CAP_TABLE_CQ,
    COMPARE_BU,
    DEAL_B,
    DILUTION_ROUNDS,
    MARKET_AW,
    METRICS_AM,
    OPTION_GRANT_OG,
    POOL_EXAMPLE,
    POOL_PLAN_CP,
    RAISE_PIPELINE_RA,
    ROUND_EXAMPLE,
    ROUND_NOTE,
    ROUND_SAFES,
    RUNWAY_W,
    WATERFALL_A,
    WATERFALL_B,
    WATERFALL_COMMON,
)
from tests.support_acquisition import ACQUISITION_XB
from tests.support_dilution_paths import DILUTION_PATHS_DP
from tests.support_founder_split import FOUNDER_SPLIT_FA, STANDARD
from tests.support_term_sheets import TERM_SHEETS_TA

_CHILD_TIMEOUT_S = 60
_PACKAGE = Path(__file__).resolve().parents[1]
# One valid tool input per scenario, as a client sends it (the MCP server's tests use the same ones).
_CALLS: dict[str, dict[str, object]] = {
    "investor": {"equity_percent": "7", "outcome_multiplier": "1.10"},
    "employee": {"gain_percent": "20", "annual_cost": "60000", "valuation": "2000000", "margin_percent": "50"},
    "pool": POOL_EXAMPLE,
    "round": {**ROUND_EXAMPLE, "instruments": [*ROUND_SAFES, ROUND_NOTE]},
    "dilution": {"holder_percent": "50", "rounds": DILUTION_ROUNDS},
    "vesting": {"grant_shares": 48_000, "month": 30, "strike_price": "0.50", "common_price": "2"},
    "waterfall": {"exit_amount": "50000000", "common_shares": WATERFALL_COMMON, "classes": [WATERFALL_A, WATERFALL_B]},
    "deal_check": DEAL_B,
    "runway_plan": RUNWAY_W,
    "metrics_check": METRICS_AM,
    "market_sizing": MARKET_AW,
    "instrument_compare": COMPARE_BU,
    "pool_plan": POOL_PLAN_CP,
    "raise_pipeline": RAISE_PIPELINE_RA,
    "cap_table_check": CAP_TABLE_CQ,
    "dilution_paths": DILUTION_PATHS_DP,
    "term_sheet_compare": TERM_SHEETS_TA,
    "founder_split": FOUNDER_SPLIT_FA,
    "acquisition_proceeds": ACQUISITION_XB,
    "option_grant_check": OPTION_GRANT_OG,
    "board_check": BOARD_KS,
}
# A made-up split whose roles hold a quote mark, a letter beyond ASCII, an ampersand and a hash, each of which a shell
# or a terminal could read as something else; no departure, so the founders tab takes it.
_ODD_ROLES: dict[str, object] = {
    "founder_shares": 9_000_000,
    "founders": [
        {"role": "CEO (O'Neil)", "percent": "60", **STANDARD},
        {"role": "CTO (Zoë & #2)", "percent": "40", **STANDARD},
    ],
    "as_of_month": 12,
}
_ROUND_WITH_A_DATED_NOTE: dict[str, object] = {
    **ROUND_EXAMPLE,
    "instruments": [
        {**ROUND_NOTE, "months_outstanding": None, "issue_date": "2025-01-15", "conversion_date": "2026-07-15"}
    ],
}


def _model(scenario: str, inputs: dict[str, object]) -> ScenarioInput:
    return _INPUT_MODELS[scenario].model_validate(inputs)


def _argv(command: str) -> list[str]:
    """The command's arguments after the program's name, as a POSIX shell splits them."""
    words = shlex.split(command)
    assert words[0] == "equity_calculator"
    return words[1:]


def test_a_tool_call_is_written_as_one_known_command() -> None:
    assert command_for(_model("investor", _CALLS["investor"])) == (
        """equity_calculator investor --inputs '{"equity_percent":"7","outcome_multiplier":"1.10"}'"""
    )


def test_a_round_with_a_safe_is_written_with_only_the_fields_the_call_gave_in_the_models_order() -> None:
    call = {
        "instruments": [{"kind": "safe", "valuation_cap": "5000000", "purchase_amount": "500000"}],
        "investment": "4000000",
        "pre_money": "16000000",
        "fully_diluted_shares": 10_000_000,
    }

    assert command_for(_model("round", call)) == (
        "equity_calculator round --inputs '"
        '{"fully_diluted_shares":10000000,"pre_money":"16000000","investment":"4000000",'
        '"instruments":[{"kind":"safe","purchase_amount":"500000","valuation_cap":"5000000"}]}'
        "'"
    )


def test_a_quote_mark_a_letter_beyond_ascii_an_ampersand_and_a_hash_are_written_so_a_shell_passes_them_on() -> None:
    command = command_for(_model("founder_split", _ODD_ROLES))

    assert command.isascii()
    assert '"role":"CEO (O\'"\'"\'Neil)"' in command
    assert '"role":"CTO (Zo\\u00eb & #2)"' in command
    assert json.loads(_argv(command)[2])["founders"][1]["role"] == "CTO (Zoë & #2)"


def test_a_json_number_is_written_as_the_model_holds_it_and_reads_back_the_same() -> None:
    """A client may send 1.1 as a JSON number; the command writes the value the tool worked with."""
    model = _model("investor", {"equity_percent": 7, "outcome_multiplier": 1.1})

    assert inputs_json(model) == '{"equity_percent":"7","outcome_multiplier":"1.1"}'


async def test_a_figure_written_with_its_places_keeps_them() -> None:
    """A stated "0.0" churn is one place, and the check depends on it: the command keeps it as written."""
    call = {"period_months": 1, "starting_recurring": "100000", "churned_recurring": "400"}
    call |= {"stated_churn_percent": "0.0", "stated_churn_basis": "gross_revenue"}
    model = _model("metrics_check", call)
    printed = json.loads(await run([*_argv(command_for(model)), "--json"]))

    assert '"stated_churn_percent":"0.0"' in command_for(model)
    assert printed["checks"][0]["within_rounding"] is False
    assert printed == json.loads(compute(model).model_dump_json())


def test_inputs_whose_given_fields_alone_would_not_read_back_are_written_in_full() -> None:
    model = _model("investor", _CALLS["investor"])
    model.__pydantic_fields_set__.clear()  # as if no field had been given: an empty object would be refused
    written = json.loads(inputs_json(model))

    assert set(written) == set(type(model).model_fields) - {"scenario"}
    assert _INPUT_MODELS["investor"].model_validate(written).model_dump() == model.model_dump()


@pytest.mark.parametrize("scenario", sorted(_CALLS))
async def test_every_scenarios_command_prints_the_tools_report_and_with_json_its_text(scenario: str) -> None:
    model = _model(scenario, _CALLS[scenario])
    argv = _argv(command_for(model))

    assert await run(argv) == render_sheet(sheet_for(compute(model)))
    assert await run([*argv, "--json"]) == compute(model).model_dump_json(indent=2)


def _shell(command: str, *extra: str) -> subprocess.CompletedProcess[str]:
    """``command`` run by a real POSIX shell, ``equity_calculator`` being this test run's Python and packages."""
    shell = shutil.which("sh")
    assert shell is not None
    environment = {**os.environ, "PYTHONPATH": os.pathsep.join(path for path in sys.path if path)}
    script = f'equity_calculator() {{ "{sys.executable}" -m equity_calculator "$@"; }}\n{command} {" ".join(extra)}'
    return subprocess.run(
        [shell, "-c", script], capture_output=True, text=True, env=environment, timeout=_CHILD_TIMEOUT_S, check=False
    )


@pytest.mark.parametrize(
    ("scenario", "inputs"),
    [("round", _CALLS["round"]), ("founder_split", _ODD_ROLES), ("dilution_paths", _CALLS["dilution_paths"])],
)
def test_the_command_pasted_into_a_shell_prints_the_tools_figures(scenario: str, inputs: dict[str, object]) -> None:
    model = _model(scenario, inputs)
    completed = _shell(command_for(model), "--json")

    assert completed.returncode == 0, completed.stderr
    assert completed.stdout == compute(model).model_dump_json(indent=2) + "\n"


def test_the_tabs_are_named_only_where_their_form_takes_every_input_given() -> None:
    split_without_departure = {key: value for key, value in FOUNDER_SPLIT_FA.items() if not key.startswith("depart")}
    note_with_default_stub = {**ROUND_EXAMPLE, "instruments": [{**ROUND_NOTE, "stub_rule": "fractional_power"}]}

    title, link = playground_tab_for(_model("round", _CALLS["round"])) or ("", "")
    assert title == "SAFEs in a priced round"
    assert link.startswith("https://bwl1289.github.io/founder-deal-skills/playground/#safes?inputs=%7B%22")
    assert playground_tab_for(_model("deal_check", DEAL_B)) is not None
    assert playground_tab_for(_model("founder_split", split_without_departure)) is not None
    assert playground_tab_for(_model("founder_split", FOUNDER_SPLIT_FA)) is None  # the tab has no departure
    assert playground_tab_for(_model("round", _ROUND_WITH_A_DATED_NOTE)) is None  # nor a note's dates
    assert playground_tab_for(_model("round", note_with_default_stub)) is not None  # a default given is no input
    assert playground_tab_for(_model("investor", _CALLS["investor"])) is None  # no tab for the scenario
    assert set(NOT_IN_PLAYGROUND) == set(PLAYGROUND_TABS)


def test_a_given_input_is_named_by_its_path_with_each_items_kind() -> None:
    paths = given_paths(_model("round", _ROUND_WITH_A_DATED_NOTE))

    assert {"instruments", "instruments[note]", "instruments[note].issue_date"} <= paths
    assert "instruments[note].stub_rule" not in paths  # left at its default


@pytest.mark.parametrize("scenario", ["round", "founder_split"])
def test_a_tabs_link_carries_the_commands_inputs_whole_in_characters_a_link_keeps(scenario: str) -> None:
    """The page fills the tab with exactly these inputs, never its made-up example (which fills fields a call can
    leave out); a role's quote mark, ampersand and hash are percent-encoded, so they cannot end the link early."""
    model = _model(scenario, _ODD_ROLES if scenario == "founder_split" else _CALLS[scenario])
    _, link = playground_tab_for(model) or ("", "")
    head, _, carried = link.partition("?inputs=")

    assert head == f"{PLAYGROUND}#{PLAYGROUND_TABS[scenario][0]}"
    assert unquote(carried) == inputs_json(model)
    assert re.fullmatch(r"[A-Za-z0-9%,:._~-]+", carried)


def test_the_check_it_yourself_text_gives_the_version_the_command_what_it_needs_then_the_link() -> None:
    model = _model("round", _CALLS["round"])
    _, link = playground_tab_for(model) or ("", "")

    assert check_it_yourself(model).splitlines() == [
        f"Check it yourself. equity_calculator {__version__} worked this result. This command line prints the same "
        "result as a report (add --json for the JSON above):",
        "",
        command_for(model),
        "",
        f"It needs the equity_calculator command, version {__version__} or later, on PATH (equity_calculator --version "
        "prints the version; a later one may print a figure differently). The plugin's MCP server does not put the "
        f"command there; this does: {INSTALL}",
        "",
        'The browser playground\'s "SAFEs in a priced round" tab opens from this link with exactly these inputs, '
        f"every other field empty or at its default: {link}",
    ]
    assert len(check_it_yourself(_model("investor", _CALLS["investor"])).splitlines()) == 5


def test_the_version_the_text_names_is_the_packages_and_the_command_prints_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A later calculator can print a figure differently (the report's rounding changed once): the text names the
    version that worked the result, and the command says which one it is."""
    pyproject = tomllib.loads((_PACKAGE / "pyproject.toml").read_text(encoding="utf-8"))
    with pytest.raises(SystemExit) as exited:
        _build_parser().parse_args(["--version"])

    assert __version__ == pyproject["project"]["version"]
    assert exited.value.code == 0
    assert capsys.readouterr().out == f"equity_calculator {__version__}\n"


def test_the_install_line_is_the_readmes_for_the_command_alone() -> None:
    """The plugin's server, started with uvx, puts no command on PATH: the text says how to get one."""
    readme = (_PACKAGE.parent / "README.md").read_text(encoding="utf-8")

    assert f"\n{INSTALL}\n" in readme
    assert "[mcp]" not in INSTALL


async def test_inputs_given_with_an_equals_sign_and_a_workbook_work_as_with_flags(tmp_path: Path) -> None:
    model = _model("pool", _CALLS["pool"])
    target = tmp_path / "pool.xlsx"
    printed = await run(["pool", f"--inputs={inputs_json(model)}", "--xlsx", str(target)])

    assert printed == f"{render_sheet(sheet_for(compute(model)))}\nWorkbook: {target}"
    assert len(load_workbook(target).worksheets) == 1


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("{not json", "--inputs: not JSON (Expecting property name enclosed in double quotes at character 1)"),
        ('["7", "1.10"]', "--inputs: must be a JSON object of the scenario's fields, as its MCP tool takes it"),
        ('{"equity_percent": "7"}', "--inputs: give exactly one of outcome_multiplier, growth_percent (got 0)"),
        (
            '{"equity_percent": "seven", "outcome_multiplier": "1.1"}',
            "--inputs equity_percent: Input should be a valid decimal",
        ),
        ('{"scenario": "pool", "equity_percent": "7", "outcome_multiplier": "1.1"}', "--inputs scenario: Input"),
    ],
)
async def test_inputs_the_model_refuses_are_refused_with_the_place_and_the_reason(text: str, message: str) -> None:
    with pytest.raises(SystemExit) as refused:
        await run(["investor", "--inputs", text])

    assert str(refused.value).startswith(message)


async def test_inputs_come_alone_with_no_scenario_flag_beside_them(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as refused:
        await run(
            ["investor", "--inputs", inputs_json(_model("investor", _CALLS["investor"])), "--equity-percent", "7"]
        )

    assert refused.value.code == 2
    assert "unrecognized arguments: --equity-percent 7" in capsys.readouterr().err


def test_every_scenarios_help_names_the_inputs_flag() -> None:
    subparsers = next(action for action in _build_parser()._actions if hasattr(action, "choices") and action.choices)
    scenarios = {name: parser for name, parser in subparsers.choices.items() if name != _SERVER_COMMAND}
    for scenario, parser in scenarios.items():
        assert parser.epilog is not None and "--inputs JSON" in parser.epilog, scenario
    assert set(scenarios) == set(_INPUT_MODELS) == set(_CALLS)
    # ``mcp`` starts the server and takes no inputs, so its help offers no --inputs.
    assert "--inputs" not in (subparsers.choices[_SERVER_COMMAND].epilog or "")


async def test_the_package_readmes_inputs_example_prints_the_quick_starts_report() -> None:
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    example = re.search(r"`(equity_calculator investor --inputs '[^`]+')`", readme)

    assert example is not None
    assert await run(_argv(example.group(1))) == await run(
        ["investor", "--equity-percent", "7", "--outcome-multiplier", "1.10"]
    )
