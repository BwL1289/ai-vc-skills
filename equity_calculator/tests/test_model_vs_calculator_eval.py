"""The model-alone versus model-with-the-calculator eval in evals/model-vs-calculator/ stays true to the calculator.

Every expected figure in questions.json is what the calculator gives for the question's call, each prompt ends with the
lines its figures are read from and names no tool, the grader reads answers the way its README says, a run that failed
or did not run as designed is named and keeps the arms from being compared, and the committed results (results.md and
the README's results block) are exactly what the grader makes of the final answers stored in runs.json, which keeps no
absolute path, session detail or other server's or plugin's name. The answers and transcripts below are written for
these tests, never a model's.
"""

from __future__ import annotations

import asyncio
import importlib.util
import json
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from equity_calculator.__main__ import run

_ROOT = Path(__file__).resolve().parents[2]
_EVAL = _ROOT / "evals" / "model-vs-calculator"


def _load_grader() -> ModuleType:
    spec = importlib.util.spec_from_file_location("model_vs_calculator_grade", _EVAL / "grade.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up while the class is made
    spec.loader.exec_module(module)
    return module


grade = _load_grader()
_QUESTIONS = grade.load_questions()
_SYMBOL = {"money": "$", "price": "$", "percent": "%", "months": "months"}
_PRECISION = {
    "money": "money to the cent",
    "price": "prices per share to 6 decimal places",
    "percent": "percents to 4 decimal places",
    "months": "months to 2 decimal places",
}


def _flat(text: str) -> str:
    """Text with its table padding and line breaks evened out, as the repository's formatter may change them."""
    lines = [re.sub(r"\s+", " ", re.sub(r"-{3,}", "---", line)).strip() for line in text.strip().splitlines()]
    return "\n".join(line for line in lines if line)


def _prose(text: str) -> str:
    """Text with every run of white space, line breaks included, made one space: a wrapped sentence reads whole."""
    return re.sub(r"\s+", " ", text)


def _answer_from(question: Any, values: dict[str, str] | None = None) -> str:
    """An answer that ends with the prompt's lines, filled in with the expected figures (or ``values`` by key)."""
    lines = [f"{figure.label}: {(values or {}).get(figure.key, figure.expected)}" for figure in question.figures]
    return "Working, in a few lines.\n\n" + "\n".join(lines) + "\n"


def test_there_are_five_questions_on_made_up_companies() -> None:
    assert [question.id for question in _QUESTIONS] == ["q1", "q2", "q3", "q4", "q5"]
    assert [question.company for question in _QUESTIONS] == [f"Company M{n}" for n in range(1, 6)]
    assert sum(len(question.figures) for question in _QUESTIONS) == 28
    for question in _QUESTIONS:
        keys = [figure.key for figure in question.figures]
        assert len(keys) == len(set(keys)), question.id


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_every_expected_figure_is_the_calculators(question: Any) -> None:
    result = json.loads(asyncio.run(run([*question.argv, "--json"])))
    for figure in question.figures:
        assert grade.expected_figure(result, figure) == (figure.expected, figure.exact), (question.id, figure.key)


def test_the_expected_command_agrees_through_the_calculators_command_line() -> None:
    assert grade.expected_mismatches(_QUESTIONS) == []


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_each_prompt_ends_with_the_lines_its_figures_are_read_from(question: Any) -> None:
    lines = [line for line in question.prompt.splitlines() if line.strip()]
    template = [f"{figure.label}: {_SYMBOL[figure.unit]}" for figure in question.figures]

    assert lines[-len(template) :] == template
    assert lines[-len(template) - 1].endswith("end your answer with exactly these lines, filled in:")
    for unit in {figure.unit for figure in question.figures}:
        assert _PRECISION[unit] in question.prompt or _PRECISION[unit].split(" to ")[1] in question.prompt, unit


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_no_prompt_names_a_tool_or_the_pack(question: Any) -> None:
    lowered = question.prompt.lower()
    for word in ("calculator", "equity_", "mcp", "tool", "skill", "plugin", "claude"):
        assert word not in lowered, (question.id, word)


def test_question_2_says_who_the_existing_holders_are() -> None:
    # The calculator's existing holders are the issued shares only (64.6792%); counting the unissued pool as well gives
    # 68.0833%, so the prompt has to say which, as questions 1 and 5 do for their effective pre-money.
    prompt = _prose(grade.question_by_id(_QUESTIONS, "q2").prompt)

    assert (
        "The existing holders are the 7,600,000 issued shares; the unissued option pool is not part of their" in prompt
    )


_ROUNDING = (
    "Shares need not be whole numbers; keep every working value unrounded and round only the figures you report."
)


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_each_prompt_says_shares_need_not_be_whole_and_no_working_value_is_rounded(question: Any) -> None:
    # The calculator keeps exact fractions. Question 1's effective pre-money from whole new shares is $10,058,824.71
    # and from the price rounded to 6 places $10,058,828.00, both wrong against $10,058,823.53, so the prompt says it.
    assert _ROUNDING in _prose(question.prompt)


def test_every_label_is_read_from_its_own_line_only() -> None:
    for question in _QUESTIONS:
        keys = [grade._label_key(figure.label) for figure in question.figures]
        for key in keys:
            assert [other for other in keys if grade._matches(other, key)] == [key], (question.id, key)


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_an_answer_with_the_expected_figures_is_right_on_every_figure(question: Any) -> None:
    readings = grade.grade_answer(_answer_from(question), question)

    assert [reading.status for reading in readings] == [grade.RIGHT] * len(question.figures)
    assert [reading.shown for reading in readings] == [
        figure.expected.removesuffix(" months") for figure in question.figures
    ]


_Q1 = grade.question_by_id(_QUESTIONS, "q1")
_Q5 = grade.question_by_id(_QUESTIONS, "q5")


@pytest.mark.parametrize(
    ("line", "shown", "status"),
    [
        ("Round price per share: $1.058824", "$1.058824", "right"),
        ("**Round price per share:** $1.058824", "$1.058824", "right"),
        ("- Round price per share: $1.0588235", "$1.0588235", "right"),
        ("3. Round price per share (p): $1.058824", "$1.058824", "right"),
        ("| Round price per share | $1.058824 |", "$1.058824", "right"),
        ("Round price per share: 18/17 = $1.058824", "$1.058824", "right"),
        ("Round price per share: $18,000,000 / $17,000,000 = $1.058824", "$1.058824", "right"),
        ("Round price per share: $1.058824/share", "$1.058824", "right"),
        ("Round price per share: $1.058824 / sh", "$1.058824", "right"),
        ("Round price per share: $3,000,000 ÷ 2,833,333.33 = $1.058824", "$1.058824", "right"),
        ("Round price per share: $1.058824 (= $15,000,000 / 14,166,666.67)", "$1.058824", "right"),
        ("Round price per share: $1.058824 ≈ 18/17", "$1.058824", "right"),
        ("Round price per share: $3,000,000 ÷ 2,833,333.33", "", "missing"),
        ("Round price per share: 1/2", "", "missing"),
        ("Round price per share: $1.0588", "$1.0588", "wrong"),
        ("Round price per share: $1.058823", "$1.058823", "wrong"),
        ("Round price per share: $1.058825", "$1.058825", "wrong"),
        ("Round price per share: see above", "", "missing"),
        ("Price per share: $1.058824", "", "missing"),
    ],
)
def test_the_reader_on_one_price_line(line: str, shown: str, status: str) -> None:
    reading = grade.read_figure(f"Some working.\n{line}\n", _Q1.figures[0])

    assert (reading.shown, reading.status) == (shown, status)


@pytest.mark.parametrize(
    ("line", "index", "status"),
    [
        ("Founders’ ownership after the round: 60%", 4, "right"),
        ("Founder's ownership after the round: 60%", 4, "right"),
        ("Founder ownership after the round: 60.0000%", 4, "right"),
        ("SAFE 1's ownership after the round: 1.83824%", 5, "right"),
        ("SAFE 2 ownership after the round: 1.1028%", 6, "wrong"),
        ("SAFE 2 ownership after the round: 1.1029 %", 6, "right"),
        ("SAFE 1 conversion price: $0.768", 1, "right"),
        ("Effective pre-money: $10,058,823.53", 3, "right"),
        ("Effective pre-money: $10.06M", 3, "wrong"),
        ("Effective pre-money: $10,058,824", 3, "wrong"),
    ],
)
def test_the_reader_on_labels_and_places(line: str, index: int, status: str) -> None:
    assert grade.read_figure(line + "\n", _Q1.figures[index]).status == status


@pytest.mark.parametrize(
    ("value", "shown", "status"),
    [
        ("9,500,000 × $1.058824 = $10,058,823.53", "$10,058,823.53", "right"),
        ("9,500,000 x $1.058824 = $10,058,823.53", "$10,058,823.53", "right"),
        ("9,500,000 * $1.058824 = $10,058,823.53", "$10,058,823.53", "right"),
        ("9,500,000 shares × $1.058824/share = $10,058,823.53", "$10,058,823.53", "right"),
        ("$10,058,823.53 (= 9,500,000 × $1.058824)", "$10,058,823.53", "right"),
        ("$10,058,823.53 = 9,500,000 shares × $1.058824/share", "$10,058,823.53", "right"),
        ("**$10,058,823.53**", "$10,058,823.53", "right"),
        ("9,500,000 × $1.058824 = $10,058,828.00", "$10,058,828.00", "wrong"),
        ("9,500,000 × $1.058824", "", "missing"),
    ],
)
def test_working_on_the_answer_line_is_read_as_its_result(value: str, shown: str, status: str) -> None:
    reading = grade.read_figure(f"Effective pre-money: {value}\n", _Q1.figures[3])

    assert (reading.shown, reading.status) == (shown, status)


@pytest.mark.parametrize(
    ("value", "shown", "status"),
    [
        ("($800,000 + $3,500,000) / ($275,000 - $40,000) = 18.30 months", "18.30", "right"),
        ("18.30 months ($4,300,000 / $235,000 a month)", "18.30", "right"),
        ("$4,300,000 / ($275,000 - $40,000)", "", "missing"),
    ],
)
def test_a_minus_and_brackets_in_a_working_are_signs(value: str, shown: str, status: str) -> None:
    reading = grade.read_figure(f"Runway: {value}\n", _Q5.figures[5])

    assert (reading.shown, reading.status) == (shown, status)


def test_the_last_labelled_line_decides() -> None:
    answer = "Round price per share: $1.058824 (first try)\n\nRound price per share: $1.06\n"

    assert grade.read_figure(answer, _Q1.figures[0]) == grade.Reading("$1.06", "wrong")


def test_a_unit_after_a_slash_is_no_fraction_on_a_payout_line() -> None:
    q3 = grade.question_by_id(_QUESTIONS, "q3")

    assert grade.read_figure("Payout per common share: $0.684211 / sh\n", q3.figures[3]) == grade.Reading(
        "$0.684211", "right"
    )


def test_months_money_and_a_minus_sign_are_read() -> None:
    answer = "Runway: 18.3 months\nPost-money valuation: $17.5 million\nRound price per share: −$1.391813\n"
    readings = grade.grade_answer(answer, _Q5)

    assert [(reading.shown, reading.status) for reading in readings] == [
        ("$17.5 million", "right"),
        ("", "missing"),
        ("-$1.391813", "wrong"),
        ("", "missing"),
        ("", "missing"),
        ("18.3", "right"),
    ]


_PACK_ROOT = "/somewhere/private/ai-vc-skills"
_RUN_FOLDER = "/somewhere/runs/the-run"
_BUILT_IN = [{"name": f"built-in-{n}", "path": "builtin"} for n in range(4)]
_CALCULATOR = grade.MCP_TOOL_PREFIX + "equity_deal_check"


def _write_run(
    folder: Path,
    question: Any,
    *,
    answer: str,
    tools: list[str],
    calls: list[str],
    cost: float,
    subtype: str | None = "success",
    init: bool = True,
    server: str | None = "pending",
    extra_servers: tuple[str, ...] = (),
    reads: tuple[str, ...] = (),
    searches: tuple[tuple[str, dict[str, Any]], ...] = (),
    errors: tuple[str, ...] = (),
    error_texts: dict[str, Any] | None = None,
    tail: str = "",
) -> None:
    """A run folder with a transcript shaped like Claude Code's stream-json one. A pack run (one offered tools) loads
    the pack from _PACK_ROOT; ``calls`` are tool uses answered by a tool result (for a name in ``errors``, an error:
    Claude Code's refusal of an unknown tool, or the content ``error_texts`` gives that name), ``reads`` are Read calls
    of those paths, ``searches`` other calls with their inputs (Grep, Glob), ``subtype`` None leaves out the result line
    and ``tail`` is appended."""
    folder.mkdir(parents=True)
    (folder / "prompt.txt").write_text(question.prompt, encoding="utf-8")
    (folder / "start.txt").write_text("2026-12-06T01:02:03Z\n", encoding="utf-8")
    pack = bool(tools)
    plugins = [*([{"name": "ai-vc-skills", "path": _PACK_ROOT, "version": "0.3.14"}] if pack else []), *_BUILT_IN]
    servers = [{"name": grade.CALCULATOR_SERVER, "status": server}] if pack and server is not None else []
    servers += [{"name": name, "status": "connected"} for name in extra_servers]
    events: list[dict[str, Any]] = []
    if init:
        events.append(
            {
                "type": "system",
                "subtype": "init",
                "cwd": _RUN_FOLDER,
                "session_id": "a-session",
                "model": "claude-fable-5-2",
                "claude_code_version": "2.1.337",
                "tools": tools,
                "plugins": plugins,
                "mcp_servers": servers,
            }
        )
    uses = [(name, {}) for name in calls] + [("Read", {"file_path": path}) for path in reads] + list(searches)
    for number, (name, inputs) in enumerate(uses):
        use_id = f"toolu_{number}"
        events.append(
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "id": use_id, "name": name, "input": inputs}]},
            }
        )
        content: Any = "a result"
        if name in errors:
            refusal = f"<tool_use_error>Error: No such tool available: {name}</tool_use_error>"
            content = (error_texts or {}).get(name, refusal)
        result = {"type": "tool_result", "tool_use_id": use_id, "content": content, "is_error": name in errors}
        events.append({"type": "user", "message": {"content": [result]}})
    if subtype is not None:
        events.append(
            {
                "type": "result",
                "subtype": subtype,
                "session_id": "a-session",
                "total_cost_usd": cost,
                "num_turns": 1 + len(uses),
                "duration_ms": 1000,
                "permission_denials": [],
                **({"result": answer} if subtype == "success" else {}),
            }
        )
    text = "".join(json.dumps(event) + "\n" for event in events) + tail
    (folder / "transcript.jsonl").write_text(text, encoding="utf-8")


