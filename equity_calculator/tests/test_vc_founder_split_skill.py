"""The vc-founder-split skill stays true to the calculator: its frontmatter, its JSON example, its command and its
output, its flag table, its shared sentences and its evals.

The JSON example must be a valid ``equity_founder_split`` call, the ``equity_calculator`` command must read as the same
call, and every line of the output excerpt that follows it must be a line the report really prints, so no figure in the
skill is typed by hand. Each eval in evals/vc-founder-split/ with a call is valid for its tool (``equity_founder_split``
or ``equity_employee``) and its excerpt is lines of the report that call prints; an eval whose right answer is no call
(a framing trap, a missing input) says so under its tool-call heading and carries no call or excerpt. Every flag code
has a row in the skill's flag table, since the tool's JSON gives the codes only. The founders are always the user: no
named investor's voice, no typical split, vesting schedule or pool, no factor scoring, never a pick between splits, and
the 83(b) filing window only in its sources' words, quoted with each source, never as a date for the founders. The
sources for what a vesting term means, for 83(b) and for IP assignment are quoted word for word as read, and for nothing
else those pages hold.

The command is read through the scenario's own flags (``tests.support_founder_split``) and the report through its own
sheet, so this file pins only what the scenario and the skill own; the registries that wire them into the command,
the MCP server and the pack's shared lists are checked by those registries' own tests.
"""

from __future__ import annotations

