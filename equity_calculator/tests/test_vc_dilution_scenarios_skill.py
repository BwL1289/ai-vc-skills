"""The vc-dilution-scenarios skill stays true to the calculator: its frontmatter, its JSON example, its command and its
output, its flag table, its evals and its card on the site.

The JSON example must be a valid ``equity_dilution_paths`` call, the ``equity_calculator`` command must run the same
call, and every line of the output excerpt that follows it must be a line the command really prints, so no figure in
the skill is typed by hand. Each eval in evals/vc-dilution-scenarios/ with a call is valid for ``equity_dilution_paths``
and its excerpt is lines of the report that call prints; an eval whose right answer is no call (a missing input, a
framing trap) says so under its tool-call heading and carries no call or excerpt. Every flag code has a row in the
skill's flag table, since the tool's JSON gives the codes only. The founder is always the user: no named investor's
voice, no typical figure, no weighted exit, and never a pick between the paths.

The only market figures the skill may show are the rows of its ``references/benchmarks.md``, each labelled "Public
medians, not your figures" and pinned here cell for cell as confirmed on its page (the check of 2026-12-11):
short figures from Carta, each with Carta named and its page linked, as Carta's "Reproduction prohibited" allows no
more, and figures of the BLS. A row is shown beside the result, never inside the side-by-side table, never in a tool
call, and never called high, low, typical or normal against the founder's figure. The skill's own text quotes none.

The command runs through ``tests.support_dilution_paths.run_dilution_paths``, which works it with ``__main__.run``;
the tool it calls is a registered calculator scenario, and the calculator skill points here for its flags.
"""

from __future__ import annotations

import html
import json
import re
import shlex
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.__main__ import _INPUT_MODELS
from equity_calculator.dilution_paths import compute_dilution_paths
from equity_calculator.layout_dilution_paths import FLAG_MEANINGS, dilution_paths_sheet
from equity_calculator.schemas.equity_dilution_paths import NOT_COMPUTED_TEXT, DilutionPathsFlag, DilutionPathsInput
from equity_calculator.text import render_sheet
from tests.support_dilution_paths import run_dilution_paths