def _collect_one(tmp_path: Path, arm: str, **kwargs: Any) -> dict[str, Any]:
    _write_run(tmp_path / f"q1-{arm}", _Q1, **kwargs)
    (run,) = grade.collect(tmp_path, _QUESTIONS)["runs"]
    return run


def _pack_run(tmp_path: Path, **kwargs: Any) -> dict[str, Any]:
    settings: dict[str, Any] = {"answer": "pack", "tools": ["Skill", _CALCULATOR], "calls": [_CALCULATOR], "cost": 1.5}
    return _collect_one(tmp_path, "pack", **(settings | kwargs))


def test_collect_keeps_the_answer_and_facts_and_no_path(tmp_path: Path) -> None:
    _write_run(tmp_path / "q1-alone", _Q1, answer="alone", tools=[], calls=[], cost=0.25)
    _write_run(
        tmp_path / "q1-pack", _Q1, answer="pack", tools=["Skill", _CALCULATOR], calls=["Skill", _CALCULATOR], cost=1.5
    )

    runs = grade.collect(tmp_path, _QUESTIONS)["runs"]
    text = json.dumps(runs)

    assert [(entry["question"], entry["arm"], entry["answer"]) for entry in runs] == [
        ("q1", "alone", "alone"),
        ("q1", "pack", "pack"),
    ]
    assert runs[0]["tools_offered"] == 0 and runs[0]["tool_calls"] == [] and runs[0]["plugin_version"] is None
    assert runs[0]["calculator_server"] is None and runs[0]["other_plugins"] == 4
    assert runs[1]["tool_calls"] == ["Skill", _CALCULATOR] and runs[1]["plugin_version"] == "0.3.14"
    assert runs[1]["calculator_server"] == "pending" and runs[1]["calculator_results"] == 1
    assert runs[1]["claude_code_version"] == "2.1.337" and runs[1]["started"] == "2026-12-06T01:02:03Z"
    assert runs[0]["init_line"] and runs[1]["subtype"] == "success"
    assert [grade.run_problems(entry) for entry in runs] == [[], []]
    assert "/somewhere" not in text and "a-session" not in text and "built-in" not in text


