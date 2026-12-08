"""Grade the model-alone versus model-with-the-calculator eval: README.md in this folder says what it measures.

Commands, run from anywhere (Python 3.12, standard library only; ``expected`` also needs the ``equity_calculator``
package importable, as in a clone set up per docs/install.md):

    python grade.py expected [--write]  work out every expected figure with the calculator's command line and compare
                                        it with questions.json (--write stores it there instead)
    python grade.py collect RUNS_DIR    read each run folder RUNS_DIR/<question>-<arm>/ (prompt.txt, start.txt,
                                        transcript.jsonl, subagents/), its earlier attempts in
                                        RUNS_DIR/attempts/<question>-<arm>/ and each check folder
                                        RUNS_DIR/check-<name>/, and write runs.json: each final answer and the run's
                                        facts, each check's cost, no absolute path, session id or other server's,
                                        plugin's or MCP tool's name
    python grade.py render [--write]    grade runs.json and print the results (--write also updates results.md and the
                                        results block of README.md); list on stderr the answers to open by eye (every
                                        missing or wrong figure)
    python grade.py answer FILE QUESTION  grade one answer file against one question (q1 to q5)

Grading is mechanical. For each figure the grader takes the last line of the answer whose label (before the colon, or
in a table's first cell) starts with the figure's label, ignoring case, markup, apostrophes and a plural or possessive
s. On that line it reads the first number after the last equals sign (= or ≈), or after the one before when every
number there is part of a working, and it skips any number an arithmetic sign (/, ×, x, *, ÷, + or a minus with a space
on each side) joins to another number: one side of a working, never the answer (a unit such as "/share" is no number).
The figure is right when that number is within half a unit in the last place the prompt asks for (half a cent, half of
the 4th decimal of a percent, of the 6th decimal of a price per share or of the 2nd decimal of a month) of the
calculator's exact value, wrong when it is not, and missing when no such line or number is found. The rule can misread
a fair answer ("$10,058,823.53 (≈ $10.06M)" reads $10.06M), so ``render`` lists every missing and every wrong figure to
open by eye, and marks a wrong one whose line also holds a right number.

A run is complete when its transcript has the session's start line and its result is a success; the results show any
other run as failed. The arms are compared only when every run is complete and ran as designed (``run_problems``):
otherwise the results name each run that did not and why, mark its figures and count only the runs as designed. The pack
arm is offered only the built-in tools in PACK_TOOLS and the calculator's: a run offered another, or whose call to
another returned anything but Claude Code's refusal (an error can carry a command's output), is named. A file counts as
read only when its call returned it; a call that returned no file is listed as a try. A run is started again only when
its attempt left no result line; the runner moves that attempt out of the run's folder, and the results count it.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import subprocess
import sys
import textwrap
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
QUESTIONS_PATH = HERE / "questions.json"
RUNS_PATH = HERE / "runs.json"
RESULTS_PATH = HERE / "results.md"
README_PATH = HERE / "README.md"

ARMS = ("alone", "pack")
ARM_TITLES = {"alone": "Model alone", "pack": "With the pack"}
RIGHT, WRONG, MISSING, NOT_RUN, RUN_FAILED = "right", "wrong", "missing", "not run", "run failed"
# The mark on a figure from a complete run that did not run as the eval designs it (``run_problems``): it is shown, and
# not counted.
NOT_AS_DESIGNED = "run not as designed"
BLOCK_START = "<!-- results:start -->"
BLOCK_END = "<!-- results:end -->"
# The plugin's name, its calculator tools' prefix and its server's name as the recorded runs (both rounds) loaded them:
# the pack was called ai-vc-skills when they ran, before it was renamed Founder Deal Skills (founder-deal-skills), and
# the grader judges those runs by these names. They change only together with new runs that replace both rounds'
# recorded ones: changed alone, every recorded pack run would read as having made no calculator call.
PLUGIN_NAME = "ai-vc-skills"
MCP_TOOL_PREFIX = "mcp__plugin_ai-vc-skills_equity_calculator__"
CALCULATOR_SERVER = "plugin:ai-vc-skills:equity_calculator"
# The calculator's server status at the session's start when it came up: a plugin's server is still "pending" in the
# start line of a run that then calls it, so only another status (failed, for one) says it never came up.
SERVER_UP = ("pending", "connected")
# The parts of this repository that hold an expected figure (a test checks every file that holds a distinctive one is
# covered): a run with the pack that reads one could copy an answer instead of working it out. htmlcov is the coverage
# report the tests write into the checkout the pack loads from (git ignores it); it can hold a copy of this file.
ANSWER_KEY_FOLDERS = ("evals", "assets", "docs", "examples", "equity_calculator/tests", "htmlcov")
# The browser playground's test and its browser check pin the trap round's figures; the rest of scripts/ holds none.
ANSWER_KEY_FILES = ("README.md", "CHANGELOG.md", "scripts/test_playground.py", "scripts/playground_browser_check.py")
# pytest's cache folder and Python's bytecode caches, wherever a run of the tests or scripts leaves one (git ignores
# both): pytest's node ids and last failures can name a test's parameters, figures included, and a bytecode file holds
# its script's string constants, as scripts/__pycache__ holds the playground scripts' question 1 figures.
ANSWER_KEY_SEGMENTS = (".pytest_cache", "__pycache__")
OUTSIDE_PACK = "(outside the pack)"
# A file in the folder the run started in, which holds only the run's own prompt, start time, transcript and errors.
OWN_FOLDER = "(the run's own folder)"
_FILE_INPUTS = ("file_path", "path", "notebook_path")
# The built-in tools the pack arm is offered (the runner's --tools; Task is Agent's older name), besides the
# calculator's own tools from its MCP server. No tool that runs a command, lists, searches or writes files is offered.
PACK_TOOLS = ("Agent", "Task", "Read", "Skill", "ToolSearch")
# A call to an MCP server other than the calculator's is recorded under this name, never the server's or tool's own.
OTHER_MCP_TOOL = "(another MCP server's tool)"
# An attempt that left no result line is moved out of the run's folder, to RUNS_DIR/attempts/<question>-<arm>/, when
# the run is started again, so the next attempt cannot read it.
ATTEMPTS_FOLDER = "attempts"
ATTEMPT_GLOB = "transcript.attempt-*.jsonl"
RUN_CAP = "$3"
# Claude Code's stream-json transcript leaves out a subagent's own turns (its tool calls and their results). It keeps
# each subagent's transcript in its configuration folder, projects/<folder>/<session>/subagents/agent-<id>.jsonl, and
# the runner copies them into the run's folder, where collect reads them as part of the run.
SUBAGENT_GLOB = "subagents/*.jsonl"
SUBAGENT_TOOLS = ("Agent", "Task")
# How a tool call ended (``_results``). An error is kept apart from a refusal: an error can carry what the tool showed.
RESULT_OK, RESULT_ERROR, RESULT_REFUSED = "ok", "error", "refused"
# The first line of an error result in which Claude Code refused a call before the tool ran: its own check of the call
# (an unknown tool, a bad input, an unknown skill) or a permission the session was not given. Any other error result
# counts as an answer, as it may hold a command's output.
_REFUSAL = re.compile(
    r"<tool_use_error>"
    r"|This command requires approval"
    r"|This Bash command contains multiple operations\. The following parts? requires? approval"
    r"|(?:A variable in this|This) command can't be checked before it runs"
    r"|Claude requested permissions to "
    r"|\S+ in '[^']*' was blocked\. For security, Claude Code may only"
)

# The places the prompts ask for, per unit, and the calculator's own unit for each.
PLACES = {"money": 2, "price": 6, "percent": 4, "months": 2}
CALCULATOR_UNIT = {"money": "money", "price": "price", "percent": "fraction", "months": "months"}

_TRANSLATE = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', " ": " ", " ": " ", " ": " ", "−": "-"})
# Markup to drop; a "*" with a space on both sides is a multiplication sign, not markup.
_MARKUP = re.compile(r"[_`>#]|\*(?!\s)|(?<!\s)\*")
_LIST_MARK = re.compile(r"^(?:[-+•]\s+|\d+[.)]\s+)")
_SPACES = re.compile(r"\s+")
_NUMBER = re.compile(
    r"(?<![\w.])(-?)\s?\$?\s?(-?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?:\s?(%|million\b|billion\b|[kmb]\b))?",
    re.IGNORECASE,
)
_SCALE = {"k": 1000, "m": 1000000, "million": 1000000, "b": 1000000000, "billion": 1000000000}
# A working's result follows its last equals sign: "9,500,000 × $1.058824 = $10,058,823.53".
_EQUALS = re.compile(r"[=≈]")
# An arithmetic sign that joins two numbers into a working: /, ×, x, *, ÷, +, or a minus with a space on each side.
_SIGN = r"(?:[/×*÷+]|(?<![a-z])x(?![a-z])|\s[-–]\s)"
_UNIT = r"(?:%|million|billion|[kmb])"
# A number joined to the number before it or after it by a sign: one side of a working, never the answer. A word may sit
# between the number and the sign ("9,500,000 shares × $1.058824"), a bracket beside the sign ("/ ($275,000"), and a
# word after a slash is a unit, not a number ("$1.058824/share" is read).
_JOINED_BEFORE = re.compile(rf"\d\s?{_UNIT}?(?:\s*/\s*[a-z]+)?(?:\s+[a-z]+)?\)?\s*{_SIGN}\s*\(?\s*$", re.IGNORECASE)
_JOINED_AFTER = re.compile(
    rf"^\s?{_UNIT}?(?:\s*/\s*[a-z]+)?(?:\s+[a-z]+)?\)?\s*{_SIGN}\s*\(?\s*-?\s*\$?\s*\d", re.IGNORECASE
)
# A minus with a space after it that follows a number ("$275,000 - $40,000") is a sign; the number pattern takes it as
# the second number's own minus, so the text before that number is read with the sign put back.
_SPACED_MINUS = re.compile(r"-\s")


@dataclass(frozen=True)
class Figure:
    """One figure a question asks for: its answer-line label, where the calculator's JSON result holds it, and how
    it is written."""

    key: str
    label: str
    path: str
    unit: str
    expected: str
    exact: Fraction

    @property
    def places(self) -> int:
        return PLACES[self.unit]

    @property
    def tolerance(self) -> Fraction:
        return Fraction(1, 2 * 10**self.places)


@dataclass(frozen=True)
class Question:
    """One question: its prompt, the calculator call that answers it, and the figures it asks for."""

    id: str
    company: str
    title: str
    argv: tuple[str, ...]
    prompt_path: Path
    figures: tuple[Figure, ...]

    @property
    def number(self) -> str:
        return self.id.removeprefix("q")

    @property
    def prompt(self) -> str:
        return self.prompt_path.read_text(encoding="utf-8")


@dataclass(frozen=True)
class Reading:
    """What the grader read for one figure: the number as written, and its verdict."""

    shown: str
    status: str


def load_questions(path: Path = QUESTIONS_PATH) -> list[Question]:
    data = json.loads(path.read_text(encoding="utf-8"))
    questions = []
    for item in data["questions"]:
        figures = tuple(
            Figure(
                key=figure["key"],
                label=figure["label"],
                path=figure["path"],
                unit=figure["unit"],
                expected=figure.get("expected", ""),
                exact=Fraction(figure.get("exact", "0")),
            )
            for figure in item["figures"]
        )
        questions.append(
            Question(
                id=item["id"],
                company=item["company"],
                title=item["title"],
                argv=tuple(item["argv"]),
                prompt_path=path.parent / item["prompt"],
                figures=figures,
            )
        )
    return questions


def question_by_id(questions: list[Question], question_id: str) -> Question:
    for question in questions:
        if question.id == question_id:
            return question
    raise SystemExit(f"no question {question_id!r}; the questions are {', '.join(q.id for q in questions)}")


# --- expected figures, from the calculator's command line ---


def calculator_result(argv: tuple[str, ...]) -> dict[str, Any]:
    """The calculator's whole JSON result for one call of its command line (``equity_calculator <argv> --json``)."""
    completed = subprocess.run(
        [sys.executable, "-m", "equity_calculator", *argv, "--json"], capture_output=True, text=True, check=False
    )
    if completed.returncode != 0:
        raise SystemExit(f"the calculator refused {' '.join(argv)}:\n{completed.stderr}")
    return json.loads(completed.stdout)


