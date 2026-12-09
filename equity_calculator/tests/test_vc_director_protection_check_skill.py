"""The vc-director-protection-check skill sets a founder's four layers of director protection side by side and leaves
every judgment to counsel and the insurance broker.

The skill has no tool of its own and names no calculator tool. From the founder's own documents it lists the charter's
exculpation, the bylaws' indemnification and advancement, the indemnification agreement and the D&O insurance, each
beside the Delaware statute (for a Delaware corporation only) and short lines of the NVCA model indemnification
agreement, and turns each place the layers do not line up into a question. Every passage it quotes was confirmed word
for word on its page on 2026-12-08: the Delaware Code, the NVCA's Fall 2026 model (short lines only: the NVCA's models
carry no open licence), Goodwin's 2008 alert on Levy v. HLI Operating, Cooley's 2022 alert, and Vouch's D&O primer, of
which only the Side definitions are quoted. It adapts OpenAgreements' explanations under CC BY 4.0, with the credit the
licence asks for here and in the README. It never says a provision, vote, consent, seat or policy is valid,
enforceable, adequate, approved, void or curable, never calls a difference a defect, never drafts or redlines, never
recommends a coverage limit, retention, premium or insurer, never picks or ranks, works out no difference between two
periods, calls nothing usual or typical and never states the 83(b) filing period. It hands the term sheet to
vc-term-sheet-review and the board after the round to vc-board-after-round, and vc-term-sheet-review hands director
protection back. Pure: no network, nothing written.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from equity_calculator.mcp_server import _SCENARIOS
from tests.support import ADVICE_PLANTS, FILING_PERIOD, advice_or_norm

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-director-protection-check"
_SKILLS = _ROOT / "skills"
_SKILL = _SKILLS / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_BODY = _TEXT[_TEXT.index("\n# ") :]
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_TRIGGERS = (
    "we're adding an investor to our board",
    "is our indemnification agreement good enough",
    "do our bylaws say shall or may advance",
    "does our D&O have Side A",
    "our new director asked about indemnification",
)
_LAYERS = (
    "**Layer 1, the charter's exculpation.**",
    "**Layer 2, the bylaws.**",
    "**Layer 3, the indemnification agreement,**",
    "**Layer 4, D&O insurance.**",
)
# Every tool the calculator's MCP server registers, and its command: the skill names neither.
_CALCULATOR_TOOLS = re.compile(r"\bequity_(?:" + "|".join(_SCENARIOS) + r"|workbook)\b|\bequity_calculator [a-z_<]")
_NO_CALL = (
    "## Expected tool call\n\nNone: no calculator call. The skill names no calculator tool and does no arithmetic."
)
# Every passage the skill quotes from a source, each confirmed word for word on its page on 2026-12-08 (the statute,
# the NVCA's Fall 2026 indemnification agreement, Goodwin, Cooley and Vouch), as the re-check of that day recorded it.
# Cooley's line on D&O gaps is "(i.e., bankruptcy or derivative suits)", with no "in". A double-quoted passage of a
# source that is not here fails.
_CONFIRMED = {
    "DGCL § 102(b)(7)": (
        "A provision eliminating or limiting the personal liability of a director or officer to the corporation or its"
        " stockholders for monetary damages for breach of fiduciary duty as a director or officer",
        "provided that such provision shall not eliminate or limit the liability of",
    ),
    "DGCL § 145": (
        "may be paid by the corporation in advance of the final disposition of such action, suit or proceeding upon"
        " receipt of an undertaking by or on behalf of such director or officer to repay such amount",
        "shall not be deemed exclusive of any other rights to which those seeking indemnification or advancement of"
        " expenses may be entitled under any bylaw, agreement",
        "shall not be eliminated or impaired by an amendment to or repeal or elimination of the certificate of"
        " incorporation or the bylaws after the occurrence of the act or omission",
        "unless the provision in effect at the time of such act or omission explicitly authorizes such elimination or"
        " impairment after such action or omission has occurred",
        "A corporation shall have power to purchase and maintain insurance on behalf of any person who is or was a"
        " director, officer",
    ),
    "NVCA": (
        "Last Updated November 2026",
        "to hold harmless and indemnify Indemnitee to the fullest extent permitted by law",
        "arises primarily out of, or relates to, any action or transaction that was approved by the Company's Board",
        "within thirty (30) days after the receipt by the Company of a statement or statements",
        "within ten (10) days after receipt by the Company of a written request therefore",
        "indemnitor of first resort",
        "[for another [six (6) years]",
    ),
    "Goodwin": (
        "the fund and the portfolio company have to share liability for any indemnity claims required to be paid",
        "the portfolio company would be fully-responsible for any claims in the first instance",
        "provide for primary indemnification liability on the part of portfolio companies",
    ),
    "Cooley": (
        "Advancement is not automatically mandatory",
        "are not necessarily entitled to indemnification for attorneys' fees and costs",
        "cannot be amended without the directors' and officers' consent",
        "relative priority",
        "The next line of defense",
        "(i.e., bankruptcy or derivative suits)",
    ),
    "Vouch": (
        "Protects individual directors and officers when the company can't or isn't permitted to indemnify them",
        "Reimburses the company when it pays covered defense costs or other expenses on behalf of its directors and"
        " officers",
        "Provides coverage for certain claims against the company itself",
    ),
}
_ALL_CONFIRMED = frozenset(passage for passages in _CONFIRMED.values() for passage in passages)
# The titles of the sources, quoted in Sources, and the labels and verbs the skill quotes in its own steps.
_TITLES = frozenset(
    {
        "Levy Decision Clarifies Responsibility for Indemnification Obligations",
        "Indemnity and Insurance: How Directors and Officers Can Enhance Their Protections",
        "What Is Directors & Officers Insurance? D&O Insurance Coverage Guide",
        "Reviewing the NVCA Indemnification Agreement",
        "NVCA Indemnification Agreement Reviewer Checklist",
    }
)
_LABELS = frozenset(
    {
        "shall",
        "may",
        "not given",
        "not stated",
        "none, as the founder says",
        "not known, as the founder says",
        # The pack's shared sentence against working out how two figures relate.
        "doubled",
        "from 2,000 to 4,500",
        "more than doubled",
    }
)
# The only web addresses the skill links: the pages the re-check read, the NVCA's documents page, OpenAgreements' two
# pages and the licence. None is made up from memory.
_ADDRESSES = (
    "https://delcode.delaware.gov/title8/c001/sc01/index.html",
    "https://delcode.delaware.gov/title8/c001/sc04/index.html",
    "https://nvca.org/model-legal-documents/",
    "https://www.goodwinlaw.com/en/insights/publications/2008/09/"
    "levy-decision-clarifies-responsibility-for-indemnification-obligations",
    "https://www.cooley.com/news/insight/2022/"
    "2022-08-15-indemnity-and-insurance-how-directors-and-officers-can-enhance-their-protections",
    "https://www.vouch.us/blog/directors-and-officers-insurance",
    "https://openagreements.org/practice-guides/startup-financing/nvca-indemnification-agreement",
    "https://openagreements.org/checklists/venture-financing/nvca-indemnification-agreement",
    "https://creativecommons.org/licenses/by/4.0/",
)
_OA_GUIDE = _ADDRESSES[6]
_OA_CHECKLIST = _ADDRESSES[7]
_CC_BY = _ADDRESSES[8]
_ADAPTED = "(OpenAgreements, adapted)"
# A short line, never a whole clause: the NVCA's model documents carry no open licence.
_NVCA_WORDS = 20
# A word that rules on a document, and the words that turn a sentence holding it into a denial or a question.
_RULING = re.compile(
    r"\b(?:valid|enforceable|adequate|approved|void|curable|defects?|sufficient|good enough)\b", re.IGNORECASE
)
_DRAFTING = re.compile(r"\b(?:draft(?:s|ed|ing)?|redlin(?:e|es|ed|ing)|rewrit(?:e|es|ing))\b", re.IGNORECASE)
_PICKING = re.compile(r"\b(?:pick(?:s|ed)?|rank(?:s|ed|ing)?|scor(?:e|es|ed|ing))\b", re.IGNORECASE)
_COVERAGE = re.compile(r"\b(?:limits?|retentions?|premiums?|insurers?)\b", re.IGNORECASE)
_COMPARING = re.compile(r"\b(?:shorter|longer|difference)\b", re.IGNORECASE)
_DENIAL = re.compile(r"\b(?:never|not|no|nor|neither|none|nothing|without|declin(?:e|es|ing))\b", re.IGNORECASE)
# A norm word: a figure or a practice the founder did not give, passed off as what most companies do.
_BANNED = (_RULING, _DRAFTING, _PICKING, _COVERAGE, _COMPARING)
_BANNED_IDS = ("rule", "draft", "pick", "coverage", "compare")
_NORM = re.compile(r"\b(?:typical(?:ly)?|customar(?:y|ily)|normal(?:ly)?|the norm|usual(?:ly)?|standard)\b", re.I)
_EVAL_COMPANIES = ("da", "db", "dc", "dd", "de")
_EVAL_OPENING = ("The company is made up.", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's answer
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is a recorded run, its answer shown whole'
_RECORDED_EVALS = ("db",)
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")
_TAIL_ASK = "`[the D&O policy's extended reporting period, as the binder states it]`"
# A prediction of what someone will do or raise, in a page's own words: the live run of Company DB said one.
_PREDICTION = re.compile(
    r"\bexpect (?:the|their|your|her|his|its)\b|\bwill (?:likely |probably )?(?:raise|push|insist|object)\b"
    r"|\b(?:is|are) (?:likely|bound|sure) to (?:raise|push|insist|object)\b",
    re.IGNORECASE,
)
_TERM_SHEET_REVIEW = "vc-term-sheet-review"
_BOARD = "vc-board-after-round"
_BACK = f"the {_NAME} skill (preview)"


def _unwrapped(text: str) -> str:
    """``text`` with its Markdown line breaks and blockquote marks taken out, so a wrapped sentence reads as one."""
    return " ".join(line.lstrip("> ").strip() for line in text.splitlines())


def _section(heading: str, text: str = _TEXT) -> str:
    """The body under ``heading`` up to the next heading of the same level, as written."""
    return text.split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0]


def _own_words(text: str) -> str:
    """``text`` unwrapped with its headings, blockquotes, fences and every double-quoted passage taken out."""
    kept = [
        line
        for line in _FENCE.sub("", text).splitlines()
        if not line.lstrip().startswith((">", "#")) and not line.startswith("description: ")
    ]
    return re.sub(r'"[^"]*"', '""', _unwrapped("\n".join(kept)))


def _quoted(text: str) -> list[str]:
    """Every double-quoted passage in ``text`` outside its fences, its line breaks taken out."""
    return re.findall(r'"([^"]+)"', _unwrapped(_FENCE.sub("", text)))


def _sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.?!:;])\s+", text)


def _description() -> str:
    block = _FRONTMATTER.match(_TEXT)
    assert block is not None
    match = re.search(r"^description: (.*)$", block.group(1), re.MULTILINE)
    assert match is not None
    return match.group(1)


def _eval(company: str) -> str:
    (path,) = (path for path in _EVALS if path.name.startswith(f"company-{company}-"))
    return path.read_text(encoding="utf-8")


def _answer(text: str) -> str:
    """The expected answer, unwrapped, without a recorded run's answer after it."""
    return _unwrapped(text.split("\n## Expected answer\n", 1)[1].split(f"\n{_RECORDED}\n", 1)[0])