def test_collect_names_no_server_or_plugin_but_the_packs_own(tmp_path: Path) -> None:
    run = _pack_run(tmp_path, extra_servers=("a-private-server", "another-one"))

    assert run["calculator_server"] == "pending" and run["other_mcp_servers"] == 2 and run["other_plugins"] == 4
    assert "a-private-server" not in json.dumps(run) and "built-in" not in json.dumps(run)


def test_collect_counts_a_server_tool_use_as_a_call(tmp_path: Path) -> None:
    _write_run(tmp_path / "q1-alone", _Q1, answer="alone", tools=[], calls=[], cost=0.25)
    path = tmp_path / "q1-alone" / "transcript.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    search = {
        "type": "assistant",
        "message": {"content": [{"type": "server_tool_use", "id": "s1", "name": "web_search"}]},
    }
    path.write_text("\n".join([lines[0], json.dumps(search), *lines[1:]]) + "\n", encoding="utf-8")

    (run,) = grade.collect(tmp_path, _QUESTIONS)["runs"]

    assert run["tool_calls"] == ["web_search"]
    assert grade.run_problems(run) == ["called 1 tool"]


def test_collect_on_a_run_stopped_by_its_budget_cap(tmp_path: Path) -> None:
    run = _collect_one(tmp_path, "alone", answer="", tools=[], calls=[], cost=3.02, subtype="error_max_budget_usd")

    assert (run["subtype"], run["answer"], run["cost_usd"]) == ("error_max_budget_usd", "", 3.02)
    assert not grade.is_complete(run)
    assert grade.run_problems(run) == ["ended with error_max_budget_usd"]


def test_collect_on_an_empty_transcript(tmp_path: Path) -> None:
    run = _collect_one(tmp_path, "alone", answer="", tools=[], calls=[], cost=0, subtype=None, init=False)

    assert (run["init_line"], run["subtype"], run["cost_usd"], run["tools_offered"]) == (False, "no result", 0, 0)
    assert grade.run_problems(run) == ["no session start line", "no result line"]


def test_collect_on_a_transcript_with_no_start_line_and_a_cut_last_line(tmp_path: Path) -> None:
    run = _pack_run(tmp_path, init=False, tail='{"type": "assist')

    assert not run["init_line"] and run["plugin_version"] is None and run["calculator_server"] is None
    assert grade.run_problems(run) == ["no session start line", "the pack did not load", "no calculator server"]


def test_a_pack_run_whose_calculator_failed_or_was_never_called_is_named(tmp_path: Path) -> None:
    failed = _pack_run(tmp_path / "a", server="failed", calls=["Skill", _CALCULATOR], errors=(_CALCULATOR,))
    never = _pack_run(tmp_path / "b", calls=["Skill"])

    assert grade.run_problems(failed) == ["the calculator's server failed", "no calculator call returned a result"]
    assert grade.run_problems(never) == ["no calculator call"]


def test_collect_keeps_each_file_read_inside_the_pack_and_flags_the_answer_key(tmp_path: Path) -> None:
    reads = (
        f"{_PACK_ROOT}/skills/vc-deal-math/SKILL.md",
        f"{_PACK_ROOT}/evals/model-vs-calculator/questions.json",
        f"{_PACK_ROOT}/skills/../README.md",
        "/somewhere/else/notes.md",
    )
    run = _pack_run(tmp_path, reads=reads)

    assert run["files_read"] == [
        "skills/vc-deal-math/SKILL.md",
        "evals/model-vs-calculator/questions.json",
        "README.md",
        grade.OUTSIDE_PACK,
    ]
    assert "/somewhere" not in json.dumps(run)
    assert grade.run_problems(run) == [
        "read evals/model-vs-calculator/questions.json",
        "read README.md",
        "read a file outside the pack",
    ]


_NOT_OFFERED = "returned a result, though the pack arm is not offered it"


def test_collect_keeps_the_folders_a_search_names_and_flags_the_answer_key(tmp_path: Path) -> None:
    # The pack arm is offered no search tool; were one called, Grep and Glob name a folder in ``path`` (and Glob may
    # give an absolute pattern), and a search with no path runs in the run's own folder and names nothing.
    searches = (
        ("Grep", {"pattern": "68%", "path": f"{_PACK_ROOT}/evals"}),
        ("Glob", {"pattern": "**/*.md", "path": f"{_PACK_ROOT}/skills"}),
        ("Glob", {"pattern": f"{_PACK_ROOT}/examples/*.sh"}),
        ("Grep", {"pattern": "/api/"}),
    )
    run = _pack_run(tmp_path, searches=searches)

    assert run["files_read"] == ["evals", "skills", "examples/*.sh"]
    assert grade.run_problems(run) == [
        f"a call to Grep {_NOT_OFFERED}",
        f"a call to Glob {_NOT_OFFERED}",
        "read evals",
        "read examples/*.sh",
    ]


def test_a_pack_run_that_searched_outside_the_pack_is_named(tmp_path: Path) -> None:
    run = _pack_run(tmp_path, searches=(("Grep", {"pattern": "Effective", "path": "/somewhere/else"}),))

    assert run["files_read"] == [grade.OUTSIDE_PACK]
    assert grade.run_problems(run) == [f"a call to Grep {_NOT_OFFERED}", "read a file outside the pack"]


def test_a_pack_run_whose_call_to_a_tool_it_is_not_offered_returned_a_result_is_named(tmp_path: Path) -> None:
    # A read-only Bash command ran in an earlier pack run with these flags but no --tools, and the file check cannot
    # see what a command reads. A call that came back as an error (the tool was not there) showed nothing.
    command = ("Bash", {"command": f"cat {_PACK_ROOT}/evals/model-vs-calculator/questions.json"})
    ran = _pack_run(tmp_path / "a", searches=(command,))
    refused = _pack_run(tmp_path / "b", searches=(command,), errors=("Bash",))

    assert ran["tool_calls"] == [_CALCULATOR, "Bash"] and ran["answered_calls"] == [_CALCULATOR, "Bash"]
    assert ran["files_read"] == []
    assert grade.run_problems(ran) == [f"a call to Bash {_NOT_OFFERED}"]
    assert refused["answered_calls"] == [_CALCULATOR] and grade.run_problems(refused) == []


