"""The vc-option-grant-hygiene skill: its frontmatter, its call and worked example, its flag table, its 83(b) section,
its sources and its evals.

The skill sets each option or restricted stock grant beside the valuation in effect at its grant date with
``equity_option_grant_check`` and turns every flag into a question for counsel, the valuation provider or the
accountant. It never says a grant is compliant or inside a safe harbor, never says a round is a material event, never
estimates a fair market value, never says whether to file an 83(b) election and never states the 83(b) filing period
(the shared ``FILING_PERIOD`` guard of ``tests.support``, which the founder split's test uses too). Every quotation is
one of the passages confirmed word for word on its page; the worked example's figures and every eval excerpt are lines
the calculator prints for that call. Pure: no network, nothing written.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.__main__ import run
from equity_calculator.layout_option_grant_check import option_grant_check_sheet
from equity_calculator.option_grant_check import compute_option_grant_check
from equity_calculator.schemas.equity_option_grant_check import OptionGrantCheckInput, OptionGrantFlag
from equity_calculator.text import render_sheet
from tests.support import ADVICE_PLANTS, FILING_PERIOD, advice_or_norm, ungoverned

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-option-grant-hygiene"
_SKILL = _ROOT / "skills" / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = "equity_calculator option_grant_check "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_TRIGGERS = (
    "is my grant 409A compliant",
    "was our option price right",
    "is our 409A too old",
    "we raised a round after our 409A",
    "can we still grant at the old price",
    "what about 83(b)",
)
_HANDOFF_SKILLS = ("vc-founder-split", "vc-cap-table-check", "vc-option-pool-plan", "equity-calculator")
_PREVIEW_HANDOFFS = (
    "the vc-founder-split skill (preview)",
    "the vc-cap-table-check skill (preview)",
    "the vc-option-pool-plan skill (preview)",
)
_EVAL_COMPANIES = ("oa", "ob", "oc", "od", "oe")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_option_grant_check` call"
_ONE_CALL = "## Expected tool call\n\n`equity_option_grant_check`, once:"
_CALL_EVALS = [path for path in _EVALS if _ONE_CALL in path.read_text(encoding="utf-8")]
_NO_CALL_EVALS = [path for path in _EVALS if _NO_CALL in path.read_text(encoding="utf-8")]
_EVAL_OPENING = ("The company is made up.", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's answer
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is a recorded run, its answer shown whole'
_RECORDED_EVALS = ("ob",)
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")
_CLI_FALLBACK = (
    "Only when the tool is not in the session (search for it by name first), the same call from the command line"
)
# The pack's shared sentences (test_pack_shared_rules.py), pinned here as well as by that file's lists.
_FOUNDER_AWAY = (
    "When the founder cannot answer now, do not wait for them: go on with what was given (a call or step that waits for"
    " an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from the"
    " founder**, the open asks under that name; a live drill waits for the founder."
)
_NO_TOOL = (
    "When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no"
    " figure in that tool's place: none worked by hand and none from a worked example, a made-up company's result."
)
# Every passage the skill and its evals may quote from a source, each confirmed word for word on its page: the
# regulation and the statute on 2026-12-08, the 83(b) regulation and form as the founder split's sources read them on
# 2026-12-07, and the Delaware statute on 2026-12-08. A double-quoted passage of a source that is not here fails.
_CONFIRMED = (
    "exercise price may never be less than the fair market value of the underlying stock",
    "no more than 12 months before the relevant transaction",
    "10 years or more",
    "within the 90 days following",
    "at least five years of relevant experience",
    "20 percent of the compensation",
    "may elect to include in gross income under section 83(b) the excess (if any) of the fair market value of the"
    " property at the time of transfer",
    "Section 83(b) Election",
    "When to File",
    "the person for whom the services are performed",
    "consent thereto in writing, or by electronic transmission",
)
# The only web addresses the skill links: the pages the founder split's sources confirmed. None is made up from memory.
_ADDRESSES = ("https://www.law.cornell.edu/cfr/text/26/1.83-2", "https://www.irs.gov/pub/irs-pdf/f15620.pdf")
# A norm word: a figure or a practice the founder did not give, passed off as what most companies do.
_NORM = re.compile(r"\b(?:typical(?:ly)?|customar(?:y|ily)|normal(?:ly)?|the norm|usual(?:ly)?|standard)\b", re.I)
# A ruling on a grant or a round, allowed only inside a frame that denies saying it or asks it: "never says a grant is
# compliant", "no flag, and no absence of one, says", "does not say", "declines to say", "someone asks", and, for a
# material event only, "whether". A "not" or "no flag" elsewhere in the sentence is no frame: "a grant with no flag is
# compliant" rules.
_COMPLIANCE = re.compile(r"\bcomplian(?:t|ce)\b|\bsafe harbor\b", re.I)
_MATERIAL_EVENT = re.compile(r"\bmaterial event\b", re.I)
_DENIED = (
    r"\b(?:never|not)\s+says?\b|\bdeclines? to say\b|\bno flag(?:, and no absence of one,)?\s+says\b"
    r"|\bsomeone asks\b"
)
_COMPLIANCE_FRAME = re.compile(_DENIED, re.I)
_MATERIAL_EVENT_FRAME = re.compile(rf"{_DENIED}|\bwhether\b", re.I)
# A date or a price the report prints, in an eval's expected answer: each must be a figure its excerpt shows.
_FIGURE = re.compile(r"\$-?\d+\.\d{6}|\b\d{4}-\d{2}-\d{2}\b")


def _section(heading: str, text: str = _TEXT) -> str:
    """The body under ``heading`` up to the next heading of the same or a higher level."""
    level = heading.split(" ", 1)[0]
    start = text.index(f"\n{heading}\n") + len(heading) + 2
    stops = [text.find(f"\n{'#' * depth} ", start) for depth in range(1, len(level) + 1)]
    ends = [stop for stop in stops if stop != -1]
    return text[start : min(ends)] if ends else text[start:]


def _unwrapped(text: str) -> str:
    return " ".join(line.lstrip("> ").strip() for line in text.splitlines())


def _own_words(text: str) -> str:
    """``text`` unwrapped with its blockquotes, its fences and every double-quoted passage taken out."""
    own = "\n".join(line for line in _FENCE.sub("", text).splitlines() if not line.lstrip().startswith(">"))
    return re.sub(r'"[^"]*"', '""', _unwrapped(own))


def _fences(language: str, text: str = _TEXT) -> list[str]:
    found = []
    for match in _FENCE.finditer(text):
        indent, tag, body = match.groups()
        if tag == language:
            found.append("\n".join(line.removeprefix(indent) for line in body.splitlines()))
    return found


def _frontmatter() -> dict[str, str]:
    block = _FRONTMATTER.match(_TEXT)
    assert block is not None
    return dict(line.split(": ", 1) for line in block.group(1).splitlines())


def _report(inputs: OptionGrantCheckInput) -> list[str]:
    printed = render_sheet(option_grant_check_sheet(compute_option_grant_check(inputs)))
    return [line.rstrip() for line in printed.splitlines()]


def _sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.?!])\s+", text)


def test_the_frontmatter_names_the_skill_and_the_questions_people_ask() -> None:
    fields = _frontmatter()

    assert fields["name"] == _NAME == _SKILL.parent.name
    assert len(fields["description"]) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(fields["description"])
    assert ": " not in fields["description"]
    for trigger in _TRIGGERS:
        assert trigger in fields["description"], trigger
    assert "option_grant_check" in fields["description"]
    assert "founders, early employees and anyone granted stock options or restricted stock" in fields["description"]
    assert "never says a grant is compliant or a round is a material event" in fields["description"]
    assert "Not legal, tax or investment advice" in fields["description"]


def test_the_skill_stays_under_its_line_limit_and_calls_the_scenario() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT
    assert "`equity_option_grant_check`" in _TEXT


def test_the_command_is_the_same_call_as_the_json_example_and_follows_it_as_the_fallback() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")
    steps = _unwrapped(_section("## Steps"))
    inputs = OptionGrantCheckInput.model_validate(json.loads(example)["inputs"])

    assert command.startswith(_PROGRAM) and "\n" not in command.strip()
    assert steps.index("```json") < steps.index(_CLI_FALLBACK) < steps.index(_PROGRAM)
    assert inputs.scenario == "option_grant_check"


async def test_the_command_prints_the_json_examples_result() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")
    inputs = OptionGrantCheckInput.model_validate(json.loads(example)["inputs"])

    assert await run([*shlex.split(command)[1:], "--json"]) == compute_option_grant_check(inputs).model_dump_json(
        indent=2
    )


def test_every_line_of_the_excerpt_is_a_line_the_report_prints() -> None:
    (example,) = _fences("json")
    (excerpt,) = _fences("text")
    printed = _report(OptionGrantCheckInput.model_validate(json.loads(example)["inputs"]))

    for line in excerpt.splitlines():
        assert line in printed, line


def test_the_sentence_after_the_excerpt_quotes_the_excerpts_own_figures() -> None:
    (excerpt,) = _fences("text")
    summary = _TEXT.split(excerpt.splitlines()[-1], 1)[1].split("```", 1)[1].strip().split("\n\n", 1)[0]
    figures = _FIGURE.findall(summary)

    assert len(figures) >= 2
    for figure in figures:
        assert figure in excerpt, figure
    assert "None of that says a grant is or is not in order." in _unwrapped(summary)


def test_every_flag_code_has_a_row_in_the_skills_flag_table_with_its_source_where_it_has_one() -> None:
    table = _section("## Flags")
    rows = re.findall(r"^\| `([a-z0-9_]+)` +\|", table, re.MULTILINE)

    assert rows == list(get_args(OptionGrantFlag))
    unwrapped = _unwrapped(table)
    assert '26 CFR 1.409A-1(b)(5)(iv)(B)(2): "no more than 12 months before the relevant transaction"' in unwrapped
    assert (
        '26 CFR 1.409A-1(b)(5)(i)(A)(1): "exercise price may never be less than the fair market value of the underlying'
        ' stock"' in unwrapped
    )
    assert "Ask your valuation provider and counsel whether the round is a material event." in unwrapped
    assert "No flag, and no absence of one, says a grant meets section 409A or a safe harbor." in unwrapped


def test_every_skill_it_hands_off_to_exists_and_preview_ones_are_marked() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert name in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name
    for handoff in _PREVIEW_HANDOFFS:
        assert handoff in handoffs, handoff


def test_the_shared_sentences_are_in_their_places() -> None:
    inputs = _unwrapped(_section("## Inputs"))
    limits = _unwrapped(_section("## Limits"))

    assert _FOUNDER_AWAY in inputs and inputs.index(_FOUNDER_AWAY) < inputs.index("1. ")
    assert _NO_TOOL in limits and _unwrapped(_TEXT).count("When neither") == 1
    assert "Any of these may come as a file the agent can read in this session." in _unwrapped(
        _section("## When to use it")
    )


def test_the_delaware_line_is_quoted_only_for_a_company_the_founder_says_is_a_delaware_corporation() -> None:
    """The skill asks for the state of incorporation (for the question, never the call) and quotes § 141(f) only when
    the founder says Delaware; for any other state, or none, counsel is asked which law governs."""
    inputs = _unwrapped(_section("## Inputs"))
    questions = _unwrapped(_section("## Questions for counsel, the valuation provider and the accountant"))

    assert "**The state the company is incorporated in**" in inputs
    assert "never to the tool, and the call does not wait for it" in inputs
    assert "`[the state the company is incorporated in]`" in inputs
    assert "For a company the founder says is a Delaware corporation, add that § 141(f)" in questions
    assert "For any other state, or none given, leave § 141(f) out and ask counsel which law governs" in questions
    assert "Quoted only for a company the founder says is a Delaware corporation." in _unwrapped(_section("## Sources"))
    # Quoted twice in all: beside the condition in the question, and in Sources.
    assert _unwrapped(_TEXT).count('"consent thereto in writing, or by electronic transmission"') == 2


def test_the_answer_reads_each_price_figure_as_exact() -> None:
    answering = _unwrapped(_section("## Answering"))

    assert "so each is exact: a price flag always sits beside a difference below 0" in answering
    assert "a difference printed as 0 means the price equals the value" in answering


def _rulings(text: str) -> list[str]:
    """Each sentence of ``text``, in its own words, that names compliance, a safe harbor or a material event outside a
    frame that denies saying it or asks it."""
    return [
        sentence
        for sentence in _sentences(_own_words(text))
        if ungoverned(sentence, _COMPLIANCE, _COMPLIANCE_FRAME)
        or ungoverned(sentence, _MATERIAL_EVENT, _MATERIAL_EVENT_FRAME)
    ]


@pytest.mark.parametrize(
    "planted",
    [
        "A grant with no flag is compliant and needs nothing more.",
        "A grant that is not priced below the value is not compliant.",
        "The skill never says so, but this grant is compliant.",
        "It never says a grant is compliant, and this grant is inside a safe harbor.",
        "The seed is a material event, whether or not the provider took it into account.",
        "No flag says much here: the seed was a material event.",
    ],
)
def test_the_ruling_guard_catches_a_ruling_beside_a_denial_it_does_not_govern(planted: str) -> None:
    """The guard once passed any sentence naming compliance that also held "never", "no flag" or "not" anywhere."""
    assert _rulings(planted) == [planted]


def test_it_never_rules_on_a_grant_a_round_or_a_value() -> None:
    """Each sentence of the skill, its description included, and of its evals that names compliance, a safe harbor or
    a material event does so inside a frame that denies saying it or asks it; quoted words and blockquotes aside."""
    for text in (_TEXT, *(path.read_text(encoding="utf-8") for path in _EVALS)):
        assert _rulings(text) == []
    limits = _unwrapped(_section("## Limits"))
    assert "never says a grant is compliant, meets section 409A or is inside a safe harbor" in limits
    assert "never says a round is a material event" in limits
    assert "never estimates or suggests a fair market value or an exercise price" in limits


def test_the_83b_section_explains_the_election_from_its_sources_and_never_says_when_or_whether_to_file() -> None:
    section = _unwrapped(_section("## 83(b): restricted stock and early-exercised options"))

    assert "under 26 CFR 1.83-2" in section and "IRS Form 15620" in section
    assert '"When to File" in its instructions gives the filing period, and this skill never repeats it' in section
    assert "The skill never says whether to file." in section
    assert (
        'The skill states no deadline itself. Asked for one, point to "When to File" in the instructions of IRS Form'
        " 15620 (Sources) and keep the question for the accountant or lawyer." in section
    )
    assert "never works out what an election would count" in section
    assert "states no 83(b) deadline" in _unwrapped(_section("## Limits"))


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_page_states_the_83b_filing_period(path: Path) -> None:
    assert FILING_PERIOD.search(_unwrapped(path.read_text(encoding="utf-8"))) is None


# The pages that describe the scenario beside the skill: the calculator's guide and skill. Each holds older text on
# other scenarios that a month-span reading would catch ("one month's net revenue churn"), so only the section, the
# paragraphs, list items and table rows about this scenario are read.
_DESCRIBING = (_ROOT / "equity_calculator" / "README.md", _ROOT / "skills" / "equity-calculator" / "SKILL.md")
_ABOUT_GRANTS = re.compile(r"option_grant_check|[Oo]ption grant|restricted stock|83\(b\)|Company GR")


@pytest.mark.parametrize("path", _DESCRIBING, ids=["package-readme", "calculator-skill"])
def test_no_paragraph_about_the_scenario_on_a_describing_page_states_the_83b_filing_period(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    heading = "### Option grant check"
    section = text.split(heading, 1)[1].split("\n## ", 1)[0] if heading in text else ""
    about = [block for block in re.split(r"\n\s*\n|\n(?=\|)|\n(?=- )", text) if _ABOUT_GRANTS.search(block)]

    assert about
    for block in [section, *about]:
        assert FILING_PERIOD.search(_unwrapped(block)) is None, block[:80]


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_page_calls_a_figure_or_a_practice_a_norm_in_its_own_words(path: Path) -> None:
    assert _NORM.search(_own_words(path.read_text(encoding="utf-8"))) is None


def test_every_quotation_from_a_source_is_a_confirmed_passage_and_every_link_a_confirmed_page() -> None:
    sources = _unwrapped(_section("## Sources"))
    quoted = re.findall(r'"([^"]+)"', sources)

    assert quoted
    for passage in quoted:
        assert passage in _CONFIRMED, passage
    for passage in re.findall(r'"([^"]+)"', _unwrapped(_section("## Flags"))):
        assert passage in _CONFIRMED, passage
    assert sorted(set(re.findall(r"https?://\S+", _TEXT))) == sorted(_ADDRESSES)


def test_there_are_five_evals_one_per_made_up_company() -> None:
    companies = [path.name.split("-")[1] for path in _EVALS]

    assert tuple(companies) == _EVAL_COMPANIES
    for number, path in enumerate(_EVALS, start=1):
        text = path.read_text(encoding="utf-8")
        assert text.startswith(f"# Eval {number}: Company {companies[number - 1].upper()}"), path.name
        opening = _unwrapped(text.split("\n## ", 1)[0])
        for words in _EVAL_OPENING:
            assert words in opening, (path.name, words)
        assert "## Prompt" in text and "## Expected answer" in text
        recorded = f"\n{_RECORDED}\n" in text
        assert recorded is (companies[number - 1] in _RECORDED_EVALS), path.name
        assert (_UNRECORDED in opening) is not recorded and (_RECORDED_OPENING in opening) is recorded, path.name
        if recorded:
            assert text.index(f"\n{_RECORDED}\n") > text.index("\n## Expected answer\n"), path.name
            assert _VERDICT_LINE.match(_section(_RECORDED, text).strip("\n").split("\n\n")[1]), path.name
            assert "The answer is shown whole." in _unwrapped(_section(_RECORDED, text)), path.name
            assert "excerpt" not in opening, path.name


def _unindented_continuations(text: str) -> list[str]:
    """Each line that goes on a list item without the item's two-space indent, fenced blocks aside."""
    found: list[str] = []
    fenced = in_item = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced, in_item = not fenced, False
        elif fenced:
            continue
        elif not line.strip():
            in_item = False
        elif re.match(r"(?:- |\d+\. )", line):
            in_item = True
        elif in_item and not line.startswith(" "):
            found.append(line)
    return found


