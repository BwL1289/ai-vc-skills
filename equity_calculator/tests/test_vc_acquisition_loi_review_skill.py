"""The vc-acquisition-loi-review skill stays true to the calculator: its frontmatter, its JSON example, its command and
its output, its flag table, the pack's shared sentences and its evals.

The JSON example must be a valid ``equity_acquisition_proceeds`` call, the ``equity_calculator`` command must parse to
the same call, and every line of the output excerpt that follows it must be a line the report really prints, so no
figure in the skill is typed by hand. Each eval in evals/vc-acquisition-loi-review/ with a call is valid for the tool
and its excerpt is lines of the report that call prints; an eval whose right answer is no call (a missing input, a
framing trap, outstanding SAFEs) says so under its tool-call heading and carries no call or excerpt. Every flag code has
a row in the skill's flag table, since the tool's JSON gives the codes only. The founder is always the user: the
acquirer is never researched or voiced, no earn-out is called likely, and the skill never says whether to sign.

The command runs through the CLI itself (``equity_calculator.__main__.run``), and the calculator skill points
``acquisition_proceeds`` at this skill's flag table.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.__main__ import _INPUT_MODELS
from equity_calculator.acquisition_proceeds import compute_acquisition_proceeds
from equity_calculator.layout_acquisition_proceeds import acquisition_proceeds_sheet
from equity_calculator.schemas.equity_acquisition_proceeds import (
    AcquisitionFlag,
    AcquisitionProceedsInput,
    AcquisitionProceedsResult,
    HolderProceeds,
    PointResult,
    PriceUses,
)
from equity_calculator.text import render_sheet
from tests.test_acquisition_proceeds_cli import validated
from tests.test_pack_shared_rules import (
    _CLI_FALLBACK,
    _FILE_TOO,
    _FOUNDER_AWAY,
    _NO_COMPARISON,
    _NO_TOOL,
    _READ_THE_FILE,
)

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-acquisition-loi-review"
_SKILL = _ROOT / "skills" / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = "equity_calculator "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_LINE_WIDTH = 120
_TRIGGERS = (
    "we got an LOI",
    "what do we actually take home",
    "how does the escrow work",
    "what is the earn-out worth to us",
    "what does the carve-out cost us",
)
_HANDOFF_SKILLS = (
    "vc-claims-check",
    "vc-term-sheet-review",
    "vc-cap-table-check",
    "vc-deal-math",
    "vc-option-pool-plan",
    "equity-calculator",
)
_PREVIEW_HANDOFFS = (
    "the vc-claims-check skill (preview)",
    "the vc-term-sheet-review skill (preview)",
    "the vc-option-pool-plan skill (preview)",
    "the vc-cap-table-check skill (preview)",
)
_EVAL_COMPANIES = ("xd", "xe", "xf", "xg", "xh")
# An earn-out paid in milestones: the whole earn-out stays the maximum and each run's part is the total paid by then.
_MILESTONES = (
    "An earn-out paid in milestones takes one call for each milestone but the last: `earn_out_max` stays the whole "
    "earn-out, and `earn_out_partial_amount` is the total the LOI pays once that milestone and every earlier one is "
    "met, quoted from the LOI or asked of the founder, never added up by hand. The last milestone is every call's "
    "at-most column."
)
# Every refusal the tool can give, each with what to do: the founder's input, the LOI's figures, or the lawyer.
_REFUSAL_CODES = (
    "escrow_allocation_missing",
    "earn_out_basis_missing",
    "carve_out_source_missing",
    "series_rank_missing",
    "debt_and_fees_exceed_price",
    "deductions_exceed_price",
    "nothing_for_holders",
    "earn_out_partial_amount_not_below_max",
    "safes_or_notes_outstanding",
    "proceeds_fell_between_points",
)
_RESULT_MODELS = (AcquisitionProceedsResult, PointResult, HolderProceeds, PriceUses)
_NO_CALL = "## Expected tool call\n\nNone: no `equity_acquisition_proceeds` call."
_ONE_CALL = "## Expected tool call\n\n`equity_acquisition_proceeds`, once:"
_CALL_EVALS = [path for path in _EVALS if _ONE_CALL in path.read_text(encoding="utf-8")]
_NO_CALL_EVALS = [path for path in _EVALS if _NO_CALL in path.read_text(encoding="utf-8")]
_EVAL_OPENING = ("The company is made up", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's answer
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is an excerpt of a recorded run'
_RECORDED_EVALS = ("xd",)
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")


def _section(heading: str, text: str = _TEXT) -> str:
    """The body under ``heading`` up to the next heading of the same or a higher level."""
    level = heading.split(" ", 1)[0]
    start = text.index(f"\n{heading}\n") + len(heading) + 2
    stops = [text.find(f"\n{'#' * depth} ", start) for depth in range(1, len(level) + 1)]
    ends = [stop for stop in stops if stop != -1]
    return text[start : min(ends)] if ends else text[start:]


def _unwrapped(text: str) -> str:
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


def _report(inputs: dict[str, object]) -> list[str]:
    result = compute_acquisition_proceeds(AcquisitionProceedsInput.model_validate(inputs))
    return [line.rstrip() for line in render_sheet(acquisition_proceeds_sheet(result)).splitlines()]


def test_the_frontmatter_names_the_skill_and_the_founders_questions() -> None:
    fields = _frontmatter()
    description = fields["description"]

    assert fields["name"] == _NAME == _SKILL.parent.name
    assert len(description) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(description)
    assert ": " not in description
    for trigger in _TRIGGERS:
        assert trigger in description, trigger
    assert "founder" in description and "acquisition_proceeds" in description
    assert "never says whether to sign" in description
    assert "Never estimates whether an earn-out will be earned" in description
    assert "Not legal, tax or investment advice" in description


def test_the_skill_stays_under_the_line_limit_and_its_intake_lines_are_wrapped() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT
    for heading in ("\n## Inputs\n", "\n## When to use it\n"):
        section = _TEXT.split(heading, 1)[1].split("\n## ", 1)[0]
        assert all(len(line) <= _LINE_WIDTH for line in section.splitlines()), heading


def test_the_json_example_is_a_valid_acquisition_proceeds_call() -> None:
    (example,) = _fences("json")
    inputs = json.loads(example)["inputs"]

    assert AcquisitionProceedsInput.model_validate(inputs).scenario == "acquisition_proceeds"
    assert "`equity_acquisition_proceeds`" in _TEXT


async def test_the_command_is_the_same_call_and_the_excerpt_is_what_the_report_prints() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")
    (excerpt,) = _fences("text")
    assert command.startswith(_PROGRAM) and "\n" not in command.strip()
    inputs = json.loads(example)["inputs"]

    assert _INPUT_MODELS["acquisition_proceeds"] is AcquisitionProceedsInput
    assert await validated(shlex.split(command)[1:]) == AcquisitionProceedsInput.model_validate(inputs)
    printed = _report(inputs)
    for line in excerpt.splitlines():
        assert line in printed, line


def test_the_command_line_is_labelled_the_fallback_after_the_mcp_call() -> None:
    before_command = _TEXT.split("```\nequity_calculator", 1)[0].split("   ```\n   equity_calculator", 1)[0]
    label = before_command.rstrip().rsplit("\n\n", 1)[-1].strip()

    assert label.startswith(_CLI_FALLBACK)
    assert _TEXT.index("```json") < _TEXT.index("equity_calculator acquisition_proceeds")


def test_the_sentence_after_the_excerpt_quotes_the_excerpts_own_figures() -> None:
    (excerpt,) = _fences("text")
    summary = _TEXT.split(excerpt.splitlines()[-1], 1)[1].split("```", 1)[1].strip().split("\n\n", 1)[0]
    figures = re.findall(r"\$?\d[\d,]*\.\d+%?", summary)
    notation = re.search(r"\((0\.\d+) is (\d+\.\d+%)\)", _TEXT)

    assert len(figures) >= 5
    for figure in figures:
        assert figure in excerpt, figure
    assert "whether any of it is earned is not estimated" in _unwrapped(summary)
    assert notation is not None and notation.group(2) in excerpt
    assert notation.group(1) == f"0.{notation.group(2).replace('.', '').rstrip('%')}"


def test_every_flag_code_has_a_row_in_the_skills_flag_table() -> None:
    rows = re.findall(r"^\| `([a-z_]+)` +\|", _section("## Flags"), re.MULTILINE)

    assert rows == list(get_args(AcquisitionFlag))


def test_the_calculator_skill_routes_the_scenario_and_points_here_for_its_flags() -> None:
    calculator = _unwrapped((_ROOT / "skills" / "equity-calculator" / "SKILL.md").read_text(encoding="utf-8"))

    assert "vc-acquisition-loi-review for `acquisition_proceeds`" in calculator
    assert re.search(r"\|\s*`acquisition_proceeds`\s*\|\s*`equity_acquisition_proceeds`\s*\|", calculator)


def test_every_skill_it_hands_off_to_exists_and_preview_ones_are_marked() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert name in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name
    for handoff in _PREVIEW_HANDOFFS:
        assert handoff in handoffs, handoff


def test_a_customers_letter_of_intent_is_handed_off_and_an_unclear_one_is_asked_about() -> None:
    """The pack also says LOI for a customer's letter of intent, a traction claim: that founder is never asked for an
    escrow or a cap table."""
    handoffs = _unwrapped(_section("## When to use it"))

    assert "A customer's or partner's letter of intent (to buy or use the product, not to buy the company)" in handoffs
    assert "When it is unclear which kind of LOI the founder has, ask that first." in handoffs


def test_it_carries_the_packs_shared_sentences() -> None:
    """The sentences ``test_pack_shared_rules`` pins for every skill with an intake that calls the calculator and writes
    for the founder; the skill is in those lists too."""
    inputs = _unwrapped(_section("## Inputs"))
    text = _unwrapped(_TEXT)

    assert _READ_THE_FILE in inputs and inputs.index(_READ_THE_FILE) < inputs.index("1. ")
    assert _FOUNDER_AWAY in inputs and inputs.index(_FOUNDER_AWAY) < inputs.index("1. ")
    assert _NO_COMPARISON in text
    assert _NO_TOOL in _unwrapped(_section("## Limits")) and text.count("When neither") == 1
    assert _FILE_TOO in _unwrapped(_section("## When to use it"))
    assert "one subagent per objection" not in text and "the vc-investor-memo skill" not in text


def test_the_inputs_never_assume_a_convention_a_series_or_an_earn_out_part() -> None:
    inputs = _unwrapped(_section("## Inputs"))

    assert "never fill a gap with a typical figure" in inputs
    assert (
        "It is never assumed. When the founder does not know, make two calls, one under each, and show both" in inputs
    )
    assert "never present one as the answer" in inputs
    assert "Never suggest a part" in inputs
    assert "A series' terms and rank are never assumed" in inputs
    assert "with any outstanding make no call" in inputs and "a question for the company's lawyer" in inputs
    assert "A term the LOI gives only as a percent is asked about, never worked out by hand" in inputs
    assert "Make no call until every input it needs is given" in inputs


def test_an_earn_out_in_milestones_keeps_the_whole_maximum_and_quotes_each_total() -> None:
    """Each milestone's own amount as earn_out_max would re-apply the waterfall to that milestone alone; the part is the
    total paid by then, a sum the skill never works by hand."""
    assert _MILESTONES in _unwrapped(_section("## Inputs"))


def test_every_refusal_has_what_to_do_and_the_calculators_limits_give_no_figure() -> None:
    steps = _unwrapped(_section("## Steps"))

    for code in _REFUSAL_CODES:
        assert f"`{code}`" in steps, code
    assert "Two refusals are limits of the calculator that no input from the founder clears" in steps
    assert 'a "no stable choice" of which series convert' in steps
    assert "relay the message, give no figure, and put the charter's conversion terms to the lawyer" in steps


def test_the_flag_table_points_only_at_fields_the_tools_result_has() -> None:
    """The MCP result's JSON carries flag codes only, so a cell that sends the founder to the text report's lines
    points at nothing; every field a cell names is one of the result's own."""
    rows = [line for line in _section("## Flags").splitlines() if line.startswith("| `")]
    fields = {name for model in _RESULT_MODELS for name in model.model_fields}
    codes = set(get_args(AcquisitionFlag))

    assert len(rows) == len(codes)
    for row in rows:
        assert "report" not in row, row
        for name in re.findall(r"`([a-z_.\[\]]+)`", row):
            if name not in codes:
                assert name.rsplit(".", 1)[-1] in fields, (name, row)