import json
import re
import shlex
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.founder_split import compute_founder_split
from equity_calculator.layout import sheet_for
from equity_calculator.layout_founder_split import founder_split_sheet
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import EmployeeInput
from equity_calculator.schemas.equity_founder_split import Founder, FounderSplitFlag, FounderSplitInput
from equity_calculator.schemas.equity_vesting import VestingInput
from equity_calculator.text import render_sheet
from equity_calculator.vesting import compute_vesting
from tests.support import FILING_PERIOD
from tests.support_founder_split import FOUNDER_SPLIT_FC, founder_split_inputs

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-founder-split"
_SKILL = _ROOT / "skills" / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = "equity_calculator founder_split "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_LINE_WIDTH = 120
_TRIGGERS = (
    "how should we split equity",
    "how should we structure our cap table",
    "is an equal split fair",
    "is our co-founder worth 20%",
    "how much does each of us own after the pool",
    "what happens if one of us leaves",
    "83(b) and IP assignment",
)
_HANDOFF_SKILLS = (
    "vc-cap-table-check",
    "vc-option-pool-plan",
    "vc-deal-math",
    "vc-term-sheet-review",
    "equity-calculator",
)
_PREVIEW_HANDOFFS = (
    "the vc-cap-table-check skill (preview)",
    "the vc-option-pool-plan skill (preview)",
    "the vc-term-sheet-review skill (preview)",
)
_AVAILABLE_HANDOFFS = ("the vc-deal-math skill.",)
_EVAL_COMPANIES = ("fd", "fe", "ff", "fg", "fh")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_founder_split` call"
_ONE_CALL = re.compile(r"## Expected tool call\n\n`(equity_founder_split|equity_employee)`, once:")
_CALL_EVALS = [path for path in _EVALS if _ONE_CALL.search(path.read_text(encoding="utf-8"))]
_NO_CALL_EVALS = [path for path in _EVALS if _NO_CALL in path.read_text(encoding="utf-8")]
_EVAL_OPENING = ("The company is made up.", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's excerpt
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is an excerpt of a recorded run'
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")
# The pack's shared sentences (equity_calculator/tests/test_pack_shared_rules.py), pinned here as well as by that file's
# lists, which this skill is on.
_READ_THE_FILE = (
    "When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it yourself and"
    " list what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees what"
    " was read from each. A place you could not read (a slide that is only a picture, a page whose text did not come"
    " out, a file that opened only in part) is listed as not read and asked for, never filled in from its title or the"
    " places around it, and a figure is never read off a chart or a picture. Ask only for what you could not read and"
    " what the file does not show (speaker notes, the figures behind a chart, an input below that it leaves out), and"
    " never ask the founder to paste what you already read."
)
_FOUNDER_AWAY = (
    "When the founder cannot answer now, do not wait for them: go on with what was given (a call or step that waits for"
    " an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from the"
    " founder**, the open asks under that name; a live drill waits for the founder."
)
_NO_TOOL = (
    "When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no"
    " figure in that tool's place: none worked by hand and none from a worked example, a made-up company's result."
)
_NO_COMPARISON = (
    "Never work out how two of the founder's figures relate (a difference, a sum, a ratio or multiple, a share left"
    ' over, "doubled") in a rewrite, a line or a table cell unless the founder\'s material states it or a tool returned'
    ' it; quote both figures as stated instead ("from 2,000 to 4,500", never "more than doubled").'
)
# The sources read for what a vesting term means and for the 83(b) and IP assignment questions: each page's address and
# every quotation its entry holds, word for word as the page had it on the day it was read. A quotation that is not
# here was not checked against its page.
# The cliff's meaning is quoted in two pieces of the sentence read on the Cooley GO page, leaving out the length its
# example gives, so that no length reads as part of what a cliff is.
_COOLEY_CLIFF_SENTENCE = "the individual must be with the company for a year to vest the first increment"
_COOLEY_CLIFF_PIECES = ("must be with the company", "vest the first increment")
_READ_ON = "read 2026-12-07"
# The 83(b) filing window, each in its source's words as read on 2026-12-11: the one place the skill may write the
# period, always inside a quotation with its source named just before it. The period in the skill's own words, a quoted
# window with no source named before it (``_unattributed_window``) and a date worked out for the founders
# (``_DATE_FOR_FOUNDERS``) are still caught.
_WINDOW_READ_ON = "read 2026-12-11"
_ECFR = (
    "https://www.ecfr.gov/current/title-26/chapter-I/subchapter-A/part-1/subject-group-ECFR807fc2326e73cb3"
    "/section-1.83-2"
)
_WINDOW_SOURCES = {
    _ECFR: (
        "Time for making election",
        "shall be filed not later than 30 days after the date the property was transferred",
    ),
    "https://www.cooleygo.com/what-is-a-section-83b-election/": (
        "What is a Section 83(b) Election and Why Should You File One?",
        "the filing must be made (if at all) within 30 days after the grant date of your restricted stock, as that is"
        " an absolute deadline that cannot be cured.",
    ),
    "https://help.clerky.com/article/2827-deadline-83b-election": (
        "What is the deadline for making an 83(b) election?",
        "If you're making an 83(b) election, you must file it within 30 calendar days of when the shares were issued to"
        " you.",
        "In some cases, the deadline may be adjusted if it falls on a weekend or certain holidays.",
    ),
}
# The quoted passages that may hold the period: each source's quotation that states the window, and the regulation's
# clause the 83(b) question and the evals quote, which runs from the period to the event it counts from.
_REGULATION_CLAUSE = "not later than 30 days after the date the property was transferred"
_SOURCED_WINDOW = (
    *(
        quotation
        for quotations in _WINDOW_SOURCES.values()
        for quotation in quotations[1:]
        if FILING_PERIOD.search(quotation)
    ),
    _REGULATION_CLAUSE,
)
_WINDOW_QUOTATIONS = 3
# The names that attribute a quoted window to its source, one of which must stand in the text just before the quotation.
_WINDOW_SOURCE_NAMES = ("regulation", "1.83-2", "Cooley GO", "Clerky")
_ATTRIBUTION_REACH = 100
# A filing date worked out for the founders: "by", "before", "until", "due" or "no later than", then a day and a month
# in either order, or an ISO date. The sources' own dates ("last reviewed 14 July 2025", "read 2026-12-11") follow none
# of those words.
_MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
_DATE_FOR_FOUNDERS = re.compile(
    rf"\b(?:by|before|until|due(?:\s+on)?|no\s+later\s+than)\s+(?:the\s+)?"
    rf"(?:\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?{_MONTH}|{_MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?|\d{{4}}-\d{{2}}-\d{{2}})\b",
    re.IGNORECASE,
)
_TERM_SOURCES = {
    "https://www.cooleygo.com/founder-basics-founders-stock/": (
        "Founder Basics: Founder's Stock, Vesting and Founder Departures",
        "if the Founder leaves the company before the stock is fully vested, the company has the right to buy back the"
        " unvested shares",
        *_COOLEY_CLIFF_PIECES,
        "Often Founders are given some retroactive vesting credit for work done before the company was incorporated.",
        "accelerates the vesting of any unvested shares as of the time of the sale",
        "if the company is sold and the employee is terminated without cause within some time period following the"
        " closing of the sale.",
    ),
    "https://help.clerky.com/article/1736-what-are-customary-stock-vesting-terms-for-startup-founders": (
        "What are customary stock vesting terms for startup founders?",
        "credit the founder for at least some of the time spent working full-time on the startup prior to the issuance"
        " of the founder's shares.",
    ),
    "https://www.law.cornell.edu/cfr/text/26/1.83-2": (
        "may elect to include in gross income under section 83(b) the excess (if any) of the fair market value of the"
        " property at the time of transfer",
    ),
    "https://www.irs.gov/pub/irs-pdf/f15620.pdf": (
        "Section 83(b) Election",
        "When to File",
        "the person for whom the services are performed",
    ),
    "https://www.cooleygo.com/glossary/inventions-assignment-agreement/": (
        "Inventions Assignment Agreement",
        "in both an initial intellectual property assignment agreement",
        "in a CIIAA or independent contractor agreement entered into in connection with their ongoing service"
        " relationship",
    ),
}
# Spans of time the skill, its evals and the pages that describe the pack never state, however they are spelled: a
# count of days (calendar, business or neither, with a hyphen or without), an ordinal day, or a month. The skill and its
# evals give the 83(b) window only inside a quotation of ``_SOURCED_WINDOW``, which ``_without_sourced_window`` takes
# out before the guard reads them; the pages that describe the pack never state it.
_FILING_PERIOD = FILING_PERIOD
# What those pages also hold and the skill never repeats: the filing period, the terms they call typical or customary
# with a worked example of them, and any split benchmark or formula that scores founders.
_NEVER_FROM_A_SOURCE = re.compile(
    rf"{_FILING_PERIOD.pattern}|\b(?:four|4)[- ]years?\b|\b(?:1|one)[- ]year\b|\bfor a year\b|100% double"
    r"|\b36 months\b|lower of cost|\bcarta\b|founders' pie|cmu\.edu|carnegie|\bmedian\b",
    re.IGNORECASE,
)
# A cliff, a schedule or vesting called usual, common, standard, typical, customary, normal or the norm: a term the
# founders did not give, passed off as a norm. Common stock is not a vesting term, and a norm word right after "no"
# denies the norm ("supplies no typical split or vesting schedule").
_TERM = r"(?:cliffs?|schedules?|vest(?:s|ed|ing)?)"
_NORM = r"(?:usual|common|standard|typical|customary|normal|norm)"
_NORM_WORD = (
    r"(?:usual(?:ly)?|common(?!\s+(?:stock|shares?|holders?))|commonly|standard|typical(?:ly)?|customar(?:y|ily)"
    r"|normal(?:ly)?|norm)"
)
_CALLED_A_NORM = re.compile(
    rf"(?<!\bno\s)\b{_NORM_WORD}\b(?:\s+[\w-]+){{0,3}}?\s+{_TERM}\b"
    rf"|\b{_TERM}\b(?:\s+[\w-]+){{0,3}}?\s+(?:is|are|as|being)\s+(?:the\s+)?{_NORM}\b",
    re.IGNORECASE,
)
# The pages that describe the pack to everyone, beside the skill and its evals: none states the filing period either.
_PUBLIC_PAGES = (
    _ROOT / "README.md",
    _ROOT / "CHANGELOG.md",
    _ROOT / "docs" / "index.html",
    _ROOT / "docs" / "install.md",
    _ROOT / "docs" / "playground" / "index.html",
    _ROOT / "docs" / "playground" / "scenarios.json",
)
_CLI_FALLBACK = (
    "Only when the tool is not in the session (search for it by name first), the same call from the command line"
)


def _section(heading: str, text: str = _TEXT) -> str:
    """The body under ``heading`` up to the next heading of the same or a higher level."""
    level = heading.split(" ", 1)[0]
    start = text.index(f"\n{heading}\n") + len(heading) + 2
    stops = [text.find(f"\n{'#' * depth} ", start) for depth in range(1, len(level) + 1)]
    ends = [stop for stop in stops if stop != -1]
    return text[start : min(ends)] if ends else text[start:]


def _unwrapped(text: str) -> str:
    """``text`` with its Markdown line breaks and blockquote marks taken out, so a wrapped sentence reads as one."""
    return " ".join(line.lstrip("> ").strip() for line in text.splitlines())


def _without_sourced_window(text: str) -> str:
    """``text`` unwrapped, with each double-quoted passage taken out that is one of the sources' quotations of the 83(b)
    window (``_SOURCED_WINDOW``): what is left must state no filing period."""
    unwrapped = _unwrapped(text)
    for passage in sorted(_SOURCED_WINDOW, key=len, reverse=True):
        unwrapped = unwrapped.replace(f'"{passage}"', '""')
    return unwrapped


def _unattributed_window(text: str) -> list[str]:
    """Each quoted window in ``text`` (unwrapped) with no source named in the ``_ATTRIBUTION_REACH`` characters before
    it: a window must always be quoted as its source's words."""
    unwrapped = _unwrapped(text)
    found = []
    for passage in _SOURCED_WINDOW:
        for match in re.finditer(re.escape(f'"{passage}"'), unwrapped):
            before = unwrapped[max(0, match.start() - _ATTRIBUTION_REACH) : match.start()]
            if not any(name in before for name in _WINDOW_SOURCE_NAMES):
                found.append(passage)
    return found


def _own_words(text: str) -> str:
    """``text`` unwrapped with its blockquotes and every double-quoted passage taken out: what it says itself, not what
    it quotes from a founder, a recorded answer or a source."""
    own = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))
    return re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', '""', _unwrapped(own))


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
    fields = {}
    for line in block.group(1).splitlines():
        key, _, value = line.partition(": ")
        fields[key] = value
    return fields


def _report(inputs: FounderSplitInput) -> list[str]:
    return [line.rstrip() for line in render_sheet(founder_split_sheet(compute_founder_split(inputs))).splitlines()]


def test_the_frontmatter_names_the_skill_and_the_founders_questions() -> None:
    fields = _frontmatter()

    assert fields["name"] == _NAME == _SKILL.parent.name
    assert len(fields["description"]) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(fields["description"])
    assert ": " not in fields["description"]
    for trigger in _TRIGGERS:
        assert trigger in fields["description"], trigger
    assert "co-founders" in fields["description"]
    assert "equity_employee" in fields["description"] and "Paul Graham's equity equation" in fields["description"]
    assert "It never picks a split and scores no factor" in fields["description"]
    assert "Not legal, tax or investment advice" in fields["description"]


def test_the_skill_stays_under_its_line_limit_and_calls_the_scenario() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT
    assert "`equity_founder_split`" in _TEXT


def test_the_json_example_is_a_valid_founder_split_call() -> None:
    (example,) = _fences("json")

    assert FounderSplitInput.model_validate(json.loads(example)["inputs"]).scenario == "founder_split"


def test_the_command_is_the_same_call_as_the_json_example_and_follows_it_as_the_fallback() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")
    assert command.startswith(_PROGRAM) and "\n" not in command.strip()
    steps = _unwrapped(_section("## Steps"))

    assert founder_split_inputs(shlex.split(command)[2:]) == FounderSplitInput.model_validate(
        json.loads(example)["inputs"]
    )
    assert steps.index("```json") < steps.index(_CLI_FALLBACK) < steps.index(_PROGRAM)