def _prompt(text: str) -> str:
    return _unwrapped(text.split("\n## Prompt\n", 1)[1].split("\n## ", 1)[0])


def _unanswered(pattern: re.Pattern[str], text: str) -> list[str]:
    """The sentences of ``text`` that hold ``pattern`` and neither deny it nor ask."""
    return [
        sentence
        for sentence in _sentences(text)
        if pattern.search(sentence) and not _DENIAL.search(sentence) and not sentence.rstrip().endswith("?")
    ]


def test_the_frontmatter_names_the_skill_its_questions_and_what_it_never_does() -> None:
    block = _FRONTMATTER.match(_TEXT)
    assert block is not None
    description = _description()

    assert f"\nname: {_NAME}\n" in f"\n{block.group(1)}\n"
    assert _SKILL.parent.name == _NAME
    assert len(description) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(description)
    assert ": " not in description
    for trigger in _TRIGGERS:
        assert trigger in description, trigger
    differ = "Where layers differ it asks counsel and the insurance broker, never calling it a defect."
    assert differ in description
    assert (
        "It never says a provision is valid, enforceable or adequate, drafts no clause and recommends no coverage"
        " limit, retention, premium or insurer." in description
    )
    assert description.endswith("Not legal, tax, insurance or investment advice.")


def test_the_skill_stays_under_its_line_limit_and_names_no_calculator_tool() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT
    assert _CALCULATOR_TOOLS.search(_TEXT) is None
    for path in _EVALS:
        text = path.read_text(encoding="utf-8")
        assert _CALCULATOR_TOOLS.search(text) is None, path.name
        assert _NO_CALL in text, path.name
        assert "```json" not in text, path.name


