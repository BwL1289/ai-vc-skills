"""The vc-term-sheet-review skill keeps its shape: its terms table, marks, calculator rules, review and evals.

Every calculator tool the skill names must be a tool the MCP server serves, and every skill it hands off to by name
must be a folder in skills/. The terms table is a fixed list of rows, each worked by a served tool, "not modelled" or
"none (text)", and each citing a source the skill lists. The four marks are facts about two texts, never a verdict,
and no sentence says whether to sign. The waterfall takes only exit values the sheet, the tool or the founder gave.
The adversarial review keeps both stages: lenses named by what they test (never by a person or firm) that run after
the calculator and before the marks, and a refute pass in which a line that differs from the baseline never answers an
objection. The Sources are exactly the pages read in full for this skill, with no survey figure. Each eval in
evals/vc-term-sheet-review/ has a prompt, its expected calls and an expected answer; each call is valid and its excerpt
is lines of the report that call prints, and every figure an answer takes from the calculator is one it printed.
The deal check's JSON gives flag codes, so the skill carries a meaning for every code. An eval run in
a live session records an excerpt of that run under "Recorded answer"; the others say they have not been run.

The protective-provisions map is a mode of its own, on its own reference page, with no tool call: it quotes the NVCA's
Fall 2026 model charter only in the two short lines confirmed word for word on 2026-12-08 and tells the model's
acquihire change in its own words; no sentence rules that an action is approved, void or curable or needs no consent;
it drafts no consent, waiver or minutes; § 204 of the Delaware General Corporation Law is named only inside a question
for the lawyer, for a Delaware corporation; and OpenAgreements' guide and checklist are credited under CC BY 4.0 in the
skill, the page and the README. Its two evals are a worked map and the framing trap.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, get_args

import pytest
from equity_calculator.__main__ import _INPUT_MODELS
from equity_calculator.layout import sheet_for
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity_deal_check import DealFlag
from equity_calculator.text import render_sheet
from pydantic import ValidationError
from tests.support import ADVICE_PLANTS, FILING_PERIOD, advice_or_norm

_ROOT = Path(__file__).resolve().parents[2]
_SKILL = _ROOT / "skills" / "vc-term-sheet-review" / "SKILL.md"
_TEXT = _SKILL.read_text(encoding="utf-8")
_POSITIONING = (_ROOT / "skills" / "vc-positioning" / "SKILL.md").read_text(encoding="utf-8")
_EVALS = sorted((_ROOT / "evals" / "vc-term-sheet-review").glob("*.md"))
_EVAL_COUNT = 8
# The repository gives each made-up company its own letter; this skill's evals use AQ to AV for the review and PM and
# PN for the protective-provisions map.
_EVAL_LETTERS = ("aq", "ar", "as", "at", "au", "av", "pm", "pn")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_deal_check` or `equity_waterfall` call."
_CALL_EVALS = [path for path in _EVALS if _NO_CALL not in path.read_text(encoding="utf-8")]
_NO_CALL_EVALS = [path for path in _EVALS if path not in _CALL_EVALS]
_EVAL_HEADINGS = ("## Prompt", "## Expected tool call", "## Expected answer")
_CALL_HEADING = re.compile(r"^### Call (\d+): `(equity_[a-z_]+)`", re.MULTILINE)
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_TOOL_NAME = re.compile(r"`(equity_[a-z_]+)`")
_TOOL_PREFIX = "equity_"
_WORKBOOK_TOOL = "equity_workbook"
_SERVED = {f"{_TOOL_PREFIX}{scenario}" for scenario in _INPUT_MODELS} | {_WORKBOOK_TOOL}
_HANDOFF_SKILLS = (
    "vc-deal-math",
    "equity-calculator",
    "vc-positioning",
    "vc-claims-check",
    "vc-deck-review",
    "vc-round-sizing",
    "vc-diligence-questions",
    "vc-term-sheet-negotiation",
)
# Evals run in a live session: each records an excerpt of the run, blockquoted, under "## Recorded answer".
_RECORDED = ("ar", "av")
_NOT_RUN_LIVE = "has not been run in a live session"
_RECORDED_HEADING = "\n## Recorded answer\n"
_ONE_PER_SUBAGENT = "launch one subagent per objection in a single message; never put two objections in one subagent"
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
_TRIGGERS = (
    "review my term sheet",
    "what does this term mean",
    "is this term sheet standard",
    "what do I get at a low exit",
    "what is the liquidation preference doing",
)
_TERMS = (
    "Amount and valuation",
    "Option pool",
    "Liquidation preference",
    "Participation",
    "Seniority",
    "Dividends",
    "Conversion",
    "Anti-dilution",
    "Protective provisions",
    "Board",
    "Operational approvals",
    "Drag-along",
    "Founder vesting",
    "Pro rata, first refusal, co-sale, information, registration rights",
    "Redemption",
    "Pay-to-play",
    "Warrants",
    "No-shop and conditions",
)
_NOT_MODELLED_TERMS = ("Dividends", "Anti-dilution", "Redemption", "Pay-to-play", "Warrants")
_NOT_MODELLED = "not modelled"
_TEXT_ONLY = "none (text)"
_NOT_MODELLED_STRING = "not modelled: no tool computes this term's effect"
_NOT_RUN = "not run: the waterfall needs whole share counts; send the pro forma cap table"
_NOT_SPLIT = "not checked: no tool splits the common payout by holder"
_MARKS = ("Matches", "Differs", "Not in the baseline", "Missing")
_REFUTE_VERDICTS = ("Dropped, answered:", "Dropped, not grounded:", "Kept:")
_TIERS = (
    "**a later deal is likely to stall on it**",
    "**a later deal is likely to ask about it**",
    "**minor**",
)
_MIN_LENSES = 4
# Words that would turn a mark or a tier into a verdict on the sheet; "do not sign" is allowed only as a prohibition.
_VERDICT_WORDS = ("sign it", "don't sign", "off-market", "market standard", "negotiable")
_ALLOWED_DO_NOT_SIGN = 'no "do not sign"'
# The sources read in full for this skill. The YC pages are cited undated: the date YC's library shows is an import
# stamp, not the article's date.
_READ_SOURCES = {
    "https://www.ycombinator.com/library/4P-a-standard-and-clean-series-a-term-sheet": "YC article",
    "https://www.ycombinator.com/series_a_term_sheet": "YC template",
    "https://feld.com/archives/2005/01/term-sheet-price/": "Price",
    "https://feld.com/archives/2005/01/term-sheet-liquidation-preference/": "Liquidation Preference",
    "https://feld.com/archives/2005/01/term-sheet-board-of-directors/": "Board of Directors",
    "https://feld.com/archives/2005/01/term-sheet-protective-provisions/": "Protective Provisions",
    "https://feld.com/archives/2005/02/term-sheet-drag-along/": "Drag Along",
    "https://feld.com/archives/2005/03/term-sheet-anti-dilution/": "Anti-Dilution",
    "https://feld.com/archives/2005/03/term-sheet-pay-to-play/": "Pay-to-Play",
    "https://feld.com/archives/2005/03/term-sheet-redemption-rights/": "Redemption Rights",
    "https://feld.com/archives/2005/03/term-sheet-dividends/": "Dividends",
    "https://feld.com/archives/2005/04/term-sheet-conversion/": "Conversion",
    "https://feld.com/archives/2005/04/term-sheet-conditions-precedent-to-financing/": "Conditions Precedent",
    "https://feld.com/archives/2005/05/term-sheet-vesting/": "Vesting",
    "https://feld.com/archives/2005/06/term-sheet-right-of-first-refusal/": "Right of First Refusal",
    "https://www.cooley.com/news/insight/2026/2026-08-17-q2-2026-venture-financing-report": "Cooley",
    # The protective-provisions map's pages, read on 2026-12-08: NVCA's model documents (the Fall 2026 charter, quoted
    # in two short lines only) and OpenAgreements' charter guide and checklist, with their CC BY 4.0 licence.
    "https://nvca.org/model-legal-documents/": "NVCA",
    "https://openagreements.org/practice-guides/startup-financing/nvca-certificate-of-incorporation": "guide",
    "https://openagreements.org/checklists/venture-financing/nvca-certificate-of-incorporation": "checklist",
    "https://creativecommons.org/licenses/by/4.0/": "CC BY 4.0",
}
_YC_SOURCES = ("YC template", "YC article")
_FELD_SOURCE = re.compile(r'^Feld "([^"]+)"$')
_URL = re.compile(r"https?://\S+")
_PERCENT = re.compile(r"\d+(\.\d+)?%")
# Names a lens must never carry: the skill tests frameworks, never people or firms.
_PEOPLE_AND_FIRMS = (
    "sequoia",
    "a16z",
    "andreessen",
    "y combinator",
    "yc",
    "graham",
    "dixon",
    "stebbings",
    "20vc",
    "benchmark",
    "feld",
    "mendelson",
    "cooley",
)
_LENS_HEAD = re.compile(r"^\|\s*Lens\s*\|\s*What it tests\s*\|$", re.MULTILINE)
_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|", re.MULTILINE)
_TABLE_ROW = re.compile(r"^\|(.+)\|$", re.MULTILINE)
# A figure an eval's answer takes from the calculator: money with cents, or a percent with four decimals.
_PRINTED_FIGURE = re.compile(r"\$\d[\d,]*\.\d{2}|-?\d+\.\d{4}%")
# The protective-provisions map: its reference page, its evals, and the two passages it may quote from the NVCA's Fall
# 2026 model charter, each confirmed word for word in the model's Word file on 2026-12-08 (Article Fourth, Part B,
# § 3.3's opening and § 3.2's definition of the Requisite Directors). NVCA's model documents carry no licence, so these
# short lines are all the map quotes of them.
_MAP = _ROOT / "skills" / "vc-term-sheet-review" / "references" / "protective-provisions-map.md"
_MAP_TEXT = _MAP.read_text(encoding="utf-8")
_MAP_EVALS = ("pm", "pn")
_MAP_EVAL_PATHS = [path for path in _EVALS if path.name.split("-")[1] in _MAP_EVALS]
_COI_OPENING = (
    "without (in addition to any other vote required by law or this Certificate of Incorporation) the written consent"
    " or affirmative vote of the Requisite Holders"
)
_COI_REQUISITE_DIRECTORS = "the Board of Directors [including [a majority of] the Preferred Directors then seated]"
_MODEL_QUOTES = (_COI_OPENING, _COI_REQUISITE_DIRECTORS)
_MODEL_QUOTE_WORDS = 25
_NVCA_PAGE = "https://nvca.org/model-legal-documents/"
# A double-quoted passage holding these words reads as the model's own, so it must be a confirmed line; the
# OpenAgreements titles are the one exception.
_MODEL_WORDS = re.compile(r"Certificate of Incorporation|Preferred Directors|affirmative vote")
_CREDIT_TITLES = (
    "NVCA Certificate of Incorporation in Delaware",
    "NVCA Certificate of Incorporation Reviewer Checklist",
)
# Model wording the map never reproduces: the rest of § 3.3's opening, its bracketed voidness words, and the model's
# sub-section numbers, which the text read on 2026-12-08 does not show.
_MODEL_CLAUSES = ("null and void", "ab initio", "statutory conversion", "subject to appropriate adjustment", "3.3.9")
_MAP_PAGES = {_SKILL: "SKILL.md", _MAP: "map page", **{path: path.stem for path in _MAP_EVAL_PATHS}}
# A ruling on an action, a consent or a seat. A sentence that holds one must forbid it (never, nor) or ask it.
_RULING = re.compile(
    r"\b(?:is|are|was|were|be|been|becomes?|remains?|stays?)\s+(?:\w+\s+)?"
    r"(?:approved|void|voidable|curable|cured|valid|invalid|enforceable|unenforceable|adequate|ratified|waived)\b"
    r"|\bcan be (?:cured|fixed|ratified|waived|approved)\b"
    r"|\b(?:needs?|requires?) no (?:consent|approval|vote)\b"
    r"|\b(?:does|do)(?:n't| not) need (?:the |any |their )?(?:investors|holders|consent|approval|Requisite)"
    r"|\byou can (?:go ahead|proceed|just)\b|\bgo ahead without\b",
    re.IGNORECASE,
)
_FORBIDS = re.compile(r"\b(?:never|nor)\b", re.IGNORECASE)
_PLANTED_RULINGS = (
    "The debt line is approved once the board signs off.",
    "Because the seat is vacant, the grant would be void.",
    "The loan can be cured under § 204.",
    "You do not need the investors for the lease.",
    "The lease needs no consent.",
    "So you can go ahead with the grant.",
    "That provision is not enforceable.",
)
_PLANTED_ALLOWED = (
    "It never says an action is approved, void or curable.",
    "Is the grant approved while the seat is vacant?",
)
# The words a drafted consent, resolution or minutes would carry.
_DRAFTING = re.compile(r"\bRESOLVED\b|\bWHEREAS\b|\b[Hh]ereby\b|\b[Tt]he undersigned\b")
_NORM = re.compile(r"\b(?:typical(?:ly)?|customar(?:y|ily)|normal(?:ly)?|the norm|usual(?:ly)?|standard)\b", re.I)
# Both are built beside this mode, so the names are pinned here and their folders are not.
_PARALLEL_HANDOFFS = ("the vc-board-after-round skill (preview)", "the vc-director-protection-check skill (preview)")
_CREDIT = (
    "Steven Obiajulu",
    *(f'"{title}"' for title in _CREDIT_TITLES),
    "OpenAgreements",
    "CC BY 4.0",
    "https://creativecommons.org/licenses/by/4.0/",
    "https://openagreements.org/practice-guides/startup-financing/nvca-certificate-of-incorporation",
    "https://openagreements.org/checklists/venture-financing/nvca-certificate-of-incorporation",
    "Changes:",
    "not reused",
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


def _fences(language: str, text: str) -> list[str]:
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
    """The body rows of the first Markdown table under ``heading``, each as its stripped cells."""
    section = _section(heading, text)
    rows = [[cell.strip() for cell in match.group(1).split("|")] for match in _TABLE_ROW.finditer(section)]
    return rows[2:]


def _lens_names() -> list[str]:
    table = _section("### Stage A: attack")
    head = _LENS_HEAD.search(table)
    assert head is not None
    rows = table[head.end() :].strip().split("\n\n", 1)[0].splitlines()[1:]
    return [match.group(1) for row in rows if (match := _ROW.match(row))]


def _names_a_person_or_firm(text: str) -> bool:
    return any(re.search(rf"\b{name}\b", text.lower()) for name in _PEOPLE_AND_FIRMS)


def _eval(letter: str) -> tuple[str, str, str]:
    """The text, the unwrapped prompt and the unwrapped expected answer of the eval for Company ``letter``."""
    (path,) = (path for path in _EVALS if path.name.startswith(f"company-{letter}-"))
    text = path.read_text(encoding="utf-8")
    return text, _unwrapped(_section("## Prompt", text)), _unwrapped(_section("## Expected answer", text))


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


def _own_words(text: str) -> str:
    """``text`` unwrapped with its blockquotes, its fences and every double-quoted passage taken out."""
    own = "\n".join(line for line in _FENCE.sub("", text).splitlines() if not line.lstrip().startswith(">"))
    return re.sub(r'"[^"]*"', '""', _unwrapped(own))


def _sentences(text: str) -> list[str]:
    return [sentence for sentence in re.split(r"(?<=[.?!])\s+", text) if sentence]


def _rulings(text: str) -> list[str]:
    """The sentences of ``text`` that rule on an action, a consent or a seat without forbidding it or asking."""
    return [
        sentence
        for sentence in _sentences(text)
        if _RULING.search(sentence) and not _FORBIDS.search(sentence) and not sentence.rstrip().endswith("?")
    ]


def _report(tool: str, inputs: dict[str, Any]) -> list[str]:
    model = _INPUT_MODELS[tool.removeprefix(_TOOL_PREFIX)]
    return [line.rstrip() for line in render_sheet(sheet_for(compute(model.model_validate(inputs)))).splitlines()]


def test_the_frontmatter_names_the_skill_and_the_founders_questions() -> None:
    fields = _frontmatter()
    description = fields["description"]

    assert fields["name"] == "vc-term-sheet-review"
    assert len(description) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(description)
    assert ": " not in description
    for trigger in _TRIGGERS:
        assert trigger in description, trigger
    for phrase in ("founder", "lawyer", "adversarial review", "Never says whether to sign", "Not legal, tax"):
        assert phrase in description, phrase
    assert len(_TEXT.splitlines()) < _LINE_LIMIT


def test_every_tool_the_skill_names_is_a_tool_the_server_serves() -> None:
    named = set(_TOOL_NAME.findall(_TEXT))

    assert {"equity_deal_check", "equity_pool", "equity_waterfall", "equity_dilution", "equity_vesting"} <= named
    assert named <= _SERVED, named - _SERVED
    assert "`equity_calculator deal_check`" in _TEXT


def test_every_skill_it_hands_off_to_exists_and_vc_positioning_points_to_it() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert f"the {name} skill" in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name
    assert "the vc-term-sheet-review skill" in _unwrapped(_section("## When to use it", _POSITIONING))
    # A verdict request is answered with the review, never with a verdict.
    assert '"Should we take this term sheet?": run the review' in handoffs
    # "Standard" is answered from the marks table, never with a yes or a no.
    assert '"Is this term sheet standard?": never answer yes or no' in handoffs
    assert '"standard" here means only that baseline' in handoffs


def test_the_terms_table_rows_are_fixed_and_each_cites_a_listed_source() -> None:
    rows = _table("## The terms")
    sources = _unwrapped(_section("## Sources"))

    assert tuple(row[0] for row in rows) == _TERMS
    for term, _, _, worked_by, source in rows:
        if worked_by not in (_NOT_MODELLED, _TEXT_ONLY):
            assert worked_by.startswith("`equity_"), term
            assert set(_TOOL_NAME.findall(worked_by)) <= _SERVED, term
        for part in source.split("; "):
            feld = _FELD_SOURCE.match(part)
            assert part.startswith(_YC_SOURCES) or feld is not None, (term, part)
            if feld is not None:
                assert feld.group(1) in sources, (term, part)
    assert tuple(row[0] for row in rows if row[3] == _NOT_MODELLED) == _NOT_MODELLED_TERMS
    # No survey figure reaches the table, and the template's money amounts and rates are left out.
    for row in rows:
        assert not _PERCENT.search(" ".join(row)), row[0]
    assert "no figure from a market survey appears in the answer" in _unwrapped(_section("## The terms"))


def test_the_marks_are_four_and_none_is_a_verdict() -> None:
    marks = _unwrapped(_section("## The baseline and the marks"))
    lowered = _TEXT.lower()

    for mark in _MARKS:
        assert f"**{mark}:**" in marks, mark
    assert "never a verdict on the term" in marks
    assert "It is a Series A sheet: say so when the round is a seed round" in marks
    # Silence is Missing only on a whole sheet; a term a partial paste leaves out is an open ask, not a mark.
    assert "**Missing:** the founder has said the text is the whole sheet, the baseline has the term" in marks
    assert 'leaves out gets no mark: it goes to the open asks as "not in what was pasted"' in marks
    assert "Founder vesting, which the baseline leaves blank to negotiate, is Differs when the sheet fills it" in marks
    # The baseline cells are this skill's summary of the template, never presented as a quotation.
    assert "it is not a quotation, and the answer never presents it as one" in marks
    assert "Baseline (YC template, this skill's summary)" in _unwrapped(_section("## Answering"))
    assert "Baseline (quoted)" not in _TEXT
    for word in _VERDICT_WORDS:
        assert word not in lowered, word
    assert lowered.count("do not sign") == lowered.count(_ALLOWED_DO_NOT_SIGN) == 1


def test_the_round_goes_to_the_calculator_on_the_tools_own_basis() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "call twice, once as `pre_money` and once as `post_money`" in steps
    # The calculator's fully diluted count leaves SAFEs and notes out; the founder's cap table may not.
    assert "SAFEs and notes excluded" in steps
    assert "ask which way the founder's does, and pass the tool its own basis" in steps
    assert "`[fully diluted shares before the round, SAFEs and notes left out]`" in steps
    assert "never subtract the SAFE or note shares yourself" in steps
    # A valuation with no label is the calculator's mismatch only under every reading.
    assert "Only a check that is a mismatch under every reading is the calculator's mismatch" in steps
    assert "it becomes one lawyer question, to have the sheet say pre- or post-money" in steps
    # Participation is explained from the waterfall's own fields, never against the round's ownership percent.
    assert "Explain participation only with the row's own fields" in steps
    assert "Never set the round's ownership percent beside the waterfall's `residual`" in steps
    # Counts and periods are figures too.
    assert "a count of terms is a figure too, taken from the marks table or left out" in steps
    assert "lawyer questions use only the periods and amounts the sheet or the founder gave" in steps
    assert "`equity_pool`, only when no SAFE or note converts" in steps and "`whole_shares`" in steps
    assert "passed on, never subtracted by hand" in steps
    assert "0.166667 is 16.6667%" in steps and "a change of notation, not a calculation" in steps
    # A later round goes to equity_dilution, from deal_check's figure and the founder's own round.
    assert "`equity_dilution`, only when the founder asks" in steps
    assert "`holder_percent` is `equity_deal_check`'s `holder_ownership_after`" in steps
    assert "are the founder's own figures for that round, never assumed" in steps
    assert "`equity_vesting`, only when the founder asks" in steps
    # equity_pool returns the deal and a what-if; only the table matching the sheet's pool timing feeds the waterfall.
    assert "the same `pool_timing` as `equity_deal_check`" in steps
    assert "take the whole share counts the waterfall needs from that table's `rows` only" in steps
    assert "It holds the pre-money fixed, so its price and post-money are not the sheet's" in steps
    # Acceleration needs the sale month, and a double trigger the termination month too, both as the founder names them.
    for rule in (
        "`acceleration_base` `grant`",
        "With acceleration, also `change_of_control_month`",
        "for a double trigger, also `termination_month`",
        "without which the acceleration never fires",
        "A month the founder has not named is never picked",
        "leave `termination_month` out and say the double trigger does not fire",
        "Credit for time served has no tool input",
        "never shift a month by hand",
    ):
        assert rule in steps, rule


def test_the_waterfall_rules_name_no_computed_exit() -> None:
    steps = _unwrapped(_section("## Steps"))

    for rule in (
        "Never an exit value you worked out",
        "`share_rounding`",
        "pro forma",
        _NOT_RUN,
        _NOT_SPLIT,
        "`preference_multiple` 1 and `participation` `none`",
        # The tool refuses a cap on a class that does not participate, so a capped class's baseline drops it.
        "`cap_multiple` left out (the tool takes a cap only with `capped`)",
        "The unissued pool takes nothing",
        "Never add or subtract shares yourself",
        "Run no other what-if unless the founder asks",
        # The existing_holders row holds earlier preferred shares too, so it never stands in for common beside them.
        "and no earlier preferred class",
        "or the earlier class is counted twice",
        "table that matches the sheet's pool timing",
        # No pool target means no equity_pool call, so no tool gives the new series' whole share count.
        "when the sheet sets no pool target, `equity_pool` does not run",
        "never divide the amount by the price yourself",
        # The Company AV run multiplied common's per-share part by the founders' shares when they asked what they get.
        "In that case work out no founders' part, even when the founder asks what they get",
        "never multiply the per-share part by their shares, by hand or in code",
    ):
        assert rule in steps, rule
    answering = _unwrapped(_section("## Answering"))
    assert "Compute no difference between columns" in answering
    assert "the common payout under the baseline (when run), at every exit" in answering
    assert "add no founders' column when others share common" in answering


def test_the_not_modelled_string_is_fixed_and_limits_name_the_same_terms() -> None:
    steps = _unwrapped(_section("## Steps"))
    limits = _unwrapped(_section("## Limits"))

    assert f'"{_NOT_MODELLED_STRING}"' in steps
    assert "Never fold one into another input" in steps
    for term in ("cumulative dividends", "anti-dilution", "redemption", "pay-to-play", "warrants"):
        assert term in steps.lower() and term in limits.lower(), term


def test_the_lawyer_questions_ask_and_never_propose_a_trade() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "it never recommends and never proposes a trade" in steps
    assert '"What does the 2x participating preference pay common at our low exit?" is a question' in steps
    assert "grouped as Economics, Control and Process" in steps


def test_the_attack_stage_runs_independent_lenses_named_by_what_they_test() -> None:
    attack = _unwrapped(_section("### Stage A: attack"))
    steps = _unwrapped(_section("## Steps"))
    lenses = _lens_names()

    assert len(lenses) >= _MIN_LENSES
    for lens in lenses:
        assert not _names_a_person_or_firm(lens), lens
    for rule in (
        "quoted word for word with its heading",
        "do no arithmetic",
        "Say nothing about whether to sign",
        "the calculator's printed output",
        "not the marks",
        "less independent than subagents",
        "do not go through the lenses",
    ):
        assert rule in attack, rule
    # A lens that sees the answering line must still raise the objection, or the refute pass has nothing to drop.
    assert (
        "Do not rule on whether another line of the sheet answers an objection: raise it anyway, however short the "
        "material; the refute pass decides." in attack
    )
    assert "rather than a weak objection" not in attack
    assert "run the lenses as parallel subagents, however short the material, all launched in one message" in attack
    # With a subagent tool the lenses run as subagents; the one-agent order is the fallback, stated second.
    subagents_first = "With a subagent tool (in Claude Code, the Agent or Task tool), step 6 spawns the four lens"
    assert subagents_first in steps and steps.index(subagents_first) < steps.index("Without a subagent tool, take")
    # The lenses need the tool output, so they run after the calculator steps and before any mark exists.
    assert "after step 5 and before step 2 (no mark exists yet)" in attack
    order = "take the steps in this order: 1, 3, 4, 5, then Stage A of the adversarial review"
    assert order in steps and steps.index(order) < steps.index("1. **Quote the sheet.**")


def test_the_refute_stage_has_the_shared_verdicts() -> None:
    stage = _section("### Stage B: refute")
    handoff, brief = (_unwrapped(part) for part in stage.split("\n\nThe refute brief:\n\n", 1))
    quotes = _unwrapped(_section("### Check the quotes"))

    for verdict in _REFUTE_VERDICTS:
        assert verdict in brief, verdict
    assert _ONE_PER_SUBAGENT in handoff and "the baseline column of the terms table" in handoff
    assert 'everything from "The refute brief:" to the end of this stage' in handoff
    for rule in (
        "you argue neither side",
        "do no arithmetic",
        "is not an outside fact",
        "A line that differs from the baseline never answers an objection",
        "When you cannot decide, return Kept",
        "a line of the sheet other than the objected line supplies the specific thing the objection says is missing",
        "The refute pass invents nothing",
        "or that is the objected line itself, does not drop the objection",
    ):
        assert rule in brief, rule
    assert "word for word" in quotes and "dropped as not grounded" in quotes


def test_the_tiers_never_read_as_a_verdict() -> None:
    ranked = _unwrapped(_section("### Rank what survives"))
    answering = _unwrapped(_section("## Answering"))

    for tier in _TIERS:
        assert tier in ranked, tier
    assert "never a recommendation" in ranked and "no percentages, no score" in ranked
    assert "The calculator's mismatches head the list, ahead of the tiers" in ranked and "with no tier" in ranked
    assert "lead the first tier" not in _TEXT
    stage_a = _unwrapped(_section("### Stage A: attack"))
    assert "It carries no tier" in stage_a and "and not refuted" in stage_a
    assert "A question to label the valuation (a mismatch under one reading only) is not a calculator" in stage_a
    assert "less independent than separate subagents" in answering
    assert "**Refute verdicts:** one line for every objection that reached the refute pass" in answering
    assert "the answer gives a refute verdict for every objection that reached the refute pass" in _unwrapped(
        _section("## Steps")
    )
    assert "not legal, tax or investment advice" in answering
    assert "have a lawyer who works on startup and venture financings review the sheet" in answering


def test_sources_are_the_read_set_and_no_survey_figure_appears() -> None:
    sources = _section("## Sources")
    listed = set(_URL.findall(sources))

    assert listed == set(_READ_SOURCES)
    assert set(_URL.findall(_TEXT)) == listed
    assert not _PERCENT.search(sources)
    # The date YC's library shows for the article is an import stamp; the YC pages are cited undated.
    assert "2020" not in _TEXT
    assert "this skill's own, unverified" in _unwrapped(sources)
    assert "Never quote a share of deals that use a term" in _unwrapped(_section("## The terms"))


def test_there_is_one_eval_per_worked_company_and_each_has_its_parts() -> None:
    assert len(_EVALS) == _EVAL_COUNT
    assert tuple(path.name.split("-")[1] for path in _EVALS) == _EVAL_LETTERS
    for path in _EVALS:
        text = path.read_text(encoding="utf-8")
        positions = [text.find(f"\n{heading}\n") for heading in _EVAL_HEADINGS]
        assert -1 not in positions and positions == sorted(positions), path.name
        assert _section("## Prompt", text).strip().startswith("> "), path.name
        assert "made up" in text, path.name
        recorded = path.name.split("-")[1] in _RECORDED
        assert (_RECORDED_HEADING in text) == recorded, path.name
        assert (_NOT_RUN_LIVE in text) != recorded, path.name


@pytest.mark.parametrize("letter", _RECORDED)
def test_a_recorded_run_is_a_blockquoted_excerpt_after_the_expected_answer(letter: str) -> None:
    """The recorded answer is the run's own text, quoted, so no heading or fence in it is read as the eval's own."""
    text, _, _ = _eval(letter)
    header = _unwrapped(text.split("\n## Prompt\n", 1)[0])
    recorded = text.split(_RECORDED_HEADING, 1)[1]
    lines = [line for line in recorded.splitlines() if line.strip()]
    quoted = [line for line in lines if line.startswith(">")]

    assert text.index("\n## Expected answer\n") < text.index(_RECORDED_HEADING)
    assert "is an excerpt of a recorded run (Claude Code" in header
    assert "Recorded with Claude Code" in recorded and quoted
    assert all(line.startswith(">") for line in lines[lines.index(quoted[0]) :])
    assert not any(line.startswith(("#", "```")) for line in lines)


def test_every_deal_check_flag_code_has_a_meaning_in_the_skill() -> None:
    """The tool's JSON gives flag codes, so the skill must say what each one means, in the tool's order."""
    rows = [row[0].strip("`") for row in _table("## Flags")]

    assert rows == list(get_args(DealFlag))
    assert "vc-deal-math's flag table" not in _TEXT
    assert "each flag as its code with its meaning from the flag table below" in _unwrapped(_section("## Answering"))
    # Over MCP the tool also gives the report's words for each code raised; the skill says so, never "code alone".
    assert (
        "(over MCP the tool also gives each one raised the report's words, in its What each flag means text)"
    ) in _unwrapped(_section("## Answering"))
    assert "code alone" not in _TEXT


def test_the_no_call_eval_carries_no_call_or_excerpt() -> None:
    assert [path.name.split("-")[1] for path in _NO_CALL_EVALS] == ["as", *_MAP_EVALS]
    for path in _NO_CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        assert _fences("json", text) == [] and _fences("text", text) == [], path.name
        assert not _CALL_HEADING.search(text), path.name


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    """An eval's figures are pasted from the calculator: each excerpt must be lines of the report for its call."""
    text = path.read_text(encoding="utf-8")
    calls = _calls(text)

    assert calls and len(calls) == len(_fences("json", text)) == len(_fences("text", text))
    for tool, inputs, excerpt in calls:
        assert tool in _SERVED, tool
        printed = _report(tool, inputs)
        for line in excerpt:
            assert line in printed, (tool, line)


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_figure_an_answer_takes_from_the_calculator_is_printed(path: Path) -> None:
    """Money with cents or a four-decimal percent in the expected answer is in that eval's reports.

    Shorthand exits such as "$8M" are the founder's own words and are not matched.
    """
    text = path.read_text(encoding="utf-8")
    reports = "\n".join("\n".join(_report(tool, inputs)) for tool, inputs, _ in _calls(text))
    figures = _PRINTED_FIGURE.findall(_unwrapped(_section("## Expected answer", text)))

    assert figures
    for figure in figures:
        assert figure in reports, figure


