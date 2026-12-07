"""The vc-deal-math skill stays true to the calculator: its frontmatter, its JSON example, its command and its output.

The JSON example must be a valid ``equity_deal_check`` call, the ``equity_calculator`` command must run, and every
line of the output excerpt that follows it must be a line the command really prints, so no figure in the skill is
typed by hand. The same holds for each eval prompt in evals/vc-deal-math/: its tool call is valid for the tool it
names (``equity_deal_check``, or ``equity_instrument_compare`` for a founder choosing between a priced round and a
note, with a next round or, for a founder who hopes today's raise is the only one, with none) and its excerpt is lines
of the report that call prints. An eval whose right answer is no ``equity_deal_check``
call (a raise on a SAFE) says so under its tool-call heading and carries no call or excerpt to check, and so do the two
evals whose runway call waits for a planned spend's start month or its monthly spend (no ``equity_runway_plan`` call
yet). The SAFE-offer eval (a SAFE weighed against a priced round) makes two calls, the SAFE on ``equity_round`` and the
priced seed on ``equity_dilution``, and never passes the SAFE to ``equity_instrument_compare``; both excerpts are
checked. Every flag code has a row in the skill's flag table, since the tool's JSON gives the codes only. The fully
diluted count the tool takes leaves SAFEs and notes out, so step 2 asks which way the founder's total counts them;
runway with no raise, or on a SAFE or note raise, goes to ``equity_runway_plan``, whose flags the skill explains in
words too.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.__main__ import _INPUT_MODELS, run
from equity_calculator.layout import sheet_for
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity_deal_check import DealCheckInput, DealFlag
from equity_calculator.schemas.equity_instrument_compare import InstrumentFlag
from equity_calculator.schemas.equity_runway_plan import RunwayPlanFlag
from equity_calculator.text import render_sheet

_ROOT = Path(__file__).resolve().parents[2]
_SKILL = _ROOT / "skills" / "vc-deal-math" / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / "vc-deal-math").glob("*.md"))


def _headings(path: Path) -> set[str]:
    """Which of the no-call openings the eval's tool-call heading starts with (none for an eval with a call)."""
    text = path.read_text(encoding="utf-8")
    return {opening for opening in (_NO_CALL, _HELD_FOR_MONTH, _HELD_FOR_SPEND) if opening in text}