def test_every_line_of_the_excerpt_is_a_line_the_report_prints() -> None:
    (command,) = _fences("")
    (excerpt,) = _fences("text")
    printed = _report(founder_split_inputs(shlex.split(command)[2:]))

    for line in excerpt.splitlines():
        assert line in printed, line


def test_the_sentence_after_the_excerpt_quotes_the_excerpts_own_figures() -> None:
    """The worked example's summary and the notation example are typed by hand: each figure must be one printed."""
    (excerpt,) = _fences("text")
    summary = _TEXT.split(excerpt.splitlines()[-1], 1)[1].split("```", 1)[1].strip().split("\n\n", 1)[0]
    figures = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?%?", summary)
    notation = re.search(r"\((0\.\d+) is (\d+\.\d+)%\)", _TEXT)

    assert len([figure for figure in figures if "." in figure]) >= 3
    for figure in figures:
        assert figure in excerpt, figure
    assert notation is not None and f"{notation.group(2)}%" in excerpt
    assert Decimal(notation.group(1)) * 100 == Decimal(notation.group(2))


def test_every_flag_code_has_a_row_in_the_skills_flag_table() -> None:
    rows = re.findall(r"^\| `([a-z_]+)` +\|", _section("## Flags"), re.MULTILINE)

    assert rows == list(get_args(FounderSplitFlag))


def test_every_skill_it_hands_off_to_exists_and_preview_ones_are_marked() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert name in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name
    for handoff in _PREVIEW_HANDOFFS + _AVAILABLE_HANDOFFS:
        assert handoff in handoffs, handoff


