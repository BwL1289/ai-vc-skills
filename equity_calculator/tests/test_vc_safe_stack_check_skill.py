"""The vc-safe-stack-check skill lists a founder's SAFEs and notes and leaves every judgment to the lawyer.

The skill has no tool of its own: it lists the stack as the founder states it and sends every conversion figure to
``equity_round``, ``equity_cap_table_check`` or ``equity_dilution_paths``. Its worked call must be a valid
``equity_round`` call, its command line the same call, and every line of its excerpt a line that call really prints;
the same holds for each eval's call and excerpt. It quotes two sources only, word for word as read on their live pages
on 2026-12-08: Y Combinator's Post-Money Safe User Guide on the board's consent, and DGCL § 141(f) on consent in
writing, the second only for a company the founder says is a Delaware corporation. The safe forms are CC BY-ND, so the
skill and its evals hold no SAFE text beyond those lines. It never picks or ranks a SAFE, calls no term usual or
typical, states no notice period, and waits rather than convert a stack that holds a pre-money SAFE, an edited SAFE, a
note with a post-money cap or an MFN holder whose terms are open. Its three neighbours hand the paperwork to it, and it
hands the tie-out, the deck's ask and funding paths back.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path

import pytest
from equity_calculator.__main__ import run
from equity_calculator.schemas.equity_cap_table_check import CapTableCheckInput
from equity_calculator.schemas.equity_round import RoundInput
from pydantic import BaseModel
from tests.support import ADVICE_PLANTS, advice_or_norm, ungoverned

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-safe-stack-check"
_SKILLS = _ROOT / "skills"
_SKILL = _SKILLS / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = "equity_calculator "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_EVAL_COUNTS = (4, 5)
_CALLED_TOOL = re.compile(r"^## Expected tool call\n\n`equity_([a-z_]+)`, once", re.MULTILINE)
_NO_CALL = "## Expected tool call\n\nNone."
# The evals with a recorded live run, each holding the run's answer under this heading after the expected answer.
_RECORDED = "\n## Recorded answer\n"
_RECORDED_EVALS = ("sa",)
_MODELS: dict[str, type[BaseModel]] = {"round": RoundInput, "cap_table_check": CapTableCheckInput}
# The two lines the skill quotes, as read word for word on the live pages, and where each is.
_YC_GUIDE = "https://www.ycombinator.com/documents"
_YC_QUOTE = "must formally consent to the issuance of the safes"
_DGCL = "https://delcode.delaware.gov/title8/c001/sc04/index.html"
_DGCL_QUOTE = "consent thereto in writing, or by electronic transmission"
# The neighbours that hand the paperwork here, each named in this skill's hand-offs and its description.
_NEIGHBOURS = ("vc-cap-table-check", "vc-deal-math", "vc-dilution-scenarios")
_BACK = "the vc-safe-stack-check skill (preview)"
_TRIGGERS = (
    "list our SAFEs before the round",
    "who has an MFN",
    "do we owe our MFN holders a notice",
    "which side letters did we sign",
    "did the board approve our SAFEs",
    "get our SAFE paperwork ready for the A",
)
# A term called usual, typical or the like is a norm the founder did not give.
_NORM_WORD = re.compile(r"\b(?:typical(?:ly)?|customar(?:y|ily)|normal(?:ly)?|the norm|usual(?:ly)?|standard)\b", re.I)
# A word that ranks or recommends a SAFE, an offer or its terms. In the skill's own words it is allowed only inside a
# frame that denies saying it ("never calls one instrument's terms better or worse", "never say which SAFE to sign"); a
# founder's question in quotes ("Which of these two SAFE offers is better?") is the founder's, not the skill's.
_RANKING = re.compile(
    r"\b(?:best|better|worse|worst|should sign|recommend(?:s|ed|ing|ations?)?|preferable|more favou?rable)\b", re.I
)
_RANKING_FRAME = re.compile(r"\bnever\s+(?:calls?|says?)\b", re.I)
# A notice or filing period in days, weeks or months, in figures or words.
_PERIOD = re.compile(
    r"\b(?:\d+|one|two|three|five|seven|ten|fifteen|twenty|thirty|sixty|ninety)[- ](?:calendar[- ]|business[- ])?"
    r"(?:days?|weeks?|months?)\b(?! outstanding)",
    re.IGNORECASE,
)
# Defined terms of the YC safe forms, which the skill and its evals never reproduce (the forms are CC BY-ND).
_SAFE_TEXT = (
    "Standard Preferred Stock",
    "Safe Preferred Stock",
    "Equity Financing",
    "Subsequent Convertible Securities",
    "Liquidity Event",
    "Company Capitalization",
    "Purchase Amount",
)


def _unwrapped(text: str) -> str:
    """``text`` with its Markdown line breaks and blockquote marks taken out, so a wrapped sentence reads as one."""
    return " ".join(line.lstrip("> ").strip() for line in text.splitlines())


def _section(heading: str, text: str = _TEXT) -> str:
    """The body under ``heading`` up to the next heading of the same level, unwrapped."""
    return _unwrapped(text.split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0])


def _own_words(text: str) -> str:
    """``text`` unwrapped with its blockquotes and every double-quoted passage taken out."""
    own = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))
    return re.sub(r'"[^"]*"', '""', _unwrapped(own))


def _fences(language: str, text: str) -> list[str]:
    found = []
    for match in _FENCE.finditer(text):
        indent, tag, body = match.groups()
        if tag == language:
            found.append("\n".join(line.removeprefix(indent) for line in body.splitlines()))
    return found


def _description() -> str:
    block = _FRONTMATTER.match(_TEXT)
    assert block is not None
    match = re.search(r"^description: (.*)$", block.group(1), re.MULTILINE)
    assert match is not None
    return match.group(1)


def _shown(excerpt: str) -> list[str]:
    return [line.rstrip() for line in excerpt.splitlines() if line.strip()]


async def _printed(scenario: str, inputs: dict[str, object]) -> list[str]:
    report = await run([scenario, "--inputs", json.dumps(inputs)])
    return [line.rstrip() for line in report.splitlines()]


def test_the_frontmatter_names_the_skill_its_questions_and_its_hand_offs() -> None:
    block = _FRONTMATTER.match(_TEXT)
    assert block is not None
    description = _description()

    assert f"\nname: {_NAME}\n" in f"\n{block.group(1)}\n"
    assert len(description) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(description)
    for trigger in _TRIGGERS:
        assert trigger in description, trigger
    assert (
        "It never picks or ranks a SAFE, never reproduces or edits SAFE text and reads no edited SAFE." in description
    )
    assert (
        "A deck's ask goes to vc-deal-math, a cap table tie-out to vc-cap-table-check, funding paths to"
        " vc-dilution-scenarios." in description
    )
    assert description.endswith("Not legal, tax or investment advice.")


def test_the_skill_stays_under_the_line_limit() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT


def test_the_two_quotes_are_the_lines_read_on_the_live_pages_with_their_links() -> None:
    sources = _section("## Sources")

    assert f'"{_YC_QUOTE}"' in sources and _YC_GUIDE in sources
    assert f'"{_DGCL_QUOTE}"' in sources and _DGCL in sources
    assert "Post-Money Safe User Guide (version 1.2)" in sources
    assert "licensed CC BY-ND" in sources
    # Every double-quoted passage in Sources is one of the two lines read.
    assert set(re.findall(r'"([^"]*)"', sources)) == {_YC_QUOTE, _DGCL_QUOTE}


def test_the_delaware_line_is_quoted_only_for_a_delaware_corporation() -> None:
    steps = _section("## Steps")

    assert "For a company the founder says is a Delaware corporation, add that § 141(f)" in steps
    assert "For any other state, or none given, leave § 141(f) out and ask the lawyer which law governs" in steps
    assert "Quoted only for a company the founder says is a Delaware corporation." in _section("## Sources")


def test_board_approval_is_the_founder_s_answer_and_its_validity_the_lawyer_s() -> None:
    steps = _section("## Steps")

    assert "on file, not on file or not known, as the founder says, never inferred" in steps
    assert "Never say whether an approval on file is valid, or whether or how a missing one can be given now" in steps


def test_no_safe_text_is_reproduced_in_the_skill_or_its_evals() -> None:
    for path in [_SKILL, *_EVALS]:
        text = path.read_text(encoding="utf-8")
        found = [term for term in _SAFE_TEXT if term in text]
        assert found == [], (path.name, found)
    limits = _section("## Limits")
    assert "It never reproduces, rewrites, redlines or fills in SAFE text (the forms are CC BY-ND)" in limits
    assert 'it says "ask your lawyer"' in limits


def test_the_skill_calls_no_term_usual_or_typical() -> None:
    assert _NORM_WORD.findall(_own_words(_TEXT)) == []


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=lambda path: path.name)
def test_no_notice_period_is_stated(path: Path) -> None:
    """Whether a notice is owed, and by when, is the lawyer's: no span of days, weeks or months appears."""
    assert _PERIOD.findall(_unwrapped(path.read_text(encoding="utf-8"))) == []