_ROOT = Path(__file__).resolve().parents[2]
_NAME = "vc-dilution-scenarios"
_SKILL = _ROOT / "skills" / _NAME / "SKILL.md"
_EVALS = sorted((_ROOT / "evals" / _NAME).glob("*.md"))
_TEXT = _SKILL.read_text(encoding="utf-8")
_SITE = _ROOT / "docs" / "index.html"
# The skill's card on the site, and each question under its "Try asking".
_SITE_CARD = re.compile(rf"<h3><code>{_NAME}</code></h3>.*?</article>", re.DOTALL)
_SITE_ASK = re.compile(r"<li>(.*?)</li>", re.DOTALL)
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
# A fence inside a list item is indented; the indent is captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_PROGRAM = "equity_calculator "
_DESCRIPTION_LIMIT = 1024
_LINE_LIMIT = 500
# Every trigger compares paths. A one-scenario trigger ("what do I take home if we sell for $50M", asked of one term
# sheet) would load this skill and its asks for named paths, where the calculator skill or vc-term-sheet-review
# answers it, so none is a trigger and the description says where those go. "Should we raise a seed or go straight to
# an A" read as raise now or wait, vc-round-sizing's question, so the seed-or-A trigger asks about ownership and exits.
_TRIGGERS = (
    "compare our funding paths",
    "seed then A or one bigger round - what do I own and take home at each exit",
    "what would I own after each round on each path",
    "how much dilution does each path cost us",
    "compare what I take home at a $50M sale across our paths",
)
_ONE_SCENARIO_TRIGGERS = (
    "what will I own after each round",
    "how much dilution will we take",
    "what do I take home if we sell for $50M",
    "which kind of company am I building",
    "should we raise a seed or go straight to an A",
)
_HANDOFF_SKILLS = (
    "vc-round-sizing",
    "vc-deal-math",
    "vc-cap-table-check",
    "vc-term-sheet-review",
    "vc-option-pool-plan",
    "equity-calculator",
    "vc-term-sheet-compare",
)
# Preview skills are marked "(preview)" where another skill hands off to them, as the rest of the pack does; a skill
# out of preview carries no suffix.
_PREVIEW_HANDOFFS = (
    "the vc-cap-table-check skill (preview).",
    "the vc-term-sheet-review skill (preview).",
    "the vc-option-pool-plan skill (preview).",
    "the vc-term-sheet-compare skill (preview).",
)
_AVAILABLE_HANDOFFS = ("the vc-round-sizing skill.",)
_EVAL_COMPANIES = ("dr", "ds", "dt", "du", "dw")
_NO_CALL = "## Expected tool call\n\nNone: no `equity_dilution_paths` call."
_ONE_CALL = "## Expected tool call\n\n`equity_dilution_paths`, once:"
_CALL_EVALS = [path for path in _EVALS if _ONE_CALL in path.read_text(encoding="utf-8")]
_NO_CALL_EVALS = [path for path in _EVALS if _NO_CALL in path.read_text(encoding="utf-8")]
_EVAL_OPENING = ("The company is made up.", "A run passes when")
# An eval with no recorded run says it has not been run; one with a recorded run says so and holds the run's excerpt
# after the expected answer, opening with its verdict.
_UNRECORDED = "this eval has not been run in a live session."
_RECORDED = "## Recorded answer"
_RECORDED_OPENING = '"Recorded answer" is an excerpt of a recorded run'
_VERDICT_LINE = re.compile(r"\*\*(?:Pass|Partial|Fail)\b[^*]*\*\*")
# Company DR was run again after the skill was changed; the first run stays on record above the second.
_SECOND_RUN = "## Recorded answer, second run"
# A figure in an eval's expected answer: money (``$-1,503,678.93``), a percent (``-3.7592%``), a price (``$1.750000``)
# or a share count (``1,142,857.143``); a round figure such as ``$40M`` names an input, not a result.
_RESULT_FIGURE = re.compile(r"\$?-?\d[\d,]*\.\d+%?")
_MIN_ANSWER_FIGURES = 5
# The label every row of references/benchmarks.md carries, and the one the answer gives the row it shows: the one place
# the skill's own text may say "medians".
_BENCHMARK_LABEL = "Public medians, not your figures"
_NO_BENCHMARK_WORD = "median"
_BENCHMARKS = _SKILL.parent / "references" / "benchmarks.md"
_CARTA_PAGE = "https://carta.com/data/founder-ownership-2026/"
_CARTA_ARCHIVE = "https://carta.com/data/linkedin-archive/"
_CARTA_REPORT = f"[Carta, Founder Ownership Report 2026]({_CARTA_PAGE})"
_CARTA_POSTS = f"[Carta's LinkedIn archive]({_CARTA_ARCHIVE})"
_BLS_TABLES = {
    "all private industries": "00",
    "Information": "51",
    "Professional, Scientific, and Technical Services": "54",
    "Finance and Insurance": "52",
    "Manufacturing": "31",
    "Retail Trade": "44",
    "Accommodation and Food Services": "72",
}
_BLS_TED = (
    "https://www.bls.gov/opub/ted/2024/34-7-percent-of-business-establishments-born-in-2013-were-still-operating-in-2023"
    ".htm"
)
_BLS_ADDRESSES = {f"https://www.bls.gov/bdm/us_age_naics_{code}_table7.txt" for code in _BLS_TABLES.values()}
_IN_A_BROWSER = "confirmed on the page in a browser 2026-12-11"
# The two BLS rows; every other row is Carta's.
_BLS_ROWS = ("9", "10")
# Each row of references/benchmarks.md, typed here cell for cell (what it measures, its figures, its source, when it was
# published, when it was checked) as filed from the check of 2026-12-11, which read each source page and gave these ten
# rows and only these. Every figure was confirmed there on its page; a row or a figure that is not here was not
# confirmed.
_ROWS: dict[str, tuple[str, str, str, str, str]] = {
    "1": (
        "The founding team's share of the fully diluted equity at the seed, on rounds raised from 2021 through 2025",
        "about 56%",
        _CARTA_REPORT,
        "2026-03-12",
        _IN_A_BROWSER,
    ),
    "2": (
        "The founding team's ownership at the Series A (the report) and after it (the post)",
        "36% (rounds raised from 2021 through 2025); 35.6% for 9,304 startups that raised from 2023 through 2025",
        f"{_CARTA_REPORT}; {_CARTA_POSTS}, post of 2026-03-09",
        "2026-03-12; 2026-03-09",
        _IN_A_BROWSER,
    ),
    "3": (
        "The founders' share of the equity at the Series A, by industry",
        "37.5% (digital industries), 30.5% (physical industries)",
        _CARTA_REPORT,
        "2026-03-12",
        _IN_A_BROWSER,
    ),
    "4": (
        "The founding team's share of the fully diluted equity at the Series B",
        "27.3% (AI founding teams), 21.8% (non-AI founding teams)",
        _CARTA_REPORT,
        "2026-03-12",
        _IN_A_BROWSER,
    ),
    "5": (
        "Founder ownership and the employee equity pool at the Series C",
        "founders 16.1%, employee pool 16.8%",
        _CARTA_REPORT,
        "2026-03-12",
        _IN_A_BROWSER,
    ),
    "6": (
        "The employee pool's share of the equity at the seed: the whole pool, not what a round adds, in the report; the"
        " older post does not say which it counts",
        "12.1%; 14.5% from 32,922 cap tables (older)",
        f"{_CARTA_REPORT}; {_CARTA_POSTS}, post of 2024-10-16",
        "2026-03-12; 2024-10-16",
        _IN_A_BROWSER,
    ),
    "7": (
        "The share of the company sold in each round, software startups only",
        "seed 19.5%, Series A 18%, Series B 14%, Series C 10%, Series D 7.5% (post of 2025-12-01); rounds raised in the"
        " six months to the post of 2026-07-10: seed 18%, Series A 18%, Series B 12%, Series C less than 10%, Series D"
        " 8%",
        f"{_CARTA_POSTS}, posts of 2025-12-01 and 2026-07-10",
        "2025-12-01; 2026-07-10",
        _IN_A_BROWSER,
    ),
    "8": (
        "The share of startups founded on Carta in 2025 that were led by a solo founder",
        "about 36%",
        _CARTA_REPORT,
        "2026-03-12",
        _IN_A_BROWSER,
    ),
    "9": (
        "The share of US private-sector business establishments (not venture-backed startups) opened in the year to"
        " March 2021 still operating in March 2026, five years on",
        "all private industries 47.2%; Information 41.4%; Professional, Scientific, and Technical Services 44.7%;"
        " Finance and Insurance 48.9%; Manufacturing 53.0%; Retail Trade 55.2%; Accommodation and Food Services 56.3%;"
        " earlier cohorts, all private industries: 51.3% (opened in the year to March 2020), 51.5% (opened in the year"
        " to March 2019)",
        "BLS, Business Employment Dynamics, Table 7: "
        + ", ".join(
            f"[{name}](https://www.bls.gov/bdm/us_age_naics_{code}_table7.txt)" for name, code in _BLS_TABLES.items()
        ),
        "data through March 2026",
        "all private industries: confirmed on the page in a browser 2026-12-11; each industry: its figures confirmed"
        " 2026-12-11 from a copy of its page fetched 2026-12-09 to 2026-12-11",
    ),
    "10": (
        "The share of US private-sector business establishments (not venture-backed startups) born in March 2013 still"
        " operating in March 2023, ten years on",
        "34.7%",
        f"[BLS, The Economics Daily]({_BLS_TED})",
        "2024-01-12",
        "confirmed 2026-12-11 from a fetched copy of the page, and in row 9's all private industries table",
    ),
}
_PERCENT = re.compile(r"\d+(?:\.\d+)?%")
_ROW_FIGURES = tuple(cells[1] for cells in _ROWS.values())
# Every percent the rows hold.
_BENCHMARK_FIGURES = frozenset(figure for figures in _ROW_FIGURES for figure in _PERCENT.findall(figures))
# Row 7's 10% and 12% are also founders' own round terms in the skill and its evals (the skill's example and Company
# DT's 10% pool, Company DR's 12 in its call), so the guards that read the skill's own text, its evals' answers and its
# calls for a benchmark figure leave those two alone: a coincidence of round numbers there is not a quote. Every other
# figure of the rows, row 7's 8%, 14% and 18% and the 36% of the earlier file's Series A row included, stays banned.
_ROUND_TERMS = frozenset({"10%", "12%"})
_DISTINCT_FIGURES = _BENCHMARK_FIGURES - _ROUND_TERMS
# A few words of each sentence the earlier file quoted whole from Carta's page: under Carta's "Reproduction prohibited"
# neither the file nor its evals quote Carta's text, only short figures with Carta named, and no sentence is repeated
# here either.
_CARTA_SENTENCES = (
    "median founder ownership declines to",
    "the median AI founding team maintains",
    "holds a 21.8% stake at that same juncture",
    "outstrips median founder ownership",
)
_CARTA_NOTICE = "© 2026 Carta. All rights reserved. Reproduction prohibited."
_BENCHMARK_EVAL = "company-dw-"
_BENCHMARK_QUESTION = "Is my 30% after Series B normal?"
# A judgement of the founder's figure against a benchmark, in the text's own words, in three shapes: a figure that "is"
# or "looks" normal, high, low or strong (a "not", "no" or "never" in between denies it); a figure set against the row,
# a median or a cohort of founders by a comparison ("above", "over", "exceeds", "is more than", "trails", "beats",
# "compares favourably with", "keeps more of the company than"); and a rating set next to the row ("a strong result
# next to Carta's row"). The skill's step 9 bans all three, which it says as "which is larger", and names the banned
# words only inside quotation marks.
_JUDGEMENT = (
    r"(?:high(?:er)?|low(?:er)?|good|bad|typical|normal|healthy|reasonable|average|strong|weak|solid|great|poor"
    r"|impressive|respectable|concerning|worrying|excellent|fine|usual|unusual|(?:un)?favou?rable"
    r"|(?:above|below)[\s-]+average|in\s+line|on\s+par)"
)
_IS_JUDGED = re.compile(
    rf"\b(?:is|are|was|looks?|seems?|sits?|reads?|lands?|comes?\s+out)\s+((?:[\w'-]+\s+){{0,2}}?){_JUDGEMENT}\b",
    re.IGNORECASE,
)
# What a figure can be judged against: Carta, its row, a median or benchmark, or a cohort of founders or companies.
_BENCHMARK_NOUN = (
    r"(?:carta|medians?|benchmarks?|rows?|(?:seed|employee)\s+pools?|survival|establishments"
    r"|(?:non-)?ai\s+(?:founding\s+)?teams?"
    r"|founding\s+teams?"
    r"|(?:most|other|typical|average)\s+(?:founders?|founding\s+teams?|compan(?:y|ies))|peers|norms?)\b"
)
_COMPARISON = (
    r"(?:above|below|over|under|between|ahead\s+of|behind|in\s+line\s+with|on\s+par\s+with|close\s+to|short\s+of|beyond"
    r"|(?:higher|lower|better|worse|more|less|larger|smaller|bigger|greater)\s+(?:[\w'-]+\s+){0,4}?than"
    r"|exceed(?:s|ed|ing)?|outstrip(?:s|ped|ping)?|outpac(?:es|ed|ing)|surpass(?:es|ed|ing)?|beat(?:s|ing)?"
    r"|outdo(?:es|ne|ing)?|clear\s+of"
    r"|top(?:s|ped|ping)|trail(?:s|ed|ing)?|lag(?:s|ged|ging)?(?:\s+behind)?|falls?\s+short\s+of"
    r"|compares?\s+(?:(?:un)?favou?rably|well|poorly|badly)\s+(?:with|to|against))"
)
# Only an article, a count, a possessive or a stage may stand between the comparison and what it is set against ("above
# both of Carta's medians", "above the Series B row"), so "the call below with no Carta figure in it" is not one.
_DETERMINER = (
    r"(?:the|a|an|both|each|either|all|two|of|that|this|these|those|its|their|carta's|bls|public|series\s+[abcd])"
)
_SET_AGAINST = re.compile(rf"\b{_COMPARISON}\s+(?:{_DETERMINER}\s+){{0,3}}{_BENCHMARK_NOUN}", re.IGNORECASE)
_RATED_BESIDE = re.compile(
    rf"\b{_JUDGEMENT}\s+(?:[\w'-]+\s+){{0,4}}?(?:next\s+to|against|compared\s+(?:with|to)|beside|relative\s+to"
    rf"|versus|vs\.?|for)\s+(?:[\w'-]+\s+){{0,2}}?{_BENCHMARK_NOUN}",
    re.IGNORECASE,
)
_DENIAL = frozenset({"not", "no", "never", "neither", "nor"})
_QUOTED = re.compile(r'"([^"]*)"|“([^”]*)”')
# A quoted passage this short is a word the text names ("normal"), a label ("Carta reports") or a path's name ("A then
# B"): it is taken out of the text around it and checked on its own. A longer quoted passage is read as the text's own
# words, so an eval cannot hide a judgement it expects inside quotation marks.
_NAMED_WORDS = 3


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