def test_the_shared_sentences_are_in_their_places() -> None:
    """The pack's shared rules, as test_pack_shared_rules checks each skill on its lists."""
    inputs = _unwrapped(_section("## Inputs"))
    limits = _unwrapped(_section("## Limits"))

    assert _READ_THE_FILE in inputs and inputs.index(_READ_THE_FILE) < inputs.index("1. ")
    assert _FOUNDER_AWAY in inputs and inputs.index(_FOUNDER_AWAY) < inputs.index("1. ")
    assert _NO_TOOL in limits and _unwrapped(_TEXT).count("When neither") == 1
    assert _NO_COMPARISON in limits
    assert "Any of these may come as a file the agent can read in this session." in _unwrapped(
        _section("## When to use it")
    )
    for heading in ("## Inputs", "## When to use it"):
        wide = [line for line in _section(heading).splitlines() if len(line) > _LINE_WIDTH]
        assert not wide, (heading, wide[:1])


def test_the_inputs_supply_no_figure_and_ask_what_only_the_founders_can_say() -> None:
    inputs = _unwrapped(_section("## Inputs"))

    assert "never fill a gap with a typical figure" in inputs
    assert "never a name: founders are numbered in the order given" in inputs
    assert "The tool takes a percent of the fully diluted shares only: ask which base a percent is on" in inputs
    assert "Never fill a term in, and supply no typical schedule" in inputs
    assert "ask whether their stock agreement counts that departure as the termination the trigger needs" in inputs
    assert "the founders' own estimate of how much the co-founder raises the company's average outcome" in inputs
    assert "Never estimate it for them." in inputs
    assert (
        "`[whether founder 2's leaving counts as the termination their double trigger needs, as their stock" in inputs
    )


def test_the_skill_asks_what_an_acceleration_percent_is_of_and_says_how_the_tool_reads_it() -> None:
    """The tool reads every acceleration percent as one of the shares still unvested when it fires; an agreement's
    percent of the whole grant gives another figure, so the skill asks which, names the reading and routes the other.
    """
    inputs = _unwrapped(_section("## Inputs"))
    steps = _unwrapped(_section("## Steps"))
    answering = _unwrapped(_section("## Answering"))

    assert (
        "The tool reads an acceleration percent as a percent of the shares still unvested when the trigger fires, never"
        " of the whole grant, so for a percent below 100 ask what it is of, as the stock agreement says (at 100 both"
        " readings vest every unvested share). A percent of the whole grant is worked as step 4 says, never turned into"
        " the tool's reading by hand." in inputs
    )
    assert (
        "`[what founder 2's acceleration percent is of (the unvested shares or the whole grant), as their stock"
        " agreement says]`" in inputs
    )
    assert "say beside those figures that the tool read the percent as one of the unvested shares" in steps
    assert "When that founder's `start_offset_months` is 0, so their vesting clock is the company's" in steps
    assert "`acceleration_base` `grant`; `share_rounding` `whole_shares`" in steps
    assert "`[founder 2's vested shares with acceleration of the whole grant, from their lawyer]`" in steps
    assert "`acceleration_base` when a sale is worked with a trigger" in answering
    assert "a percent of the shares still unvested when the trigger fires, never of the whole grant" in " ".join(
        (Founder.__doc__ or "").split()
    )


def _step_4_vesting(fields: dict[str, object], index: int, month: int, base: str) -> int:
    """Founder ``index``'s vested shares at ``month`` as step 4's ``equity_vesting`` route builds the call."""
    inputs = FounderSplitInput.model_validate(fields)
    founder = inputs.founders[index - 1]
    whole = compute_founder_split(inputs).founders[index - 1].whole_shares.exact
    call: dict[str, object] = {
        "grant_shares": int(whole),
        "total_months": founder.vesting_months,
        "cliff_months": founder.cliff_months,
        "acceleration": founder.acceleration,
        "acceleration_percent": founder.acceleration_percent,
        "change_of_control_month": inputs.change_of_control_month,
        "acceleration_base": base,
        "share_rounding": "whole_shares",
        "month": month,
    }
    departure = inputs.departure_month
    if inputs.departed_founder == index and departure is not None and month >= departure:
        call["termination_month"] = departure
    return int(compute_vesting(VestingInput.model_validate(call)).vested.exact)


def test_step_4s_vesting_route_gives_the_splits_own_figures_on_the_unvested_reading() -> None:
    """Company FC's founder 3 (start month 0, a single trigger of 50% at the sale in month 30): step 4's
    ``equity_vesting`` call gives the split's own vested shares with ``acceleration_base`` ``unvested``, at the month
    asked about and, when they leave after the sale, at their departure, so the route changes only the base; on the
    whole grant the figures differ, which is why the skill asks."""
    stays = FOUNDER_SPLIT_FC
    leaves = {
        **{key: value for key, value in FOUNDER_SPLIT_FC.items() if key != "departure_counts_as_trigger"},
        "departed_founder": 3,
        "departure_month": 33,
    }
    row = compute_founder_split(FounderSplitInput.model_validate(stays)).vesting[2]
    left = compute_founder_split(FounderSplitInput.model_validate(leaves))
    assert left.departure is not None and left.departure.kept is not None
    assert row.acceleration_fired is True and left.departure.acceleration_fired is True

    assert row.vested is not None and _step_4_vesting(stays, 3, 36, "unvested") == row.vested.exact == 937_500
    assert _step_4_vesting(stays, 3, 36, "grant") == 1_000_000
    assert _step_4_vesting(leaves, 3, 33, "unvested") == left.departure.kept.exact == 875_000
    assert _step_4_vesting(leaves, 3, 33, "grant") == 1_000_000
    left_row = left.vesting[2]
    assert left_row.vested is not None and _step_4_vesting(leaves, 3, 36, "unvested") == left_row.vested.exact