_QUESTIONS_JSON = f"{_PACK_ROOT}/evals/model-vs-calculator/questions.json"


@pytest.mark.parametrize(
    "content",
    [
        "Exit code 2\n{\n  \"questions\": [...]\n}\nls: cannot access 'nothing-here': No such file or directory",
        [{"type": "text", "text": "Exit code 1\ntotal 24\n-rw-rw-r-- 1 someone group 172 prompt.txt"}],
        "Exit code 1",
    ],
)
def test_an_error_that_carries_a_commands_output_is_an_answer(tmp_path: Path, content: Any) -> None:
    # A command that printed a file and then failed comes back as an error with the file in it; Claude Code 2.1.330
    # returned "ls -la && cat ..." that way. Any error but a refusal counts, as it may hold what the command showed.
    command = ("Bash", {"command": f"cat {_QUESTIONS_JSON}; ls nothing-here"})
    run = _pack_run(tmp_path, searches=(command,), errors=("Bash",), error_texts={"Bash": content})

    assert run["answered_calls"] == [_CALCULATOR, "Bash"] and run["files_read"] == []
    assert grade.run_problems(run) == [f"a call to Bash {_NOT_OFFERED}"]


@pytest.mark.parametrize(
    "refusal",
    [
        "<tool_use_error>Error: No such tool available: Bash</tool_use_error>",
        "This command requires approval",
        "This Bash command contains multiple operations. The following parts require approval: ls a, ls b",
        "This Bash command contains multiple operations. The following part requires approval: ls a",
        "ls in '/somewhere/else' was blocked. For security, Claude Code may only list files in the allowed directories",
        "A variable in this command can't be checked before it runs",
        "This command can't be checked before it runs",
        "Claude requested permissions to use Bash, but you haven't granted it yet.",
        "",
        [],
    ],
)
def test_a_refused_call_showed_nothing_and_is_not_named(tmp_path: Path, refusal: Any) -> None:
    # Claude Code's own refusals, as earlier pack transcripts hold them, and an error with no text.
    command = ("Bash", {"command": f"cat {_QUESTIONS_JSON}"})
    run = _pack_run(tmp_path, searches=(command,), errors=("Bash",), error_texts={"Bash": refusal})

    assert run["answered_calls"] == [_CALCULATOR] and grade.run_problems(run) == []


def test_a_calculator_error_is_an_answer_but_not_a_calculator_result(tmp_path: Path) -> None:
    error = "Error executing tool equity_pool: 1 validation error for toolArguments"
    run = _pack_run(tmp_path, errors=(_CALCULATOR,), error_texts={_CALCULATOR: error})

    assert run["answered_calls"] == [_CALCULATOR] and run["calculator_results"] == 0
    assert grade.run_problems(run) == ["no calculator call returned a result"]


def test_a_read_that_returned_no_file_is_a_try_not_a_read(tmp_path: Path) -> None:
    # One earlier pack session opened by trying a file outside its folder that did not exist; that showed nothing, so
    # it is kept as a try, listed in the results and not held against the run. A read that returned the file counts.
    missing = (
        "<tool_use_error>File does not exist. Note: your current working directory is /somewhere.</tool_use_error>"
    )
    reads = ("/somewhere/else/.claude/memory.md", _QUESTIONS_JSON, f"{_PACK_ROOT}/skills/vc-deal-math/SKILL.md")
    tried = _pack_run(tmp_path / "a", reads=reads, errors=("Read",), error_texts={"Read": missing})
    read = _pack_run(tmp_path / "b", reads=reads[1:2])

    assert tried["files_read"] == [] and grade.run_problems(tried) == []
    assert tried["tried_to_read"] == [
        grade.OUTSIDE_PACK,
        "evals/model-vs-calculator/questions.json",
        "skills/vc-deal-math/SKILL.md",
    ]
    assert read["files_read"] == ["evals/model-vs-calculator/questions.json"] and read["tried_to_read"] == []
    assert grade.run_problems(read) == ["read evals/model-vs-calculator/questions.json"]
    assert "/somewhere" not in json.dumps(tried)

    runs = _runs({})
    runs[1]["tried_to_read"] = tried["tried_to_read"]
    block = _prose(grade.render(_QUESTIONS, runs))
    assert "The two arms tie" in block
    assert (
        "A call that returned no file is not a read, so these tries do not count against a run: question 1 with the "
        "pack tried a file outside the pack and evals/model-vs-calculator/questions.json."
    ) in block


def test_a_call_that_got_no_answer_names_no_file_read(tmp_path: Path) -> None:
    # A run stopped while a Read was running has the call and no result: the file was never shown.
    _write_run(tmp_path / "q1-pack", _Q1, answer="", tools=["Read", _CALCULATOR], calls=[_CALCULATOR], cost=0.5)
    path = tmp_path / "q1-pack" / "transcript.jsonl"
    use = {"type": "tool_use", "id": "cut", "name": "Read", "input": {"file_path": _QUESTIONS_JSON}}
    lines = path.read_text(encoding="utf-8").splitlines()
    cut = json.dumps({"type": "assistant", "message": {"content": [use]}})
    path.write_text("\n".join([*lines[:-1], cut, lines[-1]]) + "\n", encoding="utf-8")

    (run,) = grade.collect(tmp_path, _QUESTIONS)["runs"]

    assert run["tool_calls"] == [_CALCULATOR, "Read"] and run["answered_calls"] == [_CALCULATOR]
    assert (run["files_read"], run["tried_to_read"]) == ([], ["evals/model-vs-calculator/questions.json"])


def test_a_pack_run_offered_a_tool_outside_its_set_is_named(tmp_path: Path) -> None:
    run = _pack_run(tmp_path, tools=["Task", "Read", "Skill", "ToolSearch", "Bash", "Write", _CALCULATOR])

    assert run["tools_offered"] == 7 and run["tools_offered_outside_the_pack_set"] == 2
    assert grade.run_problems(run) == ["offered 2 tools outside the pack arm's set"]


def test_a_file_in_the_runs_own_folder_is_not_outside_the_pack(tmp_path: Path) -> None:
    # The run's own folder holds only its prompt, start time, transcript and errors; a write there is still named, as
    # the pack arm is offered no tool that writes.
    reads = (f"{_RUN_FOLDER}/prompt.txt", f"{_RUN_FOLDER}/../q1-alone/transcript.jsonl")
    write = ("Write", {"file_path": f"{_RUN_FOLDER}/answer.md", "content": "an answer"})
    run = _pack_run(tmp_path, reads=reads, searches=(write,))

    assert run["files_read"] == [grade.OWN_FOLDER, grade.OUTSIDE_PACK, grade.OWN_FOLDER]
    assert not grade.is_answer_key(grade.OWN_FOLDER)
    assert grade.run_problems(run) == [f"a call to Write {_NOT_OFFERED}", "read a file outside the pack"]
    assert grade.run_problems(_pack_run(tmp_path / "b", reads=reads[:1])) == []
    assert "/somewhere" not in json.dumps(run)