_EVAL_COUNT = 10
_RECORDED = "## Recorded answer"
# A recorded run's verdict line, in the shape the repository's recorded evals use.
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_deal_check` call."
# A SAFE raise's runway held for the month its planned spend starts, or for that spend once the month is given: no call
# yet, and the runway line says why. "the month the" keeps the first opening from matching the second's "monthly".
_HELD = "## Expected tool call\n\nNone yet: no `equity_runway_plan` call until the founder gives the "
_HELD_FOR_MONTH = _HELD + "month the"
_HELD_FOR_SPEND = _HELD + "monthly spend"
_WAITING_FOR_MONTH = '"not checked: waiting for [the month the planned spend starts]"'
_WAITING_FOR_SPEND = '"not checked: waiting for [the planned monthly spend from that month]"'
# The tool an eval's call goes to, named first under its tool-call heading ("`equity_deal_check`, once:").
_CALLED_TOOL = re.compile(r"^## Expected tool call\n\n`equity_([a-z_]+)`, once:$", re.MULTILINE)
_MULTI_CALL = "\n## Expected tool calls\n"
_CALL_EVALS = [path for path in _EVALS if not _headings(path) and _MULTI_CALL not in path.read_text(encoding="utf-8")]
_NO_CALL_EVALS = [path for path in _EVALS if _NO_CALL in _headings(path)]
_HELD_FOR_MONTH_EVALS = [path for path in _EVALS if _HELD_FOR_MONTH in _headings(path)]
_HELD_FOR_SPEND_EVALS = [path for path in _EVALS if _HELD_FOR_SPEND in _headings(path)]
_OWNERSHIP_OFFER = "it still offers `equity_round` (the equity-calculator skill) with the SAFE as an instrument"
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = "equity_calculator "
_DESCRIPTION_LIMIT = 1024
_TRIGGERS = (
    "check my deck's numbers",
    "is our raise reasonable",
    "what does this round do to my ownership",
    "how much runway does this buy",
    "will a VC question our valuation",
)
_HANDOFF_SKILLS = (
    "equity-calculator",
    "vc-round-sizing",
    "vc-metrics-readiness",
    "vc-market-sizing",
    "vc-term-sheet-review",
)
# A runway_plan call with no milestone, months to raise or landing month can raise only these three flags.
_RUNWAY_FLAGS_WITHOUT_MILESTONES = ("runway_below_band", "cash_never_runs_out", "consistent_beyond_rounding")
_NO_TOOL = "not checked: no tool computes this"
_COMPARE_STEP = "7. **A founder who has not chosen between a priced round now and a convertible note now**"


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


def test_the_frontmatter_names_the_skill_and_the_founders_questions() -> None:
    fields = _frontmatter()

    assert fields["name"] == "vc-deal-math"
    assert len(fields["description"]) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(fields["description"])
    assert ": " not in fields["description"]
    for trigger in _TRIGGERS:
        assert trigger in fields["description"]
    assert "founder" in fields["description"]


def test_the_description_names_weighing_one_way_to_raise_against_another_in_its_first_sentence() -> None:
    """Two live runs of a priced round against a note loaded the equity-calculator skill, never this one: the comparison
    sat deep in this description's trigger list. It is now in the first sentence, with the tool that works it. A SAFE
    weighed against a priced round is not weighed here: the description sends it to vc-dilution-scenarios, as step 2
    does, so a founder asking "SAFE now or a priced seed?" is not told there is no side-by-side."""
    description = _frontmatter()["description"]
    first_sentence = description.split(". ", 1)[0]

    assert (
        "and weigh a priced round against a convertible note, with the equity calculator's deal_check and"
        " instrument_compare tools"
    ) in first_sentence
    assert "or a SAFE)" not in first_sentence
    assert "A SAFE weighed against a priced round goes to vc-dilution-scenarios" in description
    assert description.index("should we raise a priced round or a note") < description.index("check my deck's numbers")


def test_the_json_example_is_a_valid_deal_check_call() -> None:
    (example,) = _fences("json")
    inputs = json.loads(example)["inputs"]

    assert DealCheckInput.model_validate(inputs).scenario == "deal_check"


async def test_the_command_runs_and_prints_every_line_of_the_excerpt() -> None:
    (command,) = _fences("")
    (excerpt,) = _fences("text")
    assert command.startswith(_PROGRAM) and "\n" not in command.strip()

    printed = (await run(shlex.split(command)[1:])).splitlines()

    for line in excerpt.splitlines():
        assert line in printed, line


async def test_the_command_and_the_json_example_are_the_same_check() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")

    printed = json.loads(await run([*shlex.split(command)[1:], "--json"]))

    assert printed["inputs"] == json.loads(
        DealCheckInput.model_validate(json.loads(example)["inputs"]).model_dump_json()
    )


def test_there_is_one_eval_per_worked_company() -> None:
    assert len(_EVALS) == _EVAL_COUNT


@pytest.mark.parametrize("path", _EVALS, ids=[path.stem for path in _EVALS])
def test_each_eval_says_whether_it_holds_a_recorded_run(path: Path) -> None:
    """An eval with no recorded run says so; one with a recorded run says so in its intro and holds the run's excerpt
    after the expected answer, opening with its verdict and what changed since, with no call or excerpt of its own."""
    text = path.read_text(encoding="utf-8")
    intro = _unwrapped(text.split("\n## ", 1)[0])

    assert "made up" in intro
    if f"\n{_RECORDED}\n" not in text:
        assert "not a recorded run" in intro and "has not been run in a live session" in intro
        return
    assert '"Recorded answer" is an excerpt of a recorded run' in intro and "not a recorded run" not in intro
    assert text.index(f"\n{_RECORDED}\n") > text.index("\n## Expected answer\n")
    recorded = _section(_RECORDED, text)
    assert _VERDICT_LINE.match(recorded.strip("\n").split("\n\n")[1])
    assert "Since this run" in _unwrapped(recorded)
    assert _fences("json", recorded) == [] and _fences("text", recorded) == []


def test_one_eval_expects_no_deal_check_call() -> None:
    (path,) = _NO_CALL_EVALS
    text = path.read_text(encoding="utf-8")

    assert _fences("json", text) == [] and _fences("text", text) == []
    assert "equity_round" in text


def test_one_eval_holds_a_safe_raises_runway_until_its_planned_spend_has_a_start_month() -> None:
    """The founder gives the planned spend but not its month: no call, no runway figure, the month asked for by name,
    and the runway line marked with the shared hold sentence's label, which the skill's step 2 carries. The SAFE's
    ownership does not wait: step 2 offers `equity_round` with the next priced round on any SAFE raise."""
    (path,) = _HELD_FOR_MONTH_EVALS
    text = path.read_text(encoding="utf-8")
    answer = _unwrapped(_section("## Expected answer", text))
    steps = _unwrapped(_section("## Steps"))

    assert path.name.startswith("company-bv-")
    assert _fences("json", text) == [] and _fences("text", text) == []
    assert "no `equity_deal_check` call" in _unwrapped(_section("## Expected tool call", text))
    assert f"marks the runway line {_WAITING_FOR_MONTH}" in answer
    assert _WAITING_FOR_MONTH in steps
    assert "It gives no runway figure" in answer and "It never assumes the month" in answer
    assert "`[planned monthly spend and revenue, from which month]` with only the month missing" in answer
    assert "The ownership offer does not wait for the month: it still offers `equity_round`" in answer
    assert _OWNERSHIP_OFFER in answer
    # No runway figure of any kind: the only months in the answer are the deck's own 24 and the phases' month 1.
    assert re.findall(r"(\d[\d.,]*) months?\b", answer) == ["24", "24"]


def test_one_eval_holds_a_safe_raises_runway_until_its_planned_change_has_a_monthly_spend() -> None:
    """The founder gives the month a planned rise starts but not its spend: no call, no runway figure, the spend asked
    for by name and never guessed, the runway line marked with the shared hold sentence's spend label, which the skill's
    step 2 carries, and the SAFE's ownership still offered to `equity_round`."""
    (path,) = _HELD_FOR_SPEND_EVALS
    text = path.read_text(encoding="utf-8")
    answer = _unwrapped(_section("## Expected answer", text))
    steps = _unwrapped(_section("## Steps"))

    assert path.name.startswith("company-bw-")
    assert _fences("json", text) == [] and _fences("text", text) == []
    assert _HELD_FOR_MONTH not in text
    assert "no `equity_deal_check` call" in _unwrapped(_section("## Expected tool call", text))
    assert f"marks the runway line {_WAITING_FOR_SPEND}" in answer
    assert _WAITING_FOR_SPEND in _unwrapped(text.split("## Prompt", 1)[0])
    assert _WAITING_FOR_SPEND in steps
    assert "It gives no runway figure" in answer and "It never assumes the spend" in answer
    assert "`[planned monthly spend and revenue, from which month]` with only the spend missing" in answer
    assert "The ownership offer does not wait for the spend: it still offers `equity_round`" in answer
    assert _OWNERSHIP_OFFER in answer
    # No runway figure and no guessed spend: the only months are the deck's own 24, and no dollar figure is new.
    assert re.findall(r"(\d[\d.,]*) months?\b", answer) == ["24", "24"]
    assert set(re.findall(r"\$[\d,]+", answer)) == {"$60,000", "$15,000"}


def test_every_flag_code_has_a_row_in_the_skills_flag_table() -> None:
    deal, runway = _TEXT.split("## Flags", 1)[1].split("\n## ", 1)[0].split("\n| `equity_runway_plan` flag", 1)

    assert re.findall(r"^\| `([a-z_]+)` +\|", deal, re.MULTILINE) == list(get_args(DealFlag))
    assert re.findall(r"^\| `([a-z_]+)` +\|", runway, re.MULTILINE) == list(get_args(RunwayPlanFlag))


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    """An eval's figures are pasted from the calculator: its excerpt must be lines of the report for its call."""
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    tool = _CALLED_TOOL.search(text)
    assert tool is not None and tool.group(1) in ("deal_check", "instrument_compare")
    model = _INPUT_MODELS[tool.group(1)]

    report = render_sheet(sheet_for(compute(model.model_validate(json.loads(example)["inputs"]))))
    printed = [line.rstrip() for line in report.splitlines()]

    for line in excerpt.splitlines():
        assert line in printed, line


def test_every_skill_it_hands_off_to_exists() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert name in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name


def test_step_2_asks_which_way_the_founders_fully_diluted_total_counts_safes_and_notes() -> None:
    """The tool's count leaves SAFEs and notes out; a total that counts them gives the founders too low a figure."""
    steps = _unwrapped(_section("## Steps"))
    (company_b,) = (path for path in _EVALS if path.name.startswith("company-b-"))
    answer = _unwrapped(_section("## Expected answer", company_b.read_text(encoding="utf-8")))

    assert "SAFEs and notes left out, since the tool converts them itself" in steps
    assert "Some cap tables count SAFEs and notes in their fully diluted total" in steps
    assert "ask which way the founder's does, and pass the tool its own basis" in steps
    assert "`[fully diluted shares before the round, SAFEs and notes left out]`" in steps
    assert "never subtract the SAFE or note shares yourself" in steps
    assert "leave the two SAFEs out, as the tool's count does" in answer
    assert "the figures stand only on that basis" in answer


def test_the_stand_in_share_count_is_named_as_this_skills_placeholder() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "offer a stand-in of 10,000,000 shares" in steps
    assert "call it this skill's placeholder in the answer, never a company figure" in steps


def test_runway_with_no_raise_or_on_a_safe_goes_to_the_runway_plan_tool() -> None:
    steps = _unwrapped(_section("## Steps"))
    handoffs = _unwrapped(_section("## When to use it"))

    assert "**Runway with no raise, or on a SAFE or note raise,** goes to `equity_runway_plan`" in steps
    assert "never to `deal_check`, which needs a priced round" in steps
    assert "With no cash or burn given, ask for them by name" in steps
    assert "make no call until they are given" in steps
    assert "`equity_runway_plan`" in handoffs
    # The JSON gives flag codes only, so the skill carries the meaning of each flag such a call can raise: the
    # three a call with no milestone raises are named here, and every code has its row under Flags.
    named = "only `runway_below_band`, `cash_never_runs_out` and `consistent_beyond_rounding` can come back"
    assert named in steps
    assert "takes its meaning from the `equity_runway_plan` flag table under Flags" in steps
    for flag in _RUNWAY_FLAGS_WITHOUT_MILESTONES:
        assert flag in get_args(RunwayPlanFlag), flag
    assert "no runway-plan flag" not in steps
    # A priced round on a phased plan: deal_check's one flat burn is a quick check, the runway plan's is the plan's.
    assert "**A priced round on a phased plan**" in steps
    assert "the round's amount as one `raises` entry (cash in at its month; nothing converts there)" in steps
    assert "the runway plan's is the plan's, and `deal_check`'s is the one-burn quick check" in steps
    # Its band flag on that flat burn is the quick check's: the plan can clear 18 months while the flat burn does not.
    assert (
        "Send `deal_check` the planned monthly spend and revenue of the phase the round lands in, and say which phase; "
        "a `runway_below_band` it returns is the quick check's, said so beside the flag, and the plan's band flag is "
        "`equity_runway_plan`'s."
    ) in steps
    assert "on a phased plan that round's runway comes from `equity_runway_plan` too" in handoffs
    assert "which today is `unverified`" not in _TEXT


def test_figures_outside_the_deal_terms_go_to_the_skills_built_for_them() -> None:
    limits = _unwrapped(_section("## Limits"))

    assert "ARR, retention, churn, CAC payback and burn multiple to the vc-metrics-readiness skill" in limits
    assert "a market size to the vc-market-sizing skill" in limits
    assert "LTV, LTV/CAC, the Rule of 40 and the magic number go to the vc-metrics-readiness skill as well" in limits
    assert f'Growth rates are quoted as stated with "{_NO_TOOL}"' in limits
    assert "(a growth rate, a market size, unit economics)" not in limits


def test_three_evals_call_the_comparison_tool_and_three_deal_check() -> None:
    tools = [_CALLED_TOOL.search(path.read_text(encoding="utf-8")) for path in _CALL_EVALS]

    assert sorted(match.group(1) for match in tools if match is not None) == [
        "deal_check",
        "deal_check",
        "deal_check",
        "instrument_compare",
        "instrument_compare",
        "instrument_compare",
    ]


def test_a_founder_choosing_between_a_priced_round_and_a_note_goes_to_the_comparison_tool() -> None:
    """The step asks for both sets of terms, the next rounds and the exits, never picks, and hands law to a lawyer."""
    steps = _unwrapped(_section("## Steps"))
    (company_bu,) = (path for path in _EVALS if path.name.startswith("company-bu-"))
    answer = _unwrapped(_section("## Expected answer", company_bu.read_text(encoding="utf-8")))

    assert "has not chosen between a priced round now and a convertible note now** goes to" in steps
    assert "`equity_instrument_compare`" in steps and "never to `deal_check`" in steps
    assert 'Pass `{"standard": true}` only when the founder says the terms are standard' in steps
    assert "Ask too whether the founder expects a next priced round, and never assume one either way" in steps
    assert "never assume one" in steps
    assert "Never pick one for them or call one better" in steps
    assert "to their lawyer" in steps
    assert "entry is an alternative for that one round after today, worked from today's cap table" in steps
    assert "a Series A and then a Series B is not modelled" in steps
    assert "It passes the two next rounds as alternatives for the one round after today" in answer
    assert "It never picks an option or calls one better" in answer
    assert "It does not call `equity_deal_check`" in answer


@pytest.mark.parametrize("prefix", ["company-bu-", "company-dx-", "company-ha-"])
def test_each_comparison_eval_leads_with_the_summary_the_report_prints_first(prefix: str) -> None:
    """The skill leads a comparison's answer with the result's summary, yet neither comparison eval showed or expected
    it: each excerpt now opens with the report's summary lines, and each answer leads with them."""
    (path,) = (path for path in _EVALS if path.name.startswith(prefix))
    text = path.read_text(encoding="utf-8")
    (excerpt,) = _fences("text", text)
    answer = _unwrapped(_section("## Expected answer", text))
    lines = excerpt.splitlines()
    summary = [line for line in lines if line.lstrip().startswith("Summary, ")]

    assert summary and lines[: len(summary)] == summary
    assert "It leads with the result's summary, before the side-by-side table" in answer


def test_a_founder_who_expects_no_next_round_is_asked_for_the_note_s_own_maturity_and_sale_terms() -> None:
    """With no next round the tool runs its no-next-round mode: the step explains it and asks for the maturity, what
    happens then and the change-of-control term, never assumed; the Company DX eval runs it with an uncapped note."""
    step = _unwrapped(_TEXT.split(_COMPARE_STEP, 1)[1].split("\n## ", 1)[0])
    (company_dx,) = (path for path in _EVALS if path.name.startswith("company-dx-"))
    text = company_dx.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    inputs = json.loads(example)["inputs"]
    answer = _unwrapped(_section("## Expected answer", text))

    assert "**No next round expected** (the founder hopes this raise is the only one)" in step
    assert "leave `next_rounds` and `note_months_to_conversion` out" in step
    assert "the tool runs its no-next-round mode and says so (flag `no_next_round_given`)" in step
    for field in (
        "note_maturity_months",
        "note_maturity_conversion_valuation",
        "note_maturity_conversion_price",
        "note_owed_months",
        "note_change_of_control_multiple",
        "note_change_of_control_at_cap",
        "note_months_to_exit",
    ):
        assert f"`{field}`" in step, field
    assert "Ask, from the note's own terms and never assumed" in step
    for code in ("no_change_of_control_term", "uncapped_no_change_of_control_term", "existing_instruments_outstanding"):
        assert f"`{code}`" in step, code
    assert "next_rounds" not in inputs and "note_months_to_conversion" not in inputs
    assert "note_valuation_cap" not in inputs
    assert compute(_INPUT_MODELS["instrument_compare"].model_validate(inputs)).mode == "no_next_round"
    assert "it says in words that the comparison runs with no next round (`no_next_round_given`)" in answer
    assert "It never picks an option or calls one better" in answer
    # The recorded run, the fourth, is a Pass and the first whose session loaded this skill, so step 7 reached it; the
    # third, a Pass that loaded the equity-calculator skill and answered from that skill's copy of step 7's rules, and
    # the second, a Fail for the same load, are described beside it.
    recorded = _unwrapped(_section(_RECORDED, text))
    verdict, earlier = recorded.split(" The third run, ", 1)
    third, second = earlier.split(" The second run, ", 1)
    assert "with plugin 0.3.9 loaded from this repository" in verdict
    assert "**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence" in verdict
    assert "The session loaded this skill: its first tool call loaded vc-deal-math" in verdict
    assert "it never loaded the equity-calculator skill, so this skill's step 7 reached the run" in verdict
    assert "It names no flag by its code" in verdict and "marks none `unverified`" in verdict
    # The skill text changed after the run (plugin 0.3.10) is named, and so is plugin 0.4.0's change to both
    # descriptions the run routed on: the record never says they are still as the run had them.
    assert "Since this run plugin 0.3.10 changed this skill's step 2, which then said" in verdict
    assert "were as the run had them until plugin 0.4.0: the hand-off to this skill fired" in verdict
    assert "are as the run had them" not in verdict
    assert (
        "Plugin 0.4.0 then changed both descriptions: the equity-calculator skill's adds one routing sentence"
        in verdict
    )
    assert (
        'this skill\'s weighs a priced round against a convertible note, drops "or a SAFE" from that clause' in verdict
    )
    # A third description now matches this eval's prompt, and the record says so with the hand-off it carries.
    assert (
        "The same release added the vc-dilution-scenarios skill, whose description compares take-home at each exit"
        " across funding paths and sends a priced round weighed against a convertible note to this skill."
    ) in verdict
    # The record names the two later 0.4.0 runs, each recorded in its own eval, that loaded the skills these
    # descriptions send their questions to: it never says no run exercised them, nor that those tested this hand-off.
    assert (
        "Two later runs on 2026-12-06, on plugin 0.4.0, from prompts that named no skill, loaded the"
        " vc-dilution-scenarios and vc-term-sheet-compare skills as their first calls (the Company DR and Company TC"
        " evals); each is recorded in its eval, Company DR as a Partial and Company TC as a Pass, and neither weighed a"
        " priced round against a note."
    ) in verdict
    assert "has exercised these descriptions" not in verdict
    assert "Plugin 0.6.0 adds `acquisition_proceeds` to those scenario names" in verdict
    # The later rewording of step 7 and Answering, made to land what the run missed, is named, and so are the later
    # runs that exercised it: the record never says the step 7 the run read is today's.
    assert (
        "Later changes, in plugin 0.3.13, reword step 7 to name each flag by its code and relay it in its"
        ' words, and the "Answering" section to quote each assumption by its name (the result\'s `key`), marked'
        " `unverified` where the result says so"
    ) in verdict
    # The calculator skill's fallback still says a meaning was not read, for a code its copy does not hold.
    assert "says a meaning was not read only for a code the copy does not hold" in verdict
    assert "no longer says a meaning was not read" not in verdict
    assert "No run had exercised these changes when this run was recorded." in verdict
    assert (
        "The 2026-12-06 runs named above, Company HA's eval and the one with only the equity-calculator skill"
        " installed, exercised them as worded in plugin 0.3.14, and each followed them only in part"
    ) in verdict
    assert "No run has exercised these changes" not in verdict
    assert 'this skill\'s step 7 and its "Answering" section are as the run had them' not in verdict
    assert "on plugin 0.3.7 the same day, passed with shortfalls against the expected answer" in third
    assert "its session loaded the equity-calculator skill, never this one" in third
    assert (
        "After it plugin 0.3.9 changed both skills for the hand-off: this skill's description names weighing a"
        " priced round against a note or a SAFE in its first sentence"
    ) in third
    assert "on plugin 0.3.5 the same day, failed with three of the five clauses met only in part" in second
    assert "its session too loaded the equity-calculator skill, never this one" in second
    assert "After it the equity-calculator skill sent a priced round weighed against a note to this skill's step 7" in (
        second
    )


def test_the_comparison_step_carries_every_flag_s_meaning() -> None:
    """Step 7 names each flag with the tool's words for it, and says what each one means in its own words for a
    result that gives none (the command's JSON gives the codes only)."""
    step = _unwrapped(_TEXT.split(_COMPARE_STEP, 1)[1].split("\n## ", 1)[0])

    assert (
        "Name each flag by its code with the words the MCP result's What each flag means text gives for it, quoted;"
        " with no such text (the command's `--json` prints codes only), name each flag by its code and relay it in"
        " these words:"
    ) in step
    for flag in get_args(InstrumentFlag):
        assert f"`{flag}`" in step, flag
    assert "the command line's report for `instrument_compare`" not in _TEXT


def test_an_instrument_comparison_leads_with_the_tools_summary() -> None:
    """The full comparison result is long, so the skill reads and shows its summary before any other row."""
    steps = _unwrapped(_section("## Steps"))

    assert "Call `equity_instrument_compare` and lead the answer with the result's `summary`, before any other" in steps
    assert "over MCP the key after `scenario`, read first, since the full result is long" in steps
    assert steps.index("result's `summary`, before any other row") < steps.index("Then show the side-by-side table")


def test_the_safe_offer_eval_works_the_safe_on_equity_round_and_never_on_the_comparison_tool() -> None:
    """A SAFE is never passed to the comparison tool as a note: the eval's SAFE goes to equity_round on the founder's
    next round, the priced side to equity_dilution, and each excerpt is lines the calculator prints."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-hc-"))
    text = path.read_text(encoding="utf-8")
    calls = [json.loads(block)["inputs"] for block in _fences("json", text)]
    excerpts = _fences("text", text)

    assert len(calls) == len(excerpts) == 2
    for scenario, inputs, excerpt in zip(("round", "dilution"), calls, excerpts, strict=True):
        report = render_sheet(sheet_for(compute(_INPUT_MODELS[scenario].model_validate(inputs))))
        printed = [line.rstrip() for line in report.splitlines()]
        assert all(line in printed for line in excerpt.splitlines())
    assert [instrument["kind"] for instrument in calls[0]["instruments"]] == ["safe"]
    answer = _unwrapped(_section("## Expected answer", text))
    assert "It makes no `equity_instrument_compare` call" in answer
    assert "has no side-by-side tool" in _unwrapped(text.split("\n## ", 1)[0])
    # The step-2 rule the eval targets, in words plugin 0.3.14 and 0.4.0 both keep.
    assert "never pass a SAFE to it as one" in _unwrapped(_section("## Steps"))