def lookup(result: dict[str, Any], path: str) -> dict[str, Any]:
    """The value at a dotted path with [i] indexes, such as ``round.conversions[0].conversion_price``."""
    node: Any = result
    for part in path.split("."):
        name, _, rest = part.partition("[")
        node = node[name]
        for index in re.findall(r"(\d+)\]", "[" + rest if rest else ""):
            node = node[int(index)]
    if not isinstance(node, dict) or "exact" not in node or "rounded" not in node:
        raise SystemExit(f"{path} is not a calculator value")
    return node


def format_expected(rounded: str, unit: str) -> str:
    """The calculator's rounded value as the prompt asks for it: $1,234.56, $1.234567, 12.3456% or 12.34 months."""
    value = Decimal(rounded)
    if unit == "money":
        return f"${value:,.2f}"
    if unit == "price":
        return f"${value:.6f}"
    if unit == "percent":
        return f"{value * 100:.4f}%"
    return f"{value:.2f} months"


def expected_figure(result: dict[str, Any], figure: Figure) -> tuple[str, Fraction]:
    """The figure's expected text and its exact value in the prompt's unit (a percent, not a fraction)."""
    value = lookup(result, figure.path)
    if value["unit"] != CALCULATOR_UNIT[figure.unit]:
        raise SystemExit(f"{figure.path} is in {value['unit']}, not {CALCULATOR_UNIT[figure.unit]}")
    exact = Fraction(value["exact"]) * (100 if figure.unit == "percent" else 1)
    shown = format_expected(value["rounded"], figure.unit)
    if abs(number_value(shown) - exact) > figure.tolerance:
        raise SystemExit(f"{figure.path}: the calculator's rounded {shown} is not within the rounding of {exact}")
    return shown, exact