def test_a_call_to_another_mcp_servers_tool_is_kept_and_shown_without_its_name(tmp_path: Path) -> None:
    run = _pack_run(tmp_path, calls=[_CALCULATOR, "mcp__a-private-server__lookup"])
    runs = _runs({})
    runs[1] |= {key: run[key] for key in ("tool_calls", "answered_calls")}
    block = grade.render(_QUESTIONS, runs)

    assert run["tool_calls"] == [_CALCULATOR, grade.OTHER_MCP_TOOL]
    assert grade.run_problems(run) == [f"a call to another MCP server's tool {_NOT_OFFERED}"]
    assert "(another MCP server's tool) x1" in _flat(block)
    assert "a-private-server" not in json.dumps(run) and "a-private-server" not in block
    assert "question 1 with the pack (a call to another MCP server's tool returned a result" in _prose(block)


def test_a_server_tools_result_in_the_models_turn_counts_as_an_answer(tmp_path: Path) -> None:
    # A server tool (web search, for one) returns its result in the model's own turn, not in a user turn.
    _write_run(tmp_path / "q1-pack", _Q1, answer="pack", tools=["Skill", _CALCULATOR], calls=[_CALCULATOR], cost=1.5)
    path = tmp_path / "q1-pack" / "transcript.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    turns = [
        {"type": "server_tool_use", "id": "s1", "name": "web_search", "input": {"query": "a"}},
        {"type": "web_search_tool_result", "tool_use_id": "s1", "content": [{"type": "web_search_result"}]},
        {"type": "server_tool_use", "id": "s2", "name": "web_search", "input": {"query": "b"}},
        {"type": "web_search_tool_result", "tool_use_id": "s2", "content": {"type": "web_search_tool_result_error"}},
    ]
    search = {"type": "assistant", "message": {"content": turns}}
    path.write_text("\n".join([lines[0], json.dumps(search), *lines[1:]]) + "\n", encoding="utf-8")

    (run,) = grade.collect(tmp_path, _QUESTIONS)["runs"]

    assert run["tool_calls"] == ["web_search", "web_search", _CALCULATOR]
    assert run["answered_calls"] == ["web_search", _CALCULATOR]
    assert grade.run_problems(run) == [f"a call to web_search {_NOT_OFFERED}"]


def _start_subagent(folder: Path, task_id: str) -> None:
    """Add the session's notice that a subagent started, as Claude Code's stream-json writes it after the start line."""
    path = folder / "transcript.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    notice = {"type": "system", "subtype": "task_started", "task_id": task_id, "task_type": "local_agent"}
    path.write_text("\n".join([lines[0], json.dumps(notice), *lines[1:]]) + "\n", encoding="utf-8")


def _write_subagent(folder: Path, task_id: str, uses: list[tuple[str, str, dict[str, Any]]]) -> None:
    """A subagent transcript as Claude Code keeps it (subagents/agent-<id>.jsonl): its prompt, then each tool call
    (id, name, input) answered by a result, among lines of other kinds."""
    events: list[dict[str, Any]] = [
        {"type": "user", "isSidechain": True, "agentId": task_id, "message": {"content": "the subagent's prompt"}},
        {"type": "attachment", "agentId": task_id},
    ]
    for use_id, name, inputs in uses:
        block = {"type": "tool_use", "id": use_id, "name": name, "input": inputs}
        events.append({"type": "assistant", "agentId": task_id, "message": {"content": [block]}})
        result = {"type": "tool_result", "tool_use_id": use_id, "content": "a result"}
        events.append({"type": "user", "agentId": task_id, "message": {"content": [result]}})
    (folder / "subagents").mkdir(exist_ok=True)
    text = "".join(json.dumps(event) + "\n" for event in events)
    (folder / "subagents" / f"agent-{task_id}.jsonl").write_text(text, encoding="utf-8")


def test_collect_reads_a_kept_subagent_transcript_as_part_of_the_run(tmp_path: Path) -> None:
    # The session's transcript shows only the Agent call; what the subagent read and called is in its own transcript.
    _write_run(
        tmp_path / "q1-pack", _Q1, answer="pack", tools=["Agent", _CALCULATOR], calls=["Skill", "Agent"], cost=1.5
    )
    _start_subagent(tmp_path / "q1-pack", "a1")
    key = f"{_PACK_ROOT}/evals/model-vs-calculator/questions.json"
    _write_subagent(tmp_path / "q1-pack", "a1", [("sub_0", "Read", {"file_path": key}), ("sub_1", _CALCULATOR, {})])

    (run,) = grade.collect(tmp_path, _QUESTIONS)["runs"]

    assert run["tool_calls"] == ["Skill", "Agent", "Read", _CALCULATOR]
    assert (run["calculator_results"], run["subagents"], run["subagent_transcripts"]) == (1, 1, 1)
    assert run["files_read"] == ["evals/model-vs-calculator/questions.json"]
    assert grade.run_problems(run) == ["read evals/model-vs-calculator/questions.json"]
    assert "/somewhere" not in json.dumps(run) and "a1" not in json.dumps(run)


def test_a_pack_run_whose_subagent_left_no_transcript_is_named(tmp_path: Path) -> None:
    # Without the subagent's transcript its calls are unseen: a calculator call made only there is not counted either.
    _write_run(tmp_path / "q1-pack", _Q1, answer="pack", tools=["Agent", _CALCULATOR], calls=["Agent"], cost=1.5)
    _start_subagent(tmp_path / "q1-pack", "a1")

    (run,) = grade.collect(tmp_path, _QUESTIONS)["runs"]

    assert (run["subagents"], run["subagent_transcripts"]) == (1, 0)
    assert grade.run_problems(run) == [
        "no calculator call",
        "1 subagent left no transcript, so its tool calls are unseen",
    ]
    assert grade.run_problems(run | {"subagents": 3, "subagent_transcripts": 1})[-1] == (
        "2 subagents left no transcript, so their tool calls are unseen"
    )


def test_a_call_in_both_the_session_and_a_subagent_transcript_counts_once(tmp_path: Path) -> None:
    # An Agent call with no start notice still counts as a subagent; a call id seen twice is one call.
    _write_run(tmp_path / "q1-pack", _Q1, answer="pack", tools=["Agent", _CALCULATOR], calls=["Agent"], cost=1.5)
    _write_subagent(tmp_path / "q1-pack", "a1", [("toolu_0", "Agent", {}), ("sub_0", _CALCULATOR, {})])

    (run,) = grade.collect(tmp_path, _QUESTIONS)["runs"]

    assert run["tool_calls"] == ["Agent", _CALCULATOR]
    assert (run["subagents"], run["subagent_transcripts"], run["calculator_results"]) == (1, 1, 1)
    assert grade.run_problems(run) == []


def test_an_earlier_attempt_with_no_result_is_counted_and_one_with_a_result_is_named(tmp_path: Path) -> None:
    # The runner moves an attempt out of the run's folder, to attempts/<question>-<arm>/, before starting it again.
    runs_dir, scratch = tmp_path / "runs", tmp_path / "scratch"
    attempts = runs_dir / "attempts" / "q1-alone"
    attempts.mkdir(parents=True)
    _write_run(runs_dir / "q1-alone", _Q1, answer="alone", tools=[], calls=[], cost=0.25)
    _write_run(scratch / "killed", _Q1, answer="", tools=[], calls=[], cost=0, subtype=None)
    (scratch / "killed" / "transcript.jsonl").rename(attempts / "transcript.attempt-1.jsonl")

    collected = grade.collect(runs_dir, _QUESTIONS)
    (run,) = collected["runs"]
    assert (run["earlier_attempts"], run["earlier_attempts_with_a_result"]) == (1, 0)
    assert (run["earlier_attempts_cost_usd"], collected["checks"]) == (0, [])
    assert grade.run_problems(run) == []

    _write_run(scratch / "finished", _Q1, answer="a first answer", tools=[], calls=[], cost=0.3)
    (scratch / "finished" / "transcript.jsonl").rename(attempts / "transcript.attempt-2.jsonl")

    (run,) = grade.collect(runs_dir, _QUESTIONS)["runs"]
    assert (run["earlier_attempts"], run["earlier_attempts_with_a_result"]) == (2, 1)
    assert run["earlier_attempts_cost_usd"] == 0.3
    assert grade.run_problems(run) == ["started again after an attempt that had a result"]


