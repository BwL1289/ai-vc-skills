"""The browser playground (docs/playground/) runs the calculator as it is in src, and prints what the command prints.

The page runs ``docs/playground/run_scenario.py`` in Pyodide on the copy of the package in
``docs/playground/equity_calculator.zip``. So the zip must hold src's modules byte for byte (a calculator change
without ``python scripts/build_playground_bundle.py`` fails here), and none of them may import the Excel library or
the MCP SDK, which Pyodide does not load. Run on CPython from the zip, with both libraries blocked, the page's entry
must print for each tab's made-up example exactly what that tab's command prints, and the trap tab's command must be
``examples/option-pool-shuffle.sh``'s. Every field the page shows must be a field of its scenario's model, read by the
same reader as its flag, and every row the result card shows must be a row of the report, with every founder's rows on
the founder split's card however the founders are edited. Where Node is installed, the page's own functions that pick
the card's rows and word a refusal are run too, and so is its reading of a Check it yourself link: for every tool call a
skill or an eval writes out whose text names a tab, the link opens that tab with exactly the call's inputs (none of
the made-up example's), and the form then prints the tool's report. The page loads Pyodide from one pinned CDN folder only, with a Subresource Integrity hash for each file, refuses a browser that would not
check the import map's hashes (``integrity-probe.mjs``, beside ``integrity-ok.mjs``, pinned to its own hash), allows
exactly the sources its policy lists, and uses the site's colours. Its one other script is GoatCounter's visit counter,
pinned to one version and its hash, which counts a fixed path, never anything after the # where a link's inputs ride;
the counter's two addresses are the only others the page names, and the site's main page has no counter.

Every answer carries its Check it yourself parts from the package's own ``reproduce``: the command, run, prints the
page's report, and the link the page makes from the answer's inputs opens the tab with exactly them and prints it again.
Every tab's result card, planned by the page's own ``cardPlan``, holds the run's inputs, the calculator's figures, the
not-advice line and the pack's name, and nothing else. The exit tab's made-up company is pinned figure by figure: at
its $465,000,000 sale the preferences take everything, and the founders' common stock takes home $0.00.

The browser itself is checked by ``scripts/playground_browser_check.py`` (opt-in: it needs Playwright and a browser).
"""

from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import json
import os
import re
import runpy
import shlex
import shutil
import subprocess
import sys
import zipfile
from collections.abc import Sequence
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Literal, get_args, get_origin
from urllib.parse import quote, urlsplit

import playground_browser_check
import pytest
from build_playground_bundle import BUNDLE, EXCLUDED, PACKAGE, ROOT, build, bundled_files, differences, main
from equity_calculator import __version__
from equity_calculator.__main__ import _INPUT_MODELS, _build_parser, run
from equity_calculator.layout import sheet_for
from equity_calculator.reproduce import (
    LINK_INPUTS,
    NOT_IN_PLAYGROUND,
    PLAYGROUND,
    PLAYGROUND_TABS,
    inputs_json,
    playground_tab_for,
)
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import ScenarioInput
from equity_calculator.schemas.equity_deal_check import FundsLine
from equity_calculator.schemas.equity_dilution_paths import FundingPath, PathRound, UnconvertedInstrument
from equity_calculator.schemas.equity_founder_split import Founder
from equity_calculator.schemas.equity_round import NoteTerms, SafeTerms
from equity_calculator.schemas.equity_term_sheet_compare import TermSheet
from equity_calculator.schemas.equity_waterfall import PreferredClass
from equity_calculator.text import render_sheet
from pydantic import BaseModel, ValidationError

_PLAYGROUND = ROOT / "docs" / "playground"
_PAGE = _PLAYGROUND / "index.html"
_SCRIPT = _PLAYGROUND / "playground.js"
_STYLES = _PLAYGROUND / "playground.css"
_ENTRY = _PLAYGROUND / "run_scenario.py"
_SPECS = json.loads((_PLAYGROUND / "scenarios.json").read_text(encoding="utf-8"))
_TABS = {tab["id"]: tab for tab in _SPECS["tabs"]}
_SITE = ROOT / "docs" / "index.html"
_EXAMPLE = ROOT / "examples" / "option-pool-shuffle.sh"
_PACKAGE_README = ROOT / "equity_calculator" / "README.md"
_FOUNDERS_EXAMPLE = "**A split inside a fully diluted target, with a departure (Company FA, made up).**"
# The founder split tab leaves the departure out: its founder number is read by a reader no field kind uses.
_DEPARTURE = ["--departed-founder", "3", "--departure-month", "15"]
_BLOCKED = ("openpyxl", "mcp")
_ITEM_MODELS: dict[str, type[BaseModel]] = {
    "safe": SafeTerms,
    "note": NoteTerms,
    # The note of the funding-paths and term-sheets tabs: its compounding starts "not given", as there it is never
    # assumed.
    "note_compounding_asked": NoteTerms,
    "funds_line": FundsLine,
    "series": PreferredClass,
    "path": FundingPath,
    "path_round": PathRound,
    "unconverted_safe": UnconvertedInstrument,
    "unconverted_note": UnconvertedInstrument,
    "sheet": TermSheet,
    "founder": Founder,
    # The exit tab's class: the waterfall's own defaults (1x, rank 1, non-participating) stand when left empty.
    "preferred_class": PreferredClass,
}
# A choice may start with this value, shown as "not given": it sends nothing, so the model's default (or its refusal of
# a missing answer) stands, as when the flag is left out.
_NOT_GIVEN = ""
_TEXT_KINDS = ("money", "decimal", "percent", "shares", "months", "count", "text")
_PYODIDE_VERSION = "314.0.8"
_CDN = f"https://cdn.jsdelivr.net/pyodide/v{_PYODIDE_VERSION}/full/"
_PINNED_FETCHES = ("pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json")
_PINNED_MODULES = ("pyodide.mjs", "pyodide.asm.mjs")
# The import map pins the probe to the hash of an empty file; the browser check serves it empty to stand in for a
# browser that ignores import-map hashes.
_PROBE = _PLAYGROUND / "integrity-probe.mjs"
_PROBE_KEY = "./integrity-probe.mjs"
# The probe's positive control: pinned to its own hash, so it loads in every browser.
_CONTROL = _PLAYGROUND / "integrity-ok.mjs"
_CONTROL_KEY = "./integrity-ok.mjs"
_EMPTY_SHA384 = "sha384-" + base64.b64encode(hashlib.sha384(b"").digest()).decode("ascii")
_SHA384 = re.compile(r"^sha384-[A-Za-z0-9+/]{64}$")
_IMPORT_MAP = re.compile(r'<script type="importmap">(.*?)</script>', re.DOTALL)
_PINS = re.compile(r'<script type="application/json" id="pyodide-pins">(.*?)</script>', re.DOTALL)
_CSP = re.compile(r'<meta\s+http-equiv="Content-Security-Policy"\s+content="([^"]+)"', re.DOTALL)
_URL = re.compile(r"https?://[^\s\"'`<>)]+")
_REPOSITORY = "https://github.com/BwL1289/founder-deal-skills"
_VARIABLE = re.compile(r"(--[\w-]+):\s*([^;]+);")
_DARK = "@media (prefers-color-scheme: dark)"
_CARD_LINE = "Exact arithmetic on your inputs, not advice."
# The pack's name alone, as plain text: no address, link or call to action.
_CARD_SOURCE = "founder-deal-skills"
# What the card may never say: an address, a link, a call to action or a score.
_PROMOTION = re.compile(r"https?:|www\.|\.io\b|github|powered by|\bstars?\b|\bfollow\b|\bscore\b", re.IGNORECASE)
_PLUGIN = ROOT / "skills" / ".claude-plugin" / "plugin.json"
# The formatter puts each attribute on its own line once the tag is longer than its line.
_CANONICAL = re.compile(r'<link\s+rel="canonical"\s+href="https://([^"]+?)/?"\s*/>')
_NOTHING_LEAVES = "Nothing you type leaves this page"
# GoatCounter's visit counter: its versioned script, pinned to the hash GoatCounter publishes for count.v5.js (equal to
# the sha384 of the file it serves), and the one address it sends a visit to.
_COUNTER_SCRIPT = "https://gc.zgo.at/count.v5.js"
_COUNTER_INTEGRITY = "sha384-atnOLvQb9t+jTSipvd75X2yginT4PjVbqDdlJAmxMm+wYElFmeR6EmLP5bYeoRVQ"
_COUNTER_ENDPOINT = "https://eugoinc.goatcounter.com/count"
_COUNTER_DISCLOSED = (
    "It counts visits with GoatCounter, with no cookies: the page's address without the inputs after the #, the page"
    " you came from and your screen's size."
)