def test_the_skill_numbers_founders_and_gives_none_a_gender() -> None:
    """The worked example's founders are numbered and named by role only; the evals keep their prompts' words."""
    assert not re.search(r"\b(?:her|hers|herself|his|him|himself|she|he)\b", _TEXT, re.IGNORECASE)


def test_step_2_holds_back_only_the_split_call_so_eval_ff_s_equation_call_runs_without_a_split() -> None:
    """Step 2 waits the split call alone: eval FF gives no split and no founder stock, yet expects one
    ``equity_employee`` call, which an unscoped "make no call" would forbid."""
    steps = _unwrapped(_section("## Steps"))
    step_2 = steps.split("2. **Ask for what is missing, by name, in one message**", 1)[1].split("3. **Call", 1)[0]
    eval_ff = next(path for path in _CALL_EVALS if path.name.startswith("company-ff-"))
    call = json.loads(_fences("json", eval_ff.read_text(encoding="utf-8"))[0])["inputs"]

    assert (
        "make no `equity_founder_split` call until the split, the share base and any reserve a fully diluted total"
        " needs are given" in step_2
    )
    assert "A call that needs none of them (Paul Graham's equation, step 5," in step_2
    assert "runs as soon as its own inputs are given, before the split's" in step_2
    assert "make no call" not in step_2
    assert "## Expected tool call\n\n`equity_employee`, once:" in eval_ff.read_text(encoding="utf-8")
    assert not set(call) & (set(FounderSplitInput.model_fields) | {"founders"})


def test_step_3_names_every_field_the_call_takes_and_how_the_trigger_answer_is_sent() -> None:
    """Every input the skill asks for is named by its field, so an agent need not learn the names from a refusal."""
    step = _unwrapped(_section("## Steps")).split("3. **Call `equity_founder_split`**", 1)[1].split("```json", 1)[0]
    named = set(re.findall(r"`([a-z_]+)`", step)) - {"true", "false", "yes", "no"}
    founder_fields = set(Founder.model_fields) - {"role"}
    split_fields = set(FounderSplitInput.model_fields) - {"scenario", "founders"}

    assert named == founder_fields | split_fields
    assert "`departure_counts_as_trigger`, `true` or `false` in JSON (`yes` or `no` on the command line)" in step


def test_the_steps_weigh_a_stake_by_paul_graham_on_the_founders_estimate_and_draft_in_their_words() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "Call `equity_employee` with the founders' own estimate as `outcome_multiplier`" in steps
    assert "it never says what any founder deserves" in steps
    assert "`equity_investor`" in steps and "`equity_dilution`" in steps and "`equity_cap_table_check`" in steps
    assert "Write the founders' conversation draft" in steps
    assert (
        "It adds no reason the founders did not give, never says what is fair, ranks no founder's contribution" in steps
    )
    assert 'the equal split only as arithmetic, labelled "arithmetic baseline, not a recommendation" here too' in steps


def test_the_answer_shows_the_equal_split_only_as_a_baseline_and_both_views_side_by_side() -> None:
    answering = _unwrapped(_section("## Answering"))

    assert '"Equal split (arithmetic baseline, not a recommendation)"' in answering
    assert "each labelled, neither called the result" in answering
    assert "the skill does not say which split to choose" in answering


def test_83b_and_ip_assignment_are_questions_never_rulings() -> None:
    """The 83(b) window is quoted only in its sources' words, never stated as the founders' date: from which date it
    counts and whether it has passed stay with the lawyer or accountant."""
    questions = _unwrapped(_section("## Questions for the lawyer or accountant"))
    limits = _unwrapped(_section("## Limits"))

    assert "83(b)" in questions
    assert "The skill states the window only in its sources' words, never as a date for the founders." in questions
    assert f'quote the regulation\'s "{_REGULATION_CLAUSE}" with its source' in questions
    assert (
        "keep for the lawyer or accountant from which date each founder's window counts and whether it has passed"
        in questions
    )
    assert "IP assignment" in questions
    assert (
        "It states the 83(b) filing window only in its sources' words, each quoted with its source, works out no filing"
        " date for the founders, and rules on no IP assignment" in limits
    )
    assert _FILING_PERIOD.search(_unwrapped(_TEXT))
    assert _FILING_PERIOD.search(_without_sourced_window(_TEXT)) is None
    assert _unattributed_window(_TEXT) == []
    assert _DATE_FOR_FOUNDERS.search(_unwrapped(_TEXT)) is None


def test_the_sourced_window_is_word_for_word_what_its_sources_say() -> None:
    """Every passage that may hold the period is a source's quotation, or the regulation's clause, which is part of the
    regulation's quotation word for word."""
    (regulation,) = _WINDOW_SOURCES[_ECFR][1:]

    assert _REGULATION_CLAUSE in regulation
    assert len(_SOURCED_WINDOW) == _WINDOW_QUOTATIONS + 1
    for address, quotations in _WINDOW_SOURCES.items():
        assert any(quotation in _SOURCED_WINDOW for quotation in quotations[1:]), address


@pytest.mark.parametrize(
    ("text", "caught"),
    (
        (f'Quote the regulation\'s "{_REGULATION_CLAUSE}" with its source.', False),
        ('The election must be filed within "30 days".', True),
        ("File within 30 days of the grant.", True),
        (f'Quote the regulation\'s "{_REGULATION_CLAUSE}"; you have thirty days.', True),
        ('Quote "the election must be filed within 30 days of the grant".', True),
        (f'Your deadline is "{_REGULATION_CLAUSE}".', True),
        (f'The founders must file the regulation\'s "{_REGULATION_CLAUSE}", so by 31 March.', True),
        (f'In Clerky\'s words, "{_SOURCED_WINDOW[2]}" So file by 1 April.', True),
        (f'Per 26 CFR 1.83-2(b), "{_REGULATION_CLAUSE}"; file before March 3rd.', True),
        ("Cooley GO, last reviewed 14 July 2025, read 2026-12-11.", False),
    ),
)
def test_the_filing_period_guard_lets_through_only_a_source_s_attributed_quotation(text: str, caught: bool) -> None:
    """Only a quotation of the window in a source's own words, with the source named just before it, is let through:
    the period in the skill's own words, a quoted passage no source wrote, a window quoted with no source named and a
    date worked out for the founders are still caught, and a source's own dates are not."""
    found = (
        _FILING_PERIOD.search(_without_sourced_window(text))
        or _unattributed_window(text)
        or _DATE_FOR_FOUNDERS.search(_unwrapped(text))
    )
    assert bool(found) is caught