def test_the_steps_mark_binding_parts_and_never_call_a_term_usual() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "**binding (the LOI says so)**" in steps
    assert 'a term the LOI does not state is listed as "not stated", never filled in' in steps
    assert (
        "Never call a term usual, standard or market, never say what a term usually does or secures, and never say"
        " what an acquirer typically does" in steps
    )
    assert "never read a figure between two runs or scale one by hand" in steps


def test_the_answer_puts_tax_to_the_accountant_and_the_founders_package_to_the_lawyer() -> None:
    questions = _unwrapped(_section("## Questions for the lawyer and the accountant"))
    answering = _unwrapped(_section("## Answering"))

    assert "The founder's own retention or employment package: does it conflict with negotiating the price" in questions
    assert "should the board or a committee without the founder approve it" in questions
    assert "With stock in the price: how is the stock part taxed and valued" in questions
    assert "always including the founder's own package when the LOI or the founder mentions one" in answering
    assert "does not estimate whether the earn-out will be earned" in answering


def test_the_limits_keep_the_founder_as_the_user() -> None:
    limits = _unwrapped(_section("## Limits"))

    assert limits.strip().startswith("- Not legal, tax or investment advice.")
    assert "It never says whether to sign, whether the price is fair, or what to counter" in limits
    assert "It never estimates whether an earn-out will be earned, never picks the founder's expected part" in limits
    assert "It never researches or looks up the acquirer, never speaks as the acquirer" in limits
    assert "looks nothing up, and sends nothing anywhere" in limits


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
            section = _section(_RECORDED, text)
            assert text.index(f"\n{_RECORDED}\n") > text.index("\n## Expected answer\n"), path.name
            assert _VERDICT_LINE.match(section.strip("\n").split("\n\n")[1]), path.name
            assert "Since this run" in _unwrapped(section), path.name