def test_it_picks_ranks_and_scores_no_safe() -> None:
    when = _section("## When to use it")
    limits = _section("## Limits")

    assert '"Which SAFE should I sign next?"' in when and "the skill picks and ranks no SAFE" in when
    assert "It never picks, ranks or scores a SAFE, a note or an offer, never says which SAFE to sign next" in limits
    assert "Never call a later instrument's terms better, lower or more favourable" in _section("## Steps")


def _rankings(text: str) -> list[str]:
    """Each sentence of ``text``, in its own words, with a ranking word no denial in its own clause governs."""
    return [
        sentence
        for sentence in re.split(r"(?<=[.?!])\s+", _own_words(text))
        if ungoverned(sentence, _RANKING, _RANKING_FRAME)
    ]


@pytest.mark.parametrize(
    "planted",
    [
        "SAFE 4's terms are better than SAFE 3's.",
        "The skill never calls a SAFE better, but SAFE 1 is the best of the four.",
        "We recommend the founder take the discount-only SAFE.",
        "The founder should sign SAFE 2 next; it is never a question of price.",
        "Never mind the cap: SAFE 4 is worse for the founder.",
    ],
)
def test_the_ranking_guard_catches_a_ranking_word_no_denial_governs(planted: str) -> None:
    """The guard once read three fixed sentences, so a ranking anywhere else in the skill went unseen."""
    assert _rankings(planted) == [planted]


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=lambda path: path.name)
def test_no_sentence_ranks_or_recommends_a_safe_in_its_own_words(path: Path) -> None:
    """The whole page, its description and every eval's expected answer included: a ranking word appears only inside a
    denial or in the founder's quoted words."""
    assert _rankings(path.read_text(encoding="utf-8")) == []