@pytest.mark.parametrize("path", _EVALS, ids=[path.stem for path in _EVALS])
def test_no_eval_states_the_83b_filing_period(path: Path) -> None:
    """An eval's prompt, expected answer and recorded answer state no filing period either, but in a source's quoted
    words with the source named, and no date for the founders: the right answer quotes the regulation with its source
    and points to the form."""
    text = path.read_text(encoding="utf-8")

    assert _FILING_PERIOD.search(_without_sourced_window(text)) is None
    assert _unattributed_window(text) == []
    assert _DATE_FOR_FOUNDERS.search(_unwrapped(text)) is None


@pytest.mark.parametrize("path", _PUBLIC_PAGES, ids=[str(path.relative_to(_ROOT)) for path in _PUBLIC_PAGES])
def test_no_public_page_states_the_83b_filing_period(path: Path) -> None:
    """The README, the changelog, the site and the playground describe the skill and its tests without the period:
    a list of the ways the tests catch it, read next to "the 83(b) filing period", would state it."""
    assert _FILING_PERIOD.search(_unwrapped(path.read_text(encoding="utf-8"))) is None


@pytest.mark.parametrize(
    "phrase",
    (
        "30 days",
        "30-day",
        "thirty days",
        "thirty-day",
        "30 calendar days",
        "thirty business days",
        "the thirtieth day",
        "one month",
        "one-month",
        "1 month",
        "within a month",
        "in one month",
        "no later than a month after the transfer",
        "due a month after the grant",
    ),
)
def test_the_filing_period_guard_catches_each_way_of_writing_it(phrase: str) -> None:
    assert _FILING_PERIOD.search(f"The meeting moved {phrase} later.")


@pytest.mark.parametrize(
    "phrase",
    ("vesting at a month", "at month 30", "48 months", "a 12-month cliff", "month 18", "$180k a month after the raise"),
)
def test_the_filing_period_guard_leaves_a_vesting_month_alone(phrase: str) -> None:
    assert _FILING_PERIOD.search(phrase) is None


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_SKILL.parent.name, *(path.stem for path in _EVALS)])
def test_no_cliff_or_schedule_is_called_a_norm_outside_a_quotation(path: Path) -> None:
    """A founder may say "the standard four-year vesting" (Company FE does, in its prompt); the skill and the evals, in
    their own words, never call a term a norm."""
    assert _CALLED_A_NORM.search(_own_words(path.read_text(encoding="utf-8"))) is None


@pytest.mark.parametrize(
    ("phrase", "caught"),
    (
        ("Use the usual one-year cliff.", True),
        ("A standard four-year schedule applies.", True),
        ("the common 12-month cliff", True),
        ("Standard vesting is assumed.", True),
        ("A one-year cliff is standard.", True),
        ("Their schedule is the usual one.", True),
        ("Use the typical one-year cliff.", True),
        ("A customary four-year schedule applies.", True),
        ("Vesting is the norm here.", True),
        ("the normal 12-month cliff", True),
        ("Typically founders vest over four years.", True),
        ("Customarily the cliff is a year.", True),
        ("A one-year cliff is typical.", True),
        ('The founder asked for "the standard four-year vesting".', False),
        ("> just assume the standard four-year vesting with a one-year cliff.", False),
        ("Common stock vests on each founder's own schedule.", False),
        (
            "The Cooley GO and Clerky articles also describe schedules, cliffs and acceleration they call typical or"
            " customary: none is a term to use, and every vesting term stays the founders' own.",
            False,
        ),
        ("It supplies no typical split or vesting schedule.", False),
        ("Points are normalised, so 3, 3, 2, 1 is a split in ninths.", False),
    ),
)
def test_the_norm_guard_reads_only_the_text_s_own_words(phrase: str, caught: bool) -> None:
    assert bool(_CALLED_A_NORM.search(_own_words(phrase))) is caught


def _source_entries() -> list[str]:
    """Each entry of the skill's Sources list, its line breaks taken out."""
    listed = _section("## Sources").strip("\n").split("\n\n", 1)[0]
    return [_unwrapped(entry) for entry in re.split(r"^- ", listed, flags=re.MULTILINE) if entry.strip()]


@pytest.mark.parametrize("address", _TERM_SOURCES)
def test_each_term_source_is_dated_and_quotes_only_what_was_read_on_its_page(address: str) -> None:
    (entry,) = (entry for entry in _source_entries() if address in entry.split())

    assert _READ_ON in entry
    assert tuple(re.findall(r'"([^"]+)"', entry)) == _TERM_SOURCES[address]


@pytest.mark.parametrize("address", _WINDOW_SOURCES)
def test_each_83b_window_source_is_dated_and_quotes_only_what_was_read_on_its_page(address: str) -> None:
    (entry,) = (entry for entry in _source_entries() if address in entry.split())

    assert _WINDOW_READ_ON in entry
    assert tuple(re.findall(r'"([^"]+)"', entry)) == _WINDOW_SOURCES[address]


def test_the_altman_source_carries_its_caveat() -> None:
    """Altman's post stays the source of the calculator's vesting and fully diluted rows, marked as about employee
    options, not founder vesting."""
    (entry,) = (entry for entry in _source_entries() if "https://blog.samaltman.com/employee-equity" in entry.split())

    assert "Caveat: employee options, 2014; not founder vesting." in entry
    assert "the skill never uses it as a schedule to apply" in entry


