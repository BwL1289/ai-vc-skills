"""``equity_calculator_mcp`` and ``equity_calculator mcp``: one tool per scenario, refusals as tool errors, the workbook
tool's folder rule, stdio, and the two commands starting the same server.

No network: most tests drive the server in process through the MCP SDK's memory transport; the ``mcp`` subcommand's
dispatch is checked with a stand-in server, and one round trip per command starts the real server as a child process
and talks to it over stdio. The only files written are under pytest's temporary directory. The MCP SDK is a dependency
of the package; the whole module is skipped only in an environment where it was removed by hand.
"""

from __future__ import annotations

import ast
import asyncio
import json
import os
import shlex
import subprocess
import sys
import tomllib
import unicodedata
import warnings
from pathlib import Path
from typing import Any, get_args

import pytest
from equity_calculator import __version__
from equity_calculator.__main__ import _INPUT_MODELS, _build_parser, main, run
from equity_calculator.layout import flag_meanings, sheet_for
from equity_calculator.result_range import OUT_OF_RANGE_REASON
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import RaisePipelineResult, ScenarioInput
from equity_calculator.text import render_sheet
from openpyxl import load_workbook
from tests.support import (
    BOARD_KS,
    CAP_TABLE_CQ,
    COMPARE_BU,
    COMPARE_DX,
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
    SAFES_PAST_RANGE,
    WATERFALL_A,
    WATERFALL_B,
    WATERFALL_COMMON,
    sliver_round,
)
from tests.support_acquisition import ACQUISITION_BARE, ACQUISITION_XB, XB_COMMAND
from tests.support_dilution_paths import DILUTION_PATHS_DP
from tests.support_founder_split import FOUNDER_SPLIT_FA, FOUNDER_SPLIT_FC
from tests.support_term_sheets import TERM_SHEETS_TA

anyio = pytest.importorskip("anyio")
mcp = pytest.importorskip("mcp")
memory = pytest.importorskip("mcp.shared.memory")
stdio = pytest.importorskip("mcp.client.stdio")
mcp_server = pytest.importorskip("equity_calculator.mcp_server")
tools_base = pytest.importorskip("mcp.server.fastmcp.tools.base")

_WORKBOOK_TOOL = "equity_workbook"
_STDIO_TIMEOUT_S = 60
_PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"
# A valid value, unlike the SDK's default, for every setting the SDK's settings class reads from FASTMCP_* variables
# and a .env file (nested fields through "__"); test_the_settings_table_names_every_sdk_setting keeps it complete.
_SDK_SETTINGS = {
    "FASTMCP_DEBUG": "true",
    "FASTMCP_LOG_LEVEL": "DEBUG",
    "FASTMCP_HOST": "0.0.0.0",
    "FASTMCP_PORT": "9999",
    "FASTMCP_MOUNT_PATH": "/other",
    "FASTMCP_SSE_PATH": "/other-sse",
    "FASTMCP_MESSAGE_PATH": "/other-messages/",
    "FASTMCP_STREAMABLE_HTTP_PATH": "/other-mcp",
    "FASTMCP_JSON_RESPONSE": "true",
    "FASTMCP_STATELESS_HTTP": "true",
    "FASTMCP_WARN_ON_DUPLICATE_RESOURCES": "false",
    "FASTMCP_WARN_ON_DUPLICATE_TOOLS": "false",
    "FASTMCP_WARN_ON_DUPLICATE_PROMPTS": "false",
    "FASTMCP_DEPENDENCIES": '["requests"]',
    "FASTMCP_LIFESPAN": "null",
    "FASTMCP_MAX_REQUEST_BODY_SIZE": "1",
    "FASTMCP_SESSION_IDLE_TIMEOUT": "1",
    "FASTMCP_MAX_SESSIONS": "1",
    "FASTMCP_AUTH__ISSUER_URL": "http://0.0.0.0:9/",
    "FASTMCP_AUTH__SERVICE_DOCUMENTATION_URL": "http://0.0.0.0:9/docs",
    "FASTMCP_AUTH__CLIENT_REGISTRATION_OPTIONS__ENABLED": "true",
    "FASTMCP_AUTH__REVOCATION_OPTIONS__ENABLED": "true",
    "FASTMCP_AUTH__REQUIRED_SCOPES": '["read"]',
    "FASTMCP_AUTH__RESOURCE_SERVER_URL": "http://0.0.0.0:9/mcp",
    "FASTMCP_AUTH__VALIDATE_TOKEN_RESOURCE": "true",
    "FASTMCP_TRANSPORT_SECURITY__ENABLE_DNS_REBINDING_PROTECTION": "false",
    "FASTMCP_TRANSPORT_SECURITY__ALLOWED_HOSTS": '["0.0.0.0:*"]',
    "FASTMCP_TRANSPORT_SECURITY__ALLOWED_ORIGINS": '["http://0.0.0.0:9"]',
}
# The settings whose value the SDK parses as JSON before the server's own arguments win, so a value that is not JSON
# stops start-up. An empty FASTMCP_DEPENDENCIES stops it too, while the two nested lists treat an empty value as unset.
# Every other setting ignores any value, empty or not JSON.
_JSON_PARSED = (
    "FASTMCP_DEPENDENCIES",
    "FASTMCP_TRANSPORT_SECURITY__ALLOWED_HOSTS",
    "FASTMCP_TRANSPORT_SECURITY__ALLOWED_ORIGINS",
)
_NOT_JSON = "requests"
# The one setting an empty value stops at start-up: the SDK parses even an empty value of it as JSON.
_EMPTY_STOPS = "FASTMCP_DEPENDENCIES"
# The names that hold a whole object rather than one value; the SDK reads them too.
_OBJECT_SETTINGS = (
    "FASTMCP_AUTH",
    "FASTMCP_AUTH__CLIENT_REGISTRATION_OPTIONS",
    "FASTMCP_AUTH__REVOCATION_OPTIONS",
    "FASTMCP_TRANSPORT_SECURITY",
)
# Names the SDK has no setting for, flat and nested.
_UNKNOWN_SETTINGS = ("FASTMCP_NOT_A_SETTING", "FASTMCP_AUTH__NOT_A_FIELD")
# File mode for a .env file that nobody but root may read.
_NO_PERMISSIONS = 0o000
# One name per kind of control character: line breaks, a tab, a terminal colour escape, delete, a bell, a C1 control
# (U+0085 NEXT LINE) and NUL.
_CONTROL_NAMES = (
    "new\nline.xlsx",
    "tab\t.xlsx",
    "cr\r.xlsx",
    "esc\x1b[31m.xlsx",
    "del\x7f.xlsx",
    "bell\x07.xlsx",
    "c1\x85.xlsx",
    "nul\x00.xlsx",
)
# A format character (U+202E RIGHT-TO-LEFT OVERRIDE, which shows "a\u202eslx.xlsx" as "axslx.xls") and a lone surrogate
# (half of a UTF-16 pair, which no file system can store on its own).
_FORMAT_AND_SURROGATE_NAMES = ("a\u202eslx.xlsx", "x\ud800.xlsx")
_REFUSED_CATEGORIES = frozenset({"Cc", "Cf", "Cs"})
_REFUSED_KINDS = "control, format or surrogate character"
_FIRST = 0