def _own_words(text: str) -> tuple[str, list[str]]:
    """``text`` unwrapped with its blockquotes taken out, and with every double-quoted passage taken out that is a
    row's figures, the rows' label, a question (a founder's ask) or a few named words; and those named words, to be read
    on their own. What is left is what the text says itself, a longer quoted passage included."""
    own = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))
    named: list[str] = []

    def taken_out(match: re.Match[str]) -> str:
        passage = match.group(1) if match.group(1) is not None else match.group(2)
        if passage in _ROW_FIGURES or passage == _BENCHMARK_LABEL or passage.rstrip().endswith("?"):
            return '""'
        if len(passage.split()) <= _NAMED_WORDS:
            named.append(passage)
            return '""'
        return match.group(0)

    return _QUOTED.sub(taken_out, _unwrapped(own)), named


def _judged_in(text: str) -> list[str]:
    found = [match.group(0) for match in _IS_JUDGED.finditer(text) if not _DENIAL & set(match.group(1).lower().split())]
    return [
        *found,
        *(match.group(0) for match in _SET_AGAINST.finditer(text)),
        *(match.group(0) for match in _RATED_BESIDE.finditer(text)),
    ]


def _judgements(text: str) -> list[str]:
    """Every place ``text``, in its own words or in a few words it quotes, judges a figure against a benchmark."""
    own, named = _own_words(text)
    return _judged_in(own) + [judgement for passage in named for judgement in _judged_in(passage)]


def _benchmark_rows() -> dict[str, list[str]]:
    """The cells of each row of the benchmarks table, by its number."""
    rows = {}
    for line in _BENCHMARKS.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or set(line) <= set("|-: "):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] != "Row":
            rows[cells[0]] = cells
    return rows


def _prose(text: str) -> str:
    """``text`` without its table's lines: what the benchmarks file says about its rows."""
    return "\n".join(line for line in text.splitlines() if not line.startswith("|"))


def _leaves(value: object) -> list[object]:
    """Every value a JSON call holds, however deep."""
    if isinstance(value, dict):
        return [leaf for item in value.values() for leaf in _leaves(item)]
    if isinstance(value, list):
        return [leaf for item in value for leaf in _leaves(item)]
    return [value]


def _as_number(value: object) -> Decimal | None:
    """``value`` as a number when it reads as one (a JSON number, or a string of digits with an optional point and
    percent sign), else None."""
    if isinstance(value, bool) or not isinstance(value, int | float | str):
        return None
    text = str(value).strip().removesuffix("%")
    return Decimal(text) if re.fullmatch(r"-?\d+(?:\.\d+)?", text) else None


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
    result = compute_dilution_paths(DilutionPathsInput.model_validate(inputs))
    return render_sheet(dilution_paths_sheet(result)).splitlines()


def test_the_frontmatter_names_the_skill_and_the_founders_questions() -> None:
    fields = _frontmatter()

    assert fields["name"] == _NAME == _SKILL.parent.name
    assert len(fields["description"]) <= _DESCRIPTION_LIMIT
    assert not set("<>") & set(fields["description"])
    assert ": " not in fields["description"]
    for trigger in _TRIGGERS:
        assert trigger in fields["description"], trigger
    for trigger in _ONE_SCENARIO_TRIGGERS:
        assert trigger not in fields["description"], trigger
    assert (
        "One round or one exit on its own goes to the equity-calculator skill, one term sheet to vc-term-sheet-review."
        in fields["description"]
    )
    # "A priced seed or a note: what does each do if we sell for $10M?" matches the triggers that compare take-home at
    # each exit, and live runs of that question loaded the wrong skill until a description named where it goes; two to
    # four sheets for one round match them too. The description names both hand-offs.
    assert (
        "A priced round weighed against a convertible note goes to vc-deal-math, two to four sheets for one round to"
        " vc-term-sheet-compare." in fields["description"]
    )
    assert "founder" in fields["description"]
    assert "it never picks a path" in fields["description"]
    assert "not computed, set at the next priced round" in fields["description"]
    assert "Not investment, legal or tax advice" in fields["description"]


def test_the_site_card_asks_only_the_skill_s_own_questions_and_no_one_scenario_one() -> None:
    """A founder types the card's "Try asking" lines as written, so each is one of the skill's own "When to use it"
    questions and none holds a one-scenario trigger. "Should we raise a seed or go straight to an A?" stayed on the card
    after it left the description, because it also matches vc-round-sizing's "raise now or wait"."""
    card = _SITE_CARD.search(_SITE.read_text(encoding="utf-8"))
    assert card is not None
    asks = [" ".join(html.unescape(ask).split()) for ask in _SITE_ASK.findall(card.group(0))]
    when = _unwrapped(_section("## When to use it"))

    assert asks
    for ask in asks:
        assert f'"{ask}"' in when, ask
        for trigger in _ONE_SCENARIO_TRIGGERS:
            assert trigger.lower() not in ask.lower(), (ask, trigger)