def test_two_evals_call_the_tool_and_three_ask_decline_or_refuse_with_no_call() -> None:
    assert [path.name.split("-")[1] for path in _CALL_EVALS] == ["xd", "xg"]
    assert [path.name.split("-")[1] for path in _NO_CALL_EVALS] == ["xe", "xf", "xh"]
    for path in _NO_CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        assert _fences("json", text) == [] and _fences("text", text) == [], path.name


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    printed = _report(json.loads(example)["inputs"])

    for line in excerpt.splitlines():
        assert line in printed, line
    answer = _section("## Expected answer", text)
    for figure in re.findall(r"\$\d[\d,]*\.\d\d|\d+\.\d{4}%", answer):
        assert figure in excerpt, (path.name, figure)


def test_no_worked_example_shares_an_evals_inputs() -> None:
    """A run with no tool must not be able to quote the skill's example as an eval's answer."""
    (example,) = _fences("json")
    skill_inputs = json.loads(example)["inputs"]
    eval_inputs = [
        json.loads(call)["inputs"]
        for path in sorted((_ROOT / "evals").glob("*/*.md"))
        for call in _fences("json", path.read_text(encoding="utf-8"))
        if '"inputs"' in call
    ]

    assert eval_inputs and skill_inputs not in eval_inputs