# One valid input per scenario, without the scenario tag (each scenario's own tool fills it in).
_SAMPLES: dict[str, dict[str, object]] = {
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
# $1M in at a $1M pre-money with a 25% pre-money pool target and a $250k SAFE at a 50% discount: the pooled price is
# exactly zero, so the round has no price (the same case as test_round_pool.py).
_NO_PRICE_ROUND: dict[str, object] = {
    **ROUND_EXAMPLE,
    "pre_money": "1000000",
    "investment": "1000000",
    "target_pool_percent": "25",
    "pool_timing": "pre_money",
    "instruments": [{"kind": "safe", "purchase_amount": "250000", "discount_percent": "50"}],
}
_NO_ANSWER = "no answer for these inputs"
_CHECK = "Check it yourself. "
_FLAGS = "What each flag means. "
_FLAG_ITEM = "- "
# How much of a server's instructions Claude Code shows: by default now, and in older releases.
_INSTRUCTIONS_SHOWN = 4096
_INSTRUCTIONS_SHOWN_BY_OLDER_CLIENTS = 2048
_TAGGED_INVESTOR = {"scenario": "investor", **_SAMPLES["investor"]}


def _expected(scenario: str, sample: dict[str, object]) -> str:
    return compute(_INPUT_MODELS[scenario].model_validate(sample)).model_dump_json(indent=2)


def _text(result: Any) -> str:
    """The result's JSON text: the first of a scenario tool's texts (then What each flag means when the result raises
    a flag, and Check it yourself last), or a refusal's or the workbook tool's one text."""
    texts = [block.text for block in result.content]
    assert len(texts) == 1 or (len(texts) == 2 and texts[1].startswith(_CHECK)) or _flags_then_check(texts)
    assert isinstance(texts[0], str)
    return texts[0]


def _flags_then_check(texts: list[str]) -> bool:
    return len(texts) == 3 and texts[1].startswith(_FLAGS) and texts[2].startswith(_CHECK)


def _check(result: Any) -> str:
    """A scenario tool's last text, Check it yourself: its second, or its third after What each flag means."""
    texts = [block.text for block in result.content]
    assert len(texts) == 2 or _flags_then_check(texts)
    text = texts[-1]
    assert isinstance(text, str) and text.startswith(_CHECK)
    return text


def _flag_words(result: Any) -> list[tuple[str, str]]:
    """Each flag code and its words from a scenario tool's What each flag means text, in order; none when the tool
    sent no such text (two texts in all)."""
    texts = [block.text for block in result.content]
    if len(texts) == 2:
        assert texts[1].startswith(_CHECK)
        return []
    assert _flags_then_check(texts)
    heading, *lines = texts[1].split("\n")
    assert heading == mcp_server._FLAGS_HEADING
    assert lines and all(line.startswith(_FLAG_ITEM) for line in lines), lines
    pairs: list[tuple[str, str]] = []
    for line in lines:
        code, words = line.removeprefix(_FLAG_ITEM).split(": ", 1)
        pairs.append((code, words))
    return pairs


async def _tools(server: Any) -> list[Any]:
    async with memory.create_connected_server_and_client_session(server._mcp_server) as session:
        tools = (await session.list_tools()).tools
    assert isinstance(tools, list)
    return tools


async def _call(server: Any, name: str, arguments: dict[str, object]) -> Any:
    async with memory.create_connected_server_and_client_session(server._mcp_server) as session:
        return await session.call_tool(name, arguments)


async def _write(folder: Path, file_name: str, inputs: dict[str, object] = _TAGGED_INVESTOR) -> Any:
    return await _call(mcp_server.build_server(folder), _WORKBOOK_TOOL, {"inputs": inputs, "file_name": file_name})


async def test_one_read_only_tool_per_scenario_and_no_workbook_tool_without_a_folder() -> None:
    tools = await _tools(mcp_server.build_server())

    assert sorted(tool.name for tool in tools) == sorted(f"equity_{scenario}" for scenario in _INPUT_MODELS)
    assert len(tools) == len(_SAMPLES) == 21
    for tool in tools:
        assert tool.annotations.readOnlyHint is True
        assert tool.annotations.openWorldHint is False
        assert tool.inputSchema["required"] == ["inputs"]


# The four safety hints each scenario tool is declared with: it reads nothing outside its inputs and writes nothing.
_SCENARIO_HINTS = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
_HINT_NAMES = tuple(_SCENARIO_HINTS)


def _registered_description(scenario: str) -> str:
    """A scenario tool's description as the registry composes it: its ``_SCENARIOS`` text, the result note for its
    scenario, then the advice on digits, each after a blank line."""
    _, _, what = mcp_server._SCENARIOS[scenario]
    return f"{what}\n\n{mcp_server._RESULT_NOTE.format(scenario=scenario)}\n\n{mcp_server._DIGITS_ADVICE}"


def _literal(node: ast.expr | None) -> object:
    """The value of a literal in the source (adjacent strings are one literal); a ``TypeError`` for anything worked
    out when the code runs, such as a name, an f-string or a call."""
    assert node is not None
    if not isinstance(node, ast.Constant):
        raise TypeError(f"not a literal: {ast.unparse(node)}")
    return node.value


def _declarations() -> list[ast.Call]:
    """The ``server.add_tool`` calls in ``mcp_server._add_scenario_tools``, in the order they are written: everything
    the function does after its docstring, so a loop or a computed call there fails the checks below."""
    tree = ast.parse(Path(mcp_server.__file__).read_text(encoding="utf-8"))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    (function,) = (node for node in functions if node.name == "_add_scenario_tools")
    docstring, *statements = function.body
    assert isinstance(docstring, ast.Expr) and isinstance(_literal(docstring.value), str)
    calls: list[ast.Call] = []
    for statement in statements:
        assert isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call), ast.unparse(statement)
        call = statement.value
        assert isinstance(call.func, ast.Attribute) and call.func.attr == "add_tool", ast.unparse(call.func)
        assert isinstance(call.func.value, ast.Name) and call.func.value.id == "server"
        calls.append(call)
    return calls


def _keywords(call: ast.Call) -> dict[str, ast.expr]:
    return {keyword.arg: keyword.value for keyword in call.keywords if keyword.arg is not None}


def test_every_scenario_has_one_literal_tool_declaration_that_matches_the_registry() -> None:
    """Each tool is written out in the source, so a reader that never starts the server (a code scanner) sees it as a
    client lists it: name, title and description string literals, the scenario's own input model, the four safety
    hints as literals. One declaration per scenario, in the registry's order (``_SCENARIOS``, and the command's
    ``_INPUT_MODELS``, which hold the same scenarios and models), each with exactly its registry entry's name, title,
    model and description: a scenario without its declaration, or a declaration that drifts from it, fails here."""
    calls = _declarations()
    registry = list(mcp_server._SCENARIOS)

    assert registry == list(_INPUT_MODELS)
    assert {model for model, _, _ in mcp_server._SCENARIOS.values()} == set(get_args(ScenarioInput))
    assert len(calls) == len(registry)
    for scenario, call in zip(registry, calls, strict=True):
        model, title, _ = mcp_server._SCENARIOS[scenario]
        keywords = _keywords(call)
        assert sorted(keywords) == ["annotations", "description", "name", "structured_output", "title"], scenario
        ((tool_function,),) = [call.args]
        assert isinstance(tool_function, ast.Call) and ast.unparse(tool_function.func) == "_scenario_tool"
        ((given_model,),) = [tool_function.args]
        assert isinstance(given_model, ast.Name) and given_model.id == model.__name__, scenario
        assert _INPUT_MODELS[scenario] is model
        assert _literal(keywords["name"]) == f"equity_{scenario}"
        assert _literal(keywords["title"]) == title
        assert _literal(keywords["description"]) == _registered_description(scenario)
        assert _literal(keywords["structured_output"]) is False
        hints = keywords["annotations"]
        assert isinstance(hints, ast.Call) and ast.unparse(hints.func) == "ToolAnnotations" and not hints.args
        assert {keyword.arg: _literal(keyword.value) for keyword in hints.keywords} == _SCENARIO_HINTS, scenario


async def test_each_listed_tool_is_its_registry_entry_with_all_four_safety_hints() -> None:
    """What a client lists, in order: each scenario tool's name, title, description and input schema are the ones its
    ``_SCENARIOS`` entry gives, and its four safety hints say read-only, not destructive, idempotent, closed world."""
    tools = await _tools(mcp_server.build_server())

    assert [tool.name for tool in tools] == [f"equity_{scenario}" for scenario in mcp_server._SCENARIOS]
    for tool, (scenario, (model, title, _)) in zip(tools, mcp_server._SCENARIOS.items(), strict=True):
        reference = tools_base.Tool.from_function(mcp_server._scenario_tool(model), structured_output=False)
        assert tool.title == title
        assert tool.description == _registered_description(scenario)
        assert tool.inputSchema == reference.parameters, scenario
        assert {name: getattr(tool.annotations, name) for name in _HINT_NAMES} == _SCENARIO_HINTS, scenario


async def test_every_tool_the_workbook_one_included_gives_all_four_safety_hints(tmp_path: Path) -> None:
    """No hint is left for a client to guess: the workbook tool writes a new file (not read-only, not idempotent) but
    never changes or deletes one (not destructive) and reaches nothing outside its folder (closed world)."""
    tools = {tool.name: tool for tool in await _tools(mcp_server.build_server(tmp_path / "out"))}

    assert len(tools) == len(_SAMPLES) + 1
    for tool in tools.values():
        assert all(getattr(tool.annotations, name) is not None for name in _HINT_NAMES), tool.name
    workbook = tools[_WORKBOOK_TOOL].annotations
    assert {name: getattr(workbook, name) for name in _HINT_NAMES} == {
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": False,
    }