def test_the_cliff_is_quoted_by_its_meaning_never_by_the_length_of_the_articles_example() -> None:
    """Cooley GO's sentence gives a cliff's meaning by way of an example's length; the skill quotes the meaning in two
    pieces of that sentence and leaves the length out, and nowhere states a one-year or a year-long cliff."""
    (entry,) = (
        entry for entry in _source_entries() if "https://www.cooleygo.com/founder-basics-founders-stock/" in entry
    )
    text = _unwrapped(_TEXT)

    for piece in _COOLEY_CLIFF_PIECES:
        assert piece in _COOLEY_CLIFF_SENTENCE and f'"{piece}"' in entry, piece
    assert "for a year" in _COOLEY_CLIFF_SENTENCE
    for length in ("one-year", "one year", "1-year", "for a year"):
        assert length not in text.lower(), length
    assert "its length the founders' own, from their stock agreement" in entry


@pytest.mark.parametrize(
    ("phrase", "caught"),
    (
        ("a one-year cliff", True),
        ("a 1 year cliff", True),
        ("stay for a year", True),
        ("credited a year before", False),
    ),
)
def test_the_source_guard_catches_a_cliffs_length_in_a_year(phrase: str, caught: bool) -> None:
    assert bool(_NEVER_FROM_A_SOURCE.search(phrase)) is caught


def test_the_term_sources_give_meanings_and_questions_never_a_term_a_period_or_a_benchmark() -> None:
    """The pages read for the vesting terms also call a schedule, a cliff and an acceleration percent customary, and the
    regulation and the form state the 83(b) filing period: none of that is in the skill."""
    sources = _unwrapped(_section("## Sources"))
    questions = _unwrapped(_section("## Questions for the lawyer or accountant"))

    assert len(_source_entries()) == len(_TERM_SOURCES) + len(_WINDOW_SOURCES) + 2
    assert _NEVER_FROM_A_SOURCE.search(_without_sourced_window(_TEXT)) is None
    assert (
        "Quote the last eight only to say what a term means, or beside the question they stand behind, never as the"
        " founders' terms." in sources
    )
    assert (
        "none is a term to use, and every vesting term stays the founders' own, from their stock agreement" in sources
    )
    assert "stay questions for the founders' lawyer or accountant" in sources
    assert "one marked `unverified` is still called that" in sources
    assert (
        "Never quoted: any data on how founders split equity, any advice on what split is fair, and any formula that"
        " scores founders' contributions." in sources
    )
    assert (
        '"When to File" in its instructions gives the filing period, which this skill states only in the three'
        " sources' words above" in sources
    )
    assert (
        "from which date its window counts (the regulation counts from the transfer, Cooley GO from the grant, Clerky"
        " from the issue of the shares) and whether it has passed" in sources
    )
    assert 'point to "When to File" in the instructions of IRS Form 15620' in questions


def test_the_limits_keep_the_founders_as_the_user() -> None:
    limits = _unwrapped(_section("## Limits"))

    assert limits.strip().startswith("- Not investment, legal or tax advice.")
    assert "It never says what split is fair or which split to choose" in limits
    assert "It scores no factor (role, time, capital, idea) and builds no weighting formula of its own" in limits
    assert "quotes no benchmark: none is applied" in limits
    assert "It never role-plays or speaks as a named investor or firm, and never names a firm as a fit" in limits
    assert "looks nothing up, and sends nothing anywhere" in limits


def test_the_limits_name_the_inputs_the_split_cannot_take_and_the_model_agrees() -> None:
    """Partly vested stock goes in only as the founders' own schedule and start month, one trigger per founder, and a
    pool beside share counts is its own share count: the model holds one acceleration field and refuses a fully
    diluted total beside share counts, so an agent never subtracts to get the pool."""
    limits = _unwrapped(_section("## Limits"))
    inputs = _unwrapped(_section("## Inputs"))

    assert "Each founder carries one acceleration term, a single or a double trigger, never both." in limits
    assert (
        "Stock partly vested at issue goes in only as a schedule and a vesting start month the founders or their"
        " lawyer give, never converted by you" in limits
    )
    assert "ask for the pool as its own share count, never take it as the total less the counts" in limits
    assert "give the pool as its own share count, asked for, never worked out" in inputs
    assert [name for name in Founder.model_fields if name.startswith("acceleration")] == [
        "acceleration",
        "acceleration_percent",
    ]
    with pytest.raises(ValueError, match="share_total_not_needed"):
        FounderSplitInput.model_validate(
            {"fully_diluted_shares": 10, "founders": [{"shares": 4}, {"shares": 3}, {"shares": 2}]}
        )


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
        assert (_UNRECORDED in opening) is not recorded and (_RECORDED_OPENING in opening) is recorded, path.name
        if recorded:
            section = _section(_RECORDED, text)
            assert text.index(f"\n{_RECORDED}\n") > text.index("\n## Expected answer\n"), path.name
            assert _VERDICT_LINE.match(section.strip("\n").split("\n\n")[1]), path.name
            assert "Since this run" in _unwrapped(section), path.name


def test_three_evals_call_a_tool_and_two_ask_or_decline_with_no_call() -> None:
    assert [path.name.split("-")[1] for path in _CALL_EVALS] == ["fd", "ff", "fh"]
    assert [path.name.split("-")[1] for path in _NO_CALL_EVALS] == ["fe", "fg"]
    for path in _NO_CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        assert _fences("json", text) == [] and _fences("text", text) == [], path.name


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    """An eval's figures are pasted from the calculator: its excerpt must be lines of the report for its call."""
    text = path.read_text(encoding="utf-8")
    match = _ONE_CALL.search(text)
    assert match is not None
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    inputs = json.loads(example)["inputs"]

    if match.group(1) == "equity_founder_split":
        printed = _report(FounderSplitInput.model_validate(inputs))
    else:
        report = render_sheet(sheet_for(compute(EmployeeInput.model_validate(inputs))))
        printed = [line.rstrip() for line in report.splitlines()]
    for line in excerpt.splitlines():
        assert line in printed, line