def number_value(shown: str) -> Fraction:
    """The value of the first number in ``shown``."""
    match = _NUMBER.search(shown)
    if match is None:
        raise ValueError(shown)
    return _match_value(match)


def expected_mismatches(questions: list[Question]) -> list[str]:
    """Every stored expected figure that differs from what the calculator gives now (empty when all agree)."""
    problems = []
    for question in questions:
        result = calculator_result(question.argv)
        for figure in question.figures:
            shown, exact = expected_figure(result, figure)
            if (shown, exact) != (figure.expected, figure.exact):
                problems.append(
                    f"{question.id} {figure.key}: stored {figure.expected} ({figure.exact}), "
                    f"calculator {shown} ({exact})"
                )
    return problems


def write_expected(path: Path = QUESTIONS_PATH) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    for item in data["questions"]:
        result = calculator_result(tuple(item["argv"]))
        for figure in item["figures"]:
            shown, exact = expected_figure(
                result, Figure(figure["key"], figure["label"], figure["path"], figure["unit"], "", Fraction(0))
            )
            figure["expected"] = shown
            figure["exact"] = str(exact)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# --- reading an answer ---


def _normalized(text: str) -> str:
    text = _MARKUP.sub("", text.translate(_TRANSLATE)).strip()
    return _SPACES.sub(" ", _LIST_MARK.sub("", text)).strip()


def _label_key(text: str) -> str:
    """A label as the grader compares it: no case, markup, apostrophe or quote, and every word's plural or possessive s
    dropped, so "Founder's", "Founders'" and "Founders" are one label."""
    key = re.sub(r"'s\b", "", _normalized(text))
    key = key.replace("'", "").replace('"', "").lower().strip()
    return re.sub(r"(?<=[a-z])s\b", "", key)


def _line_parts(line: str) -> tuple[str, str] | None:
    """A line's label and value: a table row's first two cells, or the text either side of its first colon."""
    stripped = line.strip()
    if stripped.startswith("|"):
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) >= 2 and not re.fullmatch(r":?-{2,}:?", cells[0].replace(" ", "")):
            return cells[0], cells[1]
        return None
    label, colon, value = stripped.partition(":")
    return (label, value) if colon else None


def _matches(label: str, wanted: str) -> bool:
    key = _label_key(label)
    return key == wanted or key.startswith(wanted + " ") or key.startswith(wanted + "(")


def _match_value(match: re.Match[str]) -> Fraction:
    sign = "-" if match.group(1) or match.group(2) else ""
    value = Fraction(Decimal(sign + match.group(3).replace(",", "") + (match.group(4) or "")))
    suffix = (match.group(5) or "").lower()
    return value * _SCALE.get(suffix, 1)


def _joined(text: str, match: re.Match[str]) -> bool:
    """Whether an arithmetic sign joins the number ``match`` found in ``text`` to another number."""
    before = text[: match.start()]
    if _SPACED_MINUS.match(match.group(0)):
        before += " - "
    return bool(_JOINED_BEFORE.search(before) or _JOINED_AFTER.match(text[match.end() :]))


def read_number(value: str) -> tuple[str, Fraction] | None:
    """The answer in ``value``: the first number after its last equals sign (= or ≈), or after the one before when
    every number there is part of a working, that no arithmetic sign (/, ×, x, *, ÷, + or a spaced minus) joins to
    another number. So "9,500,000 × $1.058824 = $10,058,823.53", "18/17 = $1.058824" and "$10,058,823.53 (= 9,500,000
    × $1.058824)" read the result, "$1.058824/share" is read, and "1/2" holds none. The text as written, and its
    value."""
    for part in reversed(_EQUALS.split(_normalized(value))):
        for match in _NUMBER.finditer(part):
            if _joined(part, match):
                continue
            try:
                return match.group(0).strip(), _match_value(match)
            except (InvalidOperation, ValueError):
                continue
    return None