@pytest.mark.parametrize("scenario", sorted(_SAMPLES))
async def test_each_tool_returns_the_scenario_result_as_json(scenario: str) -> None:
    result = await _call(mcp_server.build_server(), f"equity_{scenario}", {"inputs": _SAMPLES[scenario]})

    assert result.isError is False
    assert _text(result) == _expected(scenario, _SAMPLES[scenario])
    assert json.loads(_text(result))["scenario"] == scenario


@pytest.mark.parametrize("scenario", sorted(_SAMPLES))
async def test_each_tools_check_it_yourself_command_prints_the_tools_own_figures(scenario: str) -> None:
    """The command the second text gives, run, prints the report of the tool's result, and with --json the tool's
    first text itself: the figures an answer quotes from the tool are the ones the founder sees when they run it."""
    result = await _call(mcp_server.build_server(), f"equity_{scenario}", {"inputs": _SAMPLES[scenario]})
    command = next(line for line in _check(result).splitlines() if line.startswith("equity_calculator "))
    argv = shlex.split(command)[1:]

    assert argv[:2] == [scenario, "--inputs"]
    assert await run([*argv, "--json"]) == _text(result)
    assert await run(argv) == render_sheet(
        sheet_for(compute(_INPUT_MODELS[scenario].model_validate(_SAMPLES[scenario])))
    )


async def test_check_it_yourself_links_the_playground_tab_only_where_its_form_takes_the_inputs() -> None:
    server = mcp_server.build_server()
    round_check = _check(await _call(server, "equity_round", {"inputs": _SAMPLES["round"]}))
    investor_check = _check(await _call(server, "equity_investor", {"inputs": _SAMPLES["investor"]}))
    # Company FA's split has a departure, which the founders tab has no place for.
    split_check = _check(await _call(server, "equity_founder_split", {"inputs": FOUNDER_SPLIT_FA}))

    last = round_check.splitlines()[-1]
    assert last.startswith(
        'The browser playground\'s "SAFEs in a priced round" tab opens from this link with exactly these inputs, '
        "every other field empty or at its default: https://bwl1289.github.io/founder-deal-skills/playground/#safes?inputs="
    )
    assert f"equity_calculator {__version__} worked this result" in round_check
    assert "playground" not in investor_check
    assert "playground" not in split_check


def _flag_codes(scenario: str) -> frozenset[str]:
    """The codes a scenario's result may hold in its ``flags`` (its schema's flag Literal); none when the result has no
    ``flags``."""
    result = compute(_INPUT_MODELS[scenario].model_validate(_SAMPLES[scenario]))
    field = type(result).model_fields.get("flags")
    if field is None:
        return frozenset()
    item, _ = get_args(field.annotation)  # tuple[<the flag Literal>, ...]
    return frozenset(get_args(item))


_FLAGGED = {scenario: codes for scenario in sorted(_SAMPLES) if (codes := _flag_codes(scenario))}
_EVERY_CODE = [(scenario, code) for scenario, codes in _FLAGGED.items() for code in sorted(codes)]
# The paid live run of 2026-12-07 (plugin 0.6.3): a $3M seed at a $12M pre-money, 8,000,000 founder shares, a 10% pool
# on the post-money made in the pre-money. Its answer gave pool_in_pre_money_lowers_price as a code only, saying it
# could not read the flag's wording.
_LIVE_RUN_DEAL: dict[str, object] = {
    "investment": "3000000",
    "pre_money": "12000000",
    "fully_diluted_shares": 8_000_000,
    "unissued_pool_shares": 0,
    "target_pool_percent": "10",
    "pool_timing": "pre_money",
    "holder_shares": 8_000_000,
}
_LIVE_RUN_POOL: dict[str, object] = {key: value for key, value in _LIVE_RUN_DEAL.items() if key != "holder_shares"}


def _raising(scenario: str, code: str) -> Any:
    """The scenario's sample result made to raise ``code`` alone: at the top, and in the first path's or sheet's own
    ``flags`` where the result keeps them per path or per sheet (the report reads which ones hold it)."""
    result = compute(_INPUT_MODELS[scenario].model_validate(_SAMPLES[scenario]))
    update: dict[str, object] = {"flags": (code,)}
    for nested in ("paths", "sheets"):
        items = getattr(result, nested, None)
        if items:
            update[nested] = (items[0].model_copy(update={"flags": (code,)}), *items[1:])
    return result.model_copy(update=update)


def _report_line(printed: str, code: str, words: str) -> list[str]:
    """The printed report's lines that show ``code`` with ``words`` as their last column."""
    return [line for line in printed.splitlines() if code in line and line.endswith(f"  {words}")]


def test_the_fourteen_scenarios_that_return_flags_are_the_ones_whose_results_carry_them() -> None:
    """A new scenario with flags joins the checks below by itself; this list says which ones they reach."""
    assert set(_FLAGGED) == {
        "acquisition_proceeds",
        "board_check",
        "cap_table_check",
        "deal_check",
        "dilution_paths",
        "founder_split",
        "instrument_compare",
        "market_sizing",
        "metrics_check",
        "option_grant_check",
        "pool_plan",
        "raise_pipeline",
        "runway_plan",
        "term_sheet_compare",
    }