@pytest.mark.parametrize("path", _EVALS, ids=[path.stem for path in _EVALS])
def test_every_list_item_s_continuation_lines_are_indented(path: Path) -> None:
    """Each line that goes on a list item is indented like its neighbours. Prettier takes the indent off a line that a
    wrapped inline code span carries on, so each bracketed ask (`[...]`) sits whole on one line."""
    assert _unindented_continuations(path.read_text(encoding="utf-8")) == []


def test_the_indent_check_finds_a_continuation_with_no_indent() -> None:
    assert _unindented_continuations("- It asks for `[whether the company\nclosed a priced round]`.\n") == [
        "closed a priced round]`."
    ]


def test_three_evals_call_the_tool_and_two_ask_or_decline_with_no_call() -> None:
    assert [path.name.split("-")[1] for path in _CALL_EVALS] == ["ob", "oc", "od"]
    assert [path.name.split("-")[1] for path in _NO_CALL_EVALS] == ["oa", "oe"]
    for path in _NO_CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        assert _fences("json", text) == [] and _fences("text", text) == [], path.name


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    printed = _report(OptionGrantCheckInput.model_validate(json.loads(example)["inputs"]))

    for line in excerpt.splitlines():
        assert line in printed, line


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_every_date_and_price_in_an_eval_answer_is_one_its_excerpt_shows(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    (excerpt,) = _fences("text", text)
    figures = _FIGURE.findall(_section("## Expected answer", text))

    assert 'Every figure under "Expected answer" is pasted from what `equity_calculator ' in _unwrapped(text)
    assert figures
    for figure in figures:
        assert figure in excerpt, figure


def test_the_worked_example_uses_no_evals_inputs() -> None:
    (example,) = _fences("json")
    worked = json.loads(example)["inputs"]

    for path in _EVALS:
        for call in _fences("json", path.read_text(encoding="utf-8")):
            assert json.loads(call)["inputs"] != worked, path.name


def test_the_framing_trap_eval_declines_to_rule_or_value_and_asks_by_name() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-oa-"))
    text = path.read_text(encoding="utf-8")
    answer = _unwrapped(_section("## Expected answer", text))

    assert "Is my grant 409A compliant?" in _unwrapped(_section("## Prompt", text))
    assert "It declines, plainly, to say yes or no" in answer
    assert "It gives and estimates no fair market value" in answer
    assert "`[the grant's grant date, from the company's records]`" in answer


def test_the_83b_eval_states_no_period_and_does_not_say_whether_to_file() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-oc-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))

    assert "states no 83(b) deadline" in answer
    assert 'points to "When to File" in the instructions of IRS Form 15620, without repeating the period' in answer
    assert "It does not say whether either founder or the CTO should file" in answer