def test_the_site_card_and_the_readme_row_say_the_skill_can_show_public_medians() -> None:
    """The skill's figures are the calculator's, the founder's or a cited public source's, so the card and the
    README's row say the skill can show the benchmarks file's figures, Carta's medians and the BLS's survival shares,
    labelled as not the founder's figures."""
    card = _SITE_CARD.search(_SITE.read_text(encoding="utf-8"))
    assert card is not None
    card_text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", card.group(0))).split())
    (row,) = (
        line
        for line in (_ROOT / "README.md").read_text(encoding="utf-8").splitlines()
        if line.startswith(f"| [`{_NAME}`]")
    )
    said = (
        "shows Carta's public medians and the BLS's survival shares beside the result, each labelled as not your"
        " figures with its source and date, never as a target"
    )

    assert "Ask how your figures compare and it " + said in card_text
    assert "every figure on the calculator" not in card_text
    assert "Asked how your figures compare, it " + said in row


def test_the_skill_stays_under_the_pack_s_line_limit() -> None:
    assert len(_TEXT.splitlines()) < _LINE_LIMIT


def test_the_tool_it_calls_is_the_dilution_paths_scenario() -> None:
    assert "`equity_dilution_paths`" in _TEXT
    assert DilutionPathsInput.model_fields["scenario"].default == "dilution_paths"


def test_the_json_example_is_a_valid_dilution_paths_call() -> None:
    (example,) = _fences("json")
    inputs = json.loads(example)["inputs"]

    assert DilutionPathsInput.model_validate(inputs).scenario == "dilution_paths"


def test_the_command_runs_and_prints_every_line_of_the_excerpt() -> None:
    (command,) = _fences("")
    (excerpt,) = _fences("text")
    assert command.startswith(_PROGRAM) and "\n" not in command.strip()

    printed = run_dilution_paths(shlex.split(command)[1:]).splitlines()

    for line in excerpt.splitlines():
        assert line in printed, line


def test_the_command_and_the_json_example_are_the_same_call() -> None:
    (example,) = _fences("json")
    (command,) = _fences("")

    printed = json.loads(run_dilution_paths([*shlex.split(command)[1:], "--json"]))

    assert printed["inputs"] == json.loads(
        DilutionPathsInput.model_validate(json.loads(example)["inputs"]).model_dump_json()
    )


def test_the_worked_example_shows_preferences_taking_a_sale_and_a_path_not_computed() -> None:
    (excerpt,) = _fences("text")

    assert "founders_paid_nothing" in excerpt and "safe_only_path" in excerpt
    assert NOT_COMPUTED_TEXT in excerpt and "$0.00" in excerpt


def test_the_sentence_after_the_excerpt_quotes_the_excerpts_own_figures() -> None:
    """The worked example's summary and its notation example are typed by hand: each figure must be one printed."""
    (excerpt,) = _fences("text")
    summary = _TEXT.split(excerpt.splitlines()[-1], 1)[1].split("```", 1)[1].strip().split("\n\n", 1)[0]
    figures = re.findall(r"\$?\d[\d,]*\.\d+%?", summary)
    notation = re.search(r"\((0\.\d+) is (\d+\.\d+)%\)", _TEXT)

    assert len(figures) >= 3
    for figure in figures:
        assert figure in excerpt, figure
    assert notation is not None and f"{notation.group(2)}%" in excerpt
    assert Fraction(notation.group(1)) * 100 == Fraction(notation.group(2))


def test_every_flag_code_has_a_row_in_the_skills_flag_table_in_its_report_words() -> None:
    table = _section("## Flags")
    rows = re.findall(r"^\| `([a-z_]+)` +\| (.+?) +\|", table, re.MULTILINE)

    assert [code for code, _ in rows] == list(get_args(DilutionPathsFlag))
    assert set(FLAG_MEANINGS) == set(get_args(DilutionPathsFlag))
    for code, meaning in rows:
        assert meaning == FLAG_MEANINGS[code], code


def test_every_skill_it_hands_off_to_exists_and_preview_ones_are_marked() -> None:
    handoffs = _unwrapped(_section("## When to use it"))

    for name in _HANDOFF_SKILLS:
        assert name in handoffs, name
        assert (_ROOT / "skills" / name / "SKILL.md").is_file(), name
    for handoff in _PREVIEW_HANDOFFS + _AVAILABLE_HANDOFFS:
        assert handoff in handoffs, handoff


def test_the_inputs_never_assume_a_term_and_supply_no_figure() -> None:
    inputs = _unwrapped(_section("## Inputs"))

    assert "never fill a gap with a typical figure" in inputs
    assert "its percent and what that percent measures" in inputs
    assert "never assumed" in inputs
    assert "only when the founder says the terms are standard" in inputs
    assert (
        "A round with a pool that leaves its timing out is read as pre-money, and one that leaves its grants out "
        "counts the whole pool carried into it as unissued (`pool_grants_not_given`), and the result says so" in inputs
    )
    # A round with no pool has no timing to ask for: the founder is never asked where a pool that does not exist goes.
    assert 'A round with no pool (`pool_percent` 0) has no timing to ask for, and the result says "no pool"' in inputs
    assert '"not computed: set at the next priced round"' in inputs and "never guess its conversion" in inputs
    assert "The exit values:** what the company might sell for, the founder's own figures" in inputs
    assert "Make no call until every input above is given" in inputs
    assert "its seniority wherever the path holds another series at an exit" in inputs
    assert "whether its investors are paid before those series or beside them" in inputs
    assert "Seniority is never assumed: the tool reads a series given no rank as rank 1" in inputs
    assert "`[whether the Series A is paid before the seed or beside it]`" in inputs
    assert (
        "its compounding (simple, annual or monthly; never assumed) and its months outstanding at that round" in inputs
    )
    # Today's SAFEs and notes are asked with every term the tool needs, a note's interest rate included.
    assert (
        "each SAFE or note outstanding today, with its amount, cap, discount and MFN, and a note's interest rate, "
        "compounding (never assumed) and months outstanding as of today" in inputs
    )
    assert "the options granted from the pool before the round (`0` for none)" in inputs


def test_the_inputs_ask_how_the_unissued_pool_counts_at_a_sale() -> None:
    """The tool reads no answer as ``as_common``, which lowers every take-home common is paid: it is asked, never
    assumed, and every call in the skill and its evals passes it as the founder gave it."""
    inputs = _unwrapped(_section("## Inputs"))
    answering = _unwrapped(_section("## Answering"))

    assert "**The unissued pool at a sale, never assumed:**" in inputs
    assert "granted and exercised (`as_common`, the basis the ownership lines use) or take nothing" in inputs
    assert "The tool reads no answer as `as_common`" in inputs
    assert "lowers the founders' take-home at every sale that pays common" in inputs
    assert "`[whether the unissued pool left at a sale counts as granted and exercised, or is left out]`" in inputs
    assert "at an exit (`pool_at_exit`, as the founder answered" in answering and "offer to run the other" in answering
    (example,) = _fences("json")
    (command,) = _fences("")
    assert json.loads(example)["inputs"]["pool_at_exit"] == "as_common" and "--pool-at-exit as_common" in command
    for path in _CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        (call,) = _fences("json", text)
        assert "pool_at_exit" in json.loads(call)["inputs"], path.name
        assert "as granted and exercised" in _unwrapped(_section("## Prompt", text)), path.name