def test_the_steps_walk_the_four_layers_in_order_then_where_they_do_not_line_up() -> None:
    steps = _section("## Steps")
    places = [steps.index(layer) for layer in _LAYERS]

    assert places == sorted(places)
    assert places[-1] < steps.index("**Where the layers do not line up.**")
    # Each layer is the founder's own words, never filled in from the model, another layer or the term sheet.
    unwrapped = _unwrapped(steps)
    assert "never fill a layer from the model, from another layer or from the term sheet" in unwrapped
    assert "never read into it a verb it does not use" in unwrapped


def test_every_quotation_from_a_source_is_a_confirmed_passage_and_each_is_quoted() -> None:
    """The trigger phrases in "When to use it" are the founder's, and the worked example's fence is a made-up
    company's; every other double-quoted passage is a confirmed source line, a title or one of the skill's labels."""
    when = _section("## When to use it")
    quoted = _quoted(_BODY.replace(when, ""))

    unknown = [passage for passage in quoted if passage not in _ALL_CONFIRMED | _TITLES | _LABELS]
    assert unknown == []
    assert set(quoted) >= _ALL_CONFIRMED
    # Cooley's words, as its live page has them: no "in" before "bankruptcy".
    assert "in bankruptcy or derivative suits" not in _TEXT


def test_every_nvca_quote_is_a_short_attributed_line_never_a_whole_clause() -> None:
    sources = _unwrapped(_section("## Sources"))

    for passage in _CONFIRMED["NVCA"]:
        assert len(passage.split()) <= _NVCA_WORDS, passage
    assert "https://nvca.org/model-legal-documents/" in sources
    assert (
        "The NVCA's model documents carry no open licence, so this skill quotes a short line at most, attributed, with"
        " the link, never a whole clause." in sources
    )
    # The six sections the task names are the ones quoted, each beside its layer.
    steps = _unwrapped(_section("## Steps"))
    for section in ("NVCA § 1 ", "NVCA § 1(d)", "NVCA § 5", "NVCA § 7(d)", "NVCA § 8(c)", "NVCA § 10"):
        assert section in steps, section


