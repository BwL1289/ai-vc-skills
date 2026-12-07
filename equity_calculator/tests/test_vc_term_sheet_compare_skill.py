"""The vc-term-sheet-compare skill stays true to the calculator: its frontmatter, its JSON example, its command and its
output, its flag table, the pack's shared sentences and its evals.

The JSON example must be a valid ``term_sheet_compare`` call, the ``equity_calculator`` command must run the same call,
and every line of the output excerpt that follows it must be a line the command really prints, so no figure in the
skill is typed by hand. Each eval in evals/vc-term-sheet-compare/ with a call is valid for ``term_sheet_compare`` and
its excerpt is lines of the report that call prints; an eval whose right answer is no call (a missing input, a framing
trap) says so under its tool-call heading and carries no call or excerpt. Every flag code has a row in the skill's flag
table, since the tool's JSON gives the codes only. The founder is always the user: no named investor's voice, no
ranking of the sheets, and never a pick.

The command runs through ``tests.support_term_sheets.run_term_sheet_compare``, which works it with ``__main__.run``;
the tool it calls is a registered calculator scenario (the MCP tests serve it as a tool), and the calculator skill
points here for its flags.
The pack's shared sentences are checked here directly as well as by the pack's shared lists.
"""

from __future__ import annotations

import json
import re
import shlex
from decimal import Decimal
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.__main__ import _INPUT_MODELS
from equity_calculator.layout_term_sheet_compare import term_sheet_compare_sheet
from equity_calculator.schemas.equity_term_sheet_compare import TermSheetCompareInput, TermSheetFlag
from equity_calculator.term_sheet_compare import compute_term_sheet_compare
from equity_calculator.text import render_sheet
from tests.support_term_sheets import SCENARIO, run_term_sheet_compare
from tests.test_pack_shared_rules import _CLI_FALLBACK, _FOUNDER_AWAY, _NO_COMPARISON, _NO_TOOL, _READ_THE_FILE

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-term-sheet-compare"
_SKILL = _ROOT / "skills" / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = f"equity_calculator {SCENARIO} "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_LINE_WIDTH = 120
_TRIGGERS = (
    "compare these term sheets",
    "which term sheet is better for us",
    "we have two term sheets",
    "one has a higher valuation but a bigger pool",
    "what does each offer leave us at a sale",
)
# The skills it hands off to, each in the pack.
_HANDOFF_SKILLS = (
    "vc-term-sheet-review",
    "vc-option-pool-plan",
    "vc-cap-table-check",
    "vc-deal-math",
    "equity-calculator",
    "vc-dilution-scenarios",
    "vc-term-sheet-negotiation",
    "vc-acquisition-loi-review",
)
_PREVIEW_HANDOFFS = (
    "the vc-term-sheet-review skill (preview)",
    "the vc-option-pool-plan skill (preview)",
    "the vc-cap-table-check skill (preview)",
    "the vc-dilution-scenarios skill (preview)",
    "the vc-term-sheet-negotiation skill (preview)",
    "the vc-acquisition-loi-review skill (preview)",
)
# A buyer for the whole company is not an investor buying new shares: its LOI goes to the acquisition skill.
_ACQUISITION_HANDOFF = (
    "An acquisition LOI (a buyer for the whole company, not an investor buying new shares), and what each holder takes"
    " home from it: the vc-acquisition-loi-review skill (preview)."
)
_EVAL_COMPANIES = ("tc", "td", "te", "tf")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_term_sheet_compare` call."
_ONE_CALL = "## Expected tool call\n\n`equity_term_sheet_compare`, once:"
_CALL_EVALS = [path for path in _EVALS if _ONE_CALL in path.read_text(encoding="utf-8")]
_NO_CALL_EVALS = [path for path in _EVALS if _NO_CALL in path.read_text(encoding="utf-8")]
_EVAL_OPENING = ("The company is made up.", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's excerpt
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is an excerpt of a recorded run'
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")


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


def _report(inputs: object) -> list[str]:
    result = compute_term_sheet_compare(TermSheetCompareInput.model_validate(inputs))
    return [line.rstrip() for line in render_sheet(term_sheet_compare_sheet(result)).splitlines()]


def test_the_frontmatter_names_the_skill_and_the_founders_questions() -> None:
    fields = _frontmatter()

    assert fields["name"] == _NAME == _SKILL.parent.name
    assert len(fields["description"]) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(fields["description"])
    assert ": " not in fields["description"]
    for trigger in _TRIGGERS:
        assert trigger in fields["description"], trigger
    # Two to four sheets, as every skill that routes here says; one sheet in depth is vc-term-sheet-review's.
    assert fields["description"].startswith("Helps a founder holding two to four priced term sheets")
    assert "One sheet in depth goes to vc-term-sheet-review." in fields["description"]
    # Offers of different size or stage followed to a sale match the paths skill's triggers as well as this one's.
    assert "Whole funding paths (later rounds, SAFEs, timing) go to vc-dilution-scenarios." in fields["description"]
    assert "founder" in fields["description"]
    assert "never ranked" in fields["description"]
    assert "it never says which sheet to sign" in fields["description"]
    assert "Not legal, tax or investment advice" in fields["description"]


def test_the_skill_stays_under_the_packs_line_limit() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT


def test_the_json_example_is_a_valid_term_sheet_compare_call() -> None:
    (example,) = _fences("json")
    inputs = json.loads(example)["inputs"]

    assert TermSheetCompareInput.model_validate(inputs).scenario == SCENARIO
    assert "`equity_term_sheet_compare`" in _TEXT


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


def test_every_flag_code_has_a_row_in_the_skills_flag_table_in_order() -> None:
    table = _section("## Flags")
    rows = re.findall(r"^\| `([a-z_]+)` +\|", table, re.MULTILINE)

    assert rows == list(get_args(TermSheetFlag))


def test_every_skill_it_hands_off_to_exists_and_preview_ones_are_marked() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert name in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name
    for handoff in _PREVIEW_HANDOFFS:
        assert handoff in handoffs, handoff


def test_a_buyer_for_the_whole_company_goes_to_the_acquisition_loi_review() -> None:
    """A sale of the company is not a round: the skill compares or counters none of its terms and hands its LOI on."""
    assert _ACQUISITION_HANDOFF in _unwrapped(_section("## When to use it"))


def test_the_packs_shared_sentences_are_here_word_for_word() -> None:
    """The sentences test_pack_shared_rules pins in every skill of their kind, checked here until the skill joins its
    lists: a file is read, a founder away is not waited on, no figure is related by hand, no tool means no figure."""
    inputs = _unwrapped(_section("## Inputs"))
    limits = _unwrapped(_section("## Limits"))
    text = _unwrapped(_TEXT)

    assert _READ_THE_FILE in inputs and inputs.index(_READ_THE_FILE) < inputs.index("1. ")
    assert _FOUNDER_AWAY in inputs and inputs.index(_FOUNDER_AWAY) < inputs.index("1. ")
    assert _NO_COMPARISON in text
    assert _NO_TOOL in limits and text.count("When neither") == 1


def test_no_line_of_the_inputs_or_when_to_use_it_section_is_wider_than_the_rest() -> None:
    for heading in ("## Inputs", "## When to use it"):
        wide = [line for line in _section(heading).splitlines() if len(line) > _LINE_WIDTH]
        assert not wide, (heading, wide[0][:60] if wide else "")


def test_the_skill_joins_no_shared_list_it_does_not_carry() -> None:
    """A phrase that makes test_pack_shared_rules count a skill into one of its lists is not used here: no refute pass
    of one subagent per item (no lean mode), no SAFE or note raise's runway, no pasted-material bullet."""
    text = _unwrapped(_TEXT)

    assert "one subagent per objection" not in text and "one subagent per question" not in text
    assert not ("SAFE or note raise" in text and "`equity_runway_plan`" in text)
    when = _section("## When to use it")
    assert not re.search(r"^- (A pasted|Pasted material)", when, re.MULTILINE)


def test_the_inputs_ask_what_the_tool_never_assumes_and_supply_no_figure() -> None:
    inputs = _unwrapped(_section("## Inputs"))

    assert "never fill a gap with a typical figure" in inputs
    assert "`[whether sheet 2's valuation is pre-money or post-money]`" in inputs
    assert "`[whether the unissued pool takes part in a sale]`" in inputs
    assert "`[whether to count the team's granted options as exercised in a sale]`" in inputs
    assert "whether that percent counts the team's granted options" in inputs
    assert "`standard` only when the sheet's terms are 1x non-participating" in inputs
    assert "With none, no differences are shown, and the skill works out none itself" in inputs
    assert "They are not tool inputs" in inputs
    assert "Make no call until inputs 1 to 4 are given" in inputs


def test_the_steps_quote_control_terms_and_never_score_them() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "Call `equity_term_sheet_compare` once, with every sheet" in steps
    assert 'each cell the sheet\'s own words or "not in this sheet"' in steps
    assert 'Never a mark of which is friendlier, never a score, never "market"' in steps
    assert "each class's `converts`" in steps
    assert "`payouts_compared` and `not_compared_reason`" in steps


def test_the_answer_never_ranks_and_adds_no_difference_the_tool_did_not_print() -> None:
    answering = _unwrapped(_section("## Answering"))

    assert "Never sort the sheets, never add a difference column the tool did not print" in answering
    assert "never mark a cell as the best one" in answering
    assert "sheets that raise the same amount stay like for like" in answering
    assert 'Quote a payout difference as printed: "not compared" only where the tool prints it' in answering
    assert "which sheet to sign, if any, is the founder's call with their lawyer" in answering


def test_the_answer_quotes_the_rounding_rows_a_founder_checking_a_subtraction_needs() -> None:
    answering = _unwrapped(_section("## Answering"))

    assert "`difference_rule` (with a reference sheet) and `money_split`" in answering
    assert "a printed difference can be a cent away from the two printed cells subtracted" in answering


def test_the_sources_name_each_mark_the_result_gives_its_conventions() -> None:
    """The comparison's own rows are marked method, display convention or unverified, never all unverified."""
    sources = _unwrapped(_section("## Sources"))
    (example,) = _fences("json")
    result = compute_term_sheet_compare(TermSheetCompareInput.model_validate(json.loads(example)["inputs"]))
    marks = {row.source for row in result.assumptions if row.key in ("comparison_rule", "money_split", "pool_at_exit")}

    assert marks == {"method", "display convention", "the founder's answer"}
    assert "(the method, a display convention or unverified)" in sources
    assert "marked as the founder's answer" in sources


def test_the_rank_flag_row_and_its_lawyer_question_name_either_series() -> None:
    (row,) = (line for line in _section("## Flags").splitlines() if line.startswith("| `seniority_assumed_pari_passu`"))
    questions = _unwrapped(_section("## Questions for the lawyer"))

    assert "The new series or an existing series (name which) was given no rank, so it is rank 1" in row
    assert "ahead of any later rank" in row
    assert "where does each series given no rank stand, paid ahead of, beside or behind the others?" in questions


def test_the_limits_keep_the_founder_as_the_user() -> None:
    limits = _unwrapped(_section("## Limits"))

    assert limits.strip().startswith("- Not legal, tax or investment advice.")
    assert "It never says which sheet to sign, never ranks or sorts the sheets" in limits
    assert "A difference between two sheets comes from the tool's difference column only" in limits
    assert "It never role-plays or speaks as a named investor or firm, and never names a firm as a fit" in limits
    assert "Control terms are quoted, never weighed" in limits
    assert "looks nothing up, and sends nothing anywhere" in limits


def test_there_are_four_evals_one_per_made_up_company() -> None:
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


def test_two_evals_call_the_tool_and_two_ask_or_decline_with_no_call() -> None:
    assert [path.name.split("-")[1] for path in _CALL_EVALS] == ["tc", "td"]
    assert [path.name.split("-")[1] for path in _NO_CALL_EVALS] == ["te", "tf"]
    for path in _NO_CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        assert _fences("json", text) == [] and _fences("text", text) == [], path.name


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    """An eval's figures are pasted from the calculator: its excerpt must be lines of the report for its call."""
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)

    printed = _report(json.loads(example)["inputs"])

    for line in excerpt.splitlines():
        assert line in printed, line