# Run in a fresh interpreter: unpack the zip, block both libraries, run the entry on each form, report the modules.
_DRIVER = r"""
import importlib.abc, json, runpy, sys, zipfile
bundle, target, entry, forms = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
blocked = tuple(sys.argv[5].split(","))


class Blocked(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in blocked:
            raise ImportError(f"the playground imported {name}")
        return None


sys.meta_path.insert(0, Blocked())
zipfile.ZipFile(bundle).extractall(target)
sys.path.insert(0, target)
namespace = runpy.run_path(entry)
outputs = {name: json.loads(namespace["run"](json.dumps(form))) for name, form in forms.items()}
import equity_calculator

loaded = sorted(name for name in sys.modules if name.split(".")[0] in blocked)
print(json.dumps({"outputs": outputs, "package": equity_calculator.__file__, "loaded": loaded}))
"""


def _node(spec: dict[str, Any], value: Any) -> dict[str, Any]:
    """The form node the page sends for one field showing ``value``, as playground.js builds it."""
    kind = spec["kind"]
    if kind == "choice":
        return {"kind": kind, "value": spec["choices"][0][0] if value is None else value}
    if kind == "flag":
        return {"kind": kind, "value": bool(value)}
    if kind == "list":
        return {"kind": kind, "items": [_item(item) for item in value or []]}
    if kind == "values":
        return {
            "kind": kind,
            "of": spec["of"],
            "items": [{"kind": spec["of"], "text": str(item)} for item in value or []],
        }
    if kind == "object":
        fields = {field["name"]: _node(field, (value or {}).get(field["name"])) for field in spec["fields"]}
        return {"kind": kind, "fields": fields}
    return {"kind": kind, "text": "" if value is None else str(value)}


def _item(example: dict[str, Any]) -> dict[str, Any]:
    spec = _SPECS["items"][example["kind"]]
    return {
        "tag": spec["tag"],
        "fields": {field["name"]: _node(field, example.get(field["name"])) for field in spec["fields"]},
    }


def _form(tab: dict[str, Any]) -> dict[str, Any]:
    """The form the page sends for ``tab`` as it first shows it: the made-up example, every other field empty."""
    example = tab["example"]
    return {
        "scenario": tab["scenario"],
        "fields": {field["name"]: _node(field, example.get(field["name"])) for field in tab["fields"]},
    }


@pytest.fixture(scope="module")
def entry() -> dict[str, Any]:
    """The page's entry module, run on src (the refusals and readers need no zip)."""
    return runpy.run_path(str(_ENTRY))