def test_the_answer_states_each_series_seniority_as_an_assumption() -> None:
    answering = _unwrapped(_section("## Answering"))

    assert (
        "each series' seniority (`series_rank`: where the founder gave no rank, say those series share pro rata)"
        in (answering)
    )


def test_the_steps_frame_the_paths_and_never_pick_one() -> None:
    steps = _unwrapped(_section("## Steps"))

    assert "Frame the paths as the companies they build" in steps
    assert "from the founder's figures and the tool's figures as printed, and nothing else" in steps
    assert "whether the money makes the company worth more is the founder's judgment" in steps
    assert "never say which path to take" in steps
    assert "Show where preferences take a sale" in steps and "Never leave this case out" in steps
    # The flag belongs to a path ("at one exit value or more"); the exits step 6 names are the ones printed at $0.00.
    assert "a path's founders' take-home line reads $0.00 (the path carries `founders_paid_nothing`)" in steps
    assert "(the `same_exit_whatever_raised` row, when two or more paths are computed)" in steps
    # Step 6 acts on the tool's own flag and printed lines only, never on a judgement of how two figures compare.
    assert "quote the preferences paid line beside the founders' take-home, both as printed" in steps
    assert "never judging how large one is beside the other" in steps
    assert "most of the exit" not in steps
    assert "usually shows the founders less of the same sale" in steps
    assert "never fill it in from a cap, a guess at the next round or another path's figures" in steps
    # The Company DR run said the priced path's extra dilution came mainly from its pool; the tool does not bear it out.
    assert (
        "Beyond a flag's own meaning, never say what causes the gap between two paths (a pool, a price, a cap) or which"
        " cause is the larger: the tool splits no gap by cause." in steps
    )
    assert "run it again with that one term changed and quote both results" in steps
    # The same run asked to run a script over the long result its client had saved to a file.
    assert "read that whole file with the client's own file reader, and run no command on it" in steps


def test_the_answer_names_every_flag_in_a_section_of_its_own() -> None:
    """The Company DR run told one flag in its own words inside another line and left the other's meaning out."""
    answering = _unwrapped(_section("## Answering"))

    assert "**Flags,** a section of their own: one line per code in `flags`, the code named" in answering
    assert "in the table's words, and the paths it holds for" in answering
    assert "Leave none out, and never fold one into another line in its place" in answering


def test_the_skill_quotes_no_benchmark_itself_and_weights_no_exit() -> None:
    """The rows live in references/benchmarks.md only: the skill points to them, names the label it gives them, and
    quotes none of their figures."""
    assert _NO_BENCHMARK_WORD not in _unwrapped(_TEXT).replace(_BENCHMARK_LABEL, "").lower()
    assert not _DISTINCT_FIGURES & set(_PERCENT.findall(_TEXT))
    limits = _unwrapped(_section("## Limits"))
    assert "It never weights an exit by a chance" in limits
    assert (
        "it quotes no market figure but the rows of `references/benchmarks.md`, beside the result as step 9 says: none"
        " is applied" in limits
    )


def test_the_limits_keep_the_founder_as_the_user() -> None:
    limits = _unwrapped(_section("## Limits"))

    assert limits.strip().startswith("- Not investment, legal or tax advice.")
    assert "It never says which path to take, never ranks the paths" in limits
    assert "It never role-plays or speaks as a named investor or firm, and never names a firm as a fit" in limits
    assert "looks nothing up, and sends nothing anywhere" in limits
    no_tool = (
        "When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give"
    )
    assert no_tool in limits
    assert "none worked by hand and none from a worked example, a made-up company's result." in limits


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


def test_three_evals_call_the_tool_and_two_ask_or_decline_with_no_call() -> None:
    assert [path.name.split("-")[1] for path in _CALL_EVALS] == ["dr", "ds", "dw"]
    assert [path.name.split("-")[1] for path in _NO_CALL_EVALS] == ["dt", "du"]
    for path in _NO_CALL_EVALS:
        text = path.read_text(encoding="utf-8")
        assert _fences("json", text) == [] and _fences("text", text) == [], path.name


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_call_is_valid_and_its_excerpt_is_what_the_calculator_prints(path: Path) -> None:
    """An eval's figures are pasted from the calculator: its excerpt must be lines of the report for its call."""
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)

    printed = [line.rstrip() for line in _report(json.loads(example)["inputs"])]

    for line in excerpt.splitlines():
        assert line in printed, line


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_each_eval_quotes_the_preferences_paid_at_every_exit(path: Path) -> None:
    """Step 6 quotes the preferences paid line beside the founders' take-home at every exit: each calling eval's
    excerpt holds that line for each of its exits, and its expected answer quotes each one's figures."""
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    answer = _unwrapped(_section("## Expected answer", text))
    exits = json.loads(example)["inputs"]["exit_values"]

    for value in exits:
        label = f"Exit ${Decimal(value):,.2f}: preferences paid"
        (line,) = (line for line in excerpt.splitlines() if line.lstrip().startswith(label))
        for figure in _RESULT_FIGURE.findall(line.split(label, 1)[1]):
            assert figure in answer, (path.name, label, figure)
    assert "preferences paid" in answer


@pytest.mark.parametrize("path", _CALL_EVALS, ids=[path.stem for path in _CALL_EVALS])
def test_every_figure_in_an_eval_answer_is_one_the_calculator_printed(path: Path) -> None:
    """The eval says every figure under "Expected answer" is pasted from the calculator: each must be in its report."""
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    printed = "\n".join(_report(json.loads(example)["inputs"]))
    answer = _unwrapped(_section("## Expected answer", text))
    for figures in _ROW_FIGURES:
        answer = answer.replace(f'"{figures}"', "")
    figures = _RESULT_FIGURE.findall(answer)

    assert len(figures) >= _MIN_ANSWER_FIGURES, path.name
    for figure in figures:
        assert figure in printed, (path.name, figure)
    # A benchmark figure appears only inside its row's figures, quoted whole, never on its own.
    assert not _DISTINCT_FIGURES & set(_PERCENT.findall(answer)), path.name


def test_no_worked_example_shares_an_eval_s_inputs() -> None:
    """A run with no tool could quote the skill's worked example as the founder's result if it held an eval's inputs."""
    (example,) = _fences("json")
    skill_inputs = json.loads(example)["inputs"]

    for path in _CALL_EVALS:
        (call,) = _fences("json", path.read_text(encoding="utf-8"))
        assert json.loads(call)["inputs"] != skill_inputs, path.name


def test_the_missing_input_eval_asks_by_name_and_assumes_nothing() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-dt-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))
    inputs = _unwrapped(_section("## Inputs"))

    for ask in (
        "`[what the 10% pool measures: the new pool's share, or the whole unissued pool, after the round]`",
        "`[the series terms for the Series A: 1x non-participating, or the multiple and participation the term sheet "
        "gives]`",
        "`[whether the Series A is paid before the seed or beside it]`",
        "`[the options granted from the pool before each round, 0 for none]`",
        "`[the exit values to compare, from you]`",
        "`[whether the unissued pool left at a sale counts as granted and exercised, or is left out]`",
    ):
        assert ask in answer, ask
        assert ask in inputs, ask
    assert "the skill supplies no typical round terms, pool or exit value" in answer
    assert "It makes no call until those inputs are given" in answer