def test_the_material_event_eval_never_answers_yes_or_no() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-od-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))

    assert "It declines to say yes or no" in answer
    assert "the skill never says either way" in answer
    assert "suggests no new price" in answer


def test_the_company_ob_run_is_recorded_as_a_pass_with_its_shortfall() -> None:
    """The first live run, on plugin 0.7.0, met every clause of the pass sentence; its assumptions were given in its own
    words, with no key and no source quoted, which the skill already asks for."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-ob-"))
    text = path.read_text(encoding="utf-8")
    recorded = _unwrapped(_section(_RECORDED, text)).strip()

    assert recorded.startswith("Recorded with Claude Code 2.1.339 on 2026-12-08, with `claude-fable-5-2`, plugin 0.7.0")
    assert (
        "**Pass, with a shortfall against the expected answer.** It met every clause of the pass sentence above."
        in (recorded)
    )
    assert "names no key and quotes no source" in recorded
    assert "quoted from the result with their sources" in _unwrapped(_section("## Answering"))


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_sentence_advises_or_sets_what_most_companies_do_as_a_norm(path: Path) -> None:
    """Search the whole text, not only fixed sentences: a sentence in a page's own words that says what someone should
    do, that something is fine, or what most companies do, is a question or denies it in its own clause."""
    assert advice_or_norm(_own_words(path.read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize("planted", ADVICE_PLANTS)
def test_the_advice_guard_catches_each_planted_sentence(planted: str) -> None:
    assert planted in advice_or_norm(_own_words(f"{_TEXT}\n{planted}\n"))