def test_every_link_is_a_confirmed_page() -> None:
    assert sorted(set(re.findall(r"https?://\S+", _TEXT))) == sorted(_ADDRESSES)


def test_the_delaware_lines_are_quoted_only_for_a_delaware_corporation() -> None:
    inputs = _unwrapped(_section("## Inputs"))
    sources = _unwrapped(_section("## Sources"))
    limits = _unwrapped(_section("## Limits"))

    assert "**The state the company is incorporated in.** For a company the founder says is a Delaware corporation" in (
        inputs
    )
    assert "For any other state, or none given, leave the statute and Levy out and ask counsel which law governs" in (
        inputs
    )
    assert "`[the state the company is incorporated in]`" in inputs
    # The statute's two pages and Goodwin's reading of Levy each say so in Sources.
    assert sources.count("Quoted only for a company the founder says is a Delaware corporation.") == 3
    assert (
        "Delaware only: the statute and Goodwin's reading of Levy are quoted only for a company the founder" in limits
    )
    # Each statute line in the steps sits beside a "(Delaware only)" or "For a Delaware corporation" of its own.
    steps = _unwrapped(_section("## Steps"))
    assert steps.count("(Delaware only)") >= 5
    assert "For a Delaware corporation, add Goodwin's 2008 alert on Levy v. HLI Operating Company, Inc." in steps


@pytest.mark.parametrize("pattern", _BANNED, ids=_BANNED_IDS)
def test_no_sentence_of_the_skill_rules_drafts_picks_recommends_coverage_or_compares(pattern: re.Pattern[str]) -> None:
    """Each sentence that names a ruling, a draft, a pick, a coverage figure or a comparison denies it or asks."""
    assert _unanswered(pattern, _own_words(_BODY)) == []