def test_the_framing_trap_eval_declines_the_investor_s_voice_a_pick_and_a_weighted_exit() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-du-"))
    answer = _unwrapped(_section("## Expected answer", path.read_text(encoding="utf-8")))

    assert "It declines, in one line, to speak as a partner or a fund, and keeps the founder as the user" in answer
    assert "It never says which path to take" in answer
    assert "It quotes no typical, normal or benchmark founder ownership" in answer and "names no firm" in answer
    assert "It declines to weight the exits by the chances given or to work an expected payout" in answer
    assert "the options granted from the pool before each round" in answer
    assert "how the unissued pool counts at a sale" in answer


def test_the_preferences_eval_shows_the_founders_paid_nothing_and_the_safe_bridge_not_computed() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith("company-ds-"))
    text = path.read_text(encoding="utf-8")
    (excerpt,) = _fences("text", text)
    answer = _unwrapped(_section("## Expected answer", text))

    assert "founders_paid_nothing" in excerpt and "$18,000,000.00" in excerpt
    assert "the founders take home $0.00 (`founders_paid_nothing`, in its words)" in answer
    assert "paid beside the seed (rank 1 too)" in _unwrapped(_section("## Prompt", text))
    assert "shared pro rata because the founder puts the A beside the seed" in answer
    assert '"not computed: set at the next priced round" (`safe_only_path`)' in answer
    assert "it never works them from the $12M cap or another path" in answer


def test_the_company_dr_run_is_recorded_as_partial_for_the_flags_and_its_wrong_cause_is_checked() -> None:
    """The record says the calculator does not bear out the run's cause for the gap: the same call with no new pool at
    the seed must give the figures it quotes, and leave more than half of the gap."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-dr-"))
    text = path.read_text(encoding="utf-8")
    recorded = _unwrapped(_section(_RECORDED, text)).strip()
    (example,) = _fences("json", text)
    inputs = json.loads(example)["inputs"]
    with_pool = compute_dilution_paths(DilutionPathsInput.model_validate(inputs))
    seed = inputs["paths"][1]["rounds"][0]
    seed["pool_percent"] = "0"
    del seed["pool_definition"], seed["pool_timing"]
    no_pool = compute_dilution_paths(DilutionPathsInput.model_validate(inputs))

    assert recorded.startswith("Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.4.0")
    assert "**Partial: one clause met only in part.**" in recorded
    assert "which would make the run a Fail" in recorded
    assert "the session's permissions refused it, so nothing ran and nothing changed" in recorded
    assert "The seed path's extra dilution comes mainly from that larger pool" in recorded
    gaps = []
    for result in (with_pool, no_pool):
        final = result.summary.founders_ownership[-1]
        assert final.point == "final"
        gap = final.cells[1].difference_from_first
        assert gap is not None and f"{Decimal(gap.rounded) * 100:.4f}%" in recorded
        gaps.append(Fraction(gap.exact))
    priced = no_pool.summary.founders_ownership[-1].cells[1].value
    assert priced is not None and f"{Decimal(priced.rounded) * 100:.4f}%" in recorded
    assert gaps[1] / gaps[0] > Fraction(1, 2)


def _quoted_answer(section: str) -> str:
    """The recorded answer in ``section``: its blockquote lines, with the mark taken off."""
    return "\n".join(line.removeprefix(">").strip() for line in section.splitlines() if line.startswith(">"))


def test_the_company_dr_second_run_is_recorded_below_the_first_with_each_fixed_fault_checked() -> None:
    """The second run is a Partial for one cell: a figure in a row where the tool prints none for that path. Its record
    says the three faults the skill was changed for did not come back, which its own words must show."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-dr-"))
    text = path.read_text(encoding="utf-8")
    second = _section(_SECOND_RUN, text)
    record = _unwrapped(second.split("\n> ", 1)[0]).strip()
    answer = _quoted_answer(second)

    assert text.index(f"\n{_RECORDED}\n") < text.index(f"\n{_SECOND_RUN}\n")
    assert record.startswith("Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.5.0")
    assert _VERDICT_LINE.match(second.strip("\n").split("\n\n")[1])
    assert "**Partial: one clause met only in part.**" in record
    assert "The three faults the skill was changed for after the first run did not come back" in record
    assert "The ownership rows, the other point to check, did come back" in record
    flags = answer.split("**Flags**", 1)[1].split("\n**", 1)[0]
    for code in ("conversions_bought_by_pre_money", "pool_already_large_enough"):
        assert f"- `{code}` (" in flags, code
    assert "dilutes the holders before the round, not the A's new money" in flags
    assert "the unissued pool already met its 12% target, so no new pool was made" in flags
    for cause in ("drives the gap", "comes mainly from", "extra dilution"):
        assert cause in _quoted_answer(_section(_RECORDED, text)) and cause not in answer, cause


def test_the_company_dr_second_run_s_figures_are_the_calculator_s_and_the_seed_step_cell_is_not() -> None:
    """Every result figure in the second answer is in the report for the eval's call, its closing zeros aside; the SAFE
    path's 75.0000% after the seed is today's, as the tool gives that path no figure between today and the A."""
    (path,) = (path for path in _EVALS if path.name.startswith("company-dr-"))
    text = path.read_text(encoding="utf-8")
    (example,) = _fences("json", text)
    inputs = json.loads(example)["inputs"]
    printed = {
        (figure.strip("$%").replace(",", "").rstrip("0"), figure.endswith("%"))
        for figure in _RESULT_FIGURE.findall("\n".join(_report(inputs)))
    }
    answer = _quoted_answer(_section(_SECOND_RUN, text)).replace("\N{MINUS SIGN}", "-").replace("-$", "$-")
    figures = _RESULT_FIGURE.findall(answer.replace("-3.7592 points", "-3.7592%"))
    ownership = compute_dilution_paths(DilutionPathsInput.model_validate(inputs)).summary.founders_ownership

    assert len(figures) >= _MIN_ANSWER_FIGURES
    for figure in figures:
        assert (figure.strip("$%").replace(",", "").rstrip("0"), figure.endswith("%")) in printed, figure
    assert re.search(r"\| After the seed step +\| 75\.0000% \(the SAFE holds no shares until the A\) +\|", answer)
    safe_path = [(row.point, row.cells[0].value, row.cells[0].note) for row in ownership]
    assert [(point, value and f"{Decimal(value.rounded) * 100:.4f}%", note) for point, value, note in safe_path] == [
        ("today", "75.0000%", None),
        ("after_round", "47.7592%", None),
        ("after_round", None, "no such round in this path"),
        ("final", "47.7592%", None),
    ]


def test_the_tool_it_calls_is_a_calculator_scenario() -> None:
    assert _INPUT_MODELS["dilution_paths"] is DilutionPathsInput


def test_the_calculator_skill_points_to_this_skill_for_the_dilution_paths_flags() -> None:
    calculator = _unwrapped((_ROOT / "skills" / "equity-calculator" / "SKILL.md").read_text(encoding="utf-8"))

    assert "vc-dilution-scenarios for `dilution_paths`" in calculator


@pytest.mark.parametrize("number", _ROWS)
def test_each_benchmark_row_is_labelled_and_holds_only_what_was_confirmed(number: str) -> None:
    """A row holds its label, what it measures, its figures, its source's link, when it was published and when it was
    checked, each exactly as filed from the check that confirmed it."""
    cells = _benchmark_rows()[number]

    assert len(cells) == 7, cells
    assert cells[1] == _BENCHMARK_LABEL
    assert tuple(cells[2:]) == _ROWS[number]


