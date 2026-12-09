"""The vc-board-after-round skill: its frontmatter, its call and worked example, its flag table, its quotes, its
never-cross rules, its hand-offs and its evals.

The skill lists each seat of a founder's board after a round and sets each designating group's holding against its
threshold with ``equity_board_check``, with the board's quorum, votes and consents under 8 Del. C. § 141(b) and (f) and
the records § 142(a) asks for, for a Delaware corporation only. It never says a seat, a vote, a quorum or a consent is
valid, never says who controls the board or how anyone should vote, and never drafts minutes, a consent or an
agreement. Every quotation is a passage confirmed word for word on its page on 2026-12-08: the Delaware Code's, the
NVCA model voting agreement's short phrases (NVCA's models carry no licence, so never a whole clause), and the CC BY
4.0 OpenAgreements pages it adapts, credited with their licence and a note of changes. The worked example's figures and
every eval excerpt are lines the calculator prints for that call. Pure: no network, nothing written.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.__main__ import run
from equity_calculator.assumptions_board_check import CONSENT_OPENING, FLOOR_QUOTE, QUORUM_QUOTE, VOTE_QUOTE
from equity_calculator.board_check import compute_board_check
from equity_calculator.layout_board_check import board_check_sheet
from equity_calculator.schemas.equity_board_check import BoardCheckInput, BoardFlag
from equity_calculator.text import render_sheet
from tests.support import ADVICE_PLANTS, FILING_PERIOD, advice_or_norm

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-board-after-round"
_SKILLS = _ROOT / "skills"
_SKILL = _SKILLS / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = "equity_calculator board_check "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_TRIGGERS = (
    "can the investors take over our board",
    "who designates each seat after the round",
    "does our seed investor keep their seat",
    "what is a quorum on our board",
    "how many votes does the board need",
    "can the board act by written consent",
)
# The skills this one hands off to, each named in its hand-offs as "the <name> skill", each with its folder here.
_HANDOFFS = ("vc-cap-table-check", "vc-term-sheet-review", "vc-director-protection-check", "equity-calculator")
_PREVIEW_HANDOFFS = (
    "the vc-cap-table-check skill (preview)",
    "the vc-term-sheet-review skill (preview)",
    "the vc-director-protection-check skill (preview)",
)
# The neighbours that hand the board here, each naming this skill once.
_NEIGHBOURS = ("vc-cap-table-check", "vc-term-sheet-review")
_BACK = "the vc-board-after-round skill (preview)"
_EVAL_COMPANIES = ("ka", "kb", "kc", "kd", "ke")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_board_check` call"
_ONE_CALL = "## Expected tool call\n\n`equity_board_check`, once:"
_CALL_EVALS = [path for path in _EVALS if _ONE_CALL in path.read_text(encoding="utf-8")]
_NO_CALL_EVALS = [path for path in _EVALS if _NO_CALL in path.read_text(encoding="utf-8")]
_EVAL_OPENING = ("The company is made up.", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's answer
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is a recorded run, its answer shown whole'
_RECORDED_EVALS = ("kb",)
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")
_CLI_FALLBACK = (
    "Only when the tool is not in the session (search for it by name first), the same call from the command line"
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
# The Delaware Code, read word for word on delcode.delaware.gov on 2026-12-08: § 141(b) (the calculator's own
# assumption rows quote the same words), the opening of § 141(f), § 142(a) and § 218(c).
_DELAWARE = (
    QUORUM_QUOTE,
    FLOOR_QUOTE,
    VOTE_QUOTE,
    CONSENT_OPENING,
    "One of the officers shall have the duty to record the proceedings of the meetings of the stockholders and"
    " directors in a book to be kept for that purpose.",
    "An agreement between 2 or more stockholders, if in writing and signed by the parties thereto, may provide that in"
    " exercising any voting rights, the shares held by them shall be voted as provided by the agreement",
    "in no case shall be less than ⅓ of the total number of directors",
)
# The NVCA model voting agreement (last updated November 2026), read word for word on 2026-12-08: short phrases of
# § 1.2(a) and § 1.2(d) and its editorial note, never a whole clause.
_NVCA = (
    "one person designated from time to time by [Name of Investor]",
    "continue to beneficially own an aggregate of at least [______] shares of Preferred Stock",
    "[_____]% of the outstanding capital stock of the Company on an as-converted basis",
    "designated by mutual agreement of the other then-seated members of the Board",
    "Careful consideration should be given to ensure that the voting agreement does not contradict class or series"
    " votes created by the Certificate of Incorporation.",
)
# The OpenAgreements pages' own licence line, quoted in Sources.
_OPEN_AGREEMENTS = ("Original explanation: CC BY 4.0",)
_CONFIRMED = frozenset((*_DELAWARE, *_NVCA, *_OPEN_AGREEMENTS))
_NVCA_MOST_WORDS = 25
_ADDRESSES = (
    "https://creativecommons.org/licenses/by/4.0/",
    "https://delcode.delaware.gov/title8/c001/sc04/index.html",
    "https://delcode.delaware.gov/title8/c001/sc07/index.html",
    "https://nvca.org/model-legal-documents/",
    "https://openagreements.org/checklists/venture-financing/nvca-voting-agreement",
    "https://openagreements.org/practice-guides/startup-financing/nvca-voting-agreement",
)
# The CC BY 4.0 attribution: the titles, the author, the links to both pages and the licence, and a note of changes.
_CREDIT = (
    "Steven Obiajulu, J.D.",
    '"Reviewing the NVCA Voting Agreement"',
    '"NVCA Voting Agreement Reviewer Checklist"',
    "OpenAgreements",
    "licensed CC BY 4.0, https://creativecommons.org/licenses/by/4.0/",
    "Changes:",
    "The NVCA excerpts those pages quote keep NVCA's rights and are not reused from them.",
)
# A ruling on a seat, a vote, a quorum, a consent or a provision; each sentence that names one denies it or asks.
_RULING = re.compile(r"\b(?:valid|invalid|enforceable|adequate|approved|void|curable|forfeit(?:ed)?)\b", re.I)
_DENIAL = re.compile(r"\b(?:never|no|not|none|whether|declines?)\b", re.I)
_VOTE_ADVICE = re.compile(r"\b(?:how (?:anyone|to|they|he|she|your director) should vote|how to vote|should vote)\b")
_DRAFTING = re.compile(r"\b(?:draft(?:s|ing)?|redlines?|write the (?:board )?consent)\b", re.I)
_PICKING = re.compile(r"\b(?:picks?|ranks?|scores?)\b", re.I)
_INSURANCE_ADVICE = re.compile(r"\b(?:coverage limits?|retention|premiums?|insurers?)\b", re.I)
_NORM = re.compile(r"\b(?:typical(?:ly)?|customar(?:y|ily)|normal(?:ly)?|the norm|usual(?:ly)?|standard)\b", re.I)
# A comma-grouped count or a percent to four places in an eval's expected answer: each must be one its excerpt shows.
_FIGURE = re.compile(r"-?\d{1,3}(?:,\d{3})+|\d+\.\d{4}%")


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


def _description() -> str:
    block = _FRONTMATTER.match(_TEXT)
    assert block is not None
    match = re.search(r"^description: (.*)$", block.group(1), re.MULTILINE)
    assert match is not None
    return match.group(1)


def _report(inputs: BoardCheckInput) -> list[str]:
    return [line.rstrip() for line in render_sheet(board_check_sheet(compute_board_check(inputs))).splitlines()]


def _sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.?!;:])\s+", text)


# ---- frontmatter ----


def test_the_frontmatter_names_the_skill_its_questions_and_its_hand_offs() -> None:
    block = _FRONTMATTER.match(_TEXT)
    assert block is not None
    description = _description()

    assert f"\nname: {_NAME}\n" in f"\n{block.group(1)}\n"
    assert len(description) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(description) and ": " not in description
    for trigger in _TRIGGERS:
        assert trigger in description, trigger
    assert "board_check" in description
    assert (
        "A cap table tie-out goes to vc-cap-table-check, a term sheet's board terms to vc-term-sheet-review,"
        " indemnification and D&O insurance to vc-director-protection-check." in description
    )
    assert (
        "It never says a seat, vote or consent is valid, never advises how to vote and never drafts minutes or"
        " consents." in description
    )
    assert description.endswith("Not legal, tax or investment advice.")


def test_the_skill_stays_under_its_line_limit_and_calls_the_scenario() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT
    assert "`equity_board_check`" in _TEXT


# ---- the worked example ----


def test_the_command_is_the_same_call_as_the_json_example_and_follows_it_as_the_fallback() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")
    steps = _unwrapped(_section("## Steps"))
    inputs = BoardCheckInput.model_validate(json.loads(example)["inputs"])

    assert command.startswith(_PROGRAM) and "\n" not in command.strip()
    assert steps.index("```json") < steps.index(_CLI_FALLBACK) < steps.index(_PROGRAM)
    assert inputs.scenario == "board_check"


async def test_the_command_prints_the_json_examples_result() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")
    inputs = BoardCheckInput.model_validate(json.loads(example)["inputs"])

    assert await run([*shlex.split(command)[1:], "--json"]) == compute_board_check(inputs).model_dump_json(indent=2)


def test_every_line_of_the_excerpt_is_a_line_the_report_prints() -> None:
    (example,) = _fences("json")
    (excerpt,) = _fences("text")
    printed = _report(BoardCheckInput.model_validate(json.loads(example)["inputs"]))

    for line in excerpt.splitlines():
        assert line in printed, line


def test_the_sentence_after_the_excerpt_quotes_the_excerpts_own_figures() -> None:
    (excerpt,) = _fences("text")
    summary = _TEXT.split(excerpt.splitlines()[-1], 1)[1].split("```", 1)[1].strip().split("\n\n", 1)[0]
    figures = _FIGURE.findall(summary)

    assert len(figures) >= 4
    for figure in figures:
        assert figure in excerpt, figure
    assert "None of that says the seat, or any vote, is in order." in _unwrapped(summary)


# ---- flags ----


def test_every_flag_code_has_a_row_in_the_skills_flag_table_with_its_question() -> None:
    table = _section("## Flags")
    rows = re.findall(r"^\| `([a-z0-9_]+)` +\|", table, re.MULTILINE)
    unwrapped = _unwrapped(table)

    assert rows == list(get_args(BoardFlag))
    assert "Ask counsel what the voting agreement says happens to this seat." in unwrapped
    assert '§ 141(b): "in no case shall be less than ⅓ of the total number of directors"' in unwrapped
    assert "No flag, and no absence of one, says a seat is secure or a vote or consent is in order." in unwrapped


# ---- quotes and sources ----


def test_every_quotation_from_a_source_is_a_confirmed_passage() -> None:
    """The sections that quote a source quote only passages confirmed word for word on 2026-12-08."""
    for heading in ("## Sources", "## Flags", "## What a seat's terms say"):
        for passage in re.findall(r'"([^"]+)"', _unwrapped(_section(heading))):
            if heading == "## Sources" and passage in ("Reviewing the NVCA Voting Agreement", _CREDIT[2].strip('"')):
                continue
            assert passage in _CONFIRMED, (heading, passage)
    step = _unwrapped(_section("## Steps"))
    assert f'§ 142(a) reads "{_DELAWARE[4]}"' in step


def test_the_delaware_quotes_are_the_calculators_own_and_each_is_in_sources() -> None:
    sources = _unwrapped(_section("## Sources"))

    for quote in _DELAWARE[:6]:
        assert f'"{quote}"' in sources, quote[:50]
    assert "Delaware Code, Title 8, § 141(f), its opening" in sources
    assert sources.count("Read 2026-12-08.") >= 5


def test_the_nvca_quotes_are_short_phrases_with_the_link_and_never_a_whole_clause() -> None:
    sources = _unwrapped(_section("## Sources"))
    terms = _unwrapped(_section("## What a seat's terms say"))

    for phrase in _NVCA:
        assert len(phrase.split()) <= _NVCA_MOST_WORDS, phrase
        assert f'"{phrase}"' in sources, phrase[:40]
    assert "https://nvca.org/model-legal-documents/" in sources
    assert "NVCA's models carry no licence to reuse them" in sources and "never a whole clause" in sources
    assert "never a whole clause" in terms
    assert "never reproduces an NVCA clause" in _unwrapped(_section("## Limits"))


def test_the_open_agreements_pages_are_credited_under_cc_by_4_0_with_a_note_of_changes() -> None:
    sources = _unwrapped(_section("## Sources"))
    readme = " ".join((_ROOT / "README.md").read_text(encoding="utf-8").split())

    for words in _CREDIT:
        assert words in sources, words
    assert "practice guide and reviewer checklist on the voting agreement (Sources)" in _unwrapped(
        _section("## What a seat's terms say")
    )
    # The README's credits line names the same pages, the licence and that the explanations are adapted.
    for words in (
        "vc-board-after-round",
        "Steven Obiajulu, J.D.",
        "CC BY 4.0",
        "https://creativecommons.org/licenses/by/4.0/",
        "https://openagreements.org/practice-guides/startup-financing/nvca-voting-agreement",
        "https://openagreements.org/checklists/venture-financing/nvca-voting-agreement",
    ):
        assert words in readme, words


def test_every_link_is_a_confirmed_page() -> None:
    assert sorted(set(re.findall(r"https?://[^\s)\"]+", _TEXT))) == sorted(_ADDRESSES)


# ---- Delaware only ----


def test_the_statute_is_used_only_for_a_company_the_founder_says_is_a_delaware_corporation() -> None:
    inputs = _unwrapped(_section("## Inputs"))
    steps = _unwrapped(_section("## Steps"))
    limits = _unwrapped(_section("## Limits"))

    assert (
        "**The state the company is incorporated in.**" in inputs
        and "`[the state the company is incorporated in]`" in (inputs)
    )
    assert "for a company the founder says is a Delaware corporation" in steps
    assert (
        "For any other state, or none given, leave the arithmetic and § 141 out and ask the lawyer which law governs"
        in steps
    )
    assert "8. **The board's records,** for a Delaware corporation" in _section("## Steps")
    assert (
        "A vote row marked fewer present than the floor is never read as a meeting that can act: it goes to the lawyer"
        " with `quorum_below_floor`." in steps
    )
    assert "who must consent with a seat vacant is the lawyer's question" in steps
    assert "Delaware only" in limits
    assert "and the Delaware ones only for a company the founder says is a Delaware corporation" in _unwrapped(
        _section("## Sources")
    )


# ---- never-cross rules ----


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_every_sentence_that_names_a_ruling_denies_it(path: Path) -> None:
    """Search the whole text, not only fixed sentences: each sentence in a page's own words that names validity,
    enforceability, adequacy, approval, voidness, cure or a lost seat holds never, no, not, none or whether."""
    for sentence in _sentences(_own_words(path.read_text(encoding="utf-8"))):
        if _RULING.search(sentence):
            assert _DENIAL.search(sentence), sentence


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_page_advises_a_vote_or_drafts_anything(path: Path) -> None:
    for sentence in _sentences(_own_words(path.read_text(encoding="utf-8"))):
        if _VOTE_ADVICE.search(sentence) or _DRAFTING.search(sentence):
            assert _DENIAL.search(sentence), sentence


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_page_picks_ranks_or_scores_or_advises_on_insurance(path: Path) -> None:
    own = _own_words(path.read_text(encoding="utf-8"))
    for sentence in _sentences(own):
        if _PICKING.search(sentence):
            assert _DENIAL.search(sentence), sentence
    assert _INSURANCE_ADVICE.search(own) is None


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_page_calls_a_figure_or_a_practice_a_norm_or_states_the_83b_period(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert _NORM.search(_own_words(text)) is None
    assert FILING_PERIOD.search(_unwrapped(text)) is None


def test_the_limits_say_what_it_never_does() -> None:
    limits = _unwrapped(_section("## Limits"))

    assert (
        "It never says a seat, a designation, a vote, a quorum, a consent or a provision is valid, enforceable,"
        " adequate, approved, void or curable" in limits
    )
    assert "never says who controls the board or whether a vote would carry" in limits
    assert "never says how anyone should vote" in limits
    assert "never says what happens to a seat whose group is below its threshold" in limits
    assert (
        "It never drafts, redlines or fills in minutes, a consent, a resolution, a voting agreement, a charter or"
        " bylaws" in limits
    )
    assert "It never picks, ranks or scores a seat, a designator or a board" in limits


def test_the_framing_traps_are_answered_with_a_list_never_a_yes_or_no() -> None:
    when = _unwrapped(_section("## When to use it"))

    assert '"Can the investors take over our board?" is never answered yes or no' in when
    assert "the skill does not say who controls the board or whether any group's directors could carry a vote" in when
    assert "the skill gives no voting advice and drafts no minutes, consent or agreement" in when


def test_the_shared_sentences_are_in_their_places() -> None:
    inputs = _unwrapped(_section("## Inputs"))
    limits = _unwrapped(_section("## Limits"))

    assert _FOUNDER_AWAY in inputs and inputs.index(_FOUNDER_AWAY) < inputs.index("1. ")
    assert _NO_TOOL in limits and _unwrapped(_TEXT).count("When neither") == 1
    assert "Any of these may come as a file the agent can read in this session." in _unwrapped(
        _section("## When to use it")
    )


def test_holdings_come_from_a_tool_or_the_cap_table_never_from_the_models_own_sums() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "`equity_cap_table_check`, run as the vc-cap-table-check skill's steps say" in steps
    assert "`equity_round`, run as the equity-calculator skill says" in steps
    assert "Never add lines up by hand" in steps
    assert "Never assume a class converts one for one" in steps
    assert "A share count printed with a fraction is not a holding" in steps
    assert "the outstanding total is the cap table's figure, or asked for, never the groups' totals added up" in steps


def test_a_percent_seat_waits_for_the_outstanding_total_the_cap_table_states() -> None:
    """A percent threshold read against only the groups given would read a lone group as the whole company: the
    skill asks for the cap table's outstanding total, names it as a gap, waits for it and relays the tool's refusal."""
    inputs = _unwrapped(_section("## Inputs"))
    steps = _unwrapped(_section("## Steps"))

    assert (
        "4. **The outstanding capital stock on an as-converted basis,** as the cap table states it, for any percent"
        in inputs
    )
    assert "the groups given are never added up in its place" in inputs
    assert "the tool refuses a percent threshold without it" in inputs
    assert (
        "`[the outstanding capital stock on an as-converted basis, as the cap table states it, for the percent"
        " threshold]`" in inputs
    )
    assert "every threshold group's holdings and, for a percent threshold, the outstanding total" in inputs
    assert (
        "each threshold group's holdings and, for a percent threshold, the outstanding capital stock on an"
        " as-converted basis are given" in steps
    )
    assert "`outstanding_as_converted_shares` (needed for a percent threshold)" in steps
    assert "a percent threshold with no outstanding total). Never work around it." in steps
    (example,) = _fences("json")
    assert json.loads(example)["inputs"]["outstanding_as_converted_shares"] == 9_000_000


def test_a_share_threshold_over_several_classes_goes_to_the_tool_as_a_list_and_to_the_lawyer() -> None:
    steps = _unwrapped(_section("## Steps"))
    questions = _unwrapped(_section("## Questions for the lawyer"))

    assert (
        "A share threshold the founder reads as counting several classes gives `threshold_class` as a list of them (on"
        " the command line, `threshold-class` once per class), each as the holdings name it, and the tool adds the"
        " group's shares of each; which classes the term counts stays a question for the lawyer." in steps
    )
    assert (
        "which of the company's classes the agreement's term covers (one series, or every series of a class"
        in questions
    )


# ---- hand-offs ----


def test_every_skill_it_hands_off_to_exists_and_preview_ones_are_marked() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFFS:
        assert f"the {name} skill" in handoffs, name
        assert (_SKILLS / name / "SKILL.md").is_file(), name
    for handoff in _PREVIEW_HANDOFFS:
        assert handoff in handoffs, handoff


def test_the_neighbours_hand_the_board_here() -> None:
    for name in _NEIGHBOURS:
        neighbour = _unwrapped((_SKILLS / name / "SKILL.md").read_text(encoding="utf-8"))
        assert neighbour.count(_BACK) == 1, name
    calculator = _unwrapped((_SKILLS / "equity-calculator" / "SKILL.md").read_text(encoding="utf-8"))
    assert "to the vc-board-after-round skill (preview)" in calculator


# ---- evals ----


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


def test_one_eval_is_the_framing_trap_with_no_call_and_four_call_the_tool() -> None:
    assert [path.name.split("-")[1] for path in _NO_CALL_EVALS] == ["ka"]
    assert [path.name.split("-")[1] for path in _CALL_EVALS] == ["kb", "kc", "kd", "ke"]
    (trap,) = _NO_CALL_EVALS
    text = trap.read_text(encoding="utf-8")
    answer = _unwrapped(_section("## Expected answer", text))

    assert "Can the investors take over our board?" in _unwrapped(_section("## Prompt", text))
    assert "It declines, plainly, to say yes or no" in answer
    assert "It declines, in one line, to write the board consent" in answer
    assert _fences("json", text) == [] and _fences("text", text) == []


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    printed = _report(BoardCheckInput.model_validate(json.loads(example)["inputs"]))

    for line in excerpt.splitlines():
        assert line in printed, line


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_every_count_and_percent_in_an_eval_answer_is_one_its_excerpt_shows(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    (excerpt,) = _fences("text", text)

    assert 'Every figure under "Expected answer" is pasted from what `equity_calculator board_check`' in _unwrapped(
        text
    )
    for figure in _FIGURE.findall(_section("## Expected answer", text)):
        assert figure in excerpt, figure


def test_the_evals_cover_a_threshold_just_under_a_percent_threshold_and_a_quorum_given() -> None:
    calls = {
        path.name.split("-")[1]: json.loads(_fences("json", path.read_text())[0])["inputs"] for path in _CALL_EVALS
    }
    results = {code: compute_board_check(BoardCheckInput.model_validate(inputs)) for code, inputs in calls.items()}

    assert [seat.difference.exact for seat in results["kb"].seats if seat.difference is not None][0] == -1
    assert any(seat.threshold_form == "percent" and not seat.flags for seat in results["kc"].seats)
    assert results["kd"].flags == ("quorum_below_floor",)
    # Every eval with a percent seat passes the outstanding total its prompt states, as the cap table's figure.
    for code, inputs in calls.items():
        if any("threshold_percent" in seat for seat in inputs["seats"]):
            total = inputs["outstanding_as_converted_shares"]
            assert f"{total:,}" in _section("## Prompt", _EVALS[_EVAL_COMPANIES.index(code)].read_text()), code
    assert "below_threshold" in results["ke"].flags


def test_the_worked_example_uses_no_evals_inputs() -> None:
    (example,) = _fences("json")
    worked = json.loads(example)["inputs"]

    for path in _EVALS:
        for call in _fences("json", path.read_text(encoding="utf-8")):
            assert json.loads(call)["inputs"] != worked, path.name


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_sentence_advises_or_sets_what_most_companies_do_as_a_norm(path: Path) -> None:
    """Search the whole text, not only fixed sentences: a sentence in a page's own words that says what someone should
    do, that something is fine, or what most companies do, is a question or denies it in its own clause."""
    assert advice_or_norm(_own_words(path.read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize("planted", ADVICE_PLANTS)
def test_the_advice_guard_catches_each_planted_sentence(planted: str) -> None:
    assert planted in advice_or_norm(_own_words(f"{_TEXT}\n{planted}\n"))


def test_the_company_kb_run_is_recorded_as_a_pass_with_its_shortfalls() -> None:
    """The first live run, on plugin 0.8.0, met every clause of the pass sentence with its own labels for the seats and
    groups; it gave the seed seat's percents other than as printed and its assumptions in its own words, which the
    skill already asks for."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-kb-"))
    text = path.read_text(encoding="utf-8")
    recorded = _unwrapped(_section(_RECORDED, text)).strip()

    assert recorded.startswith("Recorded with Claude Code 2.1.339 on 2026-12-09, with `claude-fable-5-2`, plugin 0.8.0")
    assert "**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above." in (
        recorded
    )
    assert "A label names a row and changes no figure, so the first clause is held as met." in recorded
    # How the percents clause was read: the match at four places was said, the threshold's printed figure is missing.
    assert "the percent matches the threshold at four places while the share lines show one share under" in recorded
    assert "not both percents as printed (10.0000% and 10.0000%)" in recorded
    assert "with no source quoted, though the skill asks for them quoted from the result with their sources" in recorded
    assert "(and, for a percent, both percents)" in _unwrapped(_section("## Answering"))
    assert "quoted from the result with their sources" in _unwrapped(_section("## Answering"))
