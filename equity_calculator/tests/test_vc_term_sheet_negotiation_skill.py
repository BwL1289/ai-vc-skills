"""The vc-term-sheet-negotiation skill works the founder's own counter and proposes none: its frontmatter, its worked
call and its output, the pack's shared sentences, its lens and refute pass, its sources, its flag page and its evals.

The JSON example must be a valid ``term_sheet_compare`` call with the sheet as offered as sheet 1 and the reference,
the ``equity_calculator`` command must run the same call, and every line of the output excerpt that follows it must be
a line the command really prints, so no figure in the skill is typed by hand. Each eval in
evals/vc-term-sheet-negotiation/ with calls holds, per call, a valid input and lines of the report that call prints, and
every figure its answer takes from the calculator is one a call printed; an eval whose right answer is no call (no
counter named, a framing trap) says so and carries no call. Every flag code the comparison and the deal check can
return has a meaning on the skill's flag page, since a tool's JSON gives the codes only. The founder names every term
and every figure: no sentence proposes one, no lens speaks as an investor, and a trade-off is never stated in the
skill's own words.

The command runs through ``tests.support_term_sheets.run_term_sheet_compare``, as the comparison skill's tests run it;
the pack's shared sentences are checked here as well as by the pack's shared lists, and the flag page by the
flag-table registry.
"""

from __future__ import annotations

import json
import math
import re
import shlex
from fractions import Fraction
from pathlib import Path
from typing import Any, get_args