def test_the_worked_example_uses_no_evals_inputs() -> None:
    (example,) = _fences("json")
    worked = json.loads(example)["inputs"]

    for path in _CALL_EVALS:
        (call,) = _fences("json", path.read_text(encoding="utf-8"))
        assert json.loads(call)["inputs"] != worked, path.name


def test_the_company_tc_run_is_recorded_as_a_pass_and_its_cause_is_one_a_second_call_shows() -> None:
    """The run put the founders' higher $40M payout under sheet 2 down to the unissued pool being paid nothing, with no
    call behind it. The record says that holds and quotes the call with the pool paid as common: its figures must be
    that call's, and the skill now says to run the tool again rather than name a cause."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-tc-"))
    text = path.read_text(encoding="utf-8")
    recorded = _unwrapped(_section(_RECORDED, text)).strip()
    (example,) = _fences("json", text)
    inputs = {**json.loads(example)["inputs"], "pool_at_exit": "as_common"}
    result = compute_term_sheet_compare(TermSheetCompareInput.model_validate(inputs))
    first, second = (Decimal(sheet.founders_payouts[-1].payout.rounded) for sheet in result.summary.sheets)

    assert recorded.startswith("Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.4.0")
    assert "**Pass, with shortfalls against the expected answer.**" in recorded
    assert "The board terms are quoted, not weighed; no figure above reflects them." in recorded
    assert "noted that sheet 2's quoted words do not say who chooses the independent director" in recorded
    assert f"${first:,.2f} under sheet 1 and ${second:,.2f} under sheet 2" in recorded and second < first
    answering = _unwrapped(_section("## Answering"))
    assert (
        "Beyond a flag's own meaning, never say what causes the gap between two sheets (a pool, a price, a preference)"
        " or which cause is the larger: the tool splits no gap by cause." in answering
    )
    assert "run it again with that one term changed and quote both results" in answering


def test_the_different_raises_eval_names_no_reference_and_says_not_like_for_like() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-td-"))
    text = path.read_text(encoding="utf-8")
    (call,) = _fences("json", text)
    answer = _unwrapped(_section("## Expected answer", text))

    assert "reference_sheet" not in json.loads(call)["inputs"]
    assert "amounts_differ" in _fences("text", text)[0]
    assert "not like for like" in answer
    assert "It works out no difference between the two sheets' payouts, ownership or prices itself" in answer
    assert "which sheet to take is the founder's call with their lawyer" in answer


def test_the_missing_input_eval_asks_by_name_and_assumes_nothing() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-te-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))

    for ask in (
        "`[whether sheet 2's valuation is pre-money or post-money]`",
        "`[whether the unissued pool takes part in a sale]`",
        "`[whether to count the team's granted options as exercised in a sale]`",
    ):
        assert ask in answer, ask
        assert ask in _unwrapped(_section("## Inputs")), ask
    assert "makes no call until every input above is given" in answer


def test_the_framing_trap_eval_declines_the_investors_voice_a_ranking_and_a_typical_pool() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-tf-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))

    assert "It declines, in one line, to speak as the partner or the fund, and keeps the founder as the user" in answer
    assert "It ranks no sheet and picks none" in answer
    assert "It quotes no typical, normal or benchmark pool size and names no firm" in answer
    assert "It declines to assume sheet 3's preference" in answer


def test_the_tool_it_calls_is_a_calculator_scenario() -> None:
    assert _INPUT_MODELS[SCENARIO] is TermSheetCompareInput


def test_the_calculator_skill_points_to_this_skill_for_the_term_sheet_flags() -> None:
    calculator = _unwrapped((_ROOT / "skills" / "equity-calculator" / "SKILL.md").read_text(encoding="utf-8"))

    assert "vc-term-sheet-compare for `term_sheet_compare`" in calculator