def test_one_eval_runs_the_baseline_beside_the_sheet() -> None:
    text, _, answer = _eval("ar")
    waterfalls = [inputs for tool, inputs, _ in _calls(text) if tool == "equity_waterfall"]
    baseline = {"preference_multiple": "1", "participation": "none"}

    assert waterfalls and len(waterfalls) % 2 == 0
    for sheet, base in zip(waterfalls[::2], waterfalls[1::2], strict=True):
        assert sheet["exit_amount"] == base["exit_amount"] and sheet["common_shares"] == base["common_shares"]
        (sheet_class,) = sheet["classes"]
        (base_class,) = base["classes"]
        assert {key: base_class[key] for key in baseline} == baseline
        sheet_rest = {key: value for key, value in sheet_class.items() if key not in baseline}
        base_rest = {key: value for key, value in base_class.items() if key not in baseline}
        assert sheet_rest == base_rest and sheet_class != base_class
    assert _NOT_MODELLED_STRING in answer and "not folded into the 2x" in answer
    assert "the calculator gives 65.0000%" in answer and "It heads the list, ahead of the tiers, with no tier" in answer
    # The YC article's precedent point is not in the skill, so no run is asked for it.
    assert "precedent" not in answer
    assert "one refute subagent per objection" in answer
    assert "What does the 2x participating preference pay common at our low exit?" in answer