@pytest.mark.parametrize(("scenario", "code"), _EVERY_CODE, ids=[f"{s}:{c}" for s, c in _EVERY_CODE])
async def test_every_flag_code_a_scenario_can_raise_comes_with_the_reports_words(
    scenario: str, code: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Whatever code a result raises, the tool's What each flag means text gives it, with words that are not empty
    and are exactly the ones the printed report shows beside the code: one source, the report's flag line."""
    raised = _raising(scenario, code)
    monkeypatch.setattr(mcp_server, "compute", lambda _: raised)
    result = await _call(mcp_server.build_server(), f"equity_{scenario}", {"inputs": _SAMPLES[scenario]})

    ((given, words),) = _flag_words(result)
    assert given == code
    assert words.strip() and words == words.strip()
    assert flag_meanings(raised) == ((code, words),)
    assert len(_report_line(render_sheet(sheet_for(raised)), code, words)) == 1


@pytest.mark.parametrize("scenario", sorted(_SAMPLES))
async def test_each_tools_flag_words_are_what_its_check_it_yourself_command_prints(scenario: str) -> None:
    """Each flag in the JSON's ``flags``, in its order, comes with the words the command the last text gives prints
    beside it; a result with no flag raised has no such text, only the JSON and Check it yourself."""
    result = await _call(mcp_server.build_server(), f"equity_{scenario}", {"inputs": _SAMPLES[scenario]})
    raised = json.loads(_text(result)).get("flags", [])
    words = _flag_words(result)
    command = next(line for line in _check(result).splitlines() if line.startswith("equity_calculator "))
    printed = await run(shlex.split(command)[1:])

    assert [code for code, _ in words] == raised
    assert len(result.content) == (3 if raised else 2)
    for code, text in words:
        assert text.strip()
        assert len(_report_line(printed, code, text)) == 1, (code, text)


def test_the_samples_raise_a_flag_in_every_scenario_that_has_flags_but_the_founder_split() -> None:
    """So the check above reaches the tool's flag text for thirteen scenarios; Company FA's split raises none."""
    quiet = [
        scenario
        for scenario in _FLAGGED
        if not compute(_INPUT_MODELS[scenario].model_validate(_SAMPLES[scenario])).flags
    ]

    assert quiet == ["founder_split"]


async def test_the_live_runs_deal_check_flag_comes_with_its_meaning_and_its_pool_call_with_none() -> None:
    """The live run's two calls again: the deal check now gives pool_in_pre_money_lowers_price with the report's words
    (the README's report shows the same line), and the pool call, which has no flags, still returns two texts."""
    server = mcp_server.build_server()
    deal = await _call(server, "equity_deal_check", {"inputs": _LIVE_RUN_DEAL})
    pool = await _call(server, "equity_pool", {"inputs": _LIVE_RUN_POOL})

    assert _flag_words(deal) == [
        (
            "pool_in_pre_money_lowers_price",
            "The new pool is paid for out of the pre-money, so the effective pre-money and the price per share are "
            "below the headline; a VC prices it this way",
        )
    ]
    assert len(pool.content) == 2 and _flag_words(pool) == []


def test_the_pipelines_runway_flags_are_always_among_its_own_flags() -> None:
    """A raise pipeline keeps its runway plan's flags under ``timing``, a plan with no raise and no milestone, which
    can raise only the two codes the pipeline raises as its own: so each has words in the pipeline's report."""
    runway = _SAMPLES["raise_pipeline"]["runway"]
    assert isinstance(runway, dict)
    never_runs_out = {**runway, "phases": [{"from_month": 1, "gross_burn": "10", "revenue": "20"}]}
    for sample in (_SAMPLES["raise_pipeline"], {**_SAMPLES["raise_pipeline"], "runway": never_runs_out}):
        result = compute(_INPUT_MODELS["raise_pipeline"].model_validate(sample))
        assert isinstance(result, RaisePipelineResult) and result.timing is not None
        assert set(result.timing.runway_flags) <= set(result.flags)


async def test_the_instructions_ask_for_a_check_it_yourself_part_that_adds_no_figure() -> None:
    async with memory.create_connected_server_and_client_session(mcp_server.build_server()._mcp_server) as session:
        instructions = (await session.initialize()).instructions

    assert instructions is not None
    assert "End an answer that uses a tool's figures with a short Check it yourself part" in instructions
    assert "the part adds no figure, and never one the tool did not print" in instructions
    assert "never say a flag's meaning could not be read" in instructions


def test_the_instructions_fit_a_clients_cap_and_ask_for_check_it_yourself_within_the_older_cut() -> None:
    """Claude Code shows a server's instructions up to 4,096 characters by default, and older releases cut them at
    2,048: the whole text fits the first, and the Check it yourself rule ends inside the second."""
    rule_end = mcp_server._INSTRUCTIONS.index("never one the tool did not print.") + len(
        "never one the tool did not print."
    )
    flag_rule_end = mcp_server._INSTRUCTIONS.index("could not be read.") + len("could not be read.")

    assert len(mcp_server._INSTRUCTIONS) <= _INSTRUCTIONS_SHOWN
    assert rule_end <= _INSTRUCTIONS_SHOWN_BY_OLDER_CLIENTS
    assert flag_rule_end <= _INSTRUCTIONS_SHOWN_BY_OLDER_CLIENTS


async def test_the_comparison_tool_schema_names_both_options_the_next_rounds_and_the_exits() -> None:
    """The tool's input schema carries every field of both options and of the no-next-round mode; with no next round
    the tool runs that mode, and a conversion month given with no next round is a tool error naming it."""
    tools = await _tools(mcp_server.build_server())
    tool = next(tool for tool in tools if tool.name == "equity_instrument_compare")
    schema = json.dumps(tool.inputSchema)

    fields = (
        "priced_pre_money",
        "priced_preference",
        "note_valuation_cap",
        "next_rounds",
        "exit_amounts",
        "note_owed_months",
        "note_maturity_conversion_valuation",
        "note_change_of_control_multiple",
        "note_change_of_control_at_cap",
        "note_months_to_exit",
    )
    for field in fields:
        assert f'"{field}"' in schema, field
    assert "never a pick" in (tool.title or "")
    assert "mode no_next_round" in (tool.description or "")
    assert "The result opens with summary" in (tool.description or "")
    without = {key: value for key, value in COMPARE_BU.items() if key != "next_rounds"}
    refused = await _call(mcp_server.build_server(), "equity_instrument_compare", {"inputs": without})
    assert refused.isError is True
    assert "no_next_round_given: note_months_to_conversion" in _text(refused)
    only_round = await _call(mcp_server.build_server(), "equity_instrument_compare", {"inputs": COMPARE_DX})
    assert only_round.isError is False
    assert _text(only_round) == _expected("instrument_compare", COMPARE_DX)
    assert json.loads(_text(only_round))["mode"] == "no_next_round"


async def test_the_cap_table_tool_schema_names_its_fields_and_a_percent_with_no_basis_is_a_tool_error() -> None:
    """The tool's input schema carries the table's fields; a stated percent sent with no basis is refused naming it."""
    tools = await _tools(mcp_server.build_server())
    tool = next(tool for tool in tools if tool.name == "equity_cap_table_check")
    schema = json.dumps(tool.inputSchema)

    fields = ("classes", "holders", "holder_lines", "stated_percent_basis", "conversion_preview", "planned_rounds")
    for field in fields:
        assert f'"{field}"' in schema, field
    assert "must not repeat it" in (tool.description or "")
    without = {key: value for key, value in CAP_TABLE_CQ.items() if key != "stated_percent_basis"}
    refused = await _call(mcp_server.build_server(), "equity_cap_table_check", {"inputs": without})
    assert refused.isError is True
    assert "stated_percent_basis" in _text(refused)


async def test_the_founder_split_tool_schema_names_its_fields_and_a_trigger_answer_is_never_assumed() -> None:
    """The tool's input schema carries the split's fields. A departed founder's double trigger at or after the change
    of control needs the founders' answer: left out, the call is a tool error naming it, never read as no; sent as the
    text "true", it is a tool error too, never read as yes (the field takes a JSON true or false only)."""
    tools = await _tools(mcp_server.build_server())
    tool = next(tool for tool in tools if tool.name == "equity_founder_split")
    schema = json.dumps(tool.inputSchema)

    fields = (
        "founders",
        "founder_shares",
        "fully_diluted_shares",
        "reserve_percent_of_fully_diluted",
        "reserve_shares",
        "as_of_month",
        "change_of_control_month",
        "departed_founder",
        "departure_month",
        "departure_counts_as_trigger",
    )
    for field in fields:
        assert f'"{field}"' in schema, field
    assert "never a pick" in (tool.title or "")
    assert "departure_counts_as_trigger (true or false)" in (tool.description or "")
    given = await _call(mcp_server.build_server(), "equity_founder_split", {"inputs": FOUNDER_SPLIT_FC})
    assert given.isError is False
    assert _text(given) == _expected("founder_split", FOUNDER_SPLIT_FC)
    without = {key: value for key, value in FOUNDER_SPLIT_FC.items() if key != "departure_counts_as_trigger"}
    missing = await _call(mcp_server.build_server(), "equity_founder_split", {"inputs": without})
    assert missing.isError is True
    assert "departure_trigger_missing" in _text(missing)
    as_text = await _call(
        mcp_server.build_server(),
        "equity_founder_split",
        {"inputs": {**FOUNDER_SPLIT_FC, "departure_counts_as_trigger": "true"}},
    )
    assert as_text.isError is True
    assert "departure_counts_as_trigger" in _text(as_text)


async def test_the_acquisition_tool_names_its_choices_refuses_safes_and_matches_the_command() -> None:
    """The tool's input schema carries the LOI's fields and the escrow convention's and the carve-out's choices; an
    outstanding SAFE or note is a tool error whose refusal opens with its code; and the tool's text is exactly what the
    command prints with --json for the same LOI."""
    tools = await _tools(mcp_server.build_server())
    tool = next(tool for tool in tools if tool.name == "equity_acquisition_proceeds")
    schema = json.dumps(tool.inputSchema)

    for field in ("headline_price", "escrow_allocation", "earn_out_basis", "carve_out_source", "series", "options"):
        assert f'"{field}"' in schema, field
    for choice in ("contingent_consideration", "pro_rata_withheld", "from_price", "on_top"):
        assert f'"{choice}"' in schema, choice
    refused = await _call(
        mcp_server.build_server(),
        "equity_acquisition_proceeds",
        {"inputs": {**ACQUISITION_BARE, "outstanding_safes_and_notes": 2}},
    )
    assert refused.isError is True
    assert "Value error, safes_or_notes_outstanding: 2 SAFE(s) or note(s) are still outstanding" in _text(refused)
    given = await _call(mcp_server.build_server(), "equity_acquisition_proceeds", {"inputs": ACQUISITION_XB})
    printed = await run([*shlex.split(XB_COMMAND)[1:], "--json"])
    assert given.isError is False
    assert _text(given) == printed


@pytest.mark.parametrize(("segment", "flagged"), [({}, True), ({"price_period_months": 12}, False)])
async def test_the_market_tool_flags_a_price_period_left_out(segment: dict[str, object], flagged: bool) -> None:
    """The tool reads a left-out price period as the yearly default and says so; an explicit 12 is the founder's."""
    inputs = {"segments": [{"customers": "1000", "price": "400", **segment}]}
    result = await _call(mcp_server.build_server(), "equity_market_sizing", {"inputs": inputs})

    answer = json.loads(_text(result))
    assert ("price_period_defaulted" in answer["flags"]) is flagged
    assert answer["segments"][0]["price_period_given"] is not flagged


async def test_the_market_tools_echoed_inputs_fed_back_keep_the_price_period_flag() -> None:
    """The echo shows a left-out price period as null, so a second call (or the workbook tool) built from it is still
    flagged, never silently given 12."""
    server = mcp_server.build_server()
    first = json.loads(
        _text(
            await _call(
                server, "equity_market_sizing", {"inputs": {"segments": [{"customers": "1000", "price": "400"}]}}
            )
        )
    )
    again = json.loads(_text(await _call(server, "equity_market_sizing", {"inputs": first["inputs"]})))

    assert first["inputs"]["segments"][0]["price_period_months"] is None
    assert "price_period_defaulted" in first["flags"] and again["flags"] == first["flags"]
    assert again["segments"][0]["price_period_given"] is False


async def test_the_metrics_tool_reads_a_zero_sent_as_text_with_its_places() -> None:
    """A document's "0.0%" churn sent as the text "0.0" is one place: against 0.4% it is no rounding, and the echo
    keeps "0.0", so a second call built from it gives the same row."""
    server = mcp_server.build_server()
    inputs = {"period_months": 1, "starting_recurring": "100000", "churned_recurring": "400"}
    inputs |= {"stated_churn_percent": "0.0", "stated_churn_basis": "gross_revenue"}
    first = json.loads(_text(await _call(server, "equity_metrics_check", {"inputs": inputs})))
    again = json.loads(_text(await _call(server, "equity_metrics_check", {"inputs": first["inputs"]})))

    assert first["inputs"]["stated_churn_percent"] == "0.0"
    assert first["checks"][0]["within_rounding"] is False
    assert "consistent_beyond_rounding" in first["flags"]
    assert again["checks"] == first["checks"]


@pytest.mark.parametrize(("typed", "verdict", "within"), [("12", "consistent", True), ("12.0", "mismatch", False)])
async def test_the_metrics_tool_holds_a_figure_sent_as_text_that_is_the_computed_one_rounded(
    typed: str, verdict: str, within: bool
) -> None:
    """A payback of 12.40 months: "12" sent as text is it rounded to no places, so it holds although 0.4 months is
    past 2% of 12.4; "12.0" claims a place it does not round to, so it is a mismatch. The echo keeps the places."""
    server = mcp_server.build_server()
    inputs = {"period_months": 1, "starting_recurring": "0", "new_recurring": "10", "sales_marketing_spend": "124"}
    inputs |= {"gross_margin_percent": "100", "stated_cac_payback_months": typed}
    answer = json.loads(_text(await _call(server, "equity_metrics_check", {"inputs": inputs})))

    assert answer["inputs"]["stated_cac_payback_months"] == typed
    assert (answer["checks"][0]["verdict"], answer["checks"][0]["within_rounding"]) == (verdict, within)
    assert answer["verdict"] == verdict
    assert "consistent_beyond_rounding" not in answer["flags"]


async def test_the_metrics_tool_schema_says_to_send_each_rounded_figure_as_text() -> None:
    """The nine stated percent, months and multiple fields say, in the tool's own input schema, to send text with the
    document's places (a JSON number drops or adds one); the three money fields keep the tolerance alone and say
    nothing."""
    tools = {tool.name: tool for tool in await _tools(mcp_server.build_server())}
    fields = tools["equity_metrics_check"].inputSchema["$defs"]["MetricsCheckInput"]["properties"]
    written = (
        "stated_nrr_percent",
        "stated_grr_percent",
        "stated_churn_percent",
        "stated_cac_payback_months",
        "stated_burn_multiple",
        "stated_concentration_percent",
        "stated_ltv_to_cac",
        "stated_rule_of_40_percent",
        "stated_magic_number",
    )

    for name in written:
        assert "Send it as text with exactly the places the document writes" in fields[name]["description"], name
    assert "description" not in fields["stated_arr"]
    assert "description" not in fields["stated_cac"]
    assert "description" not in fields["stated_ltv"]


async def test_the_investor_tool_answers_what_the_cli_prints_with_json() -> None:
    printed = await run(["investor", "--equity-percent", "7", "--outcome-multiplier", "1.10", "--json"])
    result = await _call(mcp_server.build_server(), "equity_investor", {"inputs": _SAMPLES["investor"]})

    assert _text(result) == printed.rstrip("\n")


async def test_a_tool_takes_its_own_scenario_tag_and_refuses_another() -> None:
    server = mcp_server.build_server()

    tagged = await _call(server, "equity_investor", {"inputs": _TAGGED_INVESTOR})
    wrong = await _call(server, "equity_investor", {"inputs": {**_SAMPLES["investor"], "scenario": "pool"}})

    assert tagged.isError is False
    assert _text(tagged) == _expected("investor", _SAMPLES["investor"])
    assert wrong.isError is True


@pytest.mark.parametrize(
    "inputs",
    [
        {"equity_percent": "7"},
        {**_SAMPLES["investor"], "unknown_field": "1"},
        {**_SAMPLES["investor"], "equity_percent": "-7"},
        {**_SAMPLES["investor"], "equity_percent": "1e4400"},
        {**_SAMPLES["investor"], "equity_percent": "seven"},
    ],
    ids=["missing", "unknown", "negative", "huge", "not-a-number"],
)
async def test_an_invalid_input_is_a_tool_error(inputs: dict[str, object]) -> None:
    result = await _call(mcp_server.build_server(), "equity_investor", {"inputs": inputs})

    assert result.isError is True


async def test_a_round_with_no_price_is_refused_with_the_reason() -> None:
    result = await _call(mcp_server.build_server(), "equity_round", {"inputs": _NO_PRICE_ROUND})

    assert result.isError is True
    assert _NO_ANSWER in _text(result)


async def test_the_workbook_tool_is_listed_with_its_folder_and_writes_one_sheet(tmp_path: Path) -> None:
    folder = tmp_path / "out"
    tools = {tool.name: tool for tool in await _tools(mcp_server.build_server(folder))}

    workbook = tools[_WORKBOOK_TOOL]
    assert len(tools) == len(_SAMPLES) + 1
    assert str(folder.resolve()) in workbook.description
    assert "written ONLY inside that folder" in workbook.description
    assert "temporary folder" in workbook.description
    assert "refused" in workbook.description
    assert workbook.annotations.readOnlyHint is False
    assert workbook.annotations.destructiveHint is False
    assert sorted(workbook.inputSchema["required"]) == ["file_name", "inputs"]

    result = await _write(folder, "round.xlsx", {"scenario": "round", **_SAMPLES["round"]})

    assert result.isError is False
    assert str(folder.resolve() / "round.xlsx") in _text(result)
    assert [path.name for path in folder.iterdir()] == ["round.xlsx"]
    assert len(load_workbook(folder / "round.xlsx").worksheets) == 1


async def test_the_workbook_tool_needs_the_scenario_tag(tmp_path: Path) -> None:
    folder = tmp_path / "out"

    result = await _write(folder, "a.xlsx", _SAMPLES["investor"])

    assert result.isError is True
    assert list(folder.iterdir()) == []


@pytest.mark.parametrize(
    "file_name",
    [
        "../a.xlsx",
        "sub/a.xlsx",
        "sub\\a.xlsx",
        "a.txt",
        "a.xlsx.txt",
        "",
        "..",
        ".xlsx",
        ".a.xlsx",
        "x" * 251 + ".xlsx",
    ],
)
async def test_the_workbook_tool_refuses_a_name_that_is_not_a_plain_file_in_the_folder(
    tmp_path: Path, file_name: str
) -> None:
    folder = tmp_path / "out"

    result = await _write(folder, file_name)

    assert result.isError is True
    assert list(folder.iterdir()) == []
    assert sorted(path.name for path in tmp_path.iterdir()) == ["out"]


@pytest.mark.parametrize("file_name", _CONTROL_NAMES + _FORMAT_AND_SURROGATE_NAMES)
async def test_the_workbook_tool_refuses_a_name_with_a_control_format_or_surrogate_character(
    tmp_path: Path, file_name: str
) -> None:
    folder = tmp_path / "out"

    result = await _write(folder, file_name)

    assert result.isError is True
    assert _REFUSED_KINDS in _text(result)
    assert not any(unicodedata.category(character) in _REFUSED_CATEGORIES for character in _text(result))
    assert list(folder.iterdir()) == []
    assert sorted(path.name for path in tmp_path.iterdir()) == ["out"]


async def test_the_workbook_tool_writes_a_name_with_printable_characters_beyond_ascii(tmp_path: Path) -> None:
    folder = tmp_path / "out"

    result = await _write(folder, "café ±.xlsx")

    assert result.isError is False
    assert [path.name for path in folder.iterdir()] == ["café ±.xlsx"]


async def test_the_workbook_tool_refuses_an_absolute_path(tmp_path: Path) -> None:
    folder = tmp_path / "out"
    target = tmp_path / "elsewhere.xlsx"

    result = await _write(folder, str(target))

    assert result.isError is True
    assert not target.exists()
    assert list(folder.iterdir()) == []


async def test_the_workbook_tool_never_overwrites_a_file(tmp_path: Path) -> None:
    folder = tmp_path / "out"
    first = await _write(folder, "a.xlsx")
    before = (folder / "a.xlsx").read_bytes()

    second = await _write(folder, "a.xlsx", {"scenario": "pool", **POOL_EXAMPLE})

    assert first.isError is False
    assert second.isError is True
    assert "already exists" in _text(second)
    assert (folder / "a.xlsx").read_bytes() == before


async def test_the_workbook_tool_never_follows_a_link_out_of_the_folder(tmp_path: Path) -> None:
    folder = tmp_path / "out"
    folder.mkdir()
    outside = tmp_path / "outside.xlsx"
    outside.write_bytes(b"keep")
    (folder / "link.xlsx").symlink_to(outside)
    (folder / "dangling.xlsx").symlink_to(tmp_path / "nowhere.xlsx")

    to_file = await _write(folder, "link.xlsx")
    to_nothing = await _write(folder, "dangling.xlsx")

    assert to_file.isError is True
    assert to_nothing.isError is True
    assert outside.read_bytes() == b"keep"
    assert not (tmp_path / "nowhere.xlsx").exists()


async def test_the_workbook_tool_writes_nothing_when_the_scenario_has_no_answer(tmp_path: Path) -> None:
    folder = tmp_path / "out"

    result = await _write(folder, "a.xlsx", {"scenario": "round", **_NO_PRICE_ROUND})

    assert result.isError is True
    assert _NO_ANSWER in _text(result)
    assert list(folder.iterdir()) == []


async def test_the_workbook_tool_writes_nothing_when_the_answer_is_too_large_for_a_workbook(tmp_path: Path) -> None:
    folder = tmp_path / "out"

    result = await _write(folder, "a.xlsx", {"scenario": "round", **sliver_round(SAFES_PAST_RANGE[_FIRST])})

    assert result.isError is True
    assert _NO_ANSWER in _text(result)
    assert OUT_OF_RANGE_REASON in _text(result)
    assert list(folder.iterdir()) == []
    assert sorted(path.name for path in tmp_path.iterdir()) == ["out"]


def test_an_output_folder_that_is_a_file_stops_the_server(tmp_path: Path) -> None:
    not_a_folder = tmp_path / "file"
    not_a_folder.write_text("x")

    with pytest.raises(SystemExit):
        mcp_server.build_server(not_a_folder)


@pytest.mark.parametrize(
    "command",
    [["-m", "equity_calculator.mcp_server"], ["-m", "equity_calculator", "mcp"]],
    ids=["script", "subcommand"],
)
async def test_one_round_trip_over_stdio_with_the_real_server(command: list[str], tmp_path: Path) -> None:
    """``equity_calculator_mcp`` (its module) and ``equity_calculator mcp`` serve the same tools and answers."""
    folder = tmp_path / "out"
    params = mcp.StdioServerParameters(
        command=sys.executable,
        args=[*command, "--output-dir", str(folder)],
        env=dict(os.environ),
    )

    with anyio.fail_after(_STDIO_TIMEOUT_S):
        async with stdio.stdio_client(params) as (read, write), mcp.ClientSession(read, write) as session:
            await session.initialize()
            names = sorted(tool.name for tool in (await session.list_tools()).tools)
            answer = await session.call_tool("equity_investor", {"inputs": _SAMPLES["investor"]})
            written = await session.call_tool(_WORKBOOK_TOOL, {"inputs": _TAGGED_INVESTOR, "file_name": "a.xlsx"})

    assert names == sorted([*(f"equity_{scenario}" for scenario in _INPUT_MODELS), _WORKBOOK_TOOL])
    assert answer.isError is False
    assert _text(answer) == _expected("investor", _SAMPLES["investor"])
    assert "equity_calculator investor --inputs '" in _check(answer)
    assert written.isError is False
    assert len(load_workbook(folder / "a.xlsx").worksheets) == 1


def _settings(server: Any) -> dict[str, Any]:
    settings = server.settings.model_dump(exclude={"lifespan"})
    assert isinstance(settings, dict)
    return settings


def _child_env(**extra: str) -> dict[str, str]:
    """The test's environment for a child Python, without warning filters or FASTMCP_* values from outside."""
    env = {
        key: value for key, value in os.environ.items() if key != "PYTHONWARNINGS" and not key.startswith("FASTMCP_")
    }
    env.update(extra)

    return env


def test_a_dotenv_file_and_fastmcp_variables_change_no_setting(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    clean_folder = tmp_path / "clean"
    clean_folder.mkdir()
    monkeypatch.chdir(clean_folder)
    clean = _settings(mcp_server.build_server())
    loaded_folder = tmp_path / "loaded"
    loaded_folder.mkdir()
    (loaded_folder / ".env").write_text("".join(f"{key}={value}\n" for key, value in _SDK_SETTINGS.items()))
    monkeypatch.chdir(loaded_folder)
    from_dotenv = _settings(mcp_server.build_server())
    for key, value in _SDK_SETTINGS.items():
        monkeypatch.setenv(key, value)
    from_both = _settings(mcp_server.build_server())

    assert clean["log_level"] == "WARNING"
    assert from_dotenv == clean
    assert from_both == clean


def test_the_settings_table_names_every_sdk_setting() -> None:
    from mcp.server.auth.settings import AuthSettings
    from mcp.server.fastmcp.server import Settings
    from mcp.server.transport_security import TransportSecuritySettings

    names = [key.removeprefix("FASTMCP_").lower().split("__") for key in _SDK_SETTINGS]

    assert {name[0] for name in names} == set(Settings.model_fields)
    for outer, model in (("auth", AuthSettings), ("transport_security", TransportSecuritySettings)):
        assert {name[1] for name in names if name[0] == outer} == set(model.model_fields)


def _write_settings(where: str, folder: Path, values: dict[str, str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(folder)
    if where == "dotenv":
        (folder / ".env").write_text("".join(f"{key}={value}\n" for key, value in values.items()))
    else:
        for key, value in values.items():
            monkeypatch.setenv(key, value)


@pytest.mark.parametrize("where", ["dotenv", "variable"])
@pytest.mark.parametrize("key", sorted({*_SDK_SETTINGS, *_OBJECT_SETTINGS} - set(_JSON_PARSED)))
def test_a_value_that_is_not_json_in_any_other_setting_changes_nothing(
    key: str, where: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    clean = _settings(mcp_server.build_server())
    folder = tmp_path / "loaded"
    folder.mkdir()
    _write_settings(where, folder, {key: _NOT_JSON}, monkeypatch)

    assert _settings(mcp_server.build_server()) == clean


@pytest.mark.parametrize("where", ["dotenv", "variable"])
@pytest.mark.parametrize("key", _JSON_PARSED)
def test_a_value_that_is_not_json_in_a_json_parsed_setting_stops_start_up(
    key: str, where: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pydantic_settings import SettingsError

    _write_settings(where, tmp_path, {key: _NOT_JSON}, monkeypatch)
    field = key.removeprefix("FASTMCP_").lower().split("__")[0]

    with pytest.raises(SettingsError, match=field):
        mcp_server.build_server()


@pytest.mark.parametrize("where", ["dotenv", "variable"])
@pytest.mark.parametrize("key", [spelling for key in _JSON_PARSED for spelling in (key.lower(), key.title())])
def test_the_sdk_reads_a_json_parsed_setting_in_any_letter_case(
    key: str, where: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pydantic_settings import SettingsError

    _write_settings(where, tmp_path, {key: _NOT_JSON}, monkeypatch)
    field = key.lower().removeprefix("fastmcp_").split("__")[0]

    with pytest.raises(SettingsError, match=field):
        mcp_server.build_server()


@pytest.mark.parametrize("where", ["dotenv", "variable"])
def test_an_empty_dependencies_value_stops_start_up(
    where: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pydantic_settings import SettingsError

    _write_settings(where, tmp_path, {_EMPTY_STOPS: ""}, monkeypatch)

    with pytest.raises(SettingsError, match="dependencies"):
        mcp_server.build_server()


@pytest.mark.parametrize("where", ["dotenv", "variable"])
@pytest.mark.parametrize("key", sorted({*_SDK_SETTINGS, *_OBJECT_SETTINGS} - {_EMPTY_STOPS}))
def test_an_empty_value_in_any_other_setting_changes_nothing(
    key: str, where: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    clean = _settings(mcp_server.build_server())
    folder = tmp_path / "loaded"
    folder.mkdir()
    _write_settings(where, folder, {key: ""}, monkeypatch)

    assert _settings(mcp_server.build_server()) == clean


@pytest.mark.parametrize("where", ["dotenv", "variable"])
@pytest.mark.parametrize("value", [_NOT_JSON, ""])
@pytest.mark.parametrize("key", _UNKNOWN_SETTINGS)
def test_a_name_the_sdk_has_no_setting_for_changes_nothing(
    key: str, value: str, where: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    clean = _settings(mcp_server.build_server())
    folder = tmp_path / "loaded"
    folder.mkdir()
    _write_settings(where, folder, {key: value}, monkeypatch)

    assert _settings(mcp_server.build_server()) == clean


def test_a_dotenv_file_the_server_may_not_read_stops_start_up(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    dotenv = tmp_path / ".env"
    dotenv.write_text("FASTMCP_PORT=9999\n")
    dotenv.chmod(_NO_PERMISSIONS)
    monkeypatch.chdir(tmp_path)
    if os.access(dotenv, os.R_OK):
        pytest.skip("this user can read a file with no read permission (root), so the case cannot be made")

    with pytest.raises(PermissionError):
        mcp_server.build_server()


def test_a_dotenv_file_that_is_not_text_in_the_system_encoding_stops_start_up(tmp_path: Path) -> None:
    (tmp_path / ".env").write_bytes(b"FASTMCP_PORT=\xff\xfe\n")

    finished = subprocess.run(
        [sys.executable, "-c", "from equity_calculator.mcp_server import build_server; build_server()"],
        cwd=tmp_path,
        env=_child_env(PYTHONUTF8="1"),
        capture_output=True,
        text=True,
        timeout=_STDIO_TIMEOUT_S,
        check=False,
    )

    assert finished.returncode != 0
    assert "UnicodeDecodeError" in finished.stderr


def test_a_leading_tilde_in_the_output_folder_is_expanded_from_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.chdir(tmp_path)

    tools = {tool.name: tool for tool in anyio.run(_tools, mcp_server.build_server(Path("~/books")))}

    assert (home / "books").is_dir()
    assert not (tmp_path / "~").exists()
    assert str((home / "books").resolve()) in tools[_WORKBOOK_TOOL].description


def test_making_the_server_silences_only_the_sdk_settings_warning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The SDK warns once per process, so a stand-in raises both warnings on every build.
    real_server = mcp_server.FastMCP
    settings_warning = mcp_server._settings_warning()

    def warning_server(*args: Any, **kwargs: Any) -> Any:
        warnings.warn(settings_warning("Field 'lifespan' has an incomplete definition: a stand-in"), stacklevel=2)
        warnings.warn("another warning", UserWarning, stacklevel=2)
        return real_server(*args, **kwargs)

    monkeypatch.setattr(mcp_server, "FastMCP", warning_server)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        filters_before = list(warnings.filters)
        mcp_server.build_server(tmp_path / "out")
        filters_after = list(warnings.filters)

    assert [str(warning.message) for warning in caught] == ["another warning"]
    assert filters_after == filters_before


def test_starting_the_real_server_prints_nothing_to_stderr(tmp_path: Path) -> None:
    finished = subprocess.run(
        [sys.executable, "-m", "equity_calculator.mcp_server", "--output-dir", str(tmp_path / "out")],
        cwd=tmp_path,
        env=_child_env(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=_STDIO_TIMEOUT_S,
        check=False,
    )

    assert finished.returncode == 0
    assert finished.stderr == ""
    assert finished.stdout == ""


@pytest.mark.parametrize(
    "start",
    ["import equity_calculator.mcp_server", "from equity_calculator.__main__ import main; main(['mcp'])"],
    ids=["script", "subcommand"],
)
def test_without_the_mcp_sdk_the_server_names_the_pinned_install_command(start: str) -> None:
    """The SDK is a dependency, so it is missing only from an environment changed by hand: either command then says
    how to put it back, with the pin the package declares."""
    dependencies = tomllib.loads(_PYPROJECT.read_text())["project"]["dependencies"]
    hide_the_sdk = f"import sys; sys.modules['mcp'] = None; {start}"

    finished = subprocess.run(
        [sys.executable, "-c", hide_the_sdk],
        env=_child_env(),
        capture_output=True,
        text=True,
        timeout=_STDIO_TIMEOUT_S,
        check=False,
    )

    assert [pin for pin in dependencies if pin.startswith("mcp")] == ["mcp==1.30.0"]
    assert finished.returncode == 1
    assert finished.stderr.strip() == "The equity calculator's MCP server needs the MCP SDK: pip install 'mcp==1.30.0'"


def test_the_mcp_sdk_is_a_dependency_and_the_mcp_extra_an_empty_alias() -> None:
    """Every install, the command line's included, gets the SDK, so `equity_calculator mcp` needs no extra; the `mcp`
    extra stays, empty, so install lines that name it (`equity_calculator[mcp]`) keep working."""
    project = tomllib.loads(_PYPROJECT.read_text())["project"]

    assert "mcp==1.30.0" in project["dependencies"]
    assert project["optional-dependencies"]["mcp"] == []
    assert project["scripts"]["equity_calculator_mcp"] == "equity_calculator.mcp_server:main"


class _StandInServer:
    """Records how it was made and run, in place of the real server, which would wait on stdin."""

    def __init__(self, calls: list[tuple[str, object]], output_dir: Path | None) -> None:
        self._calls = calls
        calls.append(("build", output_dir))

    def run(self, transport: str) -> None:
        # The real server starts its own event loop, so it must be run outside one.
        with pytest.raises(RuntimeError):
            asyncio.get_running_loop()
        self._calls.append(("run", transport))


def _stand_in(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, object]]:
    calls: list[tuple[str, object]] = []
    monkeypatch.setattr(mcp_server, "build_server", lambda output_dir=None: _StandInServer(calls, output_dir))
    return calls


@pytest.mark.parametrize("flags", [[], ["--output-dir", "books"]], ids=["no-folder", "folder"])
def test_the_mcp_subcommand_starts_the_server_the_script_starts(
    flags: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """``equity_calculator mcp`` reaches the same entry point as ``equity_calculator_mcp``, with the same flag, and
    serves over stdio; a stand-in server keeps the test from waiting on stdin."""
    calls = _stand_in(monkeypatch)
    main(["mcp", *flags])
    through_the_subcommand = list(calls)
    calls.clear()
    mcp_server.main(flags)

    folder = Path("books") if flags else None
    assert through_the_subcommand == [("build", folder), ("run", "stdio")]
    assert calls == through_the_subcommand


def test_the_command_s_help_lists_the_mcp_subcommand(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        _build_parser().parse_args(["--help"])
    text = " ".join(capsys.readouterr().out.split())

    assert stopped.value.code == 0
    assert "mcp Start the calculator's MCP server over stdio, one tool per scenario: the same server as " in text
    assert "equity_calculator_mcp" in text


def test_the_mcp_subcommand_s_help_names_the_server_s_flag(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = _stand_in(monkeypatch)
    with pytest.raises(SystemExit) as stopped:
        main(["mcp", "--help"])
    text = capsys.readouterr().out

    assert stopped.value.code == 0
    assert "usage: equity_calculator mcp [-h] [--output-dir OUTPUT_DIR]" in text
    assert calls == []


@pytest.mark.parametrize("flag", ["--json", "--xlsx=a.xlsx", "--equity-percent=7", "--inputs={}"])
def test_the_mcp_subcommand_takes_no_scenario_flag(
    flag: str, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The server prints no report: --json, --xlsx, a scenario's flags and --inputs are refused before anything
    starts."""
    calls = _stand_in(monkeypatch)
    with pytest.raises(SystemExit) as stopped:
        main(["mcp", flag])

    assert stopped.value.code == 2
    assert f"unrecognized arguments: {flag}" in capsys.readouterr().err
    assert calls == []


async def test_run_refuses_the_mcp_subcommand_which_has_no_printout(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _stand_in(monkeypatch)
    with pytest.raises(SystemExit) as stopped:
        await run(["mcp"])

    assert stopped.value.code == "equity_calculator mcp starts the MCP server and prints no report: run it as a command"
    assert calls == []


def test_a_scenario_never_imports_the_mcp_sdk() -> None:
    """The SDK is installed with every install, but only ``mcp`` loads it: a scenario's command stays light."""
    scenario = (
        "import sys; from equity_calculator.__main__ import main; "
        "main(['investor', '--equity-percent', '7', '--outcome-multiplier', '1.10']); "
        "print(sorted(name for name in sys.modules if name == 'mcp' or name.startswith('mcp.')))"
    )

    finished = subprocess.run(
        [sys.executable, "-c", scenario],
        env=_child_env(),
        capture_output=True,
        text=True,
        timeout=_STDIO_TIMEOUT_S,
        check=False,
    )

    assert finished.returncode == 0, finished.stderr
    assert finished.stdout.splitlines()[-1] == "[]"


@pytest.mark.parametrize(("typed", "verdict", "within"), [("12", "consistent", True), ("12.0", "mismatch", False)])
async def test_the_deal_check_tool_holds_a_runway_sent_as_text_that_is_the_computed_one_rounded(
    typed: str, verdict: str, within: bool
) -> None:
    """(240k + 1M)/100k = 12.40 months: "12" sent as text is it rounded to no places, so it holds although 0.4 months
    is past 2% of 12.40; "12.0" claims a place it does not round to. The echo keeps the places, so a second call
    built from it gives the same rows."""
    server = mcp_server.build_server()
    inputs = {"investment": "1000000", "pre_money": "4000000", "cash_on_hand": "240000"}
    inputs |= {"planned_monthly_gross_burn": "100000", "stated_runway_months": typed}
    answer = json.loads(_text(await _call(server, "equity_deal_check", {"inputs": inputs})))
    again = json.loads(_text(await _call(server, "equity_deal_check", {"inputs": answer["inputs"]})))

    assert answer["inputs"]["stated_runway_months"] == typed
    assert (answer["checks"][0]["verdict"], answer["checks"][0]["within_rounding"]) == (verdict, within)
    assert answer["verdict"] == verdict
    assert again["checks"] == answer["checks"]


async def test_the_deal_check_tool_holds_a_percent_sold_sent_as_text_that_rounds_to_it() -> None:
    """1M at 5M pre is 16.6667% sold: "17" holds with no points tolerance (the rounding alone), "20" does not."""
    server = mcp_server.build_server()
    inputs = {"investment": "1000000", "pre_money": "5000000", "post_money": "6000000", "tolerance_points": "0"}
    held = json.loads(
        _text(await _call(server, "equity_deal_check", {"inputs": {**inputs, "stated_investor_percent": "17"}}))
    )
    missed = json.loads(
        _text(await _call(server, "equity_deal_check", {"inputs": {**inputs, "stated_investor_percent": "20"}}))
    )

    assert (held["checks"][-1]["verdict"], held["checks"][-1]["within_rounding"]) == ("consistent", True)
    assert (missed["checks"][-1]["verdict"], missed["checks"][-1]["within_rounding"]) == ("mismatch", False)
    assert held["checks"][0]["within_rounding"] is None


async def test_the_deal_check_tool_schema_says_to_send_each_rounded_figure_as_text() -> None:
    """The stated percents and runway say, in the tool's own input schema, to send text with the deck's places; the
    money fields keep the tolerance alone and say nothing."""
    tools = {tool.name: tool for tool in await _tools(mcp_server.build_server())}
    fields = tools["equity_deal_check"].inputSchema["$defs"]["DealCheckInput"]["properties"]

    for name in ("stated_investor_percent", "stated_holder_percent", "stated_runway_months"):
        assert "Send it as text with exactly the places the document writes" in fields[name]["description"], name
    for name in ("investment", "pre_money", "post_money"):
        assert "description" not in fields[name], name


async def test_the_runway_plan_tool_description_names_the_run_rate_the_milestone_type_and_any_instrument() -> None:
    """An agent reads the description before it builds a call: it named none of the run-rate, the milestone type or a
    raise as cash of any instrument, though the tool takes all three."""
    tools = await _tools(mcp_server.build_server())
    description = next(tool for tool in tools if tool.name == "equity_runway_plan").description or ""

    assert "revenue_run_rate, annualised, divided by 12 exactly" in description
    assert "a raise is cash of any instrument, a priced round, a SAFE or a note" in description
    assert "milestone_type self_funding" in description and "refuses months_to_raise" in description


@pytest.mark.parametrize(("typed", "verdict", "within"), [("12", "consistent", True), ("12.0", "mismatch", False)])
async def test_the_runway_plan_tool_holds_a_runway_sent_as_text_that_is_the_computed_one_rounded(
    typed: str, verdict: str, within: bool
) -> None:
    """$1.24M at $100k a month is 12.40 months: "12" sent as text is it rounded to no places, so it holds although 0.4
    months is past 2% of 12.40; "12.0" claims a place it does not round to. The echo keeps the places, so a second call
    built from it gives the same rows."""
    server = mcp_server.build_server()
    plan = {"name": "plan", "phases": [{"from_month": 1, "gross_burn": "100000"}]}
    inputs = {"cash_on_hand": "1240000", "cases": [plan], "stated_runway_months": typed}
    answer = json.loads(_text(await _call(server, "equity_runway_plan", {"inputs": inputs})))
    again = json.loads(_text(await _call(server, "equity_runway_plan", {"inputs": answer["inputs"]})))

    assert answer["inputs"]["stated_runway_months"] == typed
    assert (answer["checks"][0]["verdict"], answer["checks"][0]["within_rounding"]) == (verdict, within)
    assert answer["verdict"] == verdict
    assert again["checks"] == answer["checks"]


async def test_the_runway_plan_tool_keeps_a_raises_places_and_leaves_the_use_of_funds_to_the_tolerance() -> None:
    """A raise's runway from landing sent as "16" holds against 16.40 months, and echoes as "16"; its use-of-funds
    total has no rounding test."""
    server = mcp_server.build_server()
    plan = {"name": "plan", "phases": [{"from_month": 1, "gross_burn": "100000"}]}
    raised = {"amount": "1240000", "lands_month": 6, "stated_runway_months": "16", "stated_runway_from": "landing"}
    raised |= {"use_of_funds": [{"percent": "60"}, {"percent": "40"}]}
    answer = json.loads(
        _text(
            await _call(
                server,
                "equity_runway_plan",
                {"inputs": {"cash_on_hand": "1000000", "cases": [plan], "raises": [raised]}},
            )
        )
    )

    assert answer["inputs"]["raises"][0]["stated_runway_months"] == "16"
    assert [(row["key"], row["verdict"], row["within_rounding"]) for row in answer["checks"]] == [
        ("runway_months", "consistent", True),
        ("use_of_funds_total", "consistent", None),
    ]


async def test_the_runway_plan_tool_schema_says_to_send_each_stated_runway_as_text() -> None:
    """The no-raise and each raise's stated runway say, in the tool's own input schema, to send text with the places
    the founder writes; the money fields keep the tolerance alone and say nothing."""
    tools = {tool.name: tool for tool in await _tools(mcp_server.build_server())}
    defs = tools["equity_runway_plan"].inputSchema["$defs"]

    for model in ("RunwayPlanInput", "RaiseOption"):
        description = defs[model]["properties"]["stated_runway_months"]["description"]
        assert "Send it as text with exactly the places the document writes" in description, model
    assert "description" not in defs["RunwayPlanInput"]["properties"]["cash_on_hand"]
    assert "description" not in defs["RaiseOption"]["properties"]["amount"]