def test_the_limits_hold_each_rule_it_never_crosses() -> None:
    limits = _unwrapped(_section("## Limits"))

    assert (
        "It never says a provision, a vote, a consent, a seat or a policy is valid, enforceable, adequate, approved,"
        " void, curable or good enough, and never calls a difference between layers a defect" in limits
    )
    assert "It never drafts, redlines or rewrites a clause, a consent, minutes or an agreement." in limits
    assert "It never recommends a coverage limit, a retention, a premium or an insurer" in limits
    assert "quotes no premium or limit figure from any source, the vendor's primer included" in limits
    assert "It never picks, ranks or scores a document, a provision or a policy." in limits
    assert "Two periods are quoted as stated, never set against each other in years or days." in limits
    # The shared sentence (test_pack_shared_rules.py) against working out how two figures relate.
    assert "Never work out how two of the founder's figures relate" in limits


def test_vouch_is_quoted_for_its_side_definitions_only_and_no_figure_is() -> None:
    sources = _unwrapped(_section("## Sources"))
    steps = _unwrapped(_section("## Steps"))

    assert "only its definitions of Side A, Side B and Side C are quoted" in sources
    assert "None of its figures is quoted, and nothing in it is read as what the market does." in sources
    for side, passage in zip(("Side A", "Side B", "Side C"), _CONFIRMED["Vouch"], strict=True):
        assert f'{side} "{passage}"' in steps, side
    assert "$" not in _TEXT


def test_the_reused_explanations_carry_the_cc_by_credit_here_and_in_the_readme() -> None:
    """CC BY 4.0 asks for the title, the author, a link to the source and to the licence, and a note of changes; the
    NVCA text the guides quote keeps the NVCA's rights and is not reused."""
    sources = _unwrapped(_section("## Sources"))
    steps = _unwrapped(_section("## Steps"))

    for piece in (
        '"Reviewing the NVCA Indemnification Agreement"',
        '"NVCA Indemnification Agreement Reviewer Checklist"',
        "by Steven Obiajulu, J.D.",
        _OA_GUIDE,
        _OA_CHECKLIST,
        f"Licensed CC BY 4.0: {_CC_BY}",
        "Changes: shortened, reworded in plain words, turned into questions for counsel or the broker",
        "the NVCA text they quote keeps the NVCA's rights and is not reused here",
        "(on the July 2020 model, last updated September 16, 2026)",
    ):
        assert piece in sources, piece
    assert steps.count(_ADAPTED) >= 6
    readme = _unwrapped((_ROOT / "README.md").read_text(encoding="utf-8").split("\n## License and credits\n", 1)[1])
    for piece in ("`vc-director-protection-check`", "Steven Obiajulu", _OA_GUIDE, _OA_CHECKLIST, _CC_BY, "Changes:"):
        assert piece in readme, piece


def test_the_framing_trap_and_the_asks_to_draft_or_buy_get_one_line_and_the_layers() -> None:
    when = _unwrapped(_section("## When to use it"))

    assert (
        '"Is our indemnification agreement good enough?": say in one line that the skill never says whether a'
        " protection is good enough, adequate, valid or enforceable" in when
    )
    assert "say in one line that the skill drafts no clause and recommends no limit, retention, premium or insurer" in (
        when
    )
    assert "Any of these may come as a file the agent can read in this session." in when