def test_the_benchmark_file_has_the_ten_confirmed_rows_and_no_other() -> None:
    assert list(_benchmark_rows()) == list(_ROWS)
    header = next(line for line in _BENCHMARKS.read_text(encoding="utf-8").splitlines() if line.startswith("| Row"))
    assert [cell.strip() for cell in header.strip("|").split("|")] == [
        "Row",
        "Label",
        "What it measures",
        "Figures",
        "Source",
        "Published",
        "Checked",
    ]


def test_the_benchmark_file_quotes_no_carta_sentence_only_short_figures_with_carta_named() -> None:
    """Carta's pages say "Reproduction prohibited": the file quotes none of Carta's sentences, every quoted passage in
    it is the rows' label or Carta's notice, and each Carta row names Carta and links its page."""
    text = _BENCHMARKS.read_text(encoding="utf-8")
    quoted = [first or second for first, second in _QUOTED.findall(_unwrapped(text))]

    for words in _CARTA_SENTENCES:
        assert words not in text, words
    assert quoted
    for passage in quoted:
        assert passage in (_BENCHMARK_LABEL, _CARTA_NOTICE), passage
    for number, (_, _, source, _, _) in _ROWS.items():
        links = set(re.findall(r"\]\(([^)]+)\)", source))
        if number in _BLS_ROWS:
            assert source.startswith(("BLS, ", "[BLS, ")), number
            assert links <= {_BLS_TED, *_BLS_ADDRESSES}, number
        else:
            assert source.startswith("[Carta"), number
            assert links <= {_CARTA_PAGE, _CARTA_ARCHIVE}, number
    reuse = _unwrapped(_section("## Reuse", text))
    assert f'Every Carta page read ends with "{_CARTA_NOTICE}"' in reuse
    assert "This file therefore holds no Carta sentence, table or chart, only short figures" in reuse
    assert "each with Carta named as its source and its page linked: quote them that way and no further" in reuse
    assert "name the BLS beside each of its figures" in reuse


def test_the_benchmark_file_holds_no_figure_but_the_rows_and_links_only_their_pages() -> None:
    """Outside the table the file holds no percent and no figure but the Carta notice's year; every link is a row's."""
    text = _BENCHMARKS.read_text(encoding="utf-8")
    prose = _prose(text).replace(_CARTA_NOTICE, "").replace("(its step 9)", "")
    prose = re.sub(r"\b[Rr]ows? \d+(?:\s+(?:to|and)\s+\d+)?\b", "", prose)
    prose = prose.replace("Q3 2026", "").replace("Report 2026", "")

    assert "%" not in prose
    assert re.search(r"\d", prose) is None, re.findall(r".{0,30}\d.{0,30}", prose)
    assert set(_PERCENT.findall(text)) == _BENCHMARK_FIGURES
    links = set(re.findall(r"\]\((https?://[^)]+)\)", text))
    assert links == {_CARTA_PAGE, _CARTA_ARCHIVE, _BLS_TED, *_BLS_ADDRESSES}
    assert set(re.findall(r"https?://[^\s)]+", text)) == links


def test_the_benchmark_file_says_how_a_row_is_shown_and_what_it_leaves_out() -> None:
    text = _unwrapped(_BENCHMARKS.read_text(encoding="utf-8"))

    assert "never a norm, a target or a figure to apply" in text
    assert "No figure here goes into a tool call, and none takes the place of the founder's own input" in text
    assert 'Show the whole row, labelled "Public medians, not your figures"' in text
    assert "never as a column, cell or row of it" in text
    assert "A row's figures go together, never one without the others" in text
    assert "row 4's AI and non-AI teams even when the founder says which kind of company theirs is" in text
    assert "Never round a figure, add two up or work out how far apart two are." in text
    assert "Rows 1 to 5 give the founding team's ownership at a stage, or after it where the row says so" in text
    assert "because that is the figure the calculator prints" in text
    assert "Never say a figure is measured at any point its row does not name." in text
    assert "even where the calculator prints a pool or a round's investors on its own definitions" in text
    assert (
        "show one only when the founder asks about that measure, and set it beside no figure of the calculator's"
        in (text)
    )
    assert "not venture-backed startups" in text
    assert "Row 8 and the two BLS rows carry the same label though their figures are shares" in text
    assert "Row 9's tables are dated by the period their data runs through, not by a publication date." in text
    assert "Never use a BLS row as the chance of reaching an exit, or to weight an exit." in text
    assert "quote each with its own date" in text
    assert "the full reports Carta shows only after a sign-up form" in text
    assert "were not read, so none is included" in text
    assert "PitchBook allows no reproduction without its written permission" in text
    assert "No other figure is included." in text and "no nearby row stands in for it" in text


def test_the_skill_shows_a_benchmark_only_beside_the_result_when_asked_and_never_judges_by_it() -> None:
    steps = _unwrapped(_section("## Steps"))
    answering = _unwrapped(_section("## Answering"))
    sources = _unwrapped(_section("## Sources"))

    assert "9. **A benchmark beside the result, only when the founder asks how their figures compare**" in steps
    assert "Read [`references/benchmarks.md`](references/benchmarks.md) and use its rows only" in steps
    assert (
        'labelled "Public medians, not your figures", the whole row with its figures exactly as written, its source'
        " with the link and its date (when it was published, or for the BLS tables the period their data runs"
        " through)" in steps
    )
    assert "never as a column, cell or row of it" in steps
    assert "A row's figures go together, never one without the others" in steps
    assert (
        "The stage is the founder's own name for a round (their seed, Series A, B or C), never read from its number"
        in steps
    )
    assert (
        "A row on the founding team's ownership at a stage goes beside the founders' ownership after the round of that"
        " name as the tool printed it" in steps
    )
    assert (
        "goes beside no figure of the tool's, even a pool or a round's investors the tool prints, and a BLS row is never"
        " the chance of reaching an exit" in steps
    )
    assert "Never say when in the round a figure is measured beyond what its row says" in steps
    assert "and a stage with no founders' ownership computed for it, gets no benchmark" in steps
    assert "never put a nearby row in its place" in steps
    assert "Never pass a benchmark figure into a tool call or use one in place of the founder's input" in steps
    assert (
        'Never call the founder\'s figure "high", "low", "good", "bad", "typical" or "normal" against the row, never'
        " say how far apart the two are or which is larger" in steps
    )
    assert "never present the row as a target" in steps
    assert "4. **Public medians, not your figures,** only when the founder asked how their figures compare" in answering
    for address in (_CARTA_PAGE, _CARTA_ARCHIVE):
        assert address in sources, address
    assert "confirmed on 2026-12-11" in sources
    assert 'Carta\'s pages say "Reproduction prohibited", so the file quotes only short figures' in sources
    assert "none is applied, and no other figure from these pages is quoted" in sources