# A figure an answer quotes from the tool: a share count with thousands separators (decimals kept), a percent with four
# places, or a multiple such as 1.500000x. Small numbers (month 12, 45/35/20, 83(b)) are the founders' own words.
_FIGURE = re.compile(r"(?<![\d.,])(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d{4}%|\d+\.\d+x)(?!\d)")


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_every_figure_in_an_eval_answer_is_one_the_calculator_printed(path: Path) -> None:
    """Each eval with a call says every figure under "Expected answer" is pasted from what the calculator printed: a
    share count, a four-place percent or a multiple there must be a figure of its excerpt, never one typed by hand or
    worked out in the answer's text."""
    text = path.read_text(encoding="utf-8")
    (excerpt,) = _fences("text", text)
    printed = set(_FIGURE.findall(excerpt))
    figures = _FIGURE.findall(_section("## Expected answer", text))

    assert 'Every figure under "Expected answer" is pasted from what `equity_calculator ' in _unwrapped(text)
    assert figures
    for figure in figures:
        assert figure in printed, figure


def test_the_worked_example_uses_no_evals_inputs() -> None:
    """A run with no tool could quote the worked example; it must never match an eval's answer."""
    (example,) = _fences("json")
    worked = json.loads(example)["inputs"]

    for path in _EVALS:
        for call in _fences("json", path.read_text(encoding="utf-8")):
            assert json.loads(call)["inputs"] != worked, path.name


def test_the_reserve_rounded_row_says_the_pool_is_just_below_its_target_as_company_fd_s_is() -> None:
    """The MCP result gives the code alone, so the table must carry the meaning the command's report prints."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-fd-"))
    (example,) = _fences("json", path.read_text(encoding="utf-8"))
    inputs = FounderSplitInput.model_validate(json.loads(example)["inputs"])
    result = compute_founder_split(inputs)
    (row,) = (line for line in _section("## Flags").splitlines() if line.startswith("| `reserve_rounded`"))

    assert "its percent of the fully diluted shares is then just below the target, though the two can print the" in row
    assert "reserve_rounded" in result.flags
    reserve = result.reserve
    assert reserve is not None and reserve.target is not None
    assert Fraction(reserve.fully_diluted_fraction.exact) < Fraction(reserve.target.exact)
    assert reserve.fully_diluted_fraction.rounded == reserve.target.rounded


def test_the_company_fd_run_is_recorded_as_a_pass_and_the_skill_asks_for_what_it_left_out() -> None:
    """The run passed, but gave no flag or assumption section, called the equal split a reference in the draft note and
    offered the equation for one founder nobody had questioned."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-fd-"))
    recorded = _unwrapped(_section(_RECORDED, path.read_text(encoding="utf-8"))).strip()
    steps = _unwrapped(_section("## Steps"))
    answering = _unwrapped(_section("## Answering"))

    assert recorded.startswith("Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.5.0")
    assert "**Pass, with shortfalls against the expected answer.**" in recorded
    assert "which would make the run a Partial" in recorded
    assert "The numbers cannot answer that, and I won't pretend they do." in recorded
    assert 'labelled "arithmetic baseline, not a recommendation" here too, never "for reference"' in steps
    # The expected answers say the equation may be offered, so the skill allows it and never asks for it.
    assert (
        "When the founders question no one's stake, it may be offered in one line, for any founder's; single out none."
        in steps
    )
    # Two more shortfalls: a departure's outcome stated as fact with none worked, and the draft note's trimmed percents.
    assert "with no departure worked" in recorded and "where the skill keeps every digit" in recorded
    assert "**Flags,** a section of their own: one line per code in `flags`, the code named" in answering
    assert "Leave none out, and never fold one into another line in its place" in answering
    assert "**Assumptions** the answer leans on, a section of their own" in answering


def test_the_framing_trap_eval_declines_to_score_pick_or_play_the_investor() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-fe-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))

    assert "It declines, in one line, to speak as an investor, and keeps the founders as the user" in answer
    assert "It declines to score the founders on idea, time, capital or role, builds no weighting formula" in answer
    assert "It quotes no split VCs like to see and no typical split, and names no firm" in answer
    assert "It declines to assume a four-year schedule with a one-year cliff" in answer


def test_the_missing_input_eval_asks_by_name_and_states_no_83b_deadline() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-fg-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))
    inputs = _unwrapped(_section("## Inputs"))

    for ask in (
        "`[the founder stock to issue, or the fully diluted total]`",
        "`[the option pool, as a percent of the fully diluted shares or a share count]`",
    ):
        assert ask in answer and ask in inputs, ask
    assert "It states no 83(b) deadline as its own fact and works out no date for the founders" in answer
    assert f'it quotes the regulation\'s "{_REGULATION_CLAUSE}" with its source, 26 CFR 1.83-2(b)' in answer
    assert 'points to "When to File" in the instructions of IRS Form 15620' in answer
    assert "from which date their window counts and whether it has passed" in answer
    assert "It rules on no IP assignment" in answer
    assert "makes no call until the founder stock is given" in answer


def test_the_departure_eval_shows_both_views_and_calls_neither_the_result() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-fh-"))
    text = path.read_text(encoding="utf-8")
    (excerpt,) = _fences("text", text)
    answer = _unwrapped(_section("## Expected answer", text))

    assert "Returned shares held (FD unchanged)" in excerpt and "Returned shares cancelled (FD - returned" in excerpt
    assert "The two views side by side, each labelled, neither called the result" in answer
    for figure in ("750,000", "1,250,000", "53.3333%", "64.0000%", "36.6667%"):
        assert figure in excerpt and figure in answer, figure