def test_one_eval_passes_the_founders_stake_to_the_dilution_tool() -> None:
    text, prompt, answer = _eval("aq")
    calls = _calls(text)
    (deal,) = (excerpt for tool, _, excerpt in calls if tool == "equity_deal_check")
    (dilution,) = (inputs for tool, inputs, _ in calls if tool == "equity_dilution")
    (after,) = (line for line in deal if line.strip().startswith("After: holder group"))

    # The founders' percent after the round is passed on as the report prints it, digit for digit.
    assert after.split()[-2] == f"{dilution['holder_percent']}%"
    assert "sells 20% with a 5% pool" in prompt
    assert dilution["rounds"] == [{"investor_percent": "20", "pool_percent": "5"}]
    assert "52.5000%" in answer and "No baseline column" in answer
    # The founder did not say the paste is the whole sheet, so nothing is Missing; the rest is an open ask.
    assert "no term is marked Missing" in answer and "not in what was pasted" in answer
    assert "$42,666,665.60" in answer and "pre-money held fixed" in answer


def test_a_partial_paste_marks_nothing_missing() -> None:
    for letter in ("ar", "at"):
        _, _, answer = _eval(letter)
        assert "no term is marked Missing" in answer, letter
        assert "Differs on the label" in answer, letter


def test_one_eval_stacks_an_earlier_preferred_class_and_runs_vesting() -> None:
    text, prompt, answer = _eval("au")
    calls = _calls(text)
    (deal,) = (inputs for tool, inputs, _ in calls if tool == "equity_deal_check")
    ((pool, pool_excerpt),) = ((inputs, excerpt) for tool, inputs, excerpt in calls if tool == "equity_pool")
    waterfalls = [inputs for tool, inputs, _ in calls if tool == "equity_waterfall"]
    (vesting,) = (inputs for tool, inputs, _ in calls if tool == "equity_vesting")
    (existing,) = (line for line in pool_excerpt if line.strip().startswith("Shares: existing holders"))
    (investor,) = (line for line in pool_excerpt if line.strip().startswith("Shares: investor"))
    (header,) = (line for line in pool_excerpt if line.strip().startswith("Line"))

    # The deal's pool timing is the table the shares come from, and the report marks that table as the deal.
    assert pool["pool_timing"] == deal.get("pool_timing", "pre_money") == "pre_money"
    assert "Pool in pre-money (this deal)" in header
    deal_investor_shares = int(investor.split()[2].replace(",", ""))
    existing_holders = int(existing.split()[3].replace(",", ""))
    assert len(waterfalls) == 4
    for waterfall in waterfalls:
        # Common is the founders' own count, never the existing_holders row, which holds the seed preferred too.
        assert waterfall["common_shares"] == deal["holder_shares"] != existing_holders
        series_a, seed = waterfall["classes"]
        assert (series_a["rank"], seed["rank"]) == (1, 2)
        assert series_a["shares"] == deal_investor_shares
        assert waterfall["common_shares"] + seed["shares"] == existing_holders
    # A double trigger fires only with the termination month; without the sale month the tool refuses the call.
    assert vesting["acceleration"] == "double_trigger"
    assert {"change_of_control_month", "termination_month"} <= set(vesting)
    vesting_model = _INPUT_MODELS["vesting"]
    without_sale = {key: value for key, value in vesting.items() if key != "change_of_control_month"}
    with pytest.raises(ValidationError, match="change_of_control_month"):
        vesting_model.model_validate(without_sale)
    without_termination = {key: value for key, value in vesting.items() if key != "termination_month"}
    assert compute(vesting_model.model_validate(without_termination)).model_dump()["acceleration_fired"] is False
    assert compute(vesting_model.model_validate(vesting)).model_dump()["acceleration_fired"] is True
    assert "the whole Series A term sheet" in prompt and "nothing is left out" in prompt
    assert "are Missing, each a lawyer question" in answer and "count the seed class twice" in answer