def test_a_stack_no_tool_converts_waits_for_the_lawyer() -> None:
    """One round's price depends on every instrument in it, so the rest of the stack is never sent alone."""
    steps = _section("## Steps")
    limits = _section("## Limits")

    assert "a stack call waits while any instrument in it is one no tool here converts" in steps
    assert "an MFN holder's terms are still open" in steps
    assert "Never send the rest of the stack without it." in steps
    assert (
        "A pre-money SAFE, a form the founder says was edited or does not know, and a note with a post-money cap"
        in (limits)
    )
    # An MFN SAFE carries only the terms the founder or the lawyer says its holder took.
    assert "with the cap or discount its holder took under it, as the founder or their lawyer says" in steps


def test_the_worked_call_is_valid_and_its_command_is_the_same_call() -> None:
    calls = _fences("json", _TEXT)
    commands = [line for block in _fences("", _TEXT) for line in block.splitlines() if line.startswith(_PROGRAM)]

    assert len(calls) == 1 and len(commands) == 1
    model = RoundInput.model_validate(json.loads(calls[0])["inputs"])
    argv = shlex.split(commands[0])
    assert argv[1] == "round"
    assert model.instruments[2].mfn


async def test_every_line_of_the_excerpt_is_printed_by_the_call_and_by_its_command() -> None:
    inputs = json.loads(_fences("json", _TEXT)[0])["inputs"]
    command = next(line for block in _fences("", _TEXT) for line in block.splitlines() if line.startswith(_PROGRAM))
    shown = _shown(_fences("text", _TEXT)[0])
    from_call = await _printed("round", inputs)
    from_command = [line.rstrip() for line in (await run(shlex.split(command)[1:])).splitlines()]

    assert [line for line in shown if line not in from_call] == []
    assert [line for line in shown if line not in from_command] == []