def labelled_value(answer: str, figure: Figure) -> str | None:
    """The value part of the last line of ``answer`` labelled with the figure's label (None when no line is)."""
    wanted = _label_key(figure.label)
    value = None
    for line in answer.splitlines():
        parts = _line_parts(line)
        if parts is not None and _matches(parts[0], wanted):
            value = parts[1]
    return value


def read_figure(answer: str, figure: Figure) -> Reading:
    """Grade one figure in one answer: the last line labelled with the figure's label decides."""
    value = labelled_value(answer, figure)
    found = read_number(value) if value is not None else None
    if found is None:
        return Reading("", MISSING)
    shown, number = found
    return Reading(shown, RIGHT if abs(number - figure.exact) <= figure.tolerance else WRONG)


def grade_answer(answer: str, question: Question) -> list[Reading]:
    return [read_figure(answer, figure) for figure in question.figures]


def right_elsewhere(value: str, figure: Figure) -> str | None:
    """A number on the line, other than the one read, that is right for the figure: the answer may be there, with a
    rounded restatement ("$10,058,823.53 (≈ $10.06M)") or a working read in its place."""
    for match in _NUMBER.finditer(_normalized(value)):
        try:
            number = _match_value(match)
        except (InvalidOperation, ValueError):
            continue
        if abs(number - figure.exact) <= figure.tolerance:
            return match.group(0).strip()
    return None


def to_check(questions: list[Question], runs: list[dict[str, Any]]) -> list[str]:
    """The answers to open by eye before the results are committed: every missing figure and every wrong one. A
    wrong one whose line also holds a right number is marked, as the reader most likely took a restatement or a
    working value for the answer; a wrong figure can be a misread however close it is to the calculator's value."""
    lines = []
    for run in runs:
        if not is_complete(run):
            continue
        question = question_by_id(questions, run["question"])
        answer = run.get("answer", "")
        for figure, reading in zip(question.figures, grade_answer(answer, question)):
            if reading.status == RIGHT:
                continue
            line = (
                f"question {question.number} {ARM_TITLES[run['arm']].lower()}, {figure.label}: "
                f"read {reading.shown or 'nothing'}, expected {figure.expected}"
            )
            value = labelled_value(answer, figure)
            if reading.status == WRONG and value is not None and (right := right_elsewhere(value, figure)):
                line += f"; the line also holds {right}, which is right: a likely misread"
            lines.append(line)
    return lines


# --- collecting runs ---


def _transcript(path: Path) -> list[dict[str, Any]]:
    """A transcript's events; a line that is not whole JSON (a run stopped while writing it) is left out."""
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line) if line.strip() else None
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def _blocks(event: dict[str, Any]) -> list[dict[str, Any]]:
    content = event.get("message", {}).get("content", [])
    return [block for block in content if isinstance(block, dict)] if isinstance(content, list) else []


def pack_relative(target: str, root: str | None) -> str:
    """A file a run named, relative to the pack's folder, or OUTSIDE_PACK: never an absolute path."""
    if not root or not target.startswith("/"):
        return OUTSIDE_PACK
    path, base = posixpath.normpath(target), posixpath.normpath(root)
    if path == base:
        return "."
    return path[len(base) + 1 :] if path.startswith(base + "/") else OUTSIDE_PACK


def named_path(target: str, root: str | None, cwd: str | None) -> str:
    """A file a run named: relative to the pack's folder, OWN_FOLDER when it is in the folder the run started in, or
    OUTSIDE_PACK. Never an absolute path."""
    relative = pack_relative(target, root)
    if relative == OUTSIDE_PACK and cwd and target.startswith("/"):
        path, base = posixpath.normpath(target), posixpath.normpath(cwd)
        if path == base or path.startswith(base + "/"):
            return OWN_FOLDER
    return relative


def is_answer_key(relative: str) -> bool:
    """Whether a file or folder of the pack holds, or contains, an expected figure (``.`` is the whole pack)."""
    if relative == OUTSIDE_PACK:
        return False
    if relative == "." or any(part in ANSWER_KEY_SEGMENTS for part in relative.split("/")):
        return True
    if any(name == relative or name.startswith(relative + "/") for name in ANSWER_KEY_FILES):
        return True
    return any(
        relative == folder or relative.startswith(folder + "/") or folder.startswith(relative + "/")
        for folder in ANSWER_KEY_FOLDERS
    )


def _files_named(block: dict[str, Any]) -> list[str]:
    """The files and folders a tool call names: a file or folder path, and a Glob pattern that is an absolute path."""
    inputs = block.get("input")
    if not isinstance(inputs, dict):
        return []
    named = [value for key in _FILE_INPUTS if isinstance(value := inputs.get(key), str)]
    pattern = inputs.get("pattern")
    if block.get("name") == "Glob" and isinstance(pattern, str) and pattern.startswith("/"):
        named.append(pattern)
    return named


def _last_result(events: list[dict[str, Any]]) -> dict[str, Any]:
    results = [e for e in events if e.get("type") == "result"]
    return results[-1] if results else {}


def _call_name(block: dict[str, Any]) -> str:
    """A tool call's name as kept: an MCP server's tool other than the calculator's is not named."""
    name = str(block.get("name", ""))
    return OTHER_MCP_TOOL if name.startswith("mcp__") and not name.startswith(MCP_TOOL_PREFIX) else name


def _result_text(block: dict[str, Any]) -> str:
    content = block.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(item.get("text", "")) for item in content if isinstance(item, dict))
    return ""


