"""The command line that reproduces a calculator call, and the browser playground link that opens with the same inputs.

An MCP tool call's ``inputs`` become the command line's one ``--inputs`` argument, the same object as JSON::

    equity_calculator round --inputs '{"fully_diluted_shares":"10000000","pre_money":"16000000",...}'

``command_for`` writes that command from the inputs a call was given: only the fields the call gave, each as the
model holds it, in ASCII and quoted for a POSIX shell. It checks that the JSON reads back to the same inputs, value
for value and digit for digit (a figure's written places included), and gives every field when the fields given alone
would not. Run, the command prints the report of the result the tool returned; with ``--json`` added, the tool's
result text itself.

``playground_tab_for`` names the browser playground's tab for the call's scenario when the tab's form has a place for
every input the call gave a value other than its default, with a link that carries the same JSON after the tab's id
(``#safes?inputs=<the JSON, percent-encoded>``): the page opens that tab with exactly those inputs, every other field
empty or at its default, never the tab's made-up example. ``check_it_yourself`` is the text each MCP tool returns after
its result: the calculator's version, the command, what the command needs and how to install it, and that link. None
of them reads or writes anything.
"""

from __future__ import annotations

import json
import shlex
from urllib.parse import quote

from equity_calculator import __version__
from equity_calculator.schemas.equity import ScenarioInput
from pydantic import BaseModel, ValidationError

PROGRAM = "equity_calculator"
INPUTS_FLAG = "--inputs"
PLAYGROUND = "https://bwl1289.github.io/ai-vc-skills/playground/"
# The README's install line for the command alone: the plugin's server, started with uvx, does not put it on PATH.
INSTALL = 'pip install "equity_calculator @ git+https://github.com/BwL1289/ai-vc-skills#subdirectory=equity_calculator"'
# What comes after a tab's id in a link that carries inputs; playground.js reads the rest as the --inputs JSON.
LINK_INPUTS = "?inputs="
# The characters a link keeps as written (a fragment may hold both); every other one is percent-encoded.
_LINK_SAFE = ",:"
# The scenarios the playground has a tab for: the tab's id (the part of its link after #) and its title.
PLAYGROUND_TABS: dict[str, tuple[str, str]] = {
    "deal_check": ("trap", "Catch the trap"),
    "round": ("safes", "SAFEs in a priced round"),
    "dilution_paths": ("paths", "Funding paths side by side"),
    "term_sheet_compare": ("sheets", "Term sheets side by side"),
    "founder_split": ("founders", "Splitting founder stock"),
}
# A note's date-based interest terms, which no tab's note has a place for.
_NOTE_DATES = ("stub_rule", "issue_date", "conversion_date", "day_count")


def _note_dates(path: str) -> frozenset[str]:
    return frozenset(f"{path}[note].{term}" for term in _NOTE_DATES)


# The inputs each tab's form has no place for, as paths of field names: a list's position left out, an item's kind in
# brackets. A call that gives one of them a value other than its default is not sent to the tab
# (scripts/test_playground.py works these out from docs/playground/scenarios.json and checks this table).
NOT_IN_PLAYGROUND: dict[str, frozenset[str]] = {
    "deal_check": _note_dates("instruments"),
    "round": _note_dates("instruments"),
    "dilution_paths": _note_dates("existing_instruments") | _note_dates("paths.rounds.instruments"),
    "term_sheet_compare": _note_dates("existing_instruments"),
    "founder_split": frozenset({"departed_founder", "departure_month", "departure_counts_as_trigger"}),
}
_LEFT_OUT = {"scenario"}
_KIND = "kind"
_JSON_SEPARATORS = (",", ":")


def _reads_back(inputs: ScenarioInput, text: str) -> bool:
    """Whether ``text``, read as the tool reads its ``inputs``, gives ``inputs`` again, every value as written."""
    try:
        again = type(inputs).model_validate(json.loads(text))
    except ValidationError:
        return False

    return again.model_dump(mode="json") == inputs.model_dump(mode="json")


def inputs_json(inputs: ScenarioInput) -> str:
    """``inputs`` as the one-line JSON object ``--inputs`` takes: the fields the call gave, or every field when those
    alone would not read back to the same inputs."""
    given = json.dumps(
        inputs.model_dump(mode="json", exclude_unset=True, exclude=_LEFT_OUT),
        separators=_JSON_SEPARATORS,
        ensure_ascii=True,
    )
    if _reads_back(inputs, given):
        return given

    return json.dumps(inputs.model_dump(mode="json", exclude=_LEFT_OUT), separators=_JSON_SEPARATORS, ensure_ascii=True)


def command_for(inputs: ScenarioInput) -> str:
    """The shell command that prints ``inputs``' report: ``equity_calculator <scenario> --inputs '<JSON>'``."""
    return f"{PROGRAM} {inputs.scenario} {INPUTS_FLAG} {shlex.quote(inputs_json(inputs))}"


def given_paths(model: BaseModel, prefix: str = "") -> set[str]:
    """Every field of ``model`` given a value other than its default, nested ones included, as ``NOT_IN_PLAYGROUND``
    writes a path (a list's items each add their kind in brackets, when they have one)."""
    paths: set[str] = set()
    fields = type(model).model_fields
    for name in model.model_fields_set - {*_LEFT_OUT, _KIND}:
        value = getattr(model, name)
        if value == fields[name].get_default(call_default_factory=True):
            continue
        path = prefix + name
        paths.add(path)
        if isinstance(value, BaseModel):
            paths |= given_paths(value, f"{path}.")
        elif isinstance(value, list | tuple):
            for item in value:
                if isinstance(item, BaseModel):
                    kind = getattr(item, _KIND, None)
                    at = path if kind is None else f"{path}[{kind}]"
                    paths.add(at)
                    paths |= given_paths(item, f"{at}.")

    return paths


def playground_tab_for(inputs: ScenarioInput) -> tuple[str, str] | None:
    """The playground tab's title and a link that opens it with exactly ``inputs`` (the command's ``--inputs`` JSON,
    percent-encoded after the tab's id), or ``None`` when there is no tab for its scenario or the tab's form has no
    place for an input the call gave."""
    tab = PLAYGROUND_TABS.get(inputs.scenario)
    if tab is None or given_paths(inputs) & NOT_IN_PLAYGROUND[inputs.scenario]:
        return None
    anchor, title = tab

    return title, f"{PLAYGROUND}#{anchor}{LINK_INPUTS}{quote(inputs_json(inputs), safe=_LINK_SAFE)}"


def check_it_yourself(inputs: ScenarioInput) -> str:
    """The text each MCP tool returns after its result: the version that worked it, the command that prints the same
    result, what that command needs, and the link that opens the playground's tab with the same inputs, when there is
    one."""
    lines = [
        f"Check it yourself. equity_calculator {__version__} worked this result. This command line prints the same "
        "result as a report (add --json for the JSON above):",
        "",
        command_for(inputs),
        "",
        f"It needs the equity_calculator command, version {__version__} or later, on PATH (equity_calculator --version "
        "prints the version; a later one may print a figure differently). The plugin's MCP server does not put the "
        f"command there; this does: {INSTALL}",
    ]
    tab = playground_tab_for(inputs)
    if tab is not None:
        title, link = tab
        lines += [
            "",
            f'The browser playground\'s "{title}" tab opens from this link with exactly these inputs, every other '
            f"field empty or at its default: {link}",
        ]

    return "\n".join(lines)