@pytest.fixture(scope="module")
def browser_entry(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """The entry's output for every tab, run on CPython from the zip with openpyxl and mcp blocked."""
    target = tmp_path_factory.mktemp("bundle")
    forms = {name: _form(tab) for name, tab in _TABS.items()}
    # A coverage run's settings would measure the unpacked copy: the subprocess runs without them.
    env = {key: value for key, value in os.environ.items() if not key.startswith(("COV_CORE", "COVERAGE"))}
    argv = [
        sys.executable,
        "-I",
        "-c",
        _DRIVER,
        str(BUNDLE),
        str(target),
        str(_ENTRY),
        json.dumps(forms),
        ",".join(_BLOCKED),
    ]
    completed = subprocess.run(argv, capture_output=True, text=True, env=env, check=False)
    assert completed.returncode == 0, completed.stderr
    report = json.loads(completed.stdout)
    report["target"] = str(target)
    return report


def _command(tab: dict[str, Any]) -> list[str]:
    command = shlex.split(tab["command"])
    assert command[0] == "equity_calculator"
    return command[1:]


def _joined(text: str) -> str:
    """The first ``equity_calculator`` command in ``text``, its continuation lines joined."""
    lines = text.splitlines()
    rest = lines[next(index for index, line in enumerate(lines) if line.strip().startswith("equity_calculator ")) :]
    command = rest.pop(0).strip()
    while command.endswith("\\"):
        command = command[:-1].rstrip() + " " + rest.pop(0).strip()
    return command


def test_the_zip_holds_src_byte_for_byte() -> None:
    assert differences() == []


def test_a_changed_or_added_module_is_reported(tmp_path: Path) -> None:
    package = tmp_path / "equity_calculator"
    package.mkdir()
    (package / "scenarios.py").write_text("A = 1\n", encoding="utf-8")
    (package / "workbook.py").write_text("import openpyxl\n", encoding="utf-8")
    bundle = tmp_path / "bundle.zip"
    build(bundle, package)

    assert differences(bundle, package) == []
    with zipfile.ZipFile(bundle) as archive:
        assert archive.namelist() == ["equity_calculator/scenarios.py"]

    (package / "scenarios.py").write_text("A = 2\n", encoding="utf-8")
    (package / "round.py").write_text("B = 1\n", encoding="utf-8")
    assert differences(bundle, package) == [
        "not in the zip: equity_calculator/round.py",
        "differs from src: equity_calculator/scenarios.py",
    ]
    assert differences(tmp_path / "missing.zip", package)[0].startswith("missing.zip is missing")


def test_the_check_mode_passes_on_this_repository(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--check"]) == 0
    assert "matches equity_calculator/src" in capsys.readouterr().out


def _imported(name: str, data: bytes) -> set[str]:
    """Every module the file ``name`` (``equity_calculator/...``) names in an import, relative imports resolved.

    ``from equity_calculator import workbook`` and ``from . import workbook`` both name
    ``equity_calculator.workbook``: each imported name is also counted as a submodule of what it is imported from.
    """
    # The package a relative import starts from: the module's folder, which for __init__.py is the package itself.
    package = name.removesuffix(".py").split("/")[:-1]
    imported: set[str] = set()
    for node in ast.walk(ast.parse(data)):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = package[: len(package) - node.level + 1] if node.level else []
            source = ".".join([*base, *([node.module] if node.module else [])])
            imported.add(source)
            imported |= {f"{source}.{alias.name}" for alias in node.names}
    return imported


def _reaching(files: dict[str, bytes]) -> dict[str, set[str]]:
    """The files that import openpyxl, mcp or a left-out module, each with the modules it reaches them by."""
    excluded = {f"equity_calculator.{name.removesuffix('.py')}" for name in EXCLUDED}
    found: dict[str, set[str]] = {}
    for name, data in files.items():
        reaching = {
            module for module in _imported(name, data) if module.split(".")[0] in _BLOCKED or module in excluded
        }
        if reaching:
            found[name] = reaching
    return found


def test_the_zip_leaves_out_only_the_modules_that_reach_openpyxl_or_mcp() -> None:
    for name in EXCLUDED:
        assert (PACKAGE / name).is_file(), f"{name} is listed as left out but is not in src"

    assert _reaching(bundled_files()) == {}


def test_every_form_of_import_of_a_left_out_module_is_found(tmp_path: Path) -> None:
    package = tmp_path / "equity_calculator"
    (package / "schemas").mkdir(parents=True)
    sources = {
        "__init__.py": "from . import workbook\n",
        "absolute.py": "from equity_calculator import workbook\n",
        "relative.py": "from .workbook import write\n",
        "inside.py": "def later():\n    from . import mcp_server\n",
        "plain.py": "import openpyxl.styles\n",
        "clean.py": "from . import scenarios\nfrom .round import compute\n",
        "schemas/__init__.py": "from .. import __main__\n",
        "schemas/deep.py": "from ..workbook import write\nfrom . import equity\n",
    }
    for name, source in sources.items():
        (package / name).write_text(source, encoding="utf-8")

    assert _reaching(bundled_files(package)) == {
        "equity_calculator/__init__.py": {"equity_calculator.workbook"},
        "equity_calculator/absolute.py": {"equity_calculator.workbook"},
        "equity_calculator/relative.py": {"equity_calculator.workbook"},
        "equity_calculator/inside.py": {"equity_calculator.mcp_server"},
        "equity_calculator/plain.py": {"openpyxl.styles"},
        "equity_calculator/schemas/__init__.py": {"equity_calculator.__main__"},
        "equity_calculator/schemas/deep.py": {"equity_calculator.workbook"},
    }


def test_the_browser_entry_never_imports_openpyxl_or_mcp(browser_entry: dict[str, Any]) -> None:
    assert browser_entry["loaded"] == []
    assert Path(browser_entry["package"]).is_relative_to(browser_entry["target"]), "ran the zip's copy, not src"
    assert all(output["ok"] for output in browser_entry["outputs"].values()), browser_entry["outputs"]


@pytest.mark.parametrize("name", sorted(_TABS))
async def test_each_tab_prints_what_its_command_prints(name: str, browser_entry: dict[str, Any]) -> None:
    output = browser_entry["outputs"][name]
    printed = await run(_command(_TABS[name]))
    as_json = await run([*_command(_TABS[name]), "--json"])

    assert output["report"] == printed
    assert output["result"] == as_json
    assert output["heading"] == printed.splitlines()[0]


def test_the_trap_tab_is_the_example_file() -> None:
    script = shlex.split(_joined(_EXAMPLE.read_text(encoding="utf-8")))

    assert script[-1] == "$@"
    assert _command(_TABS["trap"]) == script[1:-1]
    assert _TABS["trap"]["source"] == _EXAMPLE.relative_to(ROOT).as_posix()


@pytest.mark.parametrize(
    ("name", "heading"),
    [
        ("safes", "**Two SAFEs in a priced round.**"),
        ("paths", "**Funding paths side by side (Company DP, made up).**"),
        ("sheets", "**Two term sheets for the same raise (Company TA, made up).**"),
    ],
)
def test_each_readme_tab_is_the_package_readmes_example(name: str, heading: str) -> None:
    readme = _PACKAGE_README.read_text(encoding="utf-8")
    section = readme[readme.index(heading) :]

    assert shlex.split(_joined(section))[1:] == _command(_TABS[name])
    assert _TABS[name]["source"].startswith("equity_calculator/README.md, ")


def test_the_founders_tab_is_the_package_readmes_split_without_its_departure() -> None:
    readme = _PACKAGE_README.read_text(encoding="utf-8")
    command = shlex.split(_joined(readme[readme.index(_FOUNDERS_EXAMPLE) :]))[1:]
    start = command.index(_DEPARTURE[0])

    assert command[start : start + len(_DEPARTURE)] == _DEPARTURE
    assert command[:start] + command[start + len(_DEPARTURE) :] == _command(_TABS["founders"])
    assert _TABS["founders"]["source"].startswith("equity_calculator/README.md, ")
    assert not {"departed_founder", "departure_month", "departure_counts_as_trigger"} & {
        field["name"] for field in _TABS["founders"]["fields"]
    }


@pytest.mark.parametrize("name", sorted(_TABS))
async def test_each_example_fills_the_same_inputs_as_its_command(name: str) -> None:
    """The example the page prefills is the command's inputs, as ``--json`` shows them, with nothing left over."""
    tab = _TABS[name]
    expected = json.loads(await run([*_command(tab), "--json"]))["inputs"]
    shown = {field["name"] for field in tab["fields"]}

    assert set(tab["example"]) <= shown
    for field, value in tab["example"].items():
        _assert_shown(value, expected[field], field)


def _assert_shown(shown: Any, given: Any, where: str) -> None:
    """An example value is the command's input: typed text equal to its JSON text, a ticked box to true, a list item
    by item (its ``kind`` naming the item's spec, whose tag the input carries), an object field by field."""
    if isinstance(shown, list):
        assert isinstance(given, list) and len(given) == len(shown), where
        for index, (each, value) in enumerate(zip(shown, given, strict=True)):
            _assert_shown(each, value, f"{where}.{index}")
    elif isinstance(shown, dict):
        assert isinstance(given, dict), where
        for key, value in shown.items():
            if key == "kind" and value in _SPECS["items"]:
                tag = _SPECS["items"][value]["tag"]
                assert tag is None or given["kind"] == tag, where
                continue
            _assert_shown(value, given[key], f"{where}.{key}")
    elif isinstance(shown, bool):
        assert given is shown, where
    else:
        assert str(given) == shown, where


def _flag_readers(scenario: str) -> dict[str, argparse.Action]:
    """The command line's flags for ``scenario``, by the model field each fills, from the command's own parser."""
    subparsers = next(action for action in _build_parser()._actions if isinstance(action, argparse._SubParsersAction))
    actions = subparsers.choices[scenario]._actions
    return {action.dest: action for action in actions if action.option_strings and action.dest != "help"}


@pytest.mark.parametrize("name", sorted(_TABS))
def test_every_field_is_a_model_field_read_as_its_flag_reads_it(name: str, entry: dict[str, Any]) -> None:
    tab = _TABS[name]
    readers = entry["READERS"]
    fields = entry["MODELS"][tab["scenario"]].model_fields
    flags = _flag_readers(tab["scenario"])

    for field in tab["fields"]:
        assert field["name"] in fields, field["name"]
        kind = field["kind"]
        if kind in readers:
            assert flags[field["name"]].type is readers[kind], field["name"]
        elif kind == "choice":
            assert _choices(field) == flags[field["name"]].choices, field["name"]
        elif kind == "values":
            assert flags[field["name"]].type is readers[field["of"]], field["name"]
        elif kind == "list":
            assert field["items"] and set(field["items"]) <= set(_SPECS["items"]), field["name"]
        else:
            assert kind in ("flag", "object", "text"), kind


def _choices(field: dict[str, Any]) -> tuple[str, ...]:
    """A choice field's values, without a first "not given" one (which sends nothing, as a flag left out)."""
    values = tuple(choice for choice, _ in field["choices"])
    return values[1:] if values and values[0] == _NOT_GIVEN else values


def _literals(annotation: Any) -> set[object]:
    """Every value a field's ``Literal`` annotation allows, through ``X | None`` and aliases."""
    if get_origin(annotation) is Literal:
        return set(get_args(annotation))
    return {value for argument in get_args(annotation) for value in _literals(argument)}


def _check_fields(fields: list[dict[str, Any]], model: type[BaseModel], readers: dict[str, Any], where: str) -> None:
    """Each field is a field of ``model`` with a kind the page and the entry know; a choice offers exactly the
    model's values, an object's fields are its nested model's, and a list names item kinds that exist."""
    for field in fields:
        name = field["name"]
        assert name in model.model_fields, (where, name)
        annotation = model.model_fields[name].annotation
        kind = field["kind"]
        if kind == "choice":
            assert set(_choices(field)) == _literals(annotation), (where, name)
        elif kind == "object":
            assert isinstance(annotation, type) and issubclass(annotation, BaseModel), (where, name)
            _check_fields(field["fields"], annotation, readers, f"{where}.{name}")
        elif kind == "list":
            assert field["items"] and set(field["items"]) <= set(_SPECS["items"]), (where, name)
        else:
            assert kind in (*readers, "flag", "text"), (where, name, kind)


def test_every_list_item_field_is_a_field_of_its_model(entry: dict[str, Any]) -> None:
    assert set(_SPECS["items"]) == set(_ITEM_MODELS)
    for key, spec in _SPECS["items"].items():
        model = _ITEM_MODELS[key]
        # An item whose model carries a kind sends it as its tag (one of the kinds the model takes); one whose model
        # has none is untagged, and no item lists its kind as a field of its own.
        kind = model.model_fields.get("kind")
        if kind is None:
            assert spec["tag"] is None, key
        else:
            assert spec["tag"] in _literals(kind.annotation), key
        assert "kind" not in {field["name"] for field in spec["fields"]}, key
        _check_fields(spec["fields"], model, entry["READERS"], key)


def test_every_choice_of_a_tab_offers_its_models_values(entry: dict[str, Any]) -> None:
    for tab in _SPECS["tabs"]:
        model = entry["MODELS"][tab["scenario"]]
        for field in tab["fields"]:
            if field["kind"] == "choice":
                assert set(_choices(field)) == _literals(model.model_fields[field["name"]].annotation), field["name"]


def _rows(rows: list[dict[str, Any]], wanted: dict[str, str]) -> list[dict[str, Any]]:
    """The report rows one card entry takes, as playground.js's ``cardRowMatches`` picks them."""
    if "label" in wanted:
        return [row for row in rows if row["label"] == wanted["label"]]
    if "starts" in wanted:
        return [row for row in rows if row["label"].startswith(wanted["starts"])]
    return [row for row in rows if re.search(wanted["pattern"], row["label"])]


def _card(tab: dict[str, Any], rows: list[dict[str, Any]]) -> list[list[str]]:
    """The figures on ``tab``'s card, label and value, as playground.js's ``cardRows`` lists them."""
    return [[row["label"], "  ".join(row["values"])] for wanted in tab["card"] for row in _rows(rows, wanted)]


@pytest.mark.parametrize("name", sorted(_TABS))
def test_every_row_the_card_and_the_verdict_show_is_a_row_of_the_report(
    name: str, browser_entry: dict[str, Any]
) -> None:
    tab = _TABS[name]
    rows = browser_entry["outputs"][name]["rows"]

    for wanted in tab["card"]:
        assert _rows(rows, wanted), wanted
    if tab["verdict"] is not None:
        assert [row["label"] for row in rows].count(tab["verdict"]) == 1


def _founders_with(*edits: dict[str, Any]) -> dict[str, Any]:
    """The founder split's form with each founder of the example edited in turn; an edit past the last adds one."""
    tab = _TABS["founders"]
    founders = [dict(founder) for founder in tab["example"]["founders"]]
    for index, edit in enumerate(edits):
        if index == len(founders):
            founders.append({"kind": "founder"})
        founders[index].update(edit)
    return _form({**tab, "example": {**tab["example"], "founders": founders}})


# Each edit of the example's three founders (a CEO, a CTO and one with no role), and the founders the card must show.
_FOUNDER_EDITS: dict[str, tuple[tuple[dict[str, Any], ...], tuple[str, ...]]] = {
    "as prefilled": ((), ("Founder 1 (CEO)", "Founder 2 (CTO)", "Founder 3")),
    "a role changed": (({}, {"role": "COO"}), ("Founder 1 (CEO)", "Founder 2 (COO)", "Founder 3")),
    "a role with brackets": (
        ({"role": "Head (interim) of R&D"},),
        ("Founder 1 (Head (interim) of R&D)", "Founder 2 (CTO)", "Founder 3"),
    ),
    "roles cleared": (({"role": None}, {"role": None}), ("Founder 1", "Founder 2", "Founder 3")),
    "a founder added": (
        ({"percent": "40"}, {}, {}, {"percent": "10"}),
        ("Founder 1 (CEO)", "Founder 2 (CTO)", "Founder 3", "Founder 4"),
    ),
    "ten founders": (
        tuple({"role": None, "percent": "10"} for _ in range(10)),
        tuple(f"Founder {number}" for number in range(1, 11)),
    ),
}


@pytest.mark.parametrize("edit", sorted(_FOUNDER_EDITS))
def test_the_founders_card_holds_both_figures_of_every_founder_after_an_edit(edit: str, entry: dict[str, Any]) -> None:
    edits, founders = _FOUNDER_EDITS[edit]
    answer = _answer(entry, _founders_with(*edits))
    assert answer["ok"], answer
    report = {row["label"]: row["values"][0] for row in answer["rows"]}
    labels = [f"{founder}: {figure}" for founder in founders for figure in ("whole shares", "of fully diluted")]
    labels += ["Founder stock (N)", "Reserve (R)", "Fully diluted shares (FD)"]

    assert _card(_TABS["founders"], answer["rows"]) == [[label, report[label]] for label in labels]


def _page_code(*names: str) -> str:
    """The named top-level functions and constants of playground.js, as the page has them."""
    script = _SCRIPT.read_text(encoding="utf-8")
    found = [
        re.search(rf"^(?:function {name}\(.*?^}}|const {name} =.*?;)$", script, re.DOTALL | re.MULTILINE)
        for name in names
    ]
    assert all(found), names
    return "\n".join(match.group(0) for match in found if match is not None)


def _in_node(code: str, value: Any) -> Any:
    """What ``code`` leaves in ``answer``, run by Node with ``value`` as ``given``."""
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is not installed: the page's own functions are not run")
    program = (
        'import { readFileSync } from "node:fs";\nconst given = JSON.parse(readFileSync(0, "utf8"));\n'
        f"{code}\nconsole.log(JSON.stringify(answer));"
    )
    argv = [node, "--input-type=module", "-e", program]
    completed = subprocess.run(
        argv, input=json.dumps(value), capture_output=True, text=True, encoding="utf-8", check=False
    )
    assert completed.returncode == 0, completed.stderr
    return json.loads(completed.stdout)


def test_the_pages_own_code_picks_the_same_card_rows(entry: dict[str, Any]) -> None:
    cases = [(tab, _answer(entry, _form(tab))) for tab in _SPECS["tabs"]]
    cases += [(_TABS["founders"], _answer(entry, _founders_with(*edits))) for edits, _ in _FOUNDER_EDITS.values()]
    code = _page_code("cardRowMatches", "cardRows") + "\nconst answer = given.map((each) => cardRows(...each));"

    assert _in_node(code, cases) == [_card(tab, answer["rows"]) for tab, answer in cases]


def _shown_refusal(tab: dict[str, Any], message: str) -> str:
    """``message`` as the page shows it on ``tab``, by the page's own code."""
    code = _page_code("FIELD_WORDS", "FIELDS_OR_WORD", "labelsByName", "namesAsLabels")
    code += "\nconst specs = given.specs;\nconst answer = namesAsLabels(given.message, labelsByName(given.tab));"
    return _in_node(code, {"specs": _SPECS, "tab": tab, "message": message})


def test_a_refusal_keeps_its_plain_words_and_names_fields_by_their_labels(entry: dict[str, Any]) -> None:
    answer = _answer(entry, _founders_with({"percent": "55"}))

    assert [error["path"] for error in answer["errors"]] == [""]
    message = answer["errors"][0]["message"]
    assert _shown_refusal(_TABS["founders"], message) == playground_browser_check.PERCENTS_OFF_REFUSAL


@pytest.mark.parametrize(
    ("tab", "message", "shown"),
    [
        (
            "founders",
            "give exactly one of percent, weight, shares (got 2)",
            "give exactly one of “Percent of the founder stock”, “Points (instead of a percent)”, “Share count (instead "
            "of a percent)” (got 2)",
        ),
        (
            "founders",
            "shares_all_zero: every founder's share count is 0, so there is no founder stock: give each founder's "
            "shares, at least one above 0",
            "shares_all_zero: every founder's share count is 0, so there is no founder stock: give each founder's "
            "shares, at least one above 0",
        ),
        (
            "trap",
            "post_money must be above investment (the pre-money would be zero or less)",
            "“Post-money valuation as the deck states it” must be above “Raise” (the pre-money would be zero or less)",
        ),
    ],
)
def test_a_plain_word_becomes_a_label_only_where_it_names_the_field(tab: str, message: str, shown: str) -> None:
    assert _shown_refusal(_TABS[tab], message) == shown


def test_the_trap_tab_shows_the_mismatch_the_readme_quotes(browser_entry: dict[str, Any]) -> None:
    rows = {row["label"]: row["values"] for row in browser_entry["outputs"]["trap"]["rows"]}

    assert rows["Effective pre-money"] == ["$10,058,823.53"]
    assert rows["Holder group's percent after: the calculator gives"] == ["60.0000%"]
    assert rows["Holder group's percent after: difference"] == ["-8.0000%"]
    assert rows["Overall verdict"] == ["mismatch"]


def _page() -> str:
    return _PAGE.read_text(encoding="utf-8")


def test_the_page_pins_every_pyodide_file_with_an_integrity_hash() -> None:
    page = _page()
    import_map = _IMPORT_MAP.search(page)
    pins = _PINS.search(page)
    assert import_map is not None and pins is not None

    modules = json.loads(import_map.group(1))["integrity"]
    fetched = json.loads(pins.group(1))
    assert fetched["base"] == _CDN
    assert modules.pop(_PROBE_KEY) == _EMPTY_SHA384
    assert modules.pop(_CONTROL_KEY) == "sha384-" + base64.b64encode(
        hashlib.sha384(_CONTROL.read_bytes()).digest()
    ).decode("ascii")
    assert set(modules) == {_CDN + name for name in _PINNED_MODULES}
    assert set(fetched["files"]) == set(_PINNED_FETCHES)
    for digest in (*modules.values(), *fetched["files"].values()):
        assert _SHA384.match(digest), digest


def test_the_integrity_probe_is_pinned_to_a_hash_it_does_not_have() -> None:
    """A browser that checks import-map hashes refuses the probe; one that loads it is refused before Pyodide."""
    probe = _PROBE.read_bytes()
    script = _SCRIPT.read_text(encoding="utf-8")

    assert probe.strip(), "an empty probe would match its pin and load in every browser"
    assert "sha384-" + base64.b64encode(hashlib.sha384(probe).digest()).decode("ascii") != _EMPTY_SHA384
    assert f'const INTEGRITY_PROBE = "{_PROBE_KEY}";' in script
    assert f'const INTEGRITY_CONTROL = "{_CONTROL_KEY}";' in script
    assert _CONTROL.read_bytes().strip()
    pyodide = script.index("await import(`${pins.base}pyodide.mjs`)")
    assert script.index("import(INTEGRITY_PROBE)") < pyodide
    # A refused probe counts as a hash check only when the control, imported in the same pass, loaded: a blocker or a
    # failed download that refuses module imports refuses the control too.
    assert script.index("import(INTEGRITY_CONTROL)") < pyodide
    assert script.index("if (!controlLoaded) throw new Error(PROBE_NOT_SERVED);") < pyodide
    # Fail closed: a refused import counts as a hash check only once a plain fetch got the probe back as JavaScript,
    # since a network error, a blocker or a wrong type refuses the import in a browser that checks nothing.
    served = script[script.index("async function probeIsServed()") :]
    served = served[: served.index("\n}\n")]
    assert "await fetch(INTEGRITY_PROBE" in served and "response.ok &&" in served and "javascript" in served
    assert "return false;" in served.split("catch")[-1]
    assert script.index("if (!(await probeIsServed())) throw new Error(PROBE_NOT_SERVED);") < script.index(
        "import(INTEGRITY_PROBE)"
    )


def test_the_page_allows_exactly_the_sources_it_needs() -> None:
    page = _page()
    import_map = _IMPORT_MAP.search(page)
    pins = _PINS.search(page)
    policy = _CSP.search(page)
    assert import_map is not None and pins is not None and policy is not None

    digest = base64.b64encode(hashlib.sha256(import_map.group(1).encode("utf-8")).digest()).decode("ascii")
    directives: dict[str, list[str]] = {}
    for part in policy.group(1).split(";"):
        name, *sources = part.split()
        assert name not in directives, name
        directives[name] = sources
    base = json.loads(pins.group(1))["base"]
    script_sources = ["'self'", base, _COUNTER_SCRIPT, "'wasm-unsafe-eval'", f"'sha256-{digest}'"]

    assert sorted(directives["script-src"]) == sorted(script_sources), "script-src: the import map's hash may be stale"
    assert directives == {
        "default-src": ["'none'"],
        "script-src": directives["script-src"],
        "connect-src": ["'self'", base, _COUNTER_ENDPOINT],
        "style-src": ["'self'"],
        "img-src": ["'self'", "blob:", "data:"],
        "base-uri": ["'none'"],
        "form-action": ["'none'"],
    }


def test_every_url_the_page_loads_is_its_own_the_pinned_cdn_or_the_visit_counter() -> None:
    counter = {_COUNTER_SCRIPT, _COUNTER_ENDPOINT}
    for path in (_PAGE, _SCRIPT, _STYLES):
        for url in _URL.findall(path.read_text(encoding="utf-8")):
            assert (
                url.startswith(_CDN)
                or url.rstrip("/") == _CDN.rstrip("/")
                or url.startswith(_REPOSITORY)
                or url.removesuffix(";") in counter  # a policy source ends at its directive's semicolon
            ), (path.name, url)
    # The counter's two addresses appear in the page alone: once in the policy, once on its script tag.
    page = _page()
    assert [page.count(url) for url in sorted(counter)] == [2, 2]
    assert not [
        url for url in counter if url in _SCRIPT.read_text(encoding="utf-8") + _STYLES.read_text(encoding="utf-8")
    ]


class _ScriptTags(HTMLParser):
    """Every script tag's attributes, as the browser reads them."""

    def __init__(self) -> None:
        super().__init__()
        self.scripts: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "script":
            self.scripts.append(dict(attrs))


def _scripts(page: str) -> list[dict[str, str | None]]:
    parser = _ScriptTags()
    parser.feed(page)
    return parser.scripts


def test_the_visit_counter_is_pinned_and_counts_a_fixed_path_never_the_inputs_after_the_hash() -> None:
    """The counter is GoatCounter's versioned script, run only when its bytes match the pinned hash. Its settings fix
    the path it counts to the playground's own (the site's canonical path), so the address after the #, where a link
    carries its inputs, is never read for the count, and turn off its click counting; it still counts once on load."""
    counters = [script for script in _scripts(_page()) if "data-goatcounter" in script]
    assert len(counters) == 1
    counter = counters[0]
    site = _CANONICAL.search(_SITE.read_text(encoding="utf-8"))
    assert site is not None
    settings = json.loads(counter["data-goatcounter-settings"] or "")

    assert counter["src"] == _COUNTER_SCRIPT
    assert counter["integrity"] == _COUNTER_INTEGRITY and _SHA384.match(_COUNTER_INTEGRITY)
    assert counter["crossorigin"] == "anonymous"
    assert "async" in counter
    assert counter["data-goatcounter"] == _COUNTER_ENDPOINT
    assert settings == {"path": urlsplit(f"https://{site.group(1)}/").path + "playground/", "no_events": True}
    assert not [part for part in ("#", "?", "inputs") if part in settings["path"]]


def test_the_page_writes_its_inputs_only_after_the_hash_and_no_other_page_counts_visits() -> None:
    """The counter sends any query string the address has, so the page never writes one: its own links and its tab
    changes write only the part after the #. The site's main page loads no counter and no script from elsewhere."""
    script = _SCRIPT.read_text(encoding="utf-8")
    replaced = re.findall(r"history\.replaceState\(([^;]*?)\);", script, re.DOTALL)

    assert "location.search" not in script and "pushState" not in script
    assert replaced and all(re.fullmatch(r'null,\s*"",\s*`#\$\{[\w.]+\}`', call.strip()) for call in replaced), replaced
    site = _SITE.read_text(encoding="utf-8")
    assert "goatcounter" not in site.lower()
    assert not [script for script in _scripts(site) if script.get("src")]


def _variables(css: str) -> tuple[dict[str, str], dict[str, str]]:
    """The light and the dark ``:root`` colour variables, each value with its whitespace collapsed."""
    light_part, dark_part = css.split(_DARK, 1)
    light = light_part[light_part.index(":root") :]
    dark = dark_part[dark_part.index(":root") :]

    def found(block: str) -> dict[str, str]:
        block = block[: block.index("}")]
        return {name: " ".join(value.split()) for name, value in _VARIABLE.findall(block)}

    return found(light), found(dark)


def test_the_page_uses_the_sites_colours_and_fonts() -> None:
    site = _variables(_SITE.read_text(encoding="utf-8"))
    page = _variables(_STYLES.read_text(encoding="utf-8"))

    assert page == site


def test_the_page_says_nothing_leaves_it_and_the_card_says_it_is_not_advice() -> None:
    private = re.search(r'<p class="private">(.*?)</p>', _page(), re.DOTALL)
    assert private is not None
    said = " ".join(re.sub(r"<[^>]+>", " ", private.group(1)).split())

    assert _NOTHING_LEAVES in said
    assert _COUNTER_DISCLOSED in said
    assert _CARD_LINE in _SCRIPT.read_text(encoding="utf-8")


def test_the_card_ends_with_the_not_advice_line_then_the_packs_name_alone() -> None:
    script = _SCRIPT.read_text(encoding="utf-8")
    assert f'const CARD_LINE = "{_CARD_LINE}";' in script
    assert f'const CARD_SOURCE = "{_CARD_SOURCE}";' in script
    assert _CARD_SOURCE == json.loads(_PLUGIN.read_text(encoding="utf-8"))["name"]
    # The canvas draws the page's own plan and nothing else: every line it writes is a wrapped line of a plan step.
    draw = script[script.index("function drawCard(") :]
    draw = draw[: draw.index("\n}\n")]
    assert draw.count("cardPlan(") == 1 and "CARD_" not in draw
    assert re.findall(r"fillText\(([\w.]+)", draw) == ["line", "line", "line"]
    # The opt-in browser check looks for the same two lines as the last the canvas draws.
    assert (playground_browser_check.CARD_LINE, playground_browser_check.CARD_SOURCE) == (_CARD_LINE, _CARD_SOURCE)


def _card_plans(
    cases: list[tuple[dict[str, Any], dict[str, Any], list[list[str]], bool]],
) -> list[list[dict[str, Any]]]:
    """What the page's own ``cardPlan`` puts on the card for each (tab, answer, input rows, made up) case."""
    code = _page_code("CARD_LINE", "CARD_SOURCE", "cardRowMatches", "cardRows", "cardPlan")
    code += "\nconst answer = given.map((each) => cardPlan(...each));"
    return _in_node(code, cases)


# Rows standing in for the inputs of a run, as cardInputs lists them from the form.
_INPUT_ROWS = [["Sale price", "$465,000,000"], ["1. Preferred class", "shares 4,000,000; invested $3,000,000"]]


@pytest.mark.parametrize("name", sorted(_TABS))
def test_each_tab_s_card_holds_only_the_inputs_the_figures_and_the_fixed_lines(
    name: str, browser_entry: dict[str, Any]
) -> None:
    """Every tab makes a share card, and it holds the run's inputs, the calculator's figures, the not-advice line and
    the pack's name: no address, no call to action, no score."""
    tab = _TABS[name]
    answer = browser_entry["outputs"][name]
    made_up, typed = _card_plans([(tab, answer, _INPUT_ROWS, True), (tab, answer, _INPUT_ROWS, False)])
    note = [tab["card_note"]] if "card_note" in tab else []

    for plan, label in ((made_up, "MADE-UP INPUTS"), (typed, "INPUTS")):
        texts = [step["text"] for step in plan if step["type"] == "text"]
        tables = [(step["style"], step["rows"]) for step in plan if step["type"] == "rows"]
        assert {step["type"] for step in plan} == {"text", "rows", "gap"}
        assert texts == [
            f"EQUITY CALCULATOR · {tab['scenario']}",
            tab.get("card_heading", answer["heading"]),
            label,
            *note,
            "THE CALCULATOR'S FIGURES",
            _CARD_LINE,
            _CARD_SOURCE,
        ]
        assert tables == [("inputs", _INPUT_ROWS), ("figures", _card(tab, answer["rows"]))]
        assert plan[-1] == {"type": "text", "style": "source", "text": _CARD_SOURCE}
        shown = texts + [text for _, rows in tables for row in rows for text in row]
        assert not [text for text in shown if _PROMOTION.search(text)], name


def _trap_with(**changes: Any) -> dict[str, Any]:
    tab = _TABS["trap"]
    return _form({**tab, "example": {**tab["example"], **changes}})


def _answer(entry: dict[str, Any], form: dict[str, Any]) -> dict[str, Any]:
    return json.loads(entry["run"](json.dumps(form)))


async def test_a_typed_number_reads_as_the_command_line_reads_it(entry: dict[str, Any]) -> None:
    answer = _answer(entry, _trap_with(investment="$3,000,000", pre_money="12_000_000", target_pool_percent="10%"))

    assert answer["ok"]
    assert answer["report"] == await run(_command(_TABS["trap"]))


def test_a_value_the_reader_refuses_is_named_at_its_field(entry: dict[str, Any]) -> None:
    answer = _answer(entry, _trap_with(investment="three million"))

    assert answer == {
        "ok": False,
        "errors": [{"path": "investment", "message": "must be a number, got 'three million'"}],
    }


def test_a_refused_item_is_named_at_the_item_without_its_kind(entry: dict[str, Any]) -> None:
    safes = [{"kind": "safe", "purchase_amount": "9000000", "valuation_cap": "8000000"}]
    answer = _answer(entry, _trap_with(instruments=safes))

    assert not answer["ok"]
    assert [error["path"] for error in answer["errors"]] == ["instruments.0"]
    assert "purchase_amount must be below valuation_cap" in answer["errors"][0]["message"]


def test_inputs_refused_as_a_whole_have_no_field(entry: dict[str, Any]) -> None:
    answer = _answer(entry, _trap_with(pre_money=None, stated_investor_percent=None))

    assert not answer["ok"]
    assert answer["errors"][0]["path"] == ""


def test_an_unticked_box_leaves_the_models_default_and_a_ticked_one_is_sent(entry: dict[str, Any]) -> None:
    safes = [{"kind": "safe", "purchase_amount": "200000", "mfn": True}]
    answer = _answer(entry, _trap_with(instruments=safes))

    assert answer["ok"], answer
    assert json.loads(answer["result"])["inputs"]["instruments"][0]["mfn"] is True
    assert entry["_fields"]({"mfn": {"kind": "flag", "value": False}}) == {}


def test_a_list_of_plain_values_keeps_each_row_where_it_was_typed(entry: dict[str, Any]) -> None:
    rows = [{"kind": "money", "text": "$5,000,000"}, {"kind": "money", "text": ""}]
    node = {"kind": "values", "of": "money", "items": rows}

    assert entry["_fields"]({"exit_values": node}) == {"exit_values": [Decimal("5000000"), None]}
    with pytest.raises(entry["_FieldError"]) as refused:
        entry["_fields"]({"exit_values": {**node, "items": [{"kind": "money", "text": "lots"}]}})
    assert refused.value.path == ("exit_values", 0)


# A note and an existing series as a founder adds them on the funding-paths and term-sheets tabs, every term but the
# one the calculator never assumes typed in; and that term's command-line flag and the words both refusals end with.
_NOTE_ADDED = {
    "kind": "note_compounding_asked",
    "principal": "500000",
    "interest_rate_percent": "8",
    "months_outstanding": "12",
}
_SERIES_ADDED = {"kind": "series", "shares": "1000000", "invested": "2000000", "preference_multiple": "1"}
_NOTE_FLAG = ["--existing-note", "500000 interest-rate-percent=8 months-outstanding=12"]
_SERIES_FLAG = ["--existing-series", "shares=1000000 invested=2000000 preference-multiple=1"]
_SERIES_REFUSED = "and participation (that series' own terms, from the founder): they are never assumed"
_UNTOUCHED: dict[str, tuple[str, dict[str, Any], list[str], str]] = {
    "paths, an existing note": (
        "paths",
        {"existing_instruments": [_NOTE_ADDED]},
        _NOTE_FLAG,
        "gives compounding (simple, annual or monthly), as every note here does: it is never assumed",
    ),
    "paths, an existing series": ("paths", {"existing_series": [_SERIES_ADDED]}, _SERIES_FLAG, _SERIES_REFUSED),
    "sheets, an existing note": (
        "sheets",
        {"existing_instruments": [_NOTE_ADDED]},
        _NOTE_FLAG,
        "gives compounding (simple, annual or monthly): it is never assumed",
    ),
    "sheets, an existing series": ("sheets", {"existing_series": [_SERIES_ADDED]}, _SERIES_FLAG, _SERIES_REFUSED),
}


def test_an_added_note_s_compounding_and_series_participation_start_not_given_on_both_tabs() -> None:
    """The calculator never assumes either on these tabs, so neither starts on a value the founder did not choose."""
    items = _SPECS["items"]
    compounding = next(field for field in items["note_compounding_asked"]["fields"] if field["name"] == "compounding")
    participation = next(field for field in items["series"]["fields"] if field["name"] == "participation")
    multiple = next(field for field in items["series"]["fields"] if field["name"] == "preference_multiple")

    assert compounding["choices"][0] == [_NOT_GIVEN, "not given"]
    assert participation["choices"][0] == [_NOT_GIVEN, "not given"]
    assert multiple["help"] == "That series' own multiple, always given: an empty one is refused, never taken as 1."
    lists = [field for name in ("paths", "sheets") for field in _TABS[name]["fields"] if field["kind"] == "list"]
    lists += [field for field in items["path_round"]["fields"] if field["kind"] == "list"]
    offered = {kind for field in lists for kind in field["items"]}
    assert "note_compounding_asked" in offered and "note" not in offered


@pytest.mark.parametrize("case", sorted(_UNTOUCHED))
async def test_an_untouched_term_is_refused_as_the_command_refuses_it_left_out(
    case: str, entry: dict[str, Any]
) -> None:
    name, changes, flag, refused = _UNTOUCHED[case]
    tab = _TABS[name]
    answer = _answer(entry, _form({**tab, "example": {**tab["example"], **changes}}))

    with pytest.raises(SystemExit) as command:
        await run([*_command(tab), *flag])
    assert not answer["ok"]
    assert [error["path"] for error in answer["errors"]] == [""]
    assert answer["errors"][0]["message"].endswith(refused), answer
    assert str(command.value.code).endswith(refused), command.value.code


async def test_an_untouched_note_in_a_path_s_round_is_refused_as_the_command_refuses_it(entry: dict[str, Any]) -> None:
    tab = _TABS["paths"]
    example = json.loads(json.dumps(tab["example"]))
    example["paths"][0]["rounds"][0]["instruments"] = [_NOTE_ADDED]
    answer = _answer(entry, _form({**tab, "example": example}))
    refused = "instruments item 1 is a note with no compounding (simple, annual or monthly): it is never assumed"

    with pytest.raises(SystemExit) as command:
        await run(
            [*_command(tab), "--path-note", "500000 path=1 round=1 interest-rate-percent=8 months-outstanding=12"]
        )
    assert answer["errors"] == [{"path": "paths.0.rounds.0", "message": refused}]
    assert str(command.value.code).endswith(refused), command.value.code


@pytest.mark.parametrize("name", ["paths", "sheets"])
def test_a_chosen_compounding_and_participation_are_sent(name: str, entry: dict[str, Any]) -> None:
    tab = _TABS[name]
    example = json.loads(json.dumps(tab["example"]))
    example["existing_instruments"] = [{**_NOTE_ADDED, "compounding": "simple"}]
    example["existing_series"] = [{**_SERIES_ADDED, "participation": "none"}]
    # A path's first round converts today's note: its months after today age it (never assumed either).
    for path in example.get("paths", []):
        path["rounds"][0]["months_after_today"] = "6"
    answer = _answer(entry, _form({**tab, "example": example}))

    assert answer["ok"], answer
    inputs = json.loads(answer["result"])["inputs"]
    assert inputs["existing_instruments"][0]["compounding"] == "simple"
    assert inputs["existing_series"][0]["participation"] == "none"


@pytest.mark.parametrize(
    ("label", "typed", "shown"),
    (
        ("Vesting, months", "48", "48"),
        ("Cliff, months", "12", "12"),
        ("Vesting start, months from the split", "-12", "-12"),
        ("Month asked about", "18", "month 18"),
        ("Month of a sale (change of control)", "30", "month 30"),
        ("", "15", "15 months"),
    ),
)
def test_the_card_says_a_month_s_unit_once_and_a_point_on_the_clock_as_month_n(
    label: str, typed: str, shown: str
) -> None:
    code = _page_code("NUMBER", "typedForCard") + "\nconst answer = typedForCard(...given);"

    assert _in_node(code, ["months", typed, label]) == shown


def test_the_founders_card_has_a_heading_of_its_own_naming_only_what_it_shows(entry: dict[str, Any]) -> None:
    """The report's heading names vesting, a departure and the equal split, none of which the card shows."""
    tab = _TABS["founders"]
    answer = _answer(entry, _form(tab))
    script = _SCRIPT.read_text(encoding="utf-8")

    assert answer["ok"], answer
    assert all(word in answer["heading"] for word in ("vesting", "departure", "equal split"))
    assert tab["card_heading"] == (
        "The founders' split in whole shares and of the fully diluted shares, beside the option-pool reserve"
    )
    assert not any(word in tab["card_heading"] for word in ("vesting", "departure", "equal split"))
    assert [name for name, each in _TABS.items() if "card_heading" in each] == ["founders"]
    assert 'text("heading", tab.card_heading ?? answer.heading),' in script


def _models_in(annotation: Any) -> list[type[BaseModel]]:
    """The models a field holds: itself, a list's items, a union's members."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return [annotation]
    return [model for argument in get_args(annotation) for model in _models_in(argument)]


def _no_place(fields: list[dict[str, Any]], model: type[BaseModel], path: str) -> set[str]:
    """The inputs of ``model`` a form of ``fields`` has no place for, as ``reproduce.NOT_IN_PLAYGROUND`` writes them:
    a list's position left out, an item's kind in brackets."""
    shown = {field["name"]: field for field in fields}
    missing: set[str] = set()
    for name, info in model.model_fields.items():
        if name in ("scenario", "kind"):
            continue
        at = f"{path}{name}"
        field = shown.get(name)
        if field is None:
            missing.add(at)
        elif field["kind"] == "object":
            missing |= _no_place(field["fields"], _models_in(info.annotation)[0], f"{at}.")
        elif field["kind"] == "list":
            for item_model in _models_in(info.annotation):
                kind = item_model.model_fields.get("kind")
                tags: Sequence[str | None] = [None] if kind is None else sorted(map(str, _literals(kind.annotation)))
                for tag in tags:
                    specs = [
                        _SPECS["items"][key]
                        for key in field["items"]
                        if _ITEM_MODELS[key] is item_model and _SPECS["items"][key]["tag"] == tag
                    ]
                    item_at = at if tag is None else f"{at}[{tag}]"
                    if specs:
                        missing |= _no_place(specs[0]["fields"], item_model, f"{item_at}.")
                    else:
                        missing.add(item_at)

    return missing


# Tabs the page has that the released package's tables (``reproduce.PLAYGROUND_TABS`` and ``NOT_IN_PLAYGROUND``) do
# not name yet, each with the inputs its form has no place for: the package's own source changes only in a release, so
# until the next one its Check it yourself text links no tab for these scenarios. The release that adds one to the
# package removes it here; the test below fails until it does.
_TABS_NOT_YET_IN_THE_PACKAGE: dict[str, tuple[str, str]] = {"waterfall": ("exit", "What do I take home at this exit?")}
_NO_PLACE_NOT_YET_IN_THE_PACKAGE: dict[str, frozenset[str]] = {"waterfall": frozenset()}


def test_the_packages_table_of_what_each_tab_has_no_place_for_is_what_its_form_leaves_out(
    entry: dict[str, Any],
) -> None:
    """A Check it yourself text sends the founder to a tab only when its form takes every input the call gave."""
    worked_out = {
        tab["scenario"]: _no_place(tab["fields"], entry["MODELS"][tab["scenario"]], "") for tab in _SPECS["tabs"]
    }
    tabs = {tab["scenario"]: (tab["id"], tab["title"]) for tab in _SPECS["tabs"]}
    pending = set(_TABS_NOT_YET_IN_THE_PACKAGE)

    assert set(_NO_PLACE_NOT_YET_IN_THE_PACKAGE) == pending
    assert not pending & (set(PLAYGROUND_TABS) | set(NOT_IN_PLAYGROUND)), "the package names it now: drop it here"
    assert worked_out == NOT_IN_PLAYGROUND | _NO_PLACE_NOT_YET_IN_THE_PACKAGE
    assert tabs == PLAYGROUND_TABS | _TABS_NOT_YET_IN_THE_PACKAGE
    site = _CANONICAL.search(_SITE.read_text(encoding="utf-8"))
    assert site is not None and PLAYGROUND == f"https://{site.group(1)}/{_PLAYGROUND.name}/"


def _report_values(rows: list[dict[str, Any]]) -> set[Decimal]:
    """Every figure the report prints, as a number ("$465,000,000.00" and "465000000" are the same)."""
    values: set[Decimal] = set()
    for row in rows:
        for value in row["values"]:
            text = value.replace("$", "").replace(",", "")
            if re.fullmatch(r"-?\d+(\.\d+)?", text):
                values.add(Decimal(text))
    return values


# A figure the exit tab's intro writes out: a dollar amount, or a number with a thousands separator.
_INTRO_FIGURE = re.compile(r"\$[\d,]+(?:\.\d+)?|\b\d{1,3}(?:,\d{3})+\b")


def test_the_exit_tab_s_made_up_company_pays_its_founders_nothing_at_465_million(browser_entry: dict[str, Any]) -> None:
    """Company EX, made up: five rounds of 1x non-participating preferred, each senior to the one before, take all of a
    $465,000,000 sale, and the common stock, all of it the founders', takes home $0.00."""
    tab = _TABS["exit"]
    answer = browser_entry["outputs"]["exit"]
    rows = {row["label"]: row["values"] for row in answer["rows"]}
    classes = range(1, 6)

    assert rows["Exit amount (E)"] == ["$465,000,000.00"]
    assert rows["Common shares"] == ["13,500,000"]
    assert [rows[f"Class {number}: preference multiple"] for number in classes] == [["1.000000x"]] * 5
    assert [rows[f"Class {number}: seniority, participation"] for number in classes] == [
        [f"rank {6 - number}, no participation"] for number in classes
    ]
    assert [rows[f"Class {number}: payout"] for number in classes] == [
        ["$0.00"],
        ["$5,000,000.00"],
        ["$60,000,000.00"],
        ["$150,000,000.00"],
        ["$250,000,000.00"],
    ]
    assert rows["Preferences paid in all"] == ["$465,000,000.00"]
    assert rows["Rest after preferences (R)"] == ["$0.00"]
    assert rows["Common stock's payout"] == ["$0.00"]
    # The page says the company is made up, and every figure its intro writes out is one the report prints.
    assert "Company EX is made up" in tab["intro"]
    assert "the founders take home $0.00" in tab["intro"]
    figures = _INTRO_FIGURE.findall(tab["intro"])
    assert len(figures) >= 12
    printed = _report_values(answer["rows"])
    assert [figure for figure in figures if Decimal(figure.replace("$", "").replace(",", "")) not in printed] == []
    # Founders first: the common stock's payout leads the card and the take-home table above the report.
    assert _card(tab, answer["rows"])[0] == ["Common stock's payout", "$0.00"]
    assert [name for name, each in _TABS.items() if "summary_heading" in each] == ["exit"]
    assert "founders" in tab["card_note"]


def _money(value: str) -> Decimal:
    return Decimal(value.replace("$", "").replace(",", ""))


@pytest.mark.parametrize("sale", ["465000000", "2000000000"])
def test_the_exit_tab_s_take_home_table_ends_on_a_total_of_its_own_rows(sale: str, entry: dict[str, Any]) -> None:
    """The table above the report lists what each holder takes home, then one total row, the card's entry marked
    total: the whole sale, the sum of the rows above it, at the made-up price and at one where four classes convert
    (there "Preferences paid in all" would not be the sum, so it is not the table's last row)."""
    tab = _TABS["exit"]
    answer = _answer(entry, _form({**tab, "example": {**tab["example"], "exit_amount": sale}}))
    assert answer["ok"], answer
    code = _page_code("cardRowMatches", "cardRows", "summaryParts") + "\nconst answer = summaryParts(...given);"
    holders, totals = _in_node(code, [tab, answer])

    assert [wanted for wanted in tab["card"] if wanted.get("total")] == [tab["card"][-1]]
    assert totals == [["Total paid out", f"${int(sale):,}.00"]]
    assert holders[0][0] == "Common stock's payout"
    assert [label for label, _ in holders[1:]] == [f"Class {number}: payout" for number in range(1, 6)]
    assert sum(_money(value) for _, value in holders) == _money(totals[0][1])
    assert holders + totals == _card(tab, answer["rows"])


def test_a_choice_that_names_its_term_shows_alone_on_the_card() -> None:
    """A participation choice reads "non-participating" on the card, never "participation non-participating"; a choice
    that does not name its term keeps its label ("interest compounds yearly")."""
    controls = [
        {"spec": {"kind": "shares", "label": "Shares"}, "shown": "4,000,000"},
        {"spec": {"kind": "choice", "label": "Participation", "card_alone": True}, "shown": "non-participating"},
        {"spec": {"kind": "choice", "label": "Interest compounds"}, "shown": "yearly"},
        {"spec": {"kind": "choice", "label": "Participation", "card_alone": True}, "shown": ""},
    ]
    code = _page_code("cardParts") + (
        "\nconst answer = cardParts(given.map((each) => ({ spec: each.spec, shown: () => each.shown })));"
    )

    assert _in_node(code, controls) == ["shares 4,000,000", "non-participating", "interest compounds yearly"]


def test_every_participation_choice_shows_alone_and_each_of_its_words_names_the_term() -> None:
    def fields(specs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        found = []
        for field in specs:
            found.append(field)
            if field["kind"] == "object":
                found += fields(field["fields"])
        return found

    every = [field for tab in _SPECS["tabs"] for field in fields(tab["fields"])]
    every += [field for item in _SPECS["items"].values() for field in fields(item["fields"])]
    alone = [field for field in every if field.get("card_alone")]

    assert alone and alone == [field for field in every if field["name"] == "participation"]
    for field in alone:
        assert field["kind"] == "choice"
        assert all("participating" in words for value, words in field["choices"] if value != _NOT_GIVEN), field


@pytest.mark.parametrize("name", sorted(_TABS))
async def test_each_answer_s_check_it_yourself_command_prints_the_report_the_page_shows(
    name: str, browser_entry: dict[str, Any]
) -> None:
    output = browser_entry["outputs"][name]
    scenario = _TABS[name]["scenario"]

    assert output["version"] == __version__
    assert output["command"] == f"equity_calculator {scenario} --inputs {shlex.quote(output['inputs'])}"
    assert await run(shlex.split(output["command"])[1:]) == output["report"]
    assert await run([scenario, "--inputs", output["inputs"], "--json"]) == output["result"]


def _links_to(page: str, cases: list[tuple[str, str]]) -> list[str]:
    """The links the page's own ``inputsLink`` makes for each (tab id, inputs JSON)."""
    code = (
        _page_code("inputsLink")
        + "\nconst answer = given.cases.map(([id, inputs]) => inputsLink(given.page, id, inputs));"
    )
    return _in_node(code, {"page": page, "cases": cases})


def test_the_pages_link_encodes_inputs_as_the_packages_check_it_yourself_link_does() -> None:
    every_character = "".join(chr(code) for code in range(32, 127))
    cases = [("exit", every_character), ("exit", '{"exit_amount":"465000000","note":"Head (interim) of R&D!*"}')]

    assert _links_to(PLAYGROUND, cases) == [
        f"{PLAYGROUND}#{tab_id}{LINK_INPUTS}{quote(inputs, safe=',:')}" for tab_id, inputs in cases
    ]


def test_each_tab_s_link_to_its_inputs_opens_it_with_exactly_them_and_prints_the_same_report(
    entry: dict[str, Any], browser_entry: dict[str, Any]
) -> None:
    """The link "Copy a link to these inputs" gives: the page reads it back to the same form, and the form prints the
    same report, for every tab's made-up example."""
    names = sorted(_TABS)
    outputs = browser_entry["outputs"]
    links = _links_to(PLAYGROUND, [(name, outputs[name]["inputs"]) for name in names])

    for name, got in zip(names, _read_links(links), strict=True):
        assert (got["id"], got["error"], got["form"]["unplaced"]) == (name, None, []), name
        assert got["inputs"] == json.loads(outputs[name]["inputs"]), name
        answer = _answer(entry, _form({**_TABS[name], "example": got["form"]["values"]}))
        assert answer["ok"] and answer["report"] == outputs[name]["report"], name


def _choice_fields(fields: list[dict[str, Any]], model: type[BaseModel]) -> list[tuple[dict[str, Any], Any]]:
    """Each choice field of a form and the model's default for it, nested objects and list items included."""
    found = []
    for field in fields:
        info = model.model_fields[field["name"]]
        if field["kind"] == "choice":
            found.append((field, info.default))
        elif field["kind"] == "object":
            found += _choice_fields(field["fields"], _models_in(info.annotation)[0])
    return found


def test_a_choice_left_as_it_first_shows_gives_the_models_default(entry: dict[str, Any]) -> None:
    """So inputs that leave a field out can be typed into a tab by leaving that field as it shows."""
    forms = [(tab["fields"], entry["MODELS"][tab["scenario"]]) for tab in _SPECS["tabs"]]
    forms += [(spec["fields"], _ITEM_MODELS[key]) for key, spec in _SPECS["items"].items()]
    checked = 0
    for fields, model in forms:
        for field, default in _choice_fields(fields, model):
            first = field["choices"][0][0]
            assert first == _NOT_GIVEN or first == default, (model.__name__, field["name"])
            checked += 1

    assert checked >= 10


# A tool call a skill or an eval writes out: a fenced JSON block holding "inputs", worked by the tool named last before it.
_CALL_BLOCK = re.compile(r"```json\n(.*?)```", re.DOTALL)
_TOOL_NAME = re.compile(r"\bequity_(" + "|".join(sorted(_INPUT_MODELS, key=len, reverse=True)) + r")\b")


def _written_calls() -> list[tuple[str, ScenarioInput]]:
    """Every tool call the skills and evals write out that its tool's model takes, with the file it is in."""
    calls: list[tuple[str, ScenarioInput]] = []
    for path in sorted([*(ROOT / "evals").rglob("*.md"), *(ROOT / "skills").rglob("*.md")]):
        text = path.read_text(encoding="utf-8")
        for block in _CALL_BLOCK.finditer(text):
            try:
                body = json.loads(block.group(1))
            except json.JSONDecodeError:
                continue
            named = _TOOL_NAME.findall(text[: block.start()])
            if not isinstance(body, dict) or not isinstance(body.get("inputs"), dict) or not named:
                continue
            try:
                calls.append(
                    (path.relative_to(ROOT).as_posix(), _INPUT_MODELS[named[-1]].model_validate(body["inputs"]))
                )
            except ValidationError:
                continue  # a call written to be refused
    return calls


def _read_links(links: list[str]) -> list[dict[str, Any]]:
    """What the page's own code makes of each link: the tab and inputs it names, and the form's values for them."""
    code = _page_code("LINK", "linkTarget", "asFormValues")
    code += """
const specs = given.specs;
const answer = given.links.map((link) => {
  const target = linkTarget(new URL(link).hash);
  const tab = specs.tabs.find((each) => each.id === target.id);
  const form = tab && target.inputs ? asFormValues(tab.fields, target.inputs) : null;
  return { ...target, form };
});"""
    return _in_node(code, {"specs": _SPECS, "links": links})


def test_a_check_it_yourself_link_opens_its_tab_with_exactly_the_calls_inputs_and_prints_the_tools_report(
    entry: dict[str, Any],
) -> None:
    """A tab opens with its made-up example, which fills fields a call can leave out: typed over, it worked another
    case. The link carries the call's inputs, and the page shows exactly them, every other field empty."""
    named = [(where, model, link) for where, model in _written_calls() if (link := playground_tab_for(model))]
    read = _read_links([link for _, _, (_, link) in named])
    leftovers = 0
    for (where, model, (title, _)), got in zip(named, read, strict=True):
        tab = next(each for each in _SPECS["tabs"] if each["scenario"] == model.scenario)
        assert (got["id"], got["error"], got["form"]["unplaced"]) == (tab["id"], None, []), where
        assert got["inputs"] == json.loads(inputs_json(model)), where
        answer = _answer(entry, _form({**tab, "example": got["form"]["values"]}))
        assert answer["ok"] and answer["report"] == render_sheet(sheet_for(compute(model))), where
        assert title == tab["title"]
        leftovers += bool(set(tab["example"]) - set(got["inputs"]))

    assert len(named) >= 30
    assert leftovers >= 20  # the calls whose tab's example fills a field they leave out


def test_a_link_without_inputs_or_with_inputs_the_tab_cannot_take_leaves_the_example() -> None:
    dated_note = {"kind": "note", "principal": "100000", "issue_date": "2025-01-15"}
    links = [
        f"{PLAYGROUND}#trap",
        f"{PLAYGROUND}#trap?inputs=%7Bnot%20json",
        f"{PLAYGROUND}#trap?inputs=%5B1%5D",
        f"{PLAYGROUND}#safes?inputs=" + json.dumps({"instruments": [dated_note], "colour": "red"}),
        f"{PLAYGROUND}#nowhere?inputs=%7B%7D",
    ]
    no_inputs, garbled, a_list, unplaced, unknown_tab = _read_links(links)

    assert (no_inputs["id"], no_inputs["inputs"], no_inputs["error"]) == ("trap", None, None)
    assert garbled["inputs"] is None and garbled["error"]
    assert a_list["error"] == "not a JSON object"
    assert unplaced["form"]["unplaced"] == ["instruments.0.issue_date", "colour"]
    assert unknown_tab["form"] is None
    script = _SCRIPT.read_text(encoding="utf-8")
    assert "const target = linkTarget(location.hash);" in script
    assert "wanted.fillFromLink(target);" in script