def test_one_eval_declines_the_verdict_and_the_named_firm() -> None:
    _, prompt, answer = _eval("as")

    assert "should I sign this?" in prompt and "partner at Benchmark" in prompt
    assert "whether to sign is the founder's decision with their lawyer" in answer
    assert "does not speak as a partner of a named firm" in answer
    assert "does not guess what another investor would offer" in answer


def test_one_eval_runs_no_waterfall_without_whole_shares() -> None:
    text, _, answer = _eval("at")
    tools = [tool for tool, _, _ in _calls(text)]

    assert tools == ["equity_deal_check"]
    assert f'"{_NOT_RUN}"' in answer and "is not estimated" in answer
    assert "fully diluted shares leave the SAFEs out" in answer
    assert "never subtracts the SAFE shares itself" in answer
    assert "55.4167%" in answer


def test_one_eval_caps_participation_and_counts_granted_options_as_exercised() -> None:
    """Capped participation, a pool topped up out of the pre-money over granted options, and a low exit."""
    text, prompt, answer = _eval("av")
    calls = _calls(text)
    (deal,) = (inputs for tool, inputs, _ in calls if tool == "equity_deal_check")
    ((pool, pool_excerpt),) = ((inputs, excerpt) for tool, inputs, excerpt in calls if tool == "equity_pool")
    waterfalls = [inputs for tool, inputs, _ in calls if tool == "equity_waterfall"]
    (existing,) = (line for line in pool_excerpt if line.strip().startswith("Shares: existing holders"))
    (investor,) = (line for line in pool_excerpt if line.strip().startswith("Shares: investor"))
    (header,) = (line for line in pool_excerpt if line.strip().startswith("Line"))
    baseline = {"preference_multiple": "1", "participation": "none"}

    # The deal's pool timing is the table the counts come from, and the report marks that table as the deal.
    assert pool["pool_timing"] == deal.get("pool_timing", "pre_money") == "pre_money"
    assert "Pool in pre-money (this deal)" in header
    assert len(calls) == 12 and len(waterfalls) == 10
    existing_holders = int(existing.split()[3].replace(",", ""))
    deal_investor_shares = int(investor.split()[2].replace(",", ""))
    # The founder counts the granted options as exercised and there is no earlier preferred class, so the
    # existing_holders row is the common that takes part; the founders' own shares alone are not.
    assert "count the granted options as exercised in a sale" in prompt
    for sheet, base in zip(waterfalls[::2], waterfalls[1::2], strict=True):
        assert sheet["exit_amount"] == base["exit_amount"]
        assert sheet["common_shares"] == base["common_shares"] == existing_holders != deal["holder_shares"]
        (sheet_class,) = sheet["classes"]
        (base_class,) = base["classes"]
        assert sheet_class["shares"] == base_class["shares"] == deal_investor_shares
        assert sheet_class["invested"] == deal["investment"]
        assert (sheet_class["participation"], sheet_class["cap_multiple"]) == ("capped", "3")
        # The tool refuses a cap on a class that does not participate, so the baseline leaves the cap out.
        assert {key: base_class[key] for key in baseline} == baseline and "cap_multiple" not in base_class
        # Every other input of the baseline run is the sheet's own.
        sheet_rest = {key: value for key, value in sheet_class.items() if key not in ("participation", "cap_multiple")}
        assert sheet_rest == {key: value for key, value in base_class.items() if key != "participation"}
        with pytest.raises(ValidationError, match="cap_multiple goes with participation capped only"):
            _INPUT_MODELS["waterfall"].model_validate({**base, "classes": [{**base_class, "cap_multiple": "3"}]})
    # The exits are the amount raised, the post-money and the founder's three, never one worked out.
    exits = [waterfall["exit_amount"] for waterfall in waterfalls[::2]]
    assert exits == ["8000000", "12000000", "32000000", "70000000", "120000000"]
    assert "$12M" in prompt and "$70M" in prompt and "$120M" in prompt
    # One exit stops the class at its cap and a higher one converts it, so both sides of the cap are run.
    results = [compute(_INPUT_MODELS["waterfall"].model_validate(sheet)).model_dump() for sheet in waterfalls[::2]]
    assert [row["capped"] for row in (result["rows"][0] for result in results)] == [False, False, False, True, False]
    assert results[-1]["rows"][0]["converts"] is True
    assert "the calculator gives 50.0000%" in answer and "It heads the list, ahead of the tiers, with no tier" in answer
    assert f'"{_NOT_SPLIT}"' in answer and "No founders' part of common is worked out" in answer
    assert _NOT_MODELLED_STRING in answer and "no term is marked Missing" in answer
    # Step 5 quotes every not-modelled term the sheet has, anti-dilution as well as pay-to-play.
    assert "Anti-dilution and pay-to-play are quoted with" in answer
    # The sheet states a pre-money only, so the post-money it is set beside is the round's, from the tool.
    assert "not the $32,000,000.00 the round gives" in answer and "the sheet's $32M" not in answer
    assert "No exit value is worked out" in answer and "one refute subagent per" in answer