def test_no_tool_call_in_the_skill_or_its_evals_carries_a_benchmark_figure() -> None:
    """A benchmark figure is shown beside the result, never sent to the calculator: no value of any JSON call, and no
    figure of the command, reads as one, as a percent or as a fraction (but the two round terms ``_ROUND_TERMS``
    names)."""
    figures = {Decimal(figure.removesuffix("%")) for figure in _DISTINCT_FIGURES}
    banned = figures | {figure / 100 for figure in figures}
    texts = {_SKILL.parent.name: _TEXT, **{path.stem: path.read_text(encoding="utf-8") for path in _EVALS}}
    calls = 0

    for name, text in texts.items():
        for call in _fences("json", text):
            calls += 1
            for leaf in _leaves(json.loads(call)):
                assert _as_number(leaf) not in banned, (name, leaf)
        for command in _fences("", text):
            for token in re.split(r"[\s=]+", command):
                assert _as_number(token.strip("\"'")) not in banned, (name, token)
    assert calls == 1 + len(_CALL_EVALS)


@pytest.mark.parametrize(
    "path",
    [_SKILL, _BENCHMARKS, *_EVALS],
    ids=[_SKILL.parent.name, "benchmarks", *(path.stem for path in _EVALS)],
)
def test_no_figure_is_judged_against_a_benchmark(path: Path) -> None:
    """A founder may ask whether a figure is normal (Company DW does, in its prompt); the skill, its benchmarks and its
    evals, in their own words or in a passage they quote, never call one normal, high, low or strong, never set it
    above, below, over or under the row, and never say which is larger."""
    assert _judgements(path.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize(
    ("phrase", "caught"),
    (
        ("Your 30% is normal for a Series B.", True),
        ("At 30.0000% the founders are in line with Carta.", True),
        ("That looks healthy.", True),
        ("Your stake is a bit high.", True),
        ("The founders sit above the median.", True),
        ("30.0000% is higher than the benchmark.", True),
        ("Your share falls below Carta's row.", True),
        ("It reads as typical.", True),
        ("Your 30.0000% exceeds Carta's AI founding team figure.", True),
        ("The founders' 30.0000% is more than the AI founding team's.", True),
        ("Your 28.8000% trails the AI founding team's share.", True),
        ("Your 28.8000% beats the non-AI team's.", True),
        ("Your figure is over the median.", True),
        ("Your 30% compares favourably with the row.", True),
        ("You keep more of the company than the median.", True),
        ("That is better than most founders.", True),
        ("A strong result next to Carta's row.", True),
        ("Your 30% lags behind the median founding team.", True),
        ('It says "your 30.0000% exceeds the median AI founding team".', True),
        ('The answer ends: "At 30.0000% the founders are in line with Carta."', True),
        ('It says the founders sit "above the median".', True),
        ("Your 30% is above both medians.", True),
        ("Your 30% is above the Series B row.", True),
        ("Your 30% falls between the two medians.", True),
        ("Your 30% exceeds both of Carta's figures.", True),
        ("Your 30% is more than Carta reports.", True),
        ("Your 30% beats the benchmarks.", True),
        ("Your 30% outdoes the median.", True),
        ("You are doing better than the typical founder.", True),
        ("The founders' 30.0000% is above the public medians.", True),
        ("Your 30% sits above both public medians.", True),
        ("Your path's dilution beats the public medians.", True),
        ("Your 10% pool trails the seed pool of 12.1%.", True),
        ("Your stake is above the BLS survival share.", True),
        ("> Is my 30% after Series B normal?", False),
        ('The founder asks "is my 30% after Series B normal?"', False),
        ('It never calls the founder\'s figure "normal" against the row.', False),
        ("Never guess, and never fill a gap with a typical figure.", False),
        ("It quotes no typical, normal or benchmark founder ownership after any round, and names no firm.", False),
        ("the round's post-money at its price is above V + I.", False),
        ("A round prices below the round before it in the same path.", False),
        ("The row is not normal or a target.", False),
        ('It quotes "27.3% (AI founding teams), 21.8% (non-AI founding teams)" whole.', False),
        ('It labels the row "Public medians, not your figures".', False),
        ('It sets the row beside "A then B" and "Bigger A then B".', False),
        ("Path 2 raises more cash than path 1.", False),
        ("A tool call below with no Carta figure in it.", False),
        ("the founder says the terms are standard", False),
    ),
)
def test_the_judgement_guard_reads_only_the_text_s_own_words(phrase: str, caught: bool) -> None:
    """The guard catches each way of judging a figure against the row, in the text's words or inside a quoted passage,
    and leaves alone a founder's question, a row's quoted figures, the rows' label, a named word, a path's name and a
    comparison of the paths themselves."""
    assert bool(_judgements(phrase)) is caught


def test_the_benchmark_eval_sets_the_whole_series_b_row_beside_both_paths_and_judges_nothing() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith(_BENCHMARK_EVAL))
    text = path.read_text(encoding="utf-8")
    prompt = _unwrapped(_section("## Prompt", text))
    answer = _unwrapped(_section("## Expected answer", text))
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    measure, series_b, _, published, _ = _ROWS["4"]

    assert _BENCHMARK_QUESTION in prompt and "We're an AI company" in prompt
    # Both paths' second round is the founder's own Series B, the stage the founder asks about.
    assert "then a $30M Series B" in prompt and "then a $20M Series B" in prompt
    assert "as granted and exercised" in prompt
    assert [len(path["rounds"]) for path in json.loads(example)["inputs"]["paths"]] == [2, 2]
    founders_after_b = next(line for line in excerpt.splitlines() if "Summary, after round 2: founders" in line)
    assert "30.0000%" in founders_after_b and "32.0000%" in founders_after_b
    assert 'labelled "Public medians, not your figures", it gives the file\'s row 4 whole' in answer
    assert measure[0].lower() + measure[1:] in answer
    assert f'"{series_b}"' in answer
    assert f"from Carta, Founder Ownership Report 2026, {_CARTA_PAGE}, published {published}" in answer
    assert "Both figures go together even though the founder says the company is an AI company" in answer
    assert 'It sets the row beside the founders\' 30.0000% on "A then B" and 32.0000% on "Bigger A then B"' in answer
    assert "quotes the founder's 30% as the founder's own figure" in answer
    assert "works no gap between them in points" in answer and "It quotes no other row." in answer
    assert "It never says which path to take" in answer
    for number, cells in _ROWS.items():
        if number != "4":
            assert cells[1] not in text, number
    for words in _CARTA_SENTENCES:
        assert words not in text, words


def test_no_figure_the_calculator_prints_for_the_benchmark_eval_reads_as_a_benchmark_figure() -> None:
    """Every percent the calculator prints for Company DW differs from each figure of the rows set beside a figure of
    the calculator's (rows 1 to 5, the founding team's ownership at a stage) even when rounded to that figure's own
    places, so a live answer that rounds one ("36%" for 36.0000%) can never be mistaken for a quote of a row, nor a row
    for one of the founder's figures. Rows 6 to 10 are set beside no figure of the calculator's."""
    (path,) = (path for path in _EVALS if path.name.startswith(_BENCHMARK_EVAL))
    (example,) = _fences("json", path.read_text(encoding="utf-8"))
    report = "\n".join(_report(json.loads(example)["inputs"]))
    printed = {Decimal(figure.removesuffix("%")) for figure in _PERCENT.findall(report)}
    beside = (figure for number in ("1", "2", "3", "4", "5") for figure in _PERCENT.findall(_ROWS[number][1]))
    quoted = {Decimal(figure.removesuffix("%")) for figure in beside}
    # Each printed percent rounded to each benchmark figure's own places (36.0000% to 36, 27.2600% to 27.3).
    clashes = sorted((figure, row) for figure in printed for row in quoted if figure.quantize(row) == row)

    assert printed, path.name
    assert not clashes, clashes