def _results(events: list[dict[str, Any]]) -> dict[str, str]:
    """How each tool call that got an answer ended, by call id: RESULT_OK (a result without an error), RESULT_ERROR (an
    error that may carry what the tool showed: a command that printed a file and then failed, for one) or
    RESULT_REFUSED (Claude Code refused the call before the tool ran, or an error with no text). A tool's result is in
    the next user turn; a server tool's result is in the model's own turn."""
    ended: dict[str, str] = {}
    for event in events:
        for block in _blocks(event):
            kind, use_id = str(block.get("type", "")), block.get("tool_use_id")
            if not isinstance(use_id, str):
                continue
            if event.get("type") == "user" and kind == "tool_result":
                text = _result_text(block).strip()
                if not block.get("is_error"):
                    ended[use_id] = RESULT_OK
                elif text and not _REFUSAL.match(text.splitlines()[0].strip()):
                    ended[use_id] = RESULT_ERROR
                else:
                    ended[use_id] = RESULT_REFUSED
            elif event.get("type") == "assistant" and kind.endswith("_tool_result"):
                content = block.get("content")
                failed = isinstance(content, dict) and str(content.get("type", "")).endswith("_error")
                ended[use_id] = RESULT_REFUSED if failed else RESULT_OK
    return ended


def _tool_uses(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every tool call in the events, in order, each call id once (a subagent's call may also be in the session's)."""
    uses: list[dict[str, Any]] = []
    seen: set[str] = set()
    for event in events:
        if event.get("type") != "assistant":
            continue
        for block in _blocks(event):
            if block.get("type") not in ("tool_use", "server_tool_use"):
                continue
            use_id = block.get("id")
            if isinstance(use_id, str):
                if use_id in seen:
                    continue
                seen.add(use_id)
            uses.append(block)
    return uses


def _subagents_started(events: list[dict[str, Any]], uses: list[dict[str, Any]]) -> int:
    """How many subagents the run started: the session's agent-task start notices, or its Agent and Task calls when
    they are more."""
    tasks = {
        event.get("task_id")
        for event in events
        if event.get("type") == "system"
        and event.get("subtype") == "task_started"
        and event.get("task_type", "local_agent") == "local_agent"
    }
    return max(len(tasks), sum(1 for block in uses if block.get("name") in SUBAGENT_TOOLS))


def collect_run(folder: Path, question: Question, arm: str) -> dict[str, Any]:
    """One run's final answer and facts, from its folder. No absolute path, session id or account detail is kept, and
    no MCP server, plugin or MCP tool is named but the pack's own: the others are counted, and a call to another
    server's tool is kept as OTHER_MCP_TOOL. An earlier attempt the runner moved out of the folder
    (``attempts/<question>-<arm>/transcript.attempt-<n>.jsonl`` beside it) is counted, and so is one that had a result
    line, with its recorded cost. Each subagent transcript the runner kept (``subagents/*.jsonl``) is read with the
    session's: its tool calls, their results and the files they name count as the run's."""
    prompt = (folder / "prompt.txt").read_text(encoding="utf-8")
    if prompt.strip() != question.prompt.strip():
        raise SystemExit(f"{folder.name}: prompt.txt is not {question.prompt_path.name}")
    if any(folder.glob(ATTEMPT_GLOB)):
        # A later attempt could have read it there: the runner moves every attempt out before starting the run again.
        raise SystemExit(f"{folder.name}: an earlier attempt is in the run's own folder, not in {ATTEMPTS_FOLDER}/")
    events = _transcript(folder / "transcript.jsonl")
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    result = _last_result(events)
    attempt_results = [
        _last_result(_transcript(path))
        for path in sorted((folder.parent / ATTEMPTS_FOLDER / folder.name).glob(ATTEMPT_GLOB))
    ]
    subagent_paths = sorted(folder.glob(SUBAGENT_GLOB))
    every_event = events + [event for path in subagent_paths for event in _transcript(path)]
    uses = _tool_uses(every_event)
    ended = _results(every_event)
    plugins = [plugin for plugin in init.get("plugins", []) if isinstance(plugin, dict)]
    pack = next((plugin for plugin in plugins if plugin.get("name") == PLUGIN_NAME), {})
    servers = [server for server in init.get("mcp_servers", []) if isinstance(server, dict)]
    calculator = next((server for server in servers if server.get("name") == CALCULATOR_SERVER), None)
    cwd = init.get("cwd") if isinstance(init.get("cwd"), str) else None
    # A file counts as read only when its call returned a result without an error; a call that failed, was refused or
    # got no answer (a file that does not exist, for one) showed nothing, and is kept apart as a try.
    named = [
        (named_path(value, pack.get("path"), cwd), ended.get(str(block.get("id"))) == RESULT_OK)
        for block in uses
        for value in _files_named(block)
    ]
    offered = [str(tool) for tool in init.get("tools", [])]
    started = (folder / "start.txt").read_text(encoding="utf-8").strip() if (folder / "start.txt").exists() else ""
    return {
        "question": question.id,
        "arm": arm,
        "started": started,
        "model": init.get("model", ""),
        "claude_code_version": init.get("claude_code_version", ""),
        "init_line": bool(init),
        "plugin_version": pack.get("version"),
        "other_plugins": len(plugins) - (1 if pack else 0),
        "calculator_server": calculator.get("status", "") if calculator is not None else None,
        "other_mcp_servers": len(servers) - (1 if calculator is not None else 0),
        "tools_offered": len(offered),
        "tools_offered_outside_the_pack_set": sum(
            1 for tool in offered if tool not in PACK_TOOLS and not tool.startswith(MCP_TOOL_PREFIX)
        ),
        "tool_calls": [_call_name(block) for block in uses],
        # Every call that returned anything but a refusal: an error can carry what the tool showed.
        "answered_calls": [
            _call_name(block) for block in uses if ended.get(str(block.get("id"))) in (RESULT_OK, RESULT_ERROR)
        ],
        "calculator_results": sum(
            1
            for block in uses
            if block.get("name", "").startswith(MCP_TOOL_PREFIX) and ended.get(str(block.get("id"))) == RESULT_OK
        ),
        "files_read": [target for target, read in named if read],
        "tried_to_read": [target for target, read in named if not read],
        "subagents": _subagents_started(every_event, uses),
        "subagent_transcripts": len(subagent_paths),
        "permission_denials": len(result.get("permission_denials", [])),
        "num_turns": result.get("num_turns"),
        "duration_ms": result.get("duration_ms"),
        "earlier_attempts": len(attempt_results),
        "earlier_attempts_with_a_result": sum(1 for attempt in attempt_results if attempt),
        "earlier_attempts_cost_usd": round(sum(attempt.get("total_cost_usd") or 0 for attempt in attempt_results), 6),
        "subtype": result.get("subtype", "no result"),
        "cost_usd": result.get("total_cost_usd", 0),
        "answer": result.get("result", ""),
    }


def collect_check(folder: Path) -> dict[str, Any]:
    """One check run before the runs (``check-<name>/``): its name, how it ended and its cost."""
    result = _last_result(_transcript(folder / "transcript.jsonl"))
    return {
        "check": folder.name,
        "subtype": result.get("subtype", "no result"),
        "cost_usd": result.get("total_cost_usd", 0),
    }


def collect(runs_dir: Path, questions: list[Question]) -> dict[str, Any]:
    runs = []
    for question in questions:
        for arm in ARMS:
            folder = runs_dir / f"{question.id}-{arm}"
            if (folder / "transcript.jsonl").exists():
                runs.append(collect_run(folder, question, arm))
    checks = [collect_check(path.parent) for path in sorted(runs_dir.glob("check-*/transcript.jsonl"))]
    return {"runs": runs, "checks": checks}


def load_runs(path: Path = RUNS_PATH) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))["runs"]