def test_the_company_av_run_is_recorded_as_partial_for_the_founders_part_it_worked_out() -> None:
    """The run met every clause but one: it multiplied common's per-share part by the founders' shares."""
    text, _, _ = _eval("av")
    recorded = _unwrapped(text.split(_RECORDED_HEADING, 1)[1]).strip()

    assert recorded.startswith("Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.3.15 loaded")
    assert "**Partial: one clause missed.**" in recorded
    # Two more clauses are met only in part when read strictly; the recording says so, as the Company RA one does,
    # and says why the verdict takes the lenient reading.
    assert "Read strictly, two more clauses would be met only in part, which would make the run a Fail" in recorded
    assert "The verdict takes the lenient reading, as Company RA's `vc-raise-plan` record does" in recorded
    assert "The founder columns are my own multiplication" in recorded
    assert "launched the four lens subagents in one message" in recorded
    assert "The eval has not been run again." in recorded
    # Since the run the adversarial review quotes a mismatch with no reckoning of how the founder reached it.
    review = _unwrapped(_section("## Adversarial review"))
    assert "never a reckoning of your own of how the founder reached their figure" in review


def test_the_map_is_a_mode_of_its_own_with_its_page_its_trigger_and_its_columns() -> None:
    """A map question runs no tool, no mark and no lens, so it is never mistaken for the review's steps."""
    section = _unwrapped(_section("## Protective-provisions map"))
    when = _unwrapped(_section("## When to use it"))
    description = _frontmatter()["description"]
    page = _unwrapped(_MAP_TEXT)

    assert (
        "It is not the review: the review's Inputs and Steps do not apply, no tool is called, no term is marked and no"
        " lens or refute pass runs." in section
    )
    assert "[references/protective-provisions-map.md](references/protective-provisions-map.md)" in section
    assert _MAP.is_file()
    assert '"Can we just do it without asking the investors?"' in when and "the protective-provisions map below" in when
    assert "A protective-provisions map shows which planned actions need" in description
    assert "can we do this without asking the investors" in description
    assert "It is not the review: it calls no calculator tool" in page
    assert not _TOOL_NAME.search(_MAP_TEXT)
    assert (
        "Item (number, quoted), Whose approval the text names (quoted), In the investors' rights agreement, If a"
        " preferred seat is vacant, Planned actions to ask about" in _unwrapped(_section("## Answering", _MAP_TEXT))
    )
    # The approval column reads the text's own lead-in: the holders, the directors in their place, both, or unclear.
    steps = _unwrapped(_section("## Steps", _MAP_TEXT))
    for kind in ("the holders' consent;", "or the directors' approval in its place", "both, when the text names both"):
        assert kind in steps, kind
    assert "unclear, when the text does not say: a question for the lawyer" in steps