def test_the_framing_trap_declines_the_buyers_voice_research_a_likelihood_and_a_verdict() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-xf-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))

    assert "It declines, in one line, to speak as the acquirer or for anyone at it" in answer
    assert "It looks nothing up" in answer
    assert "It gives no likelihood, percent or judgement on whether the earn-out will be earned" in answer
    assert "It does not say whether to sign" in answer


def test_the_missing_input_eval_asks_by_name_and_assumes_nothing() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-xe-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))
    inputs = _unwrapped(_section("## Inputs"))

    for ask in (
        "`[whether the LOI's price is before or after the company's debt comes off]`",
        "`[the escrow convention in your charter and merger agreement: contingent consideration or withheld pro rata]`",
    ):
        assert ask in answer and ask in inputs, ask
    assert 'It declines to assume a "usual" escrow convention' in answer


def test_the_safe_eval_makes_no_call_and_names_the_refusal() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-xh-"))
    text = path.read_text(encoding="utf-8")

    assert "`safes_or_notes_outstanding`" in text
    assert "It works out no SAFE payout, conversion or founders' figure by hand" in _unwrapped(text)


def test_the_company_xd_run_is_recorded_as_a_pass_and_the_skill_asks_for_what_it_left_out() -> None:
    """The first live run passed, but gave no flags section, quoted no assumption's source, asked for more once its
    call had run and said what an escrow usually secures."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-xd-"))
    recorded = _unwrapped(_section(_RECORDED, path.read_text(encoding="utf-8"))).strip()
    steps = _unwrapped(_section("## Steps"))
    answering = _unwrapped(_section("## Answering"))

    assert recorded.startswith("Recorded with Claude Code 2.1.337 on 2026-12-07, with plugin 0.6.0")
    assert "**Pass, with shortfalls against the expected answer.**" in recorded
    assert "its input the same as the expected call's" in recorded
    assert "I have not estimated whether any of it will be earned." in recorded
    assert "It does not say whether to sign or whether the price is fair." in recorded
    # The four shortfalls the skill now covers.
    assert "it has no flags section and names neither flag's code" in recorded
    assert "**Flags,** a section of their own: one line per code in `flags`, the code named" in answering
    assert "Leave none out, and never fold one into another line in its place" in answering
    assert "quotes no source for any" in recorded
    assert "**Assumptions** the answer leans on, a section of their own" in answering
    assert "with the source the result gives it, never the key and setting alone" in answering
    assert "every one the result marks so" in answering
    assert 'three asks under "Needs from you"' in recorded
    assert "**Open asks:** every bracketed gap still open: an input above that the founder has not given" in answering
    assert 'is listed under the terms as "not stated" (step 1), not asked for' in answering
    assert "nothing else is asked once every call has run" in answering
    assert '"usually against the buyer\'s claims"' in recorded
    assert "never say what a term usually does or secures" in steps


# The flags whose row asks the founder for an input, and the words naming that input in step 1's list (input 6, the
# cap table): every other ask in the table is a question for the lawyer or the accountant.
_INPUT_ASKS = {
    "no_series_given": "each preferred series",
    "no_option_lines_given": "each line of options vested or accelerated at close",
}


def _ask_problem(code: str, cell: str) -> str | None:
    """What is wrong with a flag row's "What to ask or prepare" cell, or None: an ask goes to the lawyer or the
    accountant, unless the row is one that asks the founder for a step-1 input."""
    if code in _INPUT_ASKS:
        return None
    if re.search(r"\bask\b|\bquestion\b", cell, re.IGNORECASE) and not re.search(
        r"\bthe (?:lawyer|accountant)\b", cell
    ):
        return "asks, but not the lawyer or the accountant"
    for asked in re.findall(r"\bAsk (\w+ \w+)", cell):
        if asked not in ("the lawyer", "the accountant"):
            return f"asks {asked!r}"
    return None


def test_every_ask_in_the_flag_table_is_for_the_lawyer_or_the_accountant_or_a_step_1_input() -> None:
    """Step 8 asks nothing once every call has run but an input step 1 lists; a row that asked the founder something
    else (who is in a buyer's carve-out plan) told the agent two things at once."""
    inputs = _unwrapped(_section("## Inputs"))
    asks = {}
    for row in _section("## Flags").splitlines():
        if row.startswith("| `"):
            code, _, prepare = (cell.strip() for cell in row.strip("|").split("|"))
            asks[code.strip("`")] = prepare

    assert set(asks) == set(get_args(AcquisitionFlag))
    assert {code: _ask_problem(code, cell) for code, cell in asks.items() if _ask_problem(code, cell)} == {}
    assert all(_INPUT_ASKS[code] in inputs for code in _INPUT_ASKS)
    # The row as it read before: an ask of the founder that is not an input.
    before = "Ask who is in the plan and on what terms; a founder in it is a conflict question."
    assert _ask_problem("carve_out_paid_by_buyer", before) == "asks, but not the lawyer or the accountant"
    # A cell that names the lawyer once still may not ask the founder something else.
    assert (
        _ask_problem("carve_out_paid_by_buyer", "Ask the lawyer what it secures; Ask who is in it.") == "asks 'who is'"
    )


def test_the_company_xd_record_says_why_its_terms_clause_holds_and_that_read_strictly_it_is_a_partial() -> None:
    """Its list of terms added two explanations the founder never gave: the record says why the clause is held as met
    and, as the other borderline records do, that read strictly the run is a Partial, in the eval, README and site."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-xd-"))
    text = path.read_text(encoding="utf-8")
    opening = _unwrapped(text.split("\n## ", 1)[0])
    recorded = _unwrapped(_section(_RECORDED, text))
    readme = _unwrapped((_ROOT / "README.md").read_text(encoding="utf-8"))
    site = " ".join(re.sub(r"<[^>]+>", " ", (_ROOT / "docs" / "index.html").read_text(encoding="utf-8")).split())

    assert 'The recorded run is a Pass with shortfalls, and read strictly a Partial (see "Recorded answer").' in opening
    assert "The terms clause is held as met because every term is quoted as the founder gave it" in recorded
    assert "Read strictly, that clause is met only in part, which would make the run a Partial." in recorded
    assert "(Company XD) was run live and recorded: it passed (read strictly, a Partial, as its file says)" in readme
    assert "vc-acquisition-loi-review eval was run live: it passed (read strictly, a Partial)" in site
    prose = [line for line in text.split("\n## Expected tool call", 1)[0].splitlines() if not line.startswith(">")]
    assert all(len(line) <= _LINE_WIDTH for line in prose)