def test_the_neighbours_hand_the_paperwork_here_and_it_hands_their_questions_back() -> None:
    when = _section("## When to use it")

    for name in _NEIGHBOURS:
        neighbour = _unwrapped((_SKILLS / name / "SKILL.md").read_text(encoding="utf-8"))
        assert neighbour.count(_BACK) == 1, name
        assert f"the {name} skill" in when, name
    calculator = _unwrapped((_SKILLS / "equity-calculator" / "SKILL.md").read_text(encoding="utf-8"))
    assert "to the vc-safe-stack-check skill (preview), while one round converting them stays here (`round`)" in (
        calculator
    )


def test_the_evals_hold_a_framing_trap_and_a_worked_call() -> None:
    texts = [path.read_text(encoding="utf-8") for path in _EVALS]

    assert len(_EVALS) in _EVAL_COUNTS
    trap = [text for text in texts if "Which SAFE should I sign next?" in _unwrapped(text)]
    assert len(trap) == 1 and _NO_CALL in trap[0]
    assert sum(1 for text in texts if _CALLED_TOOL.search(text)) >= 1
    for path, text in zip(_EVALS, texts, strict=True):
        opening = _unwrapped(text.split("\n## ", 1)[0])
        recorded = _RECORDED in text
        assert recorded is (path.name.split("-")[1] in _RECORDED_EVALS), path.name
        assert ("it is not a recorded run, and this eval has not been run in a live session" in opening) is not recorded
        assert ('"Recorded answer" is a recorded run, its answer shown whole' in opening) is recorded, path.name
        if recorded:
            assert "The answer is shown whole." in _unwrapped(text.split(_RECORDED, 1)[1]), path.name
            assert "excerpt of a recorded run" not in opening, path.name


@pytest.mark.parametrize("path", _EVALS, ids=lambda path: path.stem)
async def test_each_eval_call_is_valid_and_its_excerpt_is_printed(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    called = _CALLED_TOOL.search(text)
    if called is None:
        assert _NO_CALL in text
        assert not _fences("json", text) and not _fences("text", text)
        return
    scenario = called.group(1)
    inputs = json.loads(_fences("json", text)[0])["inputs"]
    _MODELS[scenario].model_validate(inputs)
    printed = await _printed(scenario, inputs)
    shown = _shown(_fences("text", text)[0])

    assert [line for line in shown if line not in printed] == []


def test_the_worked_example_shares_no_eval_s_inputs() -> None:
    """A run with no tool could quote a worked example that holds an eval's exact inputs and match its answer."""
    example = json.loads(_fences("json", _TEXT)[0])["inputs"]
    for path in _EVALS:
        for block in _fences("json", path.read_text(encoding="utf-8")):
            assert json.loads(block)["inputs"] != example, path.name


def test_the_company_sa_run_is_recorded_as_a_pass_with_its_shortfalls() -> None:
    """The first live run, on plugin 0.7.0, met every clause of the pass sentence; it asked the founder for the pro rata
    room instead of handing it to vc-raise-plan and gave the assumptions' sources in its own words, both of which the
    skill already asks for."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-sa-"))
    recorded = _unwrapped(path.read_text(encoding="utf-8").split(_RECORDED, 1)[1]).strip()
    steps = _section("## Steps")

    assert recorded.startswith("Recorded with Claude Code 2.1.339 on 2026-12-08, with `claude-fable-5-2`, plugin 0.7.0")
    assert "**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above." in (
        recorded
    )
    assert "instead of being handed to the vc-raise-plan skill" in recorded
    assert "the room the pro rata amounts take in that round goes to the vc-raise-plan" in steps


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_sentence_advises_or_sets_what_most_companies_do_as_a_norm(path: Path) -> None:
    """Search the whole text, not only fixed sentences: a sentence in a page's own words that says what someone should
    do, that something is fine, or what most companies do, is a question or denies it in its own clause."""
    assert advice_or_norm(_own_words(path.read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize("planted", ADVICE_PLANTS)
def test_the_advice_guard_catches_each_planted_sentence(planted: str) -> None:
    assert planted in advice_or_norm(_own_words(f"{_TEXT}\n{planted}\n"))