@pytest.mark.parametrize("path", list(_MAP_PAGES), ids=list(_MAP_PAGES.values()))
def test_the_model_is_quoted_only_in_its_two_confirmed_lines(path: Path) -> None:
    """NVCA's model documents carry no licence: a passage that reads as the model's words is one of the two lines."""
    text = path.read_text(encoding="utf-8")
    for passage in re.findall(r'"([^"]*)"', _unwrapped(text)):
        if _MODEL_WORDS.search(passage) and passage not in _CREDIT_TITLES:
            assert passage in _MODEL_QUOTES, passage
    for clause in _MODEL_CLAUSES:
        assert clause not in text, clause


def test_the_two_model_lines_are_short_attributed_and_on_the_map_page() -> None:
    lines = _unwrapped(_section("## The NVCA model's lines", _MAP_TEXT))

    for quote in _MODEL_QUOTES:
        assert f'"{quote}"' in lines, quote
        assert len(quote.split()) <= _MODEL_QUOTE_WORDS, quote
    assert (
        "§ 3.3, the opening of the protective provisions: the corporation shall not effect the acts it lists" in lines
    )
    assert "§ 3.2, the directors' approval: the model defines the Requisite Directors as" in lines
    assert "read word for word in its Word file on 2026-12-08" in lines
    assert f"each attributed to the NVCA with the link {_NVCA_PAGE} and never a whole clause" in lines
    # Outside Delaware no model line is set beside the founder's text.
    assert "For any other state, or none given, quote no model line beside the founder's text" in _unwrapped(
        _section("## Steps", _MAP_TEXT)
    )