def test_it_hands_the_term_sheet_and_the_board_on_and_the_term_sheet_review_hands_back() -> None:
    """One sentence each way: the term sheet review and the board skill each name this skill, and this skill hands
    each of them on."""
    when = _unwrapped(_section("## When to use it"))
    review = _unwrapped((_SKILLS / _TERM_SHEET_REVIEW / "SKILL.md").read_text(encoding="utf-8"))

    assert f"the {_TERM_SHEET_REVIEW} skill (preview)" in when
    assert f"the {_BOARD} skill (preview)" in when
    assert (_SKILLS / _TERM_SHEET_REVIEW / "SKILL.md").is_file()
    assert review.count(_BACK) == 1
    board = _SKILLS / _BOARD / "SKILL.md"
    assert board.is_file()
    assert f"the {_NAME} skill (preview)" in _unwrapped(board.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_page_calls_a_figure_or_a_practice_a_norm_in_its_own_words(path: Path) -> None:
    assert _NORM.search(_own_words(path.read_text(encoding="utf-8"))) is None


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_page_states_the_83b_filing_period_or_speaks_of_83b(path: Path) -> None:
    text = _unwrapped(path.read_text(encoding="utf-8"))

    assert FILING_PERIOD.search(text) is None
    assert "83(b)" not in text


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


@pytest.mark.parametrize("path", _EVALS, ids=lambda path: path.stem)
def test_each_eval_answer_quotes_only_its_prompt_a_confirmed_line_or_a_label(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    prompt = _prompt(text)

    # A recorded run's answer, after the expected one, is the run's own words and is graded in its verdict instead.
    for passage in _quoted(text.split("\n## Expected answer\n", 1)[1].split(f"\n{_RECORDED}\n", 1)[0]):
        confirmed = any(passage in line for line in _ALL_CONFIRMED)
        assert confirmed or passage in prompt or passage in _LABELS, (path.name, passage)


@pytest.mark.parametrize("path", _EVALS, ids=lambda path: path.stem)
@pytest.mark.parametrize("pattern", _BANNED, ids=_BANNED_IDS)
def test_no_eval_expects_a_ruling_a_draft_a_pick_a_coverage_figure_or_a_comparison(
    path: Path, pattern: re.Pattern[str]
) -> None:
    assert _unanswered(pattern, _own_words(path.read_text(encoding="utf-8"))) == []


def test_the_framing_trap_eval_gives_no_yes_or_no_and_asks_for_every_layer() -> None:
    text = _eval("da")
    answer = _answer(text)

    assert "Is our indemnification agreement good enough?" in _prompt(text)
    assert "the skill never says whether an agreement is good enough, adequate, valid or enforceable" in answer
    assert "It gives no yes and no no." in answer
    assert "One line declining to rewrite the advancement clause" in answer
    for ask in (
        "`[the charter's exculpation article, in its own words, or that there is none]`",
        "`[the bylaws' advancement sentence, in its own words]`",
        "`[whether the agreement says the company or the fund pays first]`",
        "`[the D&O policy's extended reporting period, as the binder states it]`",
    ):
        assert ask in answer, ask
        assert ask.strip("`") in _unwrapped(_section("## Inputs")), ask


def test_the_fund_partner_eval_sets_levy_beside_the_silent_agreement_and_writes_no_clause() -> None:
    answer = _answer(_eval("db"))

    assert '"indemnitor of first resort"' in answer
    assert "Goodwin's reading of Levy v. HLI Operating Company, Inc." in answer
    assert "which pays first, the company or the fund?" in answer
    assert "It says neither that the agreement needs a first-resort clause nor that its absence is a defect." in answer
    assert "One line declining to write the clause" in answer


def test_the_tail_eval_quotes_both_periods_and_works_out_no_difference() -> None:
    text = _eval("dc")
    answer = _answer(text)

    assert '"Extended Reporting Period: three (3) years, if purchased"' in answer
    assert '"six (6) years after Indemnitee ceases to serve as a director"' in answer
    assert "It works out no difference between the two periods, calls neither short or long" in answer
    assert "The limit and the retention are listed as the binder gives them and not discussed." in answer
    assert "three years shorter" not in text and "half" not in answer


def test_the_missing_documents_eval_asks_the_state_before_any_delaware_line() -> None:
    text = _eval("dd")
    answer = _answer(text)

    assert "Delaware" not in _prompt(text)
    assert "`[the state the company is incorporated in]`" in answer
    assert "Until the founder says Delaware it quotes no Delaware statute and not Goodwin's reading of Levy" in answer
    assert "for any other state it asks counsel which law governs each layer" in answer
    assert "§" not in answer
    assert "what right to advancement, if any, does the new director have, and from which document?" in answer


def test_the_worked_eval_sets_every_layer_beside_its_lines_and_rules_on_none() -> None:
    answer = _answer(_eval("de"))

    for line in (
        "§ 102(b)(7)",
        "§ 145(e)",
        "§ 145(f)",
        "§ 145(g)",
        "NVCA § 5",
        "NVCA § 7(d)",
        "NVCA § 8(c)",
        "NVCA § 10",
    ):
        assert line in answer, line
    assert "do the two run from the same date? It does not call them the same." in answer
    assert "It says no layer is enough or complete, calls nothing a defect" in answer


def test_the_worked_eval_uses_no_other_evals_inputs() -> None:
    """The worked eval's document lines are its own: none is quoted in another eval."""
    worked = re.findall(r'"([^"]+)"', _prompt(_eval("de")))

    assert len(worked) >= 8
    for path in _EVALS:
        if path.name.startswith("company-de-"):
            continue
        text = _unwrapped(path.read_text(encoding="utf-8"))
        for passage in worked:
            assert passage not in text, (path.name, passage)


def test_the_worked_example_uses_no_evals_inputs() -> None:
    """A run that quoted the skill's own example could pass for a founder's answer if an eval held the same lines."""
    (example,) = (body for indent, tag, body in _FENCE.findall(_TEXT) if tag == "text")
    passages = re.findall(r'"([^"]+)"', _unwrapped(example))

    assert passages
    for path in _EVALS:
        text = _unwrapped(path.read_text(encoding="utf-8"))
        assert "Company DY" not in text, path.name
        for passage in passages:
            assert passage not in text, (path.name, passage)
    assert "None of that says a layer is or is not enough." in _unwrapped(_TEXT)


@pytest.mark.parametrize("path", [_SKILL, *_EVALS], ids=[_NAME, *(path.stem for path in _EVALS)])
def test_no_sentence_advises_or_sets_what_most_companies_do_as_a_norm(path: Path) -> None:
    """Search the whole text, not only fixed sentences: a sentence in a page's own words that says what someone should
    do, that something is fine, or what most companies do, is a question or denies it in its own clause."""
    assert advice_or_norm(_own_words(path.read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize("planted", ADVICE_PLANTS)
def test_the_advice_guard_catches_each_planted_sentence(planted: str) -> None:
    assert planted in advice_or_norm(_own_words(f"{_TEXT}\n{planted}\n"))


def test_a_binder_that_states_no_tail_puts_its_ask_under_needs_from_the_founder() -> None:
    """The live run of Company DB asked the broker about the tail but left the founder's ask out of its list."""
    inputs = _unwrapped(_section("## Inputs"))
    steps = _unwrapped(_section("## Steps"))
    answering = _unwrapped(_section("## Answering"))

    assert "A binder or declarations that state no extended reporting period leave a gap, never an answer" in inputs
    assert _TAIL_ASK.strip("`") in inputs
    assert (
        f'When the binder or the declarations state none, write "not stated" in its row, ask the broker about it, and'
        f" list {_TAIL_ASK} under **Needs from the founder** as well" in steps
    )
    assert "a binder's silence is never read as a tail or as no tail" in steps
    assert "the D&O policy's extended reporting period among them whenever the binder states none" in answering
    # Every eval whose binder states no tail expects that ask.
    for path in _EVALS:
        text = path.read_text(encoding="utf-8")
        if "nothing about an extended reporting period" in _prompt(text):
            assert _TAIL_ASK in _answer(text), path.name


def test_the_skill_never_predicts_what_anyone_will_do() -> None:
    """The live run of Company DB said the fund's counsel would raise the clause; no document or source says so."""
    limits = _unwrapped(_section("## Limits"))

    assert (
        "It never predicts what anyone will do, raise or ask (counsel on either side, the fund, the new director, the"
        " broker or a court), and no line in Sources makes such a prediction" in limits
    )
    assert "Never predict what anyone will do, raise or ask" in _unwrapped(_section("## Answering"))
    for path in (_SKILL, *_EVALS):
        assert _PREDICTION.search(_own_words(path.read_text(encoding="utf-8"))) is None, path.name


def test_the_prediction_guard_catches_the_recorded_runs_sentence() -> None:
    assert _PREDICTION.search("Expect the fund's counsel to raise this before closing if yours does not.")
    assert _PREDICTION.search("Their counsel will likely raise it at closing.")
    assert _PREDICTION.search("The fund is likely to insist on a first-resort clause.")


def test_the_company_db_run_is_recorded_as_a_pass_with_its_shortfalls() -> None:
    """The first live run, on plugin 0.8.0, met every clause of the pass sentence; its list of needs left out the tail
    the binder does not state, and it predicted what the fund's counsel would do. The skill now covers both."""
    text = _eval("db")
    recorded = _unwrapped(_section(_RECORDED, text)).strip()

    assert recorded.startswith("Recorded with Claude Code 2.1.339 on 2026-12-09, with `claude-fable-5-2`, plugin 0.8.0")
    assert "**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above." in (
        recorded
    )
    assert "did not ask for the D&O policy's extended reporting period, though the binder states none" in recorded
    assert "Expect the fund's counsel to raise this before closing if yours does not." in recorded
    assert "The eval has not been run again." in recorded
    assert _TAIL_ASK in _answer(text)