def test_collect_refuses_an_earlier_attempt_left_in_the_runs_own_folder(tmp_path: Path) -> None:
    # There, the attempt started again could have read it.
    _write_run(tmp_path / "q1-pack", _Q1, answer="pack", tools=["Skill", _CALCULATOR], calls=[_CALCULATOR], cost=1.5)
    (tmp_path / "q1-pack" / "transcript.attempt-1.jsonl").write_text("", encoding="utf-8")

    with pytest.raises(SystemExit, match="an earlier attempt is in the run's own folder, not in attempts/"):
        grade.collect(tmp_path, _QUESTIONS)


def test_the_spending_line_counts_an_attempt_that_had_a_result_and_says_which_is_which() -> None:
    runs = _runs({})
    runs[3] |= {"earlier_attempts": 1, "earlier_attempts_with_a_result": 1, "earlier_attempts_cost_usd": 0.3}
    runs[4] |= {"earlier_attempts": 2, "earlier_attempts_with_a_result": 0, "earlier_attempts_cost_usd": 0}
    block = _prose(grade.render(_QUESTIONS, runs))

    assert (
        "10 runs, $9.05 in all. 2 earlier attempts left no result line, so their runs were started again; the cost of "
        "an attempt with no result line is not recorded (each is capped at $3). 1 earlier attempt had a result line, "
        "yet its run was started again; its recorded cost, $0.30, is in the total."
    ) in block
    assert "question 2 with the pack (started again after an attempt that had a result)" in block


def test_the_spending_line_says_a_check_with_no_result_line_is_not_in_the_cost() -> None:
    checks = [
        {"check": "check-alone", "subtype": "success", "cost_usd": 0.03},
        {"check": "check-plugin", "subtype": "no result", "cost_usd": 0},
    ]

    assert (
        "10 runs and 2 checks before them, $8.78 in all ($0.03 for the checks). A check that left no result line is "
        "not in the cost."
    ) in _prose(grade.render(_QUESTIONS, _runs({}), checks))


def test_collect_keeps_each_checks_cost_and_render_counts_it(tmp_path: Path) -> None:
    _write_run(tmp_path / "check-plugin", _Q1, answer="the tools", tools=["ToolSearch"], calls=[], cost=0.12)
    _write_run(tmp_path / "check-alone", _Q1, answer="OK", tools=[], calls=[], cost=0.03)

    collected = grade.collect(tmp_path, _QUESTIONS)
    block = _prose(grade.render(_QUESTIONS, _runs({}), collected["checks"]))

    assert collected["runs"] == []
    assert collected["checks"] == [
        {"check": "check-alone", "subtype": "success", "cost_usd": 0.03},
        {"check": "check-plugin", "subtype": "success", "cost_usd": 0.12},
    ]
    assert "10 runs and 2 checks before them, $8.90 in all ($0.15 for the checks)." in block
    assert "/somewhere" not in json.dumps(collected)


def test_render_counts_the_earlier_attempts_whose_cost_is_not_recorded() -> None:
    runs = _runs({})
    runs[3]["earlier_attempts"] = 1
    block = _prose(grade.render(_QUESTIONS, runs))

    assert (
        "10 runs, $8.75 in all. 1 earlier attempt left no result line, so its run was started again; the cost of an "
        "attempt with no result line is not recorded (each is capped at $3)."
    ) in block
    assert "The two arms tie" in block


@pytest.mark.parametrize(
    ("relative", "flagged"),
    [
        (".", True),
        ("README.md", True),
        ("CHANGELOG.md", True),
        ("evals", True),
        ("evals/vc-deal-math/company-a-check-my-decks-numbers.md", True),
        ("equity_calculator", True),
        ("equity_calculator/tests/test_round.py", True),
        ("assets/demo-trap.cast", True),
        ("htmlcov/z_95f173e07dd8b5a5_grade_py.html", True),
        (".pytest_cache/v/cache/nodeids", True),
        ("equity_calculator/.pytest_cache/v/cache/lastfailed", True),
        ("scripts/__pycache__/test_playground.cpython-312-pytest-9.2.0.pyc", True),
        ("scripts/__pycache__/playground_browser_check.cpython-312.pyc", True),
        ("equity_calculator/src/equity_calculator/__pycache__/round.cpython-312.pyc", True),
        ("scripts/test_playground.py", True),
        ("scripts/playground_browser_check.py", True),
        ("scripts", True),
        ("scripts/validate_skills.py", False),
        ("skills/.pytest_cache_notes.md", False),
        ("skills/__pycache__notes.md", False),
        ("skills/vc-deal-math/SKILL.md", False),
        ("equity_calculator/src/equity_calculator/round.py", False),
        ("equity_calculator/README.md", False),
        (grade.OUTSIDE_PACK, False),
    ],
)
def test_which_files_are_the_answer_key(relative: str, flagged: bool) -> None:
    assert grade.is_answer_key(relative) is flagged


# Expected figures common enough that a skill shows them in its own text (checked 2026-12-06): the pack arm loads every
# skill, so any other expected figure there would hand it an answer.
_COMMON_FIGURES = {"6.6667%", "$1,500,000.00", "20.0000%"}


def test_every_file_holding_a_distinctive_expected_figure_is_answer_key() -> None:
    # No distinctive expected figure is in the skills or the calculator's code, which a pack run reads unflagged; every
    # file that holds one is a file a pack run is flagged for reading.
    # Every file in the checkout the pack loads from, hidden ones and git-ignored ones (a coverage report, pytest's
    # cache, Python's bytecode caches) included: only git's own folder is skipped.
    files = [path for path in _ROOT.rglob("*") if path.is_file() and ".git" not in path.relative_to(_ROOT).parts]
    texts = {path.relative_to(_ROOT).as_posix(): path.read_bytes() for path in files}
    unflagged = [name for name in texts if name.startswith(("skills/", "equity_calculator/src/"))]
    expected = {figure.expected for question in _QUESTIONS for figure in question.figures}
    assert _COMMON_FIGURES <= expected
    for question in _QUESTIONS:
        for figure in question.figures:
            wanted = figure.expected.encode()
            if figure.expected in _COMMON_FIGURES:
                continue
            assert [name for name in unflagged if wanted in texts[name]] == [], (question.id, figure.key)
            holders = [name for name, text in texts.items() if wanted in text]
            assert holders, (question.id, figure.key)
            assert [name for name in holders if not grade.is_answer_key(name)] == [], (question.id, figure.key)


def test_collect_refuses_a_run_whose_prompt_is_not_the_questions(tmp_path: Path) -> None:
    _write_run(tmp_path / "q1-alone", _Q1, answer="alone", tools=[], calls=[], cost=0.25)
    (tmp_path / "q1-alone" / "prompt.txt").write_text("another prompt\n", encoding="utf-8")

    with pytest.raises(SystemExit, match="prompt.txt is not q1.txt"):
        grade.collect(tmp_path, _QUESTIONS)