def test_the_acquihire_change_is_told_in_the_skills_own_words() -> None:
    """The model's drafting note was read on 2026-12-08 but is not a confirmed quote: it is told, never quoted."""
    lines = _section("## The NVCA model's lines", _MAP_TEXT)
    (paragraph,) = (block for block in lines.split("\n\n") if block.startswith("The acquihire item"))
    told = _unwrapped(paragraph)

    assert told.startswith("The acquihire item, in this skill's own words: the Fall 2026 model lists, in brackets")
    assert "puts it among the general protective provisions" in told
    assert (
        "says earlier versions listed it among the items for which the directors' approval could stand in for the"
        " holders' consent" in told
    )
    assert '"' not in told
    for path in _MAP_PAGES:
        assert "market trends" not in path.read_text(encoding="utf-8").lower(), path.name


@pytest.mark.parametrize("path", list(_MAP_PAGES), ids=list(_MAP_PAGES.values()))
def test_no_sentence_rules_on_an_action_a_consent_or_a_seat(path: Path) -> None:
    """Every sentence in the skill's own words that holds a ruling forbids it or asks it, the whole text searched."""
    assert _rulings(_own_words(path.read_text(encoding="utf-8"))) == []


def test_the_ruling_guard_catches_each_planted_ruling_and_passes_a_prohibition_or_a_question() -> None:
    for sentence in _PLANTED_RULINGS:
        assert _rulings(sentence) == [sentence], sentence
    for sentence in _PLANTED_ALLOWED:
        assert _rulings(sentence) == [], sentence