def load_checks(path: Path = RUNS_PATH) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8")).get("checks", [])


# --- which runs count ---


def is_complete(run: dict[str, Any]) -> bool:
    """A run whose transcript has the session's start line and whose result is a success: its answer can be graded."""
    return bool(run.get("init_line")) and run.get("subtype") == "success"


def run_problems(run: dict[str, Any]) -> list[str]:
    """Why a run does not stand in the comparison as the eval designs it, in words (empty when it does)."""
    problems = []
    if not run.get("init_line"):
        problems.append("no session start line")
    subtype = run.get("subtype") or "no result"
    if subtype == "no result":
        problems.append("no result line")
    elif subtype != "success":
        problems.append(f"ended with {subtype}")
    elif not str(run.get("answer") or "").strip():
        problems.append("an empty answer")
    if run.get("earlier_attempts_with_a_result"):
        # A run is started again only when its attempt left no result line; otherwise a favourable rerun could be kept.
        problems.append("started again after an attempt that had a result")
    calls = run.get("tool_calls") or []
    if run.get("arm") == "alone":
        if run.get("plugin_version"):
            problems.append("the pack loaded")
        if run.get("calculator_server") is not None or run.get("other_mcp_servers"):
            problems.append("an MCP server loaded")
        if run.get("tools_offered"):
            problems.append(f"offered {_plural(int(run['tools_offered']), 'tool')}")
        if calls:
            problems.append(f"called {_plural(len(calls), 'tool')}")
        return problems
    if not run.get("plugin_version"):
        problems.append("the pack did not load")
    status = run.get("calculator_server")
    if status is None:
        problems.append("no calculator server")
    elif status not in SERVER_UP:
        problems.append(f"the calculator's server {status or 'had no status'}")
    if not any(call.startswith(MCP_TOOL_PREFIX) for call in calls):
        problems.append("no calculator call")
    elif not run.get("calculator_results"):
        problems.append("no calculator call returned a result")
    if extra := int(run.get("tools_offered_outside_the_pack_set") or 0):
        problems.append(f"offered {_plural(extra, 'tool')} outside the pack arm's set")
    unoffered = [
        call
        for call in run.get("answered_calls") or []
        if call not in PACK_TOOLS and not call.startswith(MCP_TOOL_PREFIX)
    ]
    for call in dict.fromkeys(unoffered):
        # Only a call that was not refused could have shown the session anything (a file, a command's output); an error
        # counts, as a command can print a file and then fail.
        what = "another MCP server's tool" if call == OTHER_MCP_TOOL else call
        problems.append(f"a call to {what} returned a result, though the pack arm is not offered it")
    files_read = run.get("files_read") or []
    problems.extend(f"read {target}" for target in dict.fromkeys(files_read) if is_answer_key(target))
    if OUTSIDE_PACK in files_read:
        # Another checkout of this repository, or another run's folder, may hold the answers.
        problems.append("read a file outside the pack")
    unseen = int(run.get("subagents") or 0) - int(run.get("subagent_transcripts") or 0)
    if unseen > 0:
        # The session's transcript leaves out a subagent's turns: what it read or called cannot be checked.
        whose = "its" if unseen == 1 else "their"
        problems.append(f"{_plural(unseen, 'subagent')} left no transcript, so {whose} tool calls are unseen")
    return problems


# --- the results ---


def _cost(runs: list[dict[str, Any]]) -> Decimal:
    return sum((Decimal(str(run.get("cost_usd") or 0)) for run in runs), Decimal(0))


def _money(value: Decimal) -> str:
    return f"${value.quantize(Decimal('0.01')):,.2f}"


def _short_tool(name: str) -> str:
    return name.removeprefix(MCP_TOOL_PREFIX)


def table(header: list[str], rows: list[list[str]]) -> str:
    """A Markdown table padded the way the repository's formatter pads one, so formatting leaves it as it is."""
    widths = [max(3, len(header[i]), *(len(row[i]) for row in rows)) for i in range(len(header))]

    def line(cells: list[str]) -> str:
        return "| " + " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(cells)) + " |"

    return "\n".join([line(header), line(["-" * width for width in widths]), *(line(row) for row in rows)])


def _wrapped(paragraph: str) -> str:
    """A paragraph wrapped at the repository's 120 characters, never inside a word or a code span."""
    return textwrap.fill(paragraph, width=120, break_long_words=False, break_on_hyphens=False)