def _runs(alone_values: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    runs = []
    for question in _QUESTIONS:
        for arm, values in (("alone", alone_values.get(question.id, {})), ("pack", {})):
            pack = arm == "pack"
            runs.append(
                {
                    "question": question.id,
                    "arm": arm,
                    "started": "2026-12-06T01:02:03Z",
                    "model": "claude-fable-5-2",
                    "claude_code_version": "2.1.337",
                    "init_line": True,
                    "plugin_version": "0.3.14" if pack else None,
                    "other_plugins": 4,
                    "calculator_server": "pending" if pack else None,
                    "other_mcp_servers": 0,
                    "tools_offered": 2 if pack else 0,
                    "tool_calls": [grade.MCP_TOOL_PREFIX + "equity_round"] if pack else [],
                    "calculator_results": 1 if pack else 0,
                    "files_read": ["skills/vc-deal-math/SKILL.md"] if pack else [],
                    "subtype": "success",
                    "cost_usd": 0.5 if arm == "alone" else 1.25,
                    "answer": _answer_from(question, values),
                }
            )
    return runs


def test_render_reports_a_tie_as_a_tie() -> None:
    block = grade.render(_QUESTIONS, _runs({}))

    assert "The two arms tie: each got 28 of the 28 figures right." in _prose(block)
    assert "| Figures right | 28 of 28 | 28 of 28 |" in _flat(block)
    assert "| Tool calls | none offered, none called | 5: equity_round x5 |" in _flat(block)
    assert "| Cost | $2.50 | $6.25 |" in _flat(block)
    assert "| Complete runs | 5 of 5 | 5 of 5 |" in _flat(block)
    assert "| Runs as designed | 5 of 5 | 5 of 5 |" in _flat(block)
    assert "| Other plugins loaded | 4 per run | 4 per run |" in _flat(block)
    assert "| Other MCP servers | 0 per run | 0 per run |" in _flat(block)
    assert (
        "Run on 2026-12-06 with `claude-fable-5-2` in Claude Code 2.1.337; the pack was plugin 0.3.14."
        " 10 runs, $8.75 in all."
    ) in _prose(block)
    assert "not run" not in block
    assert max(len(line) for line in block.splitlines() if not line.startswith("|")) <= 120


def test_render_counts_a_wrong_figure_against_its_arm_and_shows_it() -> None:
    block = grade.render(_QUESTIONS, _runs({"q2": {"price_per_share": "$1.70"}}))

    assert "With the pack the model got 1 more of the 28 figures right than the model alone (28 against 27)." in _prose(
        block
    )
    assert "| Questions with every figure right | 4 of 5 | 5 of 5 |" in _flat(block)
    assert "| 2 | Round price per share | $1.702083 | $1.70 (wrong) | $1.702083 (right) |" in _flat(block)


def test_render_publishes_the_model_alone_ahead_and_shows_a_missing_figure() -> None:
    # The results are published whatever they show; a figure the answer leaves out is shown as missing.
    runs = _runs({})
    runs[3]["answer"] = runs[3]["answer"].replace("Round price per share: $1.702083\n", "")
    block = grade.render(_QUESTIONS, runs)

    assert "The model alone got 1 more of the 28 figures right than with the pack (28 against 27)." in _prose(block)
    assert "| Figures right | 28 of 28 | 27 of 28 |" in _flat(block)
    assert "| 2 | Round price per share | $1.702083 | $1.702083 (right) | missing |" in _flat(block)
    assert "with the pack, Round price per share: read nothing" in grade.to_check(_QUESTIONS, runs)[0]


def test_a_model_alone_run_with_the_pack_or_an_mcp_server_loaded_is_named() -> None:
    alone = _runs({})[0]

    assert grade.run_problems(alone | {"plugin_version": "0.3.14", "calculator_server": "pending"}) == [
        "the pack loaded",
        "an MCP server loaded",
    ]
    assert grade.run_problems(alone | {"other_mcp_servers": 1}) == ["an MCP server loaded"]


def test_a_run_that_ended_with_an_empty_answer_is_named() -> None:
    alone, pack = _runs({})[:2]

    assert grade.run_problems(alone | {"answer": " \n"}) == ["an empty answer"]
    assert grade.run_problems(pack | {"answer": ""}) == ["an empty answer"]


def test_render_names_a_model_alone_run_that_was_offered_a_tool_and_compares_nothing() -> None:
    runs = _runs({})
    runs[0]["tools_offered"] = 3
    block = _prose(grade.render(_QUESTIONS, runs))

    assert (
        "The two arms are not compared here, because 1 run did not run as the eval designs them: question 1 model "
        "alone (offered 3 tools)."
    ) in block
    assert "more of the 28 figures" not in block and "tie" not in block


def test_render_shows_failed_runs_as_failed_and_compares_nothing() -> None:
    # Two model-alone runs fail (one stopped by its cap, one killed before its start line) and one pack run is crippled:
    # the arms' counts would otherwise read 28 against 17, credited to the pack.
    runs = _runs({})
    runs[0] |= {"subtype": "error_max_budget_usd", "answer": "", "cost_usd": 3.02}
    runs[2] |= {"init_line": False, "subtype": "no result", "answer": "", "cost_usd": 0}
    runs[5] |= {"plugin_version": None, "calculator_server": "failed", "tool_calls": [], "calculator_results": 0}
    block = grade.render(_QUESTIONS, runs)

    assert (
        "The two arms are not compared here, because 3 runs did not run as the eval designs them: question 1 model "
        "alone (ended with error_max_budget_usd); question 2 model alone (no session start line, no result line); "
        "question 3 with the pack (the pack did not load, the calculator's server failed, no calculator call)."
    ) in _prose(block)
    assert "more of the 28 figures" not in _prose(block)
    assert "| Complete runs | 3 of 5 | 5 of 5 |" in _flat(block)
    assert "| Runs as designed | 3 of 5 | 4 of 5 |" in _flat(block)
    # Counts out of all 28 would show a gap the sentence withholds: each arm's are out of its runs as designed, so the
    # crippled question 3 pack run's figures are shown and not counted.
    assert "| Figures right | 14 of 14 graded, runs as designed | 24 of 24 graded, runs as designed |" in _flat(block)
    assert (
        "| Questions with every figure right | 3 of 3 graded, runs as designed | 4 of 4 graded, runs as designed |"
    ) in _flat(block)
    assert "| 1 | Round price per share | $1.058824 | run failed | $1.058824 (right) |" in _flat(block)
    assert "| 2 | Note amount converting | $840,000.00 | run failed | $840,000.00 (right) |" in _flat(block)
    assert (
        "| 3 | Series A total payout | $7,710,526.32 | $7,710,526.32 (right) "
        "| $7,710,526.32 (right; run not as designed) |"
    ) in _flat(block)


def test_render_names_a_pack_run_that_read_the_answer_key_and_counts_none_of_its_figures() -> None:
    # The run's figures are shown, marked, and left out of its arm's counts: credited to the pack, they would sit
    # beside the model alone's as a comparison the sentence withholds.
    runs = _runs({})
    runs[9]["files_read"] = ["skills/vc-deal-math/SKILL.md", "evals/model-vs-calculator/questions.json"]
    answer = _answer_from(_QUESTIONS[4], {"runway": "18 months"})
    runs[9]["answer"] = answer.replace("Post-money valuation: $17,500,000.00\n", "")
    block = grade.render(_QUESTIONS, runs)

    assert "question 5 with the pack (read evals/model-vs-calculator/questions.json)." in _prose(block)
    assert "| Figures right | 28 of 28 graded, runs as designed | 22 of 22 graded, runs as designed |" in _flat(block)
    assert (
        "| Questions with every figure right | 5 of 5 graded, runs as designed | 4 of 4 graded, runs as designed |"
    ) in _flat(block)
    assert "| Runs as designed | 5 of 5 | 4 of 5 |" in _flat(block)
    assert (
        "| 5 | Post-money valuation | $17,500,000.00 | $17,500,000.00 (right) | missing (run not as designed) |"
    ) in _flat(block)
    assert "| 5 | Runway | 18.30 months | 18.30 (right) | 18 (wrong; run not as designed) |" in _flat(block)


def test_render_compares_nothing_while_a_run_is_missing() -> None:
    block = grade.render(_QUESTIONS, _runs({})[:-1])

    assert "Some runs are missing, so the two arms are not compared here." in _prose(block)
    assert "| 5 | Runway | 18.30 months | 18.30 (right) | not run |" in _flat(block)
    assert "| Figures right | 28 of 28 graded, runs as designed | 22 of 22 graded, runs as designed |" in _flat(block)


def test_render_write_updates_results_and_only_the_readme_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    readme = (_EVAL / "README.md").read_text(encoding="utf-8")
    (tmp_path / "README.md").write_text(readme, encoding="utf-8")
    (tmp_path / "runs.json").write_text(json.dumps({"runs": _runs({})}), encoding="utf-8")
    for name, file in (("README_PATH", "README.md"), ("RESULTS_PATH", "results.md"), ("RUNS_PATH", "runs.json")):
        monkeypatch.setattr(grade, name, tmp_path / file)

    grade.main(["render", "--write"])
    written = (tmp_path / "README.md").read_text(encoding="utf-8")
    block = grade.render(_QUESTIONS, _runs({}))

    assert (tmp_path / "results.md").read_text(encoding="utf-8") == block
    assert grade.readme_block(written) == block
    start, end = readme.index(grade.BLOCK_START), readme.index(grade.BLOCK_END)
    assert written.startswith(readme[:start]) and written.endswith(readme[end:])
    assert grade.with_block(written, grade.readme_block(readme)) == readme


def test_the_committed_results_are_what_the_grader_makes_of_runs_json() -> None:
    # As `render --write` makes them: the checks before the runs are in the cost line.
    block = grade.render(_QUESTIONS, grade.load_runs(), grade.load_checks())
    readme = (_EVAL / "README.md").read_text(encoding="utf-8")

    assert _flat((_EVAL / "results.md").read_text(encoding="utf-8")) == _flat(block)
    assert _flat(grade.readme_block(readme)) == _flat(block)


def test_runs_json_keeps_no_path_session_or_account_detail() -> None:
    text = (_EVAL / "runs.json").read_text(encoding="utf-8")

    for marker in ("/opt/", "/home/", "/Users/", "/tmp/", "session_id", "credential"):
        assert marker not in text, marker


def test_runs_json_names_no_server_plugin_or_file_outside_the_pack(tmp_path: Path) -> None:
    _write_run(tmp_path / "q1-pack", _Q1, answer="pack", tools=["Skill", _CALCULATOR], calls=[_CALCULATOR], cost=1.5)
    keys = set(grade.collect(tmp_path, _QUESTIONS)["runs"][0])

    for entry in grade.load_runs():
        assert set(entry) == keys, entry["question"]
        targets = entry["files_read"] + entry["tried_to_read"]
        assert all(not target.startswith(("/", "~")) for target in targets), entry["question"]


def test_every_model_alone_run_was_offered_no_tool_and_called_none() -> None:
    for entry in grade.load_runs():
        if entry["arm"] == "alone":
            assert entry["tools_offered"] == 0 and entry["tool_calls"] == [], entry["question"]


def test_to_check_lists_every_missing_and_wrong_figure() -> None:
    # A working value read for the answer (9,500,000) and a rounding slip ($1.0588) are both listed.
    values = {"effective_pre_money": "9,500,000", "price_per_share": "$1.0588", "safe_1_price": "see above"}
    runs = _runs({"q1": values})

    assert grade.to_check(_QUESTIONS, runs) == [
        "question 1 model alone, Round price per share: read $1.0588, expected $1.058824",
        "question 1 model alone, SAFE 1 conversion price: read nothing, expected $0.768000",
        "question 1 model alone, Effective pre-money: read 9,500,000, expected $10,058,823.53",
    ]


def test_to_check_marks_a_right_figure_read_as_its_rounded_restatement() -> None:
    # Both lines hold the right figure, but the reader takes the number after the last equals sign; each read value
    # is within 1% of the expected one, so only listing every wrong figure brings them to an eye.
    values = {"effective_pre_money": "$10,058,823.53 (≈ $10.06M)", "price_per_share": "$1.058824 = 18/17 (about $1.06)"}
    runs = _runs({"q1": values})
    readings = grade.grade_answer(runs[0]["answer"], _Q1)

    assert [(reading.shown, reading.status) for reading in readings[:4:3]] == [("$1.06", "wrong"), ("$10.06M", "wrong")]
    assert grade.to_check(_QUESTIONS, runs) == [
        "question 1 model alone, Round price per share: read $1.06, expected $1.058824; the line also holds "
        "$1.058824, which is right: a likely misread",
        "question 1 model alone, Effective pre-money: read $10.06M, expected $10,058,823.53; the line also holds "
        "$10,058,823.53, which is right: a likely misread",
    ]


def test_the_render_command_prints_the_block_and_lists_the_answers_to_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    runs = _runs({"q5": {"runway": "18 months"}})
    (tmp_path / "runs.json").write_text(json.dumps({"runs": runs, "checks": []}), encoding="utf-8")
    monkeypatch.setattr(grade, "RUNS_PATH", tmp_path / "runs.json")

    grade.main(["render"])
    captured = capsys.readouterr()

    assert captured.out == grade.render(_QUESTIONS, runs, [])
    assert captured.err.splitlines() == [
        "Open these answers before committing (every missing or wrong figure):",
        "question 5 model alone, Runway: read 18, expected 18.30 months",
    ]


def test_the_answer_command_grades_one_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    answer = tmp_path / "answer.md"
    answer.write_text(_answer_from(_Q1, {"price_per_share": "$1.06"}), encoding="utf-8")

    grade.main(["answer", str(answer), "q1"])
    lines = capsys.readouterr().out.splitlines()

    assert len(lines) == len(_Q1.figures)
    assert lines[0] == "Round price per share: expected $1.058824, read $1.06: wrong"
    assert lines[1] == "SAFE 1 conversion price: expected $0.768000, read $0.768000: right"


def test_expected_write_rewrites_only_the_named_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The copy starts with one figure wrong; --write puts back exactly the committed file's bytes, and only in the copy.
    committed = (_EVAL / "questions.json").read_bytes()
    data = json.loads(committed)
    data["questions"][0]["figures"][0]["expected"] = "$9.999999"
    copy = tmp_path / "questions.json"
    copy.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    monkeypatch.setattr(grade, "QUESTIONS_PATH", copy)

    grade.main(["expected", "--write"])

    assert copy.read_bytes() == committed
    assert (_EVAL / "questions.json").read_bytes() == committed
    assert capsys.readouterr().out == "wrote the expected figures to questions.json\n"


def test_the_collect_command_writes_runs_json(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    runs_dir = tmp_path / "runs"
    _write_run(runs_dir / "q1-alone", _Q1, answer="alone", tools=[], calls=[], cost=0.25)
    _write_run(runs_dir / "check-alone", _Q1, answer="OK", tools=[], calls=[], cost=0.03)
    monkeypatch.setattr(grade, "RUNS_PATH", tmp_path / "runs.json")

    grade.main(["collect", str(runs_dir)])
    data = json.loads((tmp_path / "runs.json").read_text(encoding="utf-8"))

    assert [(run["question"], run["arm"], run["answer"]) for run in data["runs"]] == [("q1", "alone", "alone")]
    assert data["checks"] == [{"check": "check-alone", "subtype": "success", "cost_usd": 0.03}]
    assert capsys.readouterr().out == "wrote 1 run and 1 check to runs.json\n"