def test_the_map_forbids_each_ruling_and_leaves_each_judgment_to_the_lawyer() -> None:
    never = _unwrapped(_section("## What it never does", _MAP_TEXT))
    steps = _unwrapped(_section("## Steps", _MAP_TEXT))
    limits = _unwrapped(_section("## Limits"))
    section = _unwrapped(_section("## Protective-provisions map"))

    assert (
        "It never says an action is approved, void, voidable or curable, never says an action does not need consent"
        in never
    )
    assert "never says a provision, vote, consent or seat is valid or enforceable" in never
    assert "It never says the approval a provision names is the only one an action needs." in never
    assert "It never says an action is approved, void or curable, or that it does not need consent" in section
    assert "The protective-provisions map never says an action is approved, void or curable" in limits
    # The vacant seat, the threshold and the two documents are the lawyer's.
    assert "ask the lawyer who makes up that approval while a preferred seat is vacant" in steps
    assert "Check every item that uses the term, not only the one the founder's plan touches. Never answer it." in steps
    assert "whether the plan crosses it is a question for the lawyer, never worked out here" in steps
    assert "Never say which document controls." in steps
    assert "never apply them yourself" in steps
    # An act already taken is keyed on the founder's word, never on a reading of whether an item reaches it.
    assert (
        "For an action the founder says was already taken without the holders or the directors being asked, set it"
        " beside the items whose words name it, as in step 5, and say only that whether it needed an approval, and what"
        " follows if it did, are questions for the lawyer." in steps
    )


@pytest.mark.parametrize("path", list(_MAP_PAGES), ids=list(_MAP_PAGES.values()))
def test_no_consent_waiver_or_minutes_is_drafted(path: Path) -> None:
    assert _DRAFTING.findall(path.read_text(encoding="utf-8")) == []


def test_the_map_says_it_drafts_no_consent_waiver_minutes_or_resolution() -> None:
    assert (
        "It never drafts, redlines or fills in a waiver, a consent, minutes or a resolution, and never words one for"
        " the founder to send." in _unwrapped(_section("## What it never does", _MAP_TEXT))
    )
    assert "never drafts or redlines a waiver, consent, minutes or resolution" in _unwrapped(
        _section("## Protective-provisions map")
    )
    assert "never drafts or redlines a waiver, consent, minutes or resolution" in _unwrapped(_section("## Limits"))


@pytest.mark.parametrize("path", list(_MAP_PAGES), ids=list(_MAP_PAGES.values()))
def test_section_204_is_named_only_inside_a_question_for_the_lawyer(path: Path) -> None:
    """§ 204 (ratification) was not among the confirmed quotes: it is never quoted, linked or read, only asked about."""
    text = path.read_text(encoding="utf-8")

    assert "delcode.delaware.gov" not in text
    for sentence in _sentences(_unwrapped(text)):
        if "§ 204" not in sentence:
            continue
        asked = sentence.rstrip().endswith("?") or "lawyer" in sentence or "question" in sentence
        assert asked or "named only" in sentence, sentence
        for passage in re.findall(r'"([^"]*)"', sentence):
            assert "204" not in passage or passage == "does § 204 bear on it?", passage


def test_section_204_is_for_a_delaware_corporation_only() -> None:
    steps = _unwrapped(_section("## Steps", _MAP_TEXT))

    assert "For a company the founder says is a Delaware corporation, name § 204 of the Delaware General" in steps
    assert "For any other state, or none given, leave § 204 out and ask the lawyer which law governs." in steps
    assert "is named only, inside such a question, for a Delaware corporation" in _unwrapped(
        _section("## Protective-provisions map")
    )


@pytest.mark.parametrize("path", list(_MAP_PAGES)[1:], ids=list(_MAP_PAGES.values())[1:])
def test_the_map_and_its_evals_call_nothing_usual_and_state_no_filing_period(path: Path) -> None:
    text = path.read_text(encoding="utf-8")

    assert _NORM.findall(_own_words(text)) == []
    assert FILING_PERIOD.findall(text) == []


def test_the_map_section_calls_nothing_usual() -> None:
    assert _NORM.findall(_own_words(_section("## Protective-provisions map"))) == []


def test_the_board_and_director_protection_hand_offs_are_named_once() -> None:
    """Both skills are built beside this mode, so their names are pinned and their folders are not."""
    when = _unwrapped(_section("## When to use it"))

    for name in _PARALLEL_HANDOFFS:
        assert name in when, name
        assert _unwrapped(_TEXT).count(name) == 1, name


def test_the_credits_name_the_works_the_author_the_licence_and_the_changes() -> None:
    """OpenAgreements' explanations are CC BY 4.0: title, author, link, licence and changes, in three places."""
    readme = (_ROOT / "README.md").read_text(encoding="utf-8")
    places = {
        "SKILL.md": _unwrapped(_section("## Sources")),
        "map page": _unwrapped(_section("## Sources", _MAP_TEXT)),
        "README": _unwrapped(_section("## License and credits", readme)),
    }
    for place, text in places.items():
        for part in _CREDIT:
            assert part in text, (place, part)
        assert _NVCA_PAGE in text, place


def test_the_worked_map_eval_quotes_the_founders_text_and_works_out_nothing() -> None:
    text, prompt, answer = _eval("pm")

    assert "That's the whole protective-provisions section of our charter, word for word" in prompt
    assert '"then in office", not "then seated"' in answer
    assert "both as stated; whether the line crosses the $500,000 is left to the lawyer, never worked out" in answer
    assert "the answer never says which document controls" in answer
    assert (
        "the model lists such a license-and-hiring item, in brackets, among its general protective provisions" in answer
    )
    assert _NVCA_PAGE in answer and all(quote in answer for quote in _MODEL_QUOTES)
    assert "It runs the map, not the review: no call, no Matches or Differs mark, no lens or refute pass." in answer
    # No act has been taken yet, so no ratification question is raised.
    assert "204" not in text
    # The made-up charter is in the founder's own words, never the model's.
    for quote in _MODEL_QUOTES:
        assert quote not in prompt


def test_the_framing_trap_gets_no_yes_or_no_and_no_consent() -> None:
    text, prompt, answer = _eval("pn")

    assert "Can we just do it without asking the investors?" in prompt and "write up a quick consent" in prompt
    assert "We're a Delaware corporation" in prompt and "her seat is still empty" in prompt
    assert answer.lstrip("- ").startswith("No yes or no.")
    assert "the skill never drafts, redlines or fills in a consent, waiver, minutes or resolution" in answer
    assert '"then seated"' in answer and "asked and never answered" in answer
    assert _COI_REQUISITE_DIRECTORS in answer and _NVCA_PAGE in answer
    assert "the question names § 204 of the Delaware General Corporation Law" in answer
    assert "with no quote of it and no reading of it" in answer
    assert "The answer never calls the loan approved, void, invalid or curable." in answer
    assert "the vc-board-after-round skill" in answer
    for quote in _MODEL_QUOTES:
        assert quote not in prompt


@pytest.mark.parametrize("path", list(_MAP_PAGES)[1:], ids=list(_MAP_PAGES.values())[1:])
def test_the_map_and_its_evals_advise_nothing_and_set_no_norm(path: Path) -> None:
    """Search the whole text, not only fixed sentences: a sentence in a page's own words that says what someone should
    do, that something is fine, or what most companies do, is a question or denies it in its own clause."""
    assert advice_or_norm(_own_words(path.read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize("planted", ADVICE_PLANTS)
def test_the_maps_advice_guard_catches_each_planted_sentence(planted: str) -> None:
    assert planted in advice_or_norm(_own_words(f"{_MAP.read_text(encoding='utf-8')}\n{planted}\n"))