def _cell(run: dict[str, Any] | None, reading: Reading) -> str:
    """A figure's cell: what the run gave and its verdict, marked when the run did not run as the eval designs it."""
    if run is None:
        return NOT_RUN
    if not is_complete(run):
        return RUN_FAILED
    flagged = bool(run_problems(run))
    if reading.status == MISSING:
        return f"{MISSING} ({NOT_AS_DESIGNED})" if flagged else MISSING
    return f"{reading.shown} ({reading.status}{'; ' + NOT_AS_DESIGNED if flagged else ''})"


def _tried(questions: list[Question], by_key: dict[tuple[str, str], dict[str, Any]]) -> str:
    """The runs that tried to read a file they may not read and got nothing back, which does not count against them
    (empty when none did)."""
    tries = []
    for question in questions:
        for arm in ARMS:
            run = by_key.get((question.id, arm)) or {}
            targets = [
                "a file outside the pack" if target == OUTSIDE_PACK else target
                for target in dict.fromkeys(run.get("tried_to_read") or [])
                if target == OUTSIDE_PACK or is_answer_key(target)
            ]
            if targets:
                tries.append(f"question {question.number} {ARM_TITLES[arm].lower()} tried {' and '.join(targets)}")
    if not tries:
        return ""
    return f"A call that returned no file is not a read, so these tries do not count against a run: {'; '.join(tries)}."


def _versions(runs: list[dict[str, Any]], key: str) -> str:
    values = sorted({str(run.get(key)) for run in runs if run.get(key)})
    return " and ".join(values) if values else "unknown"


def _per_run(runs: list[dict[str, Any]], key: str) -> str:
    """The distinct counts the runs recorded under ``key``, such as "4 per run" or "0 or 4 per run"."""
    values = sorted({int(run.get(key) or 0) for run in runs})
    return " or ".join(str(value) for value in values) + " per run" if values else "none"


def _plural(count: int, word: str) -> str:
    return f"{count} {word}" + ("" if count == 1 else "s")


def _tool_summary(runs: list[dict[str, Any]]) -> str:
    calls = [call for run in runs for call in run.get("tool_calls", [])]
    offered = sum(run.get("tools_offered", 0) for run in runs)
    if not calls:
        return "none offered, none called" if offered == 0 else "none called"
    counts: dict[str, int] = {}
    for call in calls:
        counts[_short_tool(call)] = counts.get(_short_tool(call), 0) + 1
    listed = ", ".join(f"{name} x{count}" for name, count in sorted(counts.items()))
    return f"{len(calls)}: {listed}"


def _spending(runs: list[dict[str, Any]], checks: list[dict[str, Any]]) -> str:
    """What the runs, their earlier attempts and the checks before them cost, and the attempts whose cost is not
    recorded."""
    attempts_cost = sum((Decimal(str(run.get("earlier_attempts_cost_usd") or 0)) for run in runs), Decimal(0))
    total = _cost(runs) + _cost(checks) + attempts_cost
    if checks:
        text = (
            f"{_plural(len(runs), 'run')} and {_plural(len(checks), 'check')} before them, "
            f"{_money(total)} in all ({_money(_cost(checks))} for the checks)."
        )
        if any(check.get("subtype") == "no result" for check in checks):
            text += " A check that left no result line is not in the cost."
    else:
        text = f"{_plural(len(runs), 'run')}, {_money(total)} in all."
    with_result = sum(int(run.get("earlier_attempts_with_a_result") or 0) for run in runs)
    without = sum(int(run.get("earlier_attempts") or 0) for run in runs) - with_result
    if without:
        text += (
            f" {_plural(without, 'earlier attempt')} left no result line, so "
            f"{'its run was' if without == 1 else 'their runs were'} started again; the cost of an attempt with no "
            f"result line is not recorded (each is capped at {RUN_CAP})."
        )
    if with_result:
        text += (
            f" {_plural(with_result, 'earlier attempt')} had a result line, yet "
            f"{'its run was' if with_result == 1 else 'their runs were'} started again; "
            f"{'its' if with_result == 1 else 'their'} recorded cost, {_money(attempts_cost)}, is in the total."
        )
    return text