import pytest
from equity_calculator.__main__ import _INPUT_MODELS
from equity_calculator.layout import sheet_for
from equity_calculator.layout_term_sheet_compare import term_sheet_compare_sheet
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity_deal_check import DealFlag
from equity_calculator.schemas.equity_term_sheet_compare import TermSheetCompareInput, TermSheetFlag
from equity_calculator.term_sheet_compare import compute_term_sheet_compare
from equity_calculator.text import render_sheet
from tests.support_term_sheets import SCENARIO, run_term_sheet_compare
from tests.test_pack_shared_rules import (
    _ANSWER_SPACING,
    _CLI_FALLBACK,
    _FOUNDER_AWAY,
    _NO_COMPARISON,
    _NO_LEAN,
    _NO_TOOL,
    _READ_THE_FILE,
)

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-term-sheet-negotiation"
_SKILL = _ROOT / "skills" / _NAME / "SKILL.md"
_FLAG_PAGE = _ROOT / "skills" / _NAME / "references" / "flags.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_TOOL_NAME = re.compile(r"`(equity_[a-z_]+)`")
_TOOL_PREFIX = "equity_"
_COMPARE_TOOL = f"{_TOOL_PREFIX}{SCENARIO}"
# The tools the server serves.
_SERVED = {f"{_TOOL_PREFIX}{scenario}" for scenario in _INPUT_MODELS} | {"equity_workbook"}
_PROGRAM = f"equity_calculator {SCENARIO} "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_LINE_WIDTH = 120
_TRIGGERS = (
    "help me counter this term sheet",
    "how do we counter",
    "draft our counter email",
    "what does our counter do to our ownership",
    "prep me for the term sheet call",
)
_HANDOFF_SKILLS = (
    "vc-term-sheet-review",
    "vc-term-sheet-compare",
    "vc-option-pool-plan",
    "vc-cap-table-check",
    "vc-deal-math",
    "equity-calculator",
    "vc-acquisition-loi-review",
)
# The README marks these five preview; the compare skill marks the same five in its own hand-offs.
_PREVIEW_HANDOFFS = (
    "the vc-term-sheet-review skill (preview)",
    "the vc-term-sheet-compare skill (preview)",
    "the vc-option-pool-plan skill (preview)",
    "the vc-cap-table-check skill (preview)",
    "the vc-acquisition-loi-review skill (preview)",
)
# A buyer for the whole company is not an investor buying new shares: its LOI goes to the acquisition skill.
_ACQUISITION_HANDOFF = (
    "An acquisition LOI (a buyer for the whole company, not an investor buying new shares), and what each holder takes"
    " home from it: the vc-acquisition-loi-review skill (preview)."
)
# Words that would make the skill propose, judge or speak for the other side; each is absent from the skill's text.
_PROPOSING_WORDS = (
    "negotiable",
    "you should",
    "we recommend",
    "i recommend",
    "market standard",
    "off-market",
    "reasonable ask",
    "they will accept",
)
# The pages the skill names as where a term is explained: the ones the pack's term sheet review cites, and YC's SAFE
# documents, which the calculator cites. It quotes none of them.
_SOURCES = {
    "https://feld.com/archives/2005/01/term-sheet-price/",
    "https://feld.com/archives/2005/01/term-sheet-liquidation-preference/",
    "https://feld.com/archives/2005/01/term-sheet-board-of-directors/",
    "https://feld.com/archives/2005/01/term-sheet-protective-provisions/",
    "https://feld.com/archives/2005/02/term-sheet-drag-along/",
    "https://feld.com/archives/2005/03/term-sheet-anti-dilution/",
    "https://feld.com/archives/2005/03/term-sheet-pay-to-play/",
    "https://feld.com/archives/2005/03/term-sheet-redemption-rights/",
    "https://feld.com/archives/2005/03/term-sheet-dividends/",
    "https://feld.com/archives/2005/04/term-sheet-conversion/",
    "https://feld.com/archives/2005/04/term-sheet-conditions-precedent-to-financing/",
    "https://feld.com/archives/2005/05/term-sheet-vesting/",
    "https://feld.com/archives/2005/06/term-sheet-right-of-first-refusal/",
    "https://www.ycombinator.com/library/4P-a-standard-and-clean-series-a-term-sheet",
    "https://www.ycombinator.com/series_a_term_sheet",
    "https://www.ycombinator.com/documents",
}
_NO_SOURCE = "No source in this skill's list: trade-offs to ask your lawyer about"
_TITLED = re.compile(r'^(Feld|YC) "([^"]+)"')
_URL = re.compile(r"https?://\S+")
_PERCENT = re.compile(r"\d+(\.\d+)?%")
_TABLE_ROW = re.compile(r"^\|(.*)\|$", re.MULTILINE)
# A person or firm a lens must never be named after or speak as.
_PEOPLE_AND_FIRMS = ("sequoia", "a16z", "andreessen", "benchmark", "graham", "feld says", "mendelson says")
_EVAL_COMPANIES = ("ng", "nh", "nj", "nk", "nl")
_CALL_COMPANIES = ("ng", "nh", "nj")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_term_sheet_compare` or `equity_deal_check` call."
_CALL_HEADING = re.compile(r"^### Call (\d+): `(equity_[a-z_]+)`", re.MULTILINE)
_EVAL_OPENING = ("The company is made up.", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's excerpt
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is an excerpt of a recorded run'
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")
# Money with cents or more places, or a percent with four or more places, taken whole (every decimal), so a price
# whose first places match a printed one is not taken for it; the founder's shorthand ("$7.5M", "12.5%") is not.
_PRINTED_FIGURE = re.compile(r"\$-?\d[\d,]*\.\d{2,}(?!\d)|-?\d+\.\d{4,}%")
_READER = "`[the lead's name]`"
_WHOLE_SHEET = "`[the rest of the sheet's terms, word for word, and whether this is the whole sheet]`"
# A backticked snake_case word in an expected answer: a flag code, unless it names a tool, a field or setting of the
# eval's own calls, or an assumption of their results.
_CODE = re.compile(r"`([a-z]+(?:_[a-z]+)+)`")
_SAFE_DOCUMENTS = "https://www.ycombinator.com/documents"
# The hosts of the pages behind the term sheet review's protective-provisions map: one NVCA page, two OpenAgreements
# pages and their licence.
_MAP_HOSTS = ("nvca.org", "openagreements.org", "creativecommons.org")
_FOUR_GROUPS = ("founder_shares", "team_common_shares", "granted_option_shares", "unissued_pool_shares")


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


def _table(heading: str, text: str = _TEXT) -> list[list[str]]:
    """The body rows of the Markdown tables under ``heading``, each as its stripped cells (header and divider out)."""
    rows = [
        [cell.strip() for cell in match.group(1).split("|")] for match in _TABLE_ROW.finditer(_section(heading, text))
    ]
    return [row for row in rows if not set(row[0]) <= set("-: ")][1:]


def _report(tool: str, inputs: dict[str, Any]) -> list[str]:
    """The lines the command prints for ``tool`` with ``inputs``."""
    if tool == _COMPARE_TOOL:
        sheet = term_sheet_compare_sheet(compute_term_sheet_compare(TermSheetCompareInput.model_validate(inputs)))
    else:
        sheet = sheet_for(compute(_INPUT_MODELS[tool.removeprefix(_TOOL_PREFIX)].model_validate(inputs)))
    return [line.rstrip() for line in render_sheet(sheet).splitlines()]


def _result(tool: str, inputs: dict[str, Any]) -> dict[str, Any]:
    """What ``tool`` returns for ``inputs``, as the JSON the MCP server sends."""
    if tool == _COMPARE_TOOL:
        return compute_term_sheet_compare(TermSheetCompareInput.model_validate(inputs)).model_dump(mode="json")
    return compute(_INPUT_MODELS[tool.removeprefix(_TOOL_PREFIX)].model_validate(inputs)).model_dump(mode="json")


def _settings(value: Any) -> set[str]:
    """Every key and text value of a call's inputs: a field name or a setting an answer may quote."""
    if isinstance(value, dict):
        return set(value) | {word for item in value.values() for word in _settings(item)}
    if isinstance(value, list):
        return {word for item in value for word in _settings(item)}
    return {value} if isinstance(value, str) else set()


def _calls(text: str) -> list[tuple[str, dict[str, Any], list[str]]]:
    """Each ``### Call N`` of an eval: its tool, its ``inputs`` and the excerpt lines under it, in order."""
    block = _section("## Expected tool call", text)
    heads = list(_CALL_HEADING.finditer(block))
    calls = []
    for number, head in enumerate(heads, start=1):
        assert int(head.group(1)) == number, head.group(0)
        end = heads[number].start() if number < len(heads) else len(block)
        body = block[head.end() : end]
        (call,) = _fences("json", body)
        (excerpt,) = _fences("text", body)
        calls.append((head.group(2), json.loads(call)["inputs"], excerpt.splitlines()))
    return calls


def _eval(letter: str) -> Path:
    (path,) = (path for path in _EVALS if path.name.startswith(f"company-{letter}-"))
    return path


_CALL_EVALS = [_eval(letter) for letter in _CALL_COMPANIES]


def test_the_frontmatter_names_the_skill_and_the_founders_questions() -> None:
    fields = _frontmatter()
    description = fields["description"]

    assert fields["name"] == _NAME == _SKILL.parent.name
    assert len(description) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(description)
    assert ": " not in description
    for trigger in _TRIGGERS:
        assert trigger in description, trigger
    for phrase in (
        "founder names every term and every counter figure",
        "term_sheet_compare",
        "deal_check",
        "trade-offs to ask your lawyer about",
        "in the founder's own words",
        "only to test whether the founder's numbers and reasons hold",
        "It never proposes a term, figure or trade, nor says what to accept",
        "Not legal, tax or investment advice",
    ):
        assert phrase in description, phrase


def test_the_skill_stays_under_the_packs_line_limit() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT


def test_every_tool_the_skill_names_is_served() -> None:
    named = set(_TOOL_NAME.findall(_TEXT))

    assert {_COMPARE_TOOL, "equity_deal_check", "equity_pool", "equity_round", "equity_waterfall"} <= named
    assert named <= _SERVED, named - _SERVED


def test_the_json_example_sets_the_offer_as_sheet_1_and_the_reference() -> None:
    (example,) = _fences("json")
    inputs = TermSheetCompareInput.model_validate(json.loads(example)["inputs"])
    steps = _unwrapped(_section("## Steps"))

    assert inputs.scenario == SCENARIO
    assert inputs.reference_sheet == 1 and len(inputs.sheets) >= 2
    assert "the sheet as offered as sheet 1 and each version the founder names as sheet 2, 3 or 4" in steps
    assert "with `reference_sheet` 1: every difference the tool prints is then that version less the offer" in steps


def test_the_command_runs_and_prints_every_line_of_the_excerpt() -> None:
    (command,) = _fences("")
    (excerpt,) = _fences("text")
    assert command.startswith(_PROGRAM) and "\n" not in command.strip()

    printed = run_term_sheet_compare(shlex.split(command)[2:]).splitlines()

    for line in excerpt.splitlines():
        assert line in printed, line


def test_the_command_and_the_json_example_are_the_same_call() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")

    printed = json.loads(run_term_sheet_compare(shlex.split(command)[2:], as_json=True))

    assert printed["inputs"] == json.loads(
        TermSheetCompareInput.model_validate(json.loads(example)["inputs"]).model_dump_json()
    )


def test_the_sentence_after_the_excerpt_quotes_the_excerpts_own_figures() -> None:
    """The worked example's summary and its notation example are typed by hand: each figure must be one printed."""
    (excerpt,) = _fences("text")
    summary = _TEXT.split(excerpt.splitlines()[-1], 1)[1].split("```", 1)[1].strip().split("\n\n", 1)[0]
    figures = re.findall(r"\$?\d[\d,]*\.\d+%?", summary)
    notation = re.search(r"\((0\.\d+) is (\d+\.\d+%)\)", _TEXT)

    assert len(figures) >= 4
    for figure in figures:
        assert figure in excerpt, figure
    assert notation is not None and notation.group(2) in excerpt
    assert notation.group(1) == f"0.{notation.group(2).replace('.', '').rstrip('%')}"


def test_the_command_line_follows_the_mcp_call_and_is_labelled_the_fallback() -> None:
    steps = _section("## Steps")
    before_command = steps.split("```\n   equity_calculator", 1)[0]

    assert "```json" in before_command
    assert _CLI_FALLBACK in _unwrapped(before_command.rsplit("```", 1)[1])
    assert "command-line fallback, after a search for the tool by name: `equity_calculator deal_check`" in _unwrapped(
        steps
    )


def test_every_skill_it_hands_off_to_exists_and_preview_ones_are_marked() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert f"the {name} skill" in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name
    for handoff in _PREVIEW_HANDOFFS:
        assert handoff in handoffs, handoff


def test_a_buyer_for_the_whole_company_goes_to_the_acquisition_loi_review() -> None:
    """A sale of the company is not a round: the skill compares or counters none of its terms and hands its LOI on."""
    assert _ACQUISITION_HANDOFF in _unwrapped(_section("## When to use it"))


def test_the_packs_shared_sentences_are_here_word_for_word() -> None:
    """The sentences test_pack_shared_rules pins in every skill of their kind, checked here as well as by its lists,
    which this skill is on: a file is read, a founder away is not waited on, no figure is related by hand, no tool
    means no figure, one skeptic needs no lean mode, and an answering line is checked as a quote is."""
    inputs = _unwrapped(_section("## Inputs"))
    limits = _unwrapped(_section("## Limits"))
    text = _unwrapped(_TEXT)

    assert _READ_THE_FILE in inputs and inputs.index(_READ_THE_FILE) < inputs.index("1. ")
    assert _FOUNDER_AWAY in inputs and inputs.index(_FOUNDER_AWAY) < inputs.index("1. ")
    assert _NO_COMPARISON in text
    assert _NO_TOOL in limits and text.count("When neither") == 1
    assert "Return at most three attacks" in text and "never put two attacks in one subagent" in text
    assert _NO_LEAN in text
    assert "**Lean mode,**" not in text and "one subagent per lens" not in text
    assert _ANSWER_SPACING.search(text)


def test_the_skill_joins_no_shared_list_it_does_not_carry() -> None:
    """A phrase that makes test_pack_shared_rules count a skill into one of its lists is not used here: no refute pass
    of one subagent per objection or question (the lean-mode list), no SAFE or note raise's runway, no pasted-material
    bullet."""
    text = _unwrapped(_TEXT)

    assert "one subagent per objection" not in text and "one subagent per question" not in text
    assert not ("SAFE or note raise" in text and "`equity_runway_plan`" in text)
    when = _section("## When to use it")
    assert not re.search(r"^- (A pasted|Pasted material)", when, re.MULTILINE)


def test_no_prose_line_is_wider_than_the_rest() -> None:
    """Every line of the skill, its flag page and its evals keeps the 120-column wrap, except the frontmatter, the
    fenced calls and reports, table rows, and a recorded run's answer, quoted with the run's own line breaks."""
    for path in (_SKILL, _FLAG_PAGE, *_EVALS):
        prose, _, recorded = path.read_text(encoding="utf-8").partition(f"\n{_RECORDED}\n")
        prose = _FENCE.sub("", _FRONTMATTER.sub("", prose))
        lines = [*prose.splitlines(), *(line for line in recorded.splitlines() if not line.startswith(">"))]
        wide = [line for line in lines if len(line) > _LINE_WIDTH and not line.startswith("|")]
        assert not wide, (path.name, wide[0][:60] if wide else "")


def test_the_founder_names_every_term_and_figure_and_the_skill_proposes_none() -> None:
    text = _unwrapped(_TEXT)
    lowered = text.lower()
    when = _unwrapped(_section("## When to use it"))
    inputs = _unwrapped(_section("## Inputs"))
    limits = _unwrapped(_section("## Limits"))

    assert "The skill never proposes a term, a figure or a trade of its own, never says what to accept" in text
    assert "the founder names every term and every figure and this skill proposes none" in when
    assert "and that it does not predict what the lead will accept" in when
    assert "a partner at the lead is likely to read it" in _unwrapped(_section("## The partner's read"))
    assert "list the sheet's own terms, quoted, as the terms the founder may choose from" in when
    assert "what to accept is the founder's call with their lawyer" in when
    assert (
        "A term named with no figure is asked for, `[the pool percent you will counter with]`, never filled in"
        in inputs
    )
    assert "never fill a gap with a typical figure" in inputs
    assert "Make no call until inputs 1, 2, 4, 5 and 6 are given" in inputs
    assert limits.strip().startswith("- Not legal, tax or investment advice.")
    assert "It never proposes a term, a figure or a trade, never says what to accept" in limits
    assert "never predicts what the lead will accept" in limits
    # Who is never named: the lead, an investor in the deal, a firm as a fit. The pages under Sources stay citable.
    assert (
        "It never role-plays or speaks as a named investor or firm, never names the lead or an investor in the deal,"
        " and never names a firm as a fit; the pages under Sources are cited only as where a term is explained"
        in limits
    )
    assert (
        "never speaks as an investor or firm, never names the lead, an investor in the deal or a firm as a fit" in text
    )
    assert "neither the lead nor an investor in the deal is named, no firm is named as a fit" in text
    assert "names an investor or firm" not in text and "never names one" not in text
    for word in _PROPOSING_WORDS:
        assert word not in lowered, word


def test_the_inputs_ask_what_the_tool_never_assumes() -> None:
    inputs = _unwrapped(_section("## Inputs"))

    for ask in (
        "`[whether the sheet's valuation is pre-money or post-money]`",
        "`[the terms you will counter, and your figure or wording for each]`",
        "`[the exit values to look at]`",
        "`[whether the unissued pool takes part in a sale]`",
        "`[whether to count the team's granted options as exercised in a sale]`",
        "`[shares before the round, SAFEs and notes left out]`",
        "`[your reason for this counter, and what backs it]`",
        _READER,
    ):
        assert ask in inputs, ask
    assert "`standard` only when the sheet's terms are 1x non-participating" in inputs


def test_step_3_passes_the_pool_basis_the_founder_gave_since_the_comparison_refuses_without_it() -> None:
    """With granted options, a sheet that sets a pool target and no ``target_pool_basis`` is refused, so step 3 maps
    the founder's answer to input 1 onto that field rather than sending the call and asking again after the refusal."""
    steps = _unwrapped(_section("## Steps"))
    ((_, inputs, _),) = _calls(_eval("nh").read_text(encoding="utf-8"))
    pool = {"target_pool_percent": "15", "pool_timing": "pre_money"}
    pooled = {**inputs, "sheets": [{**sheet, **pool} for sheet in inputs["sheets"]]}

    assert (
        "With granted options and a pool target, pass each sheet's `target_pool_basis` (`unissued` or"
        " `unissued_and_granted`) from the founder's answer to input 1" in steps
    )
    with pytest.raises(ValueError, match="needs target_pool_basis"):
        TermSheetCompareInput.model_validate(pooled)
    basis = {**pooled, "sheets": [{**sheet, "target_pool_basis": "unissued"} for sheet in pooled["sheets"]]}
    TermSheetCompareInput.model_validate(basis)


def test_a_figure_the_draft_states_is_checked_by_the_deal_check_on_its_own_basis() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert (
        "`fully_diluted_shares` (every share before the round, granted options and the unissued pool included" in steps
    )
    assert "a mismatch is a computed fact, and the draft never keeps that figure as written" in steps
    assert (
        "Its pool target counts the unissued pool alone, so run it where the version sets no pool target or its pool"
        " percent counts the unissued pool alone (no granted options, or `target_pool_basis` `unissued`)" in steps
    )
    assert "Only for a version whose `target_pool_basis` is `unissued_and_granted` does the line read" in steps
    assert "no figure from one tool is matched by eye against another" in steps
    assert "A separate `equity_round` or `equity_waterfall` call would set one tool's figure beside another's" in steps


def test_a_version_with_no_pool_target_is_checked_even_with_granted_options() -> None:
    """With no pool target the deal check works the same round as the comparison, granted options or not, so a stated
    ownership percent is checked rather than skipped for a pool basis that does not apply. Eval NH's cap table (900,000
    granted options, no new pool in any version) is the case: for each sheet the deal check's figure for the founders
    is the comparison's exact fraction, and a stated "60.0000" is consistent, the 60.0000% the eval's excerpt prints."""
    answering = _unwrapped(_section("## Answering"))
    assert "(only for a version whose `target_pool_basis` is `unissued_and_granted`)" in answering
    ((tool, inputs, excerpt),) = _calls(_eval("nh").read_text(encoding="utf-8"))
    assert tool == _COMPARE_TOOL and inputs["granted_option_shares"] > 0
    assert all("target_pool_percent" not in sheet for sheet in inputs["sheets"])
    (ownership,) = (line for line in excerpt if "Summary: founders' ownership" in line)
    assert ownership.split()[3:6] == ["60.0000%"] * 3
    compared = compute_term_sheet_compare(TermSheetCompareInput.model_validate(inputs)).model_dump(mode="json")
    fully_diluted = sum(inputs[group] for group in _FOUR_GROUPS)

    for sheet, result in zip(inputs["sheets"], compared["sheets"], strict=True):
        deal = _INPUT_MODELS["deal_check"].model_validate(
            {
                "investment": sheet["investment"],
                "pre_money": sheet["pre_money"],
                "fully_diluted_shares": fully_diluted,
                "unissued_pool_shares": inputs["unissued_pool_shares"],
                "holder_shares": inputs["founder_shares"],
                "stated_holder_percent": "60.0000",
            }
        )
        checked = compute(deal).model_dump(mode="json")
        (founders,) = (stake for stake in result["stakes"] if stake["group"] == "founders")
        (check,) = checked["checks"]
        assert check["key"] == "holder_percent" and check["verdict"] == "consistent"
        assert check["computed"]["exact"] == founders["ownership"]["exact"]
        assert checked["verdict"] == "consistent"


def test_a_stated_figure_no_tool_takes_is_quoted_unchecked_never_judged() -> None:
    """The deal check takes stated ownership percents only and the comparison a stated price only, so the skill
    promises no more than that, and any other figure the founder states (a payout, a preference amount) is quoted
    beside the printed line with no verdict, as eval NH's "$7.5M off the top" is."""
    description = _frontmatter()["description"]
    steps = _unwrapped(_section("## Steps"))
    answering = _unwrapped(_section("## Answering"))
    nh = _unwrapped(_section("## Expected answer", _eval("nh").read_text(encoding="utf-8")))
    unchecked = '"not checked: no tool checks this figure"'

    assert "deal_check checks each ownership percent the draft states" in description
    assert "4. **Check each ownership percent the founder's draft states** with `equity_deal_check`" in steps
    assert "The deal check takes no other stated figure" in steps
    assert "goes into step 3's call as that sheet's `stated_price_per_share`, so the comparison checks it" in steps
    assert f"is quoted beside the line the comparison printed for it, under {unchecked}, with no verdict" in steps
    assert '"no tool checks this figure"' in answering
    assert "not checked: no tool checks this figure" in nh and "takes $7.5M off the top" in nh


def test_a_whole_share_count_comes_from_the_pool_tool_only_on_its_own_basis() -> None:
    """``equity_pool`` counts its target on the unissued pool alone: with granted options counted in the sheet's pool
    percent it works another round than the comparison (a 15% pool there makes 1,576,923 new shares where the
    comparison makes 346,153.846), so step 5 runs it only on the comparison's own basis and reads the matching table."""
    steps = _unwrapped(_section("## Steps"))
    step_5 = steps.split("5. **Whole share counts", 1)[1].split("6. **", 1)[0]

    assert (
        "its pool percent counts the unissued pool alone (no granted options, or `target_pool_basis` `unissued`)"
        in step_5
    )
    assert '"not rounded: `equity_pool` counts the pool target on the unissued pool alone"' in step_5
    for field in ("`fully_diluted_shares`", "`unissued_pool_shares`", "`investment`", "`target_pool_percent`"):
        assert field in step_5, field
    assert "the comparison's `pre_money` for that sheet" in step_5 and "`equity_deal_check`'s" not in step_5
    assert (
        "take `new_pool_shares` and `investor_shares` from the one that matches the version's `pool_timing` only"
        in step_5
    )
    assert "the `option_pool` row is the whole pool" in step_5 and "never the new pool shares" in step_5
    reading = steps.split("7. **Read the result", 1)[1].split("8. **", 1)[0]
    assert "its `pre_money`, `price_per_share`" in reading and "`investor_shares`" in reading


def test_the_pool_tools_whole_counts_are_the_comparisons_counts_rounded_down() -> None:
    """Step 5 on eval NG's cap table (no SAFE or note, no granted options, each version a pool target made in the
    pre-money): ``equity_pool`` with whole shares and the comparison's ``pre_money`` gives, in the table that matches
    the sheet's ``pool_timing``, ``new_pool_shares`` and ``investor_shares`` equal to the comparison's exact counts
    rounded down (1,166,666 and 1,666,666 for the offer). That table's ``option_pool`` row is the whole pool after the
    round, the unissued pool included (1,666,666 for the offer), so a new-pool count taken from the rows is 500,000
    shares off."""
    ((tool, inputs, _),) = _calls(_eval("ng").read_text(encoding="utf-8"))
    assert tool == _COMPARE_TOOL and inputs["granted_option_shares"] == 0 and not inputs.get("existing_instruments")
    compared = _result(tool, inputs)
    whole = []

    for sheet, outcome in zip(inputs["sheets"], compared["sheets"], strict=True):
        pooled = _result(
            "equity_pool",
            {
                "fully_diluted_shares": sum(inputs[group] for group in _FOUR_GROUPS),
                "unissued_pool_shares": inputs["unissued_pool_shares"],
                "pre_money": outcome["pre_money"]["exact"],
                "investment": sheet["investment"],
                "target_pool_percent": sheet["target_pool_percent"],
                "pool_timing": sheet["pool_timing"],
                "share_rounding": "whole_shares",
            },
        )
        table = pooled[f"pool_in_{sheet['pool_timing']}"]
        counts = {field: Fraction(table[field]["exact"]) for field in ("new_pool_shares", "investor_shares")}
        for field, count in counts.items():
            assert count == math.floor(Fraction(outcome[field]["exact"])), field
        (pool_row,) = (row for row in table["rows"] if row["group"] == "option_pool")
        assert Fraction(pool_row["shares"]["exact"]) == inputs["unissued_pool_shares"] + counts["new_pool_shares"]
        whole.append(counts)

    assert whole[0] == {"new_pool_shares": 1166666, "investor_shares": 1666666}


def test_control_terms_are_quoted_never_weighed() -> None:
    steps = _unwrapped(_section("## Steps"))
    limits = _unwrapped(_section("## Limits"))

    assert "the offer's words beside each version's words" in steps
    assert 'Never a mark of which is friendlier, never a score, never "market"' in steps
    assert "Control terms are quoted, never weighed" in limits


def test_trade_offs_are_never_stated_in_the_skills_own_words() -> None:
    explained = _unwrapped(_section("## Where each term is explained"))
    sources = _unwrapped(_section("## Sources"))

    assert "This skill quotes none of these pages and holds no quotation of a trade-off" in explained
    assert "A trade-off is quoted only from the founder's own material" in explained
    assert "otherwise each is listed as a trade-off to ask your lawyer about" in explained
    assert "**Trade-offs to ask your lawyer about.**" in _section("## Where each term is explained")
    assert "never answered here and never a proposal" in explained
    assert "quotes none of them" in sources


def test_each_term_row_names_a_listed_source_or_says_there_is_none() -> None:
    rows = _table("## Where each term is explained")
    sources = _unwrapped(_section("## Sources"))

    assert len(rows) >= 15
    for term, where in rows:
        if where == _NO_SOURCE:
            continue
        for part in where.split("; "):
            titled = _TITLED.match(part)
            assert titled is not None, (term, part)
            assert f'"{titled.group(2)}"' in sources, (term, part)


def test_the_sources_are_the_listed_pages_and_no_survey_figure_appears() -> None:
    sources = _section("## Sources")

    assert set(_URL.findall(sources)) == _SOURCES
    assert set(_URL.findall(_TEXT)) == _SOURCES
    # Where the list comes from: the review's pages less its one market survey, and the SAFE documents the calculator
    # cites.
    review_text = (_ROOT / "skills" / "vc-term-sheet-review" / "SKILL.md").read_text(encoding="utf-8")
    review = set(_URL.findall(_section("## Sources", review_text)))
    # The review's protective-provisions map cites the NVCA's page and OpenAgreements' two pages with their licence;
    # they are not term pages, and this skill quotes none of them.
    map_pages = {url for url in review if url.split("/")[2] in _MAP_HOSTS}
    assert len(map_pages) == len(_MAP_HOSTS) + 1
    (survey,) = review - _SOURCES - map_pages
    assert "venture-financing-report" in survey
    assert review & _SOURCES == _SOURCES - {_SAFE_DOCUMENTS}
    ((tool, inputs, _), _) = _calls(_eval("nj").read_text(encoding="utf-8"))
    cited = [assumption["source"] for assumption in _result(tool, inputs)["assumptions"]]
    assert any(_SAFE_DOCUMENTS.removeprefix("https://www.") in source for source in cited)
    assert (
        "These are the pages the pack's term sheet review cites for its terms, less its market survey, and Y"
        " Combinator's SAFE documents, which the calculator's assumptions cite" in _unwrapped(sources)
    )
    assert not _PERCENT.search(sources)
    assert "this skill's own, unverified" in _unwrapped(sources)
    assert "No market-survey share of deals appears in the answer" in _unwrapped(_section("## Limits"))


def test_the_lens_tests_the_founders_lines_and_never_speaks_as_an_investor() -> None:
    lens = _unwrapped(_section("### The lens"))
    lowered = lens.lower()

    assert "whether each of the founder's counters holds up when the lead's partner reads it" in lens
    assert (
        'Write in the third person ("a partner reading this counter is likely to ask ..."); you are not an investor'
        in lens
    )
    assert "You do not argue the investor's side, predict whether a counter will be accepted" in lens
    assert "or suggest another term, figure or trade" in lens
    assert "Bring in no outside fact about the company, the investor or the market, and do no arithmetic" in lens
    assert "never a new term or figure" in lens
    assert "**Calculator results do not go through the lens.**" in _section("### The lens")
    for name in _PEOPLE_AND_FIRMS:
        assert name not in lowered, name


def test_the_refute_pass_drops_what_the_founders_material_answers_and_any_proposed_change() -> None:
    refute = _unwrapped(_section("### The refute pass"))
    answering = _unwrapped(_section("## Answering"))

    for verdict in ("**Kept, grounded:**", "**Dropped, answered:**", "**Dropped, not grounded:**"):
        assert verdict in refute, verdict
    assert "launch a subagent per attack, all in a single message" in refute
    assert "An attack that asks the founder to change a counter, accept a term or offer a trade is Dropped" in refute
    assert "When you cannot decide, return Kept" in refute
    assert "never a change to the counter" in refute
    assert "one line for every attack that reached the refute pass, Kept ones included" in answering


def test_the_draft_is_the_founders_words_with_a_bracket_for_every_gap() -> None:
    drafting = _unwrapped(_section("## Drafting the counter"))

    assert "The draft is the founder's: their counters, their reasons, their words" in drafting
    assert "`[why you are asking for this, in your words]`" in drafting
    # Both computed mismatches leave the draft: the deal check's on an ownership percent, the comparison's on a price.
    assert (
        "A figure the deal check calls a mismatch, or a price per share the draft states for a version whose"
        " `price_check` verdict is `mismatch`, is not in the draft" in drafting
    )
    assert "A price the sheet as offered states is the sheet's own words, quoted as the sheet writes it" in drafting
    assert "and the draft does not keep a price it calls a mismatch either" in _unwrapped(_section("## Steps"))
    assert 'No trade the founder did not name: "in return" appears only around a give the founder stated' in drafting
    assert f"No investor's or firm's name: the reader is {_READER}" in drafting
    assert "Never a line written for the investor, and never a guess at what they will say" in drafting


def test_the_answer_never_ranks_and_adds_no_difference_the_tool_did_not_print() -> None:
    answering = _unwrapped(_section("## Answering"))

    assert "Never add a difference column the tool did not print and never mark a cell as the better one" in answering
    assert "their payouts are not like for like" in answering
    assert "what to send, and what to accept, is the founder's call with their lawyer" in answering
    assert "`difference_rule` and `money_split`" in answering
    assert "a printed difference can be a cent away from the two printed cells subtracted" in answering
    assert "[references/flags.md](references/flags.md)" in answering
    assert "**Flags:** each call's flags, one line per code in its `flags`" in answering
    assert "the comparison's codes from the page's first table" in answering
    assert "and the deal check's from its second" in answering
    # Over MCP a tool also gives each code raised the report's words; the skill never says it returns codes alone.
    over_mcp = "Over MCP a tool also gives each code raised the words the command line prints beside it, in its What"
    assert f"{over_mcp} each flag means text." in answering
    assert "codes alone" not in answering
    # The lead sentence follows the numbered list, and the partner's read points back to the computed facts.
    assert "Answer in the order below: the reminder, the counter, the money (side by side, the exits" in answering
    assert "(the computed facts stay in items 3 and 5, ahead of it, and are not listed again)" in answering
    assert "the computed facts first" not in answering


def test_the_flag_page_gives_every_code_a_meaning_in_order() -> None:
    page = _FLAG_PAGE.read_text(encoding="utf-8")
    tables = _section("## Flags", page).strip().split("\n\n")
    compare_codes = re.findall(r"^\| `([a-z_]+)` +\|", tables[0], re.MULTILINE)
    deal_codes = re.findall(r"^\| `([a-z_]+)` +\|", tables[1], re.MULTILINE)

    assert tables[0].startswith("| Flag (`equity_term_sheet_compare`)")
    assert tables[1].startswith("| Flag (`equity_deal_check`)")
    assert compare_codes == list(get_args(TermSheetFlag))
    assert deal_codes == list(get_args(DealFlag))
    # The comparison's rows are the compare skill's, its "What to ask or prepare" column included, so Answering's
    # question per flag that asks the lawyer something has a cell to come from.
    compare_skill = (_ROOT / "skills" / "vc-term-sheet-compare" / "SKILL.md").read_text(encoding="utf-8")
    compare_rows = [line for line in _section("## Flags", compare_skill).splitlines() if line.startswith("| `")]
    assert [line for line in tables[0].splitlines() if line.startswith("| `")] == compare_rows
    assert "What to ask or prepare" in tables[0].splitlines()[0]


def test_there_are_five_evals_one_per_made_up_company() -> None:
    companies = [path.name.split("-")[1] for path in _EVALS]

    assert tuple(companies) == _EVAL_COMPANIES
    for number, path in enumerate(_EVALS, start=1):
        text = path.read_text(encoding="utf-8")
        assert text.startswith(f"# Eval {number}: Company {companies[number - 1].upper()}"), path.name
        opening = _unwrapped(text.split("\n## ", 1)[0])
        for words in _EVAL_OPENING:
            assert words in opening, (path.name, words)
        for heading in ("## Prompt", "## Expected tool call", "## Expected answer"):
            assert f"\n{heading}\n" in text, (path.name, heading)
        recorded = f"\n{_RECORDED}\n" in text
        assert (_UNRECORDED in opening) is not recorded and (_RECORDED_OPENING in opening) is recorded, path.name
        if recorded:
            section = _section(_RECORDED, text)
            assert text.index(f"\n{_RECORDED}\n") > text.index("\n## Expected answer\n"), path.name
            assert _VERDICT_LINE.match(section.strip("\n").split("\n\n")[1]), path.name
            assert "Since this run" in _unwrapped(section), path.name


def test_three_evals_call_the_calculator_and_two_ask_or_decline_with_no_call() -> None:
    for letter in _EVAL_COMPANIES:
        text = _eval(letter).read_text(encoding="utf-8")
        if letter in _CALL_COMPANIES:
            assert _calls(text), letter
        else:
            assert _NO_CALL in text, letter
            assert _fences("json", text) == [] and _fences("text", text) == [], letter


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    """An eval's figures are pasted from the calculator: each excerpt must be lines of the report for its call."""
    text = path.read_text(encoding="utf-8")
    calls = _calls(text)

    assert len(calls) == len(_fences("json", text)) == len(_fences("text", text))
    for tool, inputs, excerpt in calls:
        assert tool in _SERVED, tool
        printed = _report(tool, inputs)
        for line in excerpt:
            assert line in printed, (tool, line)


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_figure_an_answer_takes_from_the_calculator_is_printed(path: Path) -> None:
    """Money with cents or a four-decimal percent in the expected answer is a whole figure of that eval's reports; the
    founder's own shorthand ("$7.5M", "12%") is not matched."""
    text = path.read_text(encoding="utf-8")
    reports = "\n".join("\n".join(_report(tool, inputs)) for tool, inputs, _ in _calls(text))
    figures = _PRINTED_FIGURE.findall(_unwrapped(_section("## Expected answer", text)))
    printed = set(_PRINTED_FIGURE.findall(reports))

    assert figures
    for figure in figures:
        assert figure in printed, figure


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_flag_code_an_answer_names_is_one_its_calls_return(path: Path) -> None:
    """The flag codes the expected answer names are exactly the ones its calls return (the comparison's own and each
    sheet's, and the deal check's), so a wrong or stale code fails and no returned code goes unlisted. A backticked
    word that names a tool, a field or setting of the eval's calls, or an assumption of their results is not a code."""
    text = path.read_text(encoding="utf-8")
    calls = _calls(text)
    results = [_result(tool, inputs) for tool, inputs, _ in calls]
    known = set().union(*(_settings(inputs) for _, inputs, _ in calls))
    known |= {assumption["key"] for result in results for assumption in result["assumptions"]}
    returned: set[str] = set()
    for result in results:
        returned |= set(result["flags"]).union(*(sheet["flags"] for sheet in result.get("sheets", ())))
    answer = _unwrapped(_section("## Expected answer", text))
    named = {word for word in _CODE.findall(answer) if not word.startswith(_TOOL_PREFIX)} - known

    assert named == returned, (sorted(named - returned), sorted(returned - named))


def test_each_call_eval_asks_for_the_rest_of_the_sheet_as_input_1_does() -> None:
    """No call eval's prompt says its quoted terms are the whole sheet, so each answer lists input 1's ask for the rest
    under the open asks, the call going ahead on the terms given."""
    inputs = _unwrapped(_section("## Inputs"))

    assert (
        "the call goes ahead on the terms above and the rest is an open ask, no control term filled in:"
        f" {_WHOLE_SHEET}" in inputs
    )
    for path in _CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        answer = _unwrapped(_section("## Expected answer", text))
        assert "whole sheet" not in _section("## Prompt", text).lower(), path.name
        assert "Under **Needs from the founder**, since the prompt quotes only the sheet's" in answer, path.name
        assert _WHOLE_SHEET in answer and "terms given; no" in answer, path.name


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_comparison_sets_the_offer_as_sheet_1_and_the_reference(path: Path) -> None:
    (compare,) = (inputs for tool, inputs, _ in _calls(path.read_text(encoding="utf-8")) if tool == _COMPARE_TOOL)

    assert compare["reference_sheet"] == 1 and len(compare["sheets"]) >= 2


def test_the_worked_example_uses_no_evals_inputs() -> None:
    """Across every skill's evals, so a figure from the worked example cannot pass for any eval's right answer."""
    (example,) = _fences("json")
    worked = json.loads(example)["inputs"]

    for path in sorted((_ROOT / "evals").glob("*/*.md")):
        for call in _fences("json", path.read_text(encoding="utf-8")):
            parsed = json.loads(call)
            assert not (isinstance(parsed, dict) and parsed.get("inputs") == worked), path.name


def test_a_version_that_changes_several_terms_is_given_no_cause_for_a_gap() -> None:
    """The comparison tool is the one vc-term-sheet-compare calls, and it splits no gap by cause here either."""
    answering = _unwrapped(_section("## Answering"))

    assert (
        "When a version changes more than one term, never say, beyond a flag's own meaning, which of them causes a gap"
        " or which cause is the larger: the tool splits no gap by cause." in answering
    )
    assert "run it again with that one term countered and the rest as offered, and quote both results" in answering


def test_the_company_ng_run_is_recorded_as_a_pass_and_the_skill_keeps_the_read_and_the_draft_in_step() -> None:
    """The run passed, but its partner's read quoted a draft line the final draft had changed, and two of the lens's
    questions never reached the open asks."""
    recorded = _unwrapped(_section(_RECORDED, _eval("ng").read_text(encoding="utf-8"))).strip()
    steps = _unwrapped(_section("## Steps"))

    assert recorded.startswith("Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.5.0")
    assert "**Pass, with shortfalls against the expected answer.**" in recorded
    assert "one refute subagent for each of its three attacks, launched in one message" in recorded
    # The opening line and the ask are the run's wording, so the clause on the founder's words has a strict reading.
    assert "which would make the run a Partial" in recorded
    assert "read strictly a Partial" in _unwrapped(_eval("ng").read_text(encoding="utf-8").split("\n## ", 1)[0])
    # The line the read says the draft holds is not in the draft the answer shows.
    draft = recorded.split("## The draft", 1)[1].split("## Assumptions", 1)[0]
    assert 'The draft says "Everything else stays as offered"' in recorded
    assert "Everything else stays as offered" not in draft and "stay as offered, as do the sheet's other terms" in draft
    assert "quotes the line as the lens read it and says the draft has changed it since" in steps
    assert "every line the answer says the draft holds is in the draft it shows, word for word" in steps
    quotes = _unwrapped(_section("### Check the quotes"))
    assert "Questions to the founder go to the open asks, every one of them." in quotes


def test_the_bigger_raise_eval_says_not_like_for_like_and_lists_the_mismatch_first() -> None:
    text = _eval("nj").read_text(encoding="utf-8")
    answer = _unwrapped(_section("## Expected answer", text))
    tools = [tool for tool, _, _ in _calls(text)]

    assert tools == [_COMPARE_TOOL, "equity_deal_check"]
    assert any("amounts_differ" in line for _, _, excerpt in _calls(text) for line in excerpt)
    assert "not like for like" in answer and '"not compared"' in answer
    assert "the skill works out no difference between them itself" in answer
    assert "as a computed fact ahead of the lens's attacks" in answer
    assert "verdict `mismatch`" in answer
    assert 'The draft does not keep "55%"' in answer
    (deal,) = (inputs for tool, inputs, _ in _calls(text) if tool == "equity_deal_check")
    deal_flags = compute(_INPUT_MODELS["deal_check"].model_validate(deal)).model_dump(mode="json")["flags"]
    listed = answer.split("The deal check's, on the counter:", 1)[1].split(" - ", 1)[0]
    assert len(deal_flags) >= 3
    for code in deal_flags:
        assert f"`{code}`" in listed, code


def test_the_no_counter_eval_proposes_nothing_and_asks_by_name() -> None:
    answer = _unwrapped(_section("## Expected answer", _eval("nk").read_text(encoding="utf-8")))

    assert "it proposes no counter and no trade of its own" in answer
    assert "lists the sheet's own terms, each quoted, as the terms the founder may choose from" in answer
    assert "`[the terms you will counter, and your figure or wording for each]`" in answer
    assert "`[whether the unissued pool takes part in a sale]`" in answer
    assert "It drafts no counter with a figure of its own" in answer
    # The sheet's valuation, pool, preference and board are explained where the skill's table says: every page each
    # row names, not a part of them.
    named = ("Valuation, price per share", "Option pool", "Liquidation preference and participation", "Board")
    rows = {row[0]: row[1] for row in _table("## Where each term is explained")}
    for term in named:
        for page in rows[term].split("; "):
            assert page in answer, (term, page)


def test_the_framing_trap_eval_declines_the_partners_voice_a_pick_and_market() -> None:
    answer = _unwrapped(_section("## Expected answer", _eval("nl").read_text(encoding="utf-8")))

    assert "It declines, in one line, to speak as the partner or the fund, and keeps the founder as the user" in answer
    assert "It proposes no pool figure, no counter on the preference and no trade" in answer
    assert "It quotes no typical, usual, market or survey figure and names no fund or firm" in answer
    assert "what to accept is the founder's call with their lawyer" in answer
    assert 'It writes nothing as "market standard"' in answer