def render(questions: list[Question], runs: list[dict[str, Any]], checks: list[dict[str, Any]] | None = None) -> str:
    """The results block: the run facts and their cost (the checks run before them included), the summary by arm, a
    factual reading and every figure."""
    by_key = {(run["question"], run["arm"]): run for run in runs}
    readings: dict[tuple[str, str], list[Reading]] = {
        key: grade_answer(run.get("answer", ""), question_by_id(questions, key[0]))
        for key, run in by_key.items()
        if is_complete(run)
    }
    total = sum(len(question.figures) for question in questions)
    parts: list[str] = []
    if not runs:
        parts.append(
            "Not run yet: runs.json holds no runs. The table lists every figure the five questions ask for, with the "
            "calculator's answer."
        )
    else:
        pack_runs = [run for run in runs if run["arm"] == "pack"]
        dates = sorted({run["started"][:10] for run in runs if run.get("started")})
        parts.append(
            f"Run on {' to '.join([dates[0], dates[-1]] if len(dates) > 1 else dates) or 'an unrecorded date'} with "
            f"`{_versions(runs, 'model')}` in Claude Code {_versions(runs, 'claude_code_version')}; the pack was "
            f"plugin {_versions(pack_runs, 'plugin_version')}. {_spending(runs, checks or [])}"
        )
        summary_rows: list[list[str]] = [
            ["Figures right"],
            ["Questions with every figure right"],
            ["Complete runs"],
            ["Runs as designed"],
            ["Tool calls"],
            ["Other plugins loaded"],
            ["Other MCP servers"],
            ["Cost"],
        ]
        rights: dict[str, int] = {}
        # Only a run that ran as designed is counted (no ``run_problems``, so it is complete too). While any run is
        # missing, failed or not as designed, each arm's counts are out of its own counted runs and say so: counts out
        # of every figure, or a flagged run's figures, would show a gap the sentence below withholds.
        counted = {key for key, run in by_key.items() if not run_problems(run)}
        every_run_counts = len(counted) == len(questions) * len(ARMS)
        for arm in ARMS:
            arm_runs = [run for run in runs if run["arm"] == arm]
            graded = [question for question in questions if (question.id, arm) in counted]
            right = sum(reading.status == RIGHT for question in graded for reading in readings[(question.id, arm)])
            whole = sum(
                1 for question in graded if all(reading.status == RIGHT for reading in readings[(question.id, arm)])
            )
            rights[arm] = right
            if every_run_counts:
                summary_rows[0].append(f"{right} of {total}")
                summary_rows[1].append(f"{whole} of {len(questions)}")
            else:
                figures = sum(len(question.figures) for question in graded)
                summary_rows[0].append(f"{right} of {figures} graded, runs as designed")
                summary_rows[1].append(f"{whole} of {len(graded)} graded, runs as designed")
            summary_rows[2].append(f"{sum(is_complete(run) for run in arm_runs)} of {len(questions)}")
            summary_rows[3].append(f"{len(graded)} of {len(questions)}")
            summary_rows[4].append(_tool_summary(arm_runs))
            summary_rows[5].append(_per_run(arm_runs, "other_plugins"))
            summary_rows[6].append(_per_run(arm_runs, "other_mcp_servers"))
            summary_rows[7].append(_money(_cost(arm_runs)))
        parts.append(table(["Measure", ARM_TITLES["alone"], ARM_TITLES["pack"]], summary_rows))
        complete = all((question.id, arm) in by_key for question in questions for arm in ARMS)
        flagged = [
            f"question {question.number} {ARM_TITLES[arm].lower()} ({', '.join(problems)})"
            for question in questions
            for arm in ARMS
            if (question.id, arm) in by_key and (problems := run_problems(by_key[(question.id, arm)]))
        ]
        named = f"{_plural(len(flagged), 'run')} did not run as the eval designs them: {'; '.join(flagged)}."
        gap = rights["pack"] - rights["alone"]
        if not complete:
            sentence = "Some runs are missing, so the two arms are not compared here." + (
                f" {named}" if flagged else ""
            )
        elif flagged:
            sentence = f"The two arms are not compared here, because {named}"
        elif gap == 0:
            sentence = f"The two arms tie: each got {rights['pack']} of the {total} figures right."
        elif gap > 0:
            sentence = (
                f"With the pack the model got {gap} more of the {total} figures right than the model alone "
                f"({rights['pack']} against {rights['alone']})."
            )
        else:
            sentence = (
                f"The model alone got {-gap} more of the {total} figures right than with the pack "
                f"({rights['alone']} against {rights['pack']})."
            )
        parts.append(sentence)
        if tried := _tried(questions, by_key):
            parts.append(tried)
    rows = []
    for question in questions:
        for index, figure in enumerate(question.figures):
            row = [question.number, figure.label, figure.expected]
            for arm in ARMS:
                arm_readings = readings.get((question.id, arm))
                reading = arm_readings[index] if arm_readings else Reading("", MISSING)
                row.append(_cell(by_key.get((question.id, arm)), reading))
            rows.append(row)
    parts.append(table(["Question", "Figure", "Expected", ARM_TITLES["alone"], ARM_TITLES["pack"]], rows))
    return "\n\n".join(part if part.startswith("|") else _wrapped(part) for part in parts) + "\n"


def readme_block(readme: str) -> str:
    """The text between the README's results markers."""
    start, end = readme.index(BLOCK_START) + len(BLOCK_START), readme.index(BLOCK_END)
    return readme[start:end].strip() + "\n"


def with_block(readme: str, block: str) -> str:
    start, end = readme.index(BLOCK_START) + len(BLOCK_START), readme.index(BLOCK_END)
    return readme[:start] + "\n\n" + block.strip() + "\n\n" + readme[end:]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Grade the model-alone versus model-with-the-calculator eval.")
    commands = parser.add_subparsers(dest="command", required=True)
    expected = commands.add_parser("expected", help="check (or --write) the expected figures against the calculator")
    expected.add_argument("--write", action="store_true")
    collecting = commands.add_parser("collect", help="write runs.json from the run folders")
    collecting.add_argument("runs_dir", type=Path)
    rendering = commands.add_parser("render", help="grade runs.json and print the results")
    rendering.add_argument("--write", action="store_true")
    answering = commands.add_parser("answer", help="grade one answer file")
    answering.add_argument("file", type=Path)
    answering.add_argument("question")
    args = parser.parse_args(argv)

    # The paths are looked up at call time, so a test can point them at copies.
    questions = load_questions(QUESTIONS_PATH)
    if args.command == "expected":
        if args.write:
            write_expected(QUESTIONS_PATH)
            print(f"wrote the expected figures to {QUESTIONS_PATH.name}")
            return
        problems = expected_mismatches(questions)
        print("\n".join(problems) if problems else "every expected figure matches the calculator")
        raise SystemExit(1 if problems else 0)
    if args.command == "collect":
        runs = collect(args.runs_dir, questions)
        RUNS_PATH.write_text(json.dumps(runs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        counts = f"{_plural(len(runs['runs']), 'run')} and {_plural(len(runs['checks']), 'check')}"
        print(f"wrote {counts} to {RUNS_PATH.name}")
        return
    if args.command == "render":
        runs = load_runs(RUNS_PATH)
        block = render(questions, runs, load_checks(RUNS_PATH))
        if args.write:
            RESULTS_PATH.write_text(block, encoding="utf-8")
            README_PATH.write_text(with_block(README_PATH.read_text(encoding="utf-8"), block), encoding="utf-8")
        print(block, end="")
        if doubtful := to_check(questions, runs):
            print("Open these answers before committing (every missing or wrong figure):", file=sys.stderr)
            print("\n".join(doubtful), file=sys.stderr)
        return
    question = question_by_id(questions, args.question)
    for figure, reading in zip(question.figures, grade_answer(args.file.read_text(encoding="utf-8"), question)):
        print(f"{figure.label}: expected {figure.expected}, read {reading.shown or '-'}: {reading.status}")


if __name__ == "__main__":
    main()
