"""The vc-dilution-scenarios skill stays true to the calculator: its frontmatter, its JSON example, its command and its
output, its flag table, its evals and its card on the site.

The JSON example must be a valid ``equity_dilution_paths`` call, the ``equity_calculator`` command must run the same
call, and every line of the output excerpt that follows it must be a line the command really prints, so no figure in
the skill is typed by hand. Each eval in evals/vc-dilution-scenarios/ with a call is valid for ``equity_dilution_paths``
and its excerpt is lines of the report that call prints; an eval whose right answer is no call (a missing input, a
framing trap) says so under its tool-call heading and carries no call or excerpt. Every flag code has a row in the
skill's flag table, since the tool's JSON gives the codes only. The founder is always the user: no named investor's
voice, no typical figure, no weighted exit, and never a pick between the paths.

The only market figures the skill may show are the rows of its ``references/benchmarks.md``, each a whole sentence
confirmed on a Carta page, pinned here word for word: shown beside the calculator's founders' ownership at the stage the
founder names, never inside the side-by-side table, never in a tool call, and never called high, low, typical or normal
against the founder's figure. The skill's own text quotes none of them.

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
# The word the skill's own text never uses: the only cited benchmarks are the rows of references/benchmarks.md, and the
# skill points to them without quoting one.
_NO_BENCHMARK_WORD = "median"
_BENCHMARKS = _SKILL.parent / "references" / "benchmarks.md"
_CARTA_PAGE = "https://carta.com/data/founder-ownership-2026/"
_CARTA_FULL_REPORT = "https://carta.com/data/founder-ownership-2026-full-report/"
_CARTA_TITLE = "Carta, Founder Ownership Report 2026"
_CONFIRMED = "confirmed on the page in a browser 2026-12-07"
# Each row of references/benchmarks.md: the page its sentences were confirmed on and the sentences, typed here word for
# word as they were confirmed there on 2026-12-07, in order. A sentence that is not here was not confirmed. The Series B
# row's second sentence says "that same juncture", which is the Series B only because the first says so: one row.
_CARTA_ROWS = {
    "Series A": (_CARTA_PAGE, ("By the time it raises a Series A, median founder ownership declines to 36%.",)),
    "Series B": (
        _CARTA_PAGE,
        (
            "At Series B, the median AI founding team maintains 27.3% of their fully diluted equity.",
            "The median non-AI founding team, meanwhile, holds a 21.8% stake at that same juncture.",
        ),
    ),
    "Series C": (
        _CARTA_FULL_REPORT,
        ("At Series C, the median employee equity pool (16.8%) outstrips median founder ownership (16.1%).",),
    ),
}
_CARTA_SENTENCES = tuple(sentence for _, sentences in _CARTA_ROWS.values() for sentence in sentences)
_PERCENT = re.compile(r"\d+(?:\.\d+)?%")
# 36%, 27.3%, 21.8%, 16.8% and 16.1%: the only figures the file may hold, each inside its sentence.
_CARTA_FIGURES = frozenset(figure for sentence in _CARTA_SENTENCES for figure in _PERCENT.findall(sentence))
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
    r"(?:carta|medians?|benchmarks?|rows?|(?:non-)?ai\s+(?:founding\s+)?teams?|founding\s+teams?"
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
_DETERMINER = r"(?:the|a|an|both|each|either|all|two|of|that|this|these|those|its|their|carta's|series\s+[abc])"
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
    confirmed Carta sentence, a question (a founder's ask) or a few named words; and those named words, to be read on
    their own. What is left is what the text says itself, a longer quoted passage included."""
    own = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))
    named: list[str] = []

    def taken_out(match: re.Match[str]) -> str:
        passage = match.group(1) if match.group(1) is not None else match.group(2)
        if passage in _CARTA_SENTENCES or passage.rstrip().endswith("?"):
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
    """The cells of each row of the benchmarks table, by its stage."""
    rows = {}
    for line in _BENCHMARKS.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or set(line) <= set("|-: "):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] != "Stage":
            rows[cells[0]] = cells
    return rows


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


def test_the_site_card_and_the_readme_row_say_the_skill_can_quote_carta() -> None:
    """The skill's figures are the calculator's, the founder's or Carta's, so the card and the README's row say the
    skill can quote what Carta reports after a Series A, B or C, the only stages its benchmarks file has rows for."""
    card = _SITE_CARD.search(_SITE.read_text(encoding="utf-8"))
    assert card is not None
    card_text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", card.group(0))).split())
    (row,) = (
        line
        for line in (_ROOT / "README.md").read_text(encoding="utf-8").splitlines()
        if line.startswith(f"| [`{_NAME}`]")
    )
    said = "what Carta reports for that round, word for word with the page's link, never as a target"

    assert "Ask how your ownership after a Series A, B or C compares and it quotes " + said in card_text
    assert "every figure on the calculator" not in card_text
    assert "Asked how your ownership after a Series A, B or C compares, it quotes " + said in row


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
    """The Carta sentences live in references/benchmarks.md only: the skill points to them and quotes none."""
    assert _NO_BENCHMARK_WORD not in _TEXT.lower()
    assert not _CARTA_FIGURES & set(_PERCENT.findall(_TEXT))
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
    for sentence in _CARTA_SENTENCES:
        answer = answer.replace(sentence, "")
    figures = _RESULT_FIGURE.findall(answer)

    assert len(figures) >= _MIN_ANSWER_FIGURES, path.name
    for figure in figures:
        assert figure in printed, (path.name, figure)
    # A Carta figure appears only inside its confirmed sentence, quoted whole, never on its own.
    assert not _CARTA_FIGURES & set(_PERCENT.findall(answer)), path.name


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


@pytest.mark.parametrize("stage", _CARTA_ROWS)
def test_each_benchmark_row_quotes_its_confirmed_sentences_whole_with_its_page(stage: str) -> None:
    """A row holds exactly the sentences confirmed on its page, word for word and in order, the page's link and the day
    they were confirmed."""
    address, sentences = _CARTA_ROWS[stage]
    cells = _benchmark_rows()[stage]

    assert len(cells) == 4, cells
    assert tuple(re.findall(r'"([^"]+)"', cells[1])) == sentences
    assert cells[2] == f"[{_CARTA_TITLE}]({address})"
    assert cells[3] == _CONFIRMED


def test_the_benchmark_file_has_a_row_for_each_confirmed_stage_and_no_other() -> None:
    assert list(_benchmark_rows()) == list(_CARTA_ROWS)
    header = next(line for line in _BENCHMARKS.read_text(encoding="utf-8").splitlines() if line.startswith("| Stage"))
    assert [cell.strip() for cell in header.strip("|").split("|")] == [
        "Stage",
        "Carta reports",
        "Page",
        "Checked",
    ]


def test_the_benchmark_file_quotes_carta_only_in_whole_sentences() -> None:
    """Every quoted passage in the file is a whole confirmed sentence or the label the answer gives a row: no part of a
    sentence is quoted on its own, where it would lose what the rest of the sentence says (a stage, a cohort)."""
    text = _unwrapped(_BENCHMARKS.read_text(encoding="utf-8"))
    quoted = [first or second for first, second in _QUOTED.findall(text)]

    assert quoted
    for passage in quoted:
        assert passage in _CARTA_SENTENCES or passage == "Carta reports", passage


def test_the_benchmark_file_holds_no_figure_but_the_confirmed_rows() -> None:
    """Outside the confirmed sentences, their two pages' addresses, the day they were confirmed and the skill's step it
    names, the file holds no figure: not the sentence with no stage in it, not the percent sold per round, and no other
    source's."""
    text = _BENCHMARKS.read_text(encoding="utf-8")
    rest = text
    for sentence in _CARTA_SENTENCES:
        rest = rest.replace(sentence, "")
    for kept in (_CARTA_PAGE, _CARTA_FULL_REPORT, _CONFIRMED, "Report 2026", "(its step 9)"):
        rest = rest.replace(kept, "")

    assert re.search(r"\d", rest) is None, re.findall(r".{0,30}\d.{0,30}", rest)
    assert set(_PERCENT.findall(text)) == _CARTA_FIGURES
    assert set(re.findall(r"https?://[^\s)]+", text)) == {_CARTA_PAGE, _CARTA_FULL_REPORT}
    for never in ("bls", "bureau of labor", "dilution-by-venture-round", "total dilution"):
        assert never not in text.lower(), never


def test_the_benchmark_file_says_what_it_leaves_out_and_keeps_the_series_b_sentences_together() -> None:
    text = _unwrapped(_BENCHMARKS.read_text(encoding="utf-8"))

    assert (
        "One sentence on the full report's page gives the median founding team's ownership with no stage in the"
        " sentence itself, so no row could say which round it follows: it is left out." in text
    )
    assert (
        "Carta's per-round medians of the percent of the company sold in each round are not included: the page that"
        " gave them no longer exists." in text
    )
    assert "No other figure is included." in text and "no nearby row stands in for it" in text
    assert "The Series B row's two sentences go together, never one without the other" in text
    assert "the second sentence names its stage only by pointing back to the first" in text
    assert "Quote the whole row even when the founder says which kind of company theirs is." in text
    assert "Only whole sentences are quoted" in text and "no part of a sentence is quoted on its own" in text
    assert "Each sentence names its stage in its own words and says nothing more about when in that round" in text
    assert "never say Carta's figure is measured after the round, or at any point its sentence does not name" in text
    assert "never a norm, a target or a figure to apply" in text
    assert "No figure here goes into a tool call" in text


def test_the_skill_shows_a_benchmark_only_beside_the_result_when_asked_and_never_judges_by_it() -> None:
    steps = _unwrapped(_section("## Steps"))
    answering = _unwrapped(_section("## Answering"))
    sources = _unwrapped(_section("## Sources"))

    assert "9. **A benchmark beside the result, only when the founder asks how their ownership compares**" in steps
    assert "Read [`references/benchmarks.md`](references/benchmarks.md) and use its rows only" in steps
    assert (
        "The stage is the founder's own name for a round (their Series A, B or C), never read from its number" in steps
    )
    assert "show its row beside the founders' ownership after that round as the tool printed it" in steps
    assert 'labelled "Carta reports", every sentence of the row quoted whole and word for word' in steps
    assert "never as a column, cell or row of it" in steps
    assert "The Series B row's two sentences go together, never one without the other" in steps
    assert (
        "Quote no part of a sentence on its own, and never say when in the round Carta's figure is measured beyond what"
        " its sentence says" in steps
    )
    assert "and a stage with no founders' ownership computed for it, gets no benchmark" in steps
    assert "never put a nearby row in its place" in steps
    assert "Never pass a benchmark figure into a tool call or use one in place of the founder's input" in steps
    assert (
        'Never call the founder\'s figure "high", "low", "good", "bad", "typical" or "normal" against the row, never'
        " say how far apart the two are or which is larger" in steps
    )
    assert "never present the row as a target" in steps
    assert "4. **Carta reports,** only when the founder asked how their ownership compares" in answering
    for address in (_CARTA_PAGE, _CARTA_FULL_REPORT):
        assert address in sources, address
    assert "confirmed on its page in a browser on 2026-12-07" in sources
    assert "none is applied, and no other figure from these pages is quoted" in sources


def test_no_tool_call_in_the_skill_or_its_evals_carries_a_benchmark_figure() -> None:
    """A Carta figure is shown beside the result, never sent to the calculator: no value of any JSON call, and no
    figure of the command, reads as one, as a percent or as a fraction."""
    figures = {Decimal(figure.removesuffix("%")) for figure in _CARTA_FIGURES}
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
        ("> Is my 30% after Series B normal?", False),
        ('The founder asks "is my 30% after Series B normal?"', False),
        ('It never calls the founder\'s figure "normal" against the row.', False),
        ("Never guess, and never fill a gap with a typical figure.", False),
        ("It quotes no typical, normal or benchmark founder ownership after any round, and names no firm.", False),
        ("the round's post-money at its price is above V + I.", False),
        ("A round prices below the round before it in the same path.", False),
        ("The row is not normal or a target.", False),
        (
            'It quotes "At Series B, the median AI founding team maintains 27.3% of their fully diluted equity."'
            " whole.",
            False,
        ),
        ('It sets the row beside "A then B" and "Bigger A then B".', False),
        ("Path 2 raises more cash than path 1.", False),
        ("A tool call below with no Carta figure in it.", False),
        ("the founder says the terms are standard", False),
    ),
)
def test_the_judgement_guard_reads_only_the_text_s_own_words(phrase: str, caught: bool) -> None:
    """The guard catches each way of judging a figure against the row, in the text's words or inside a quoted passage,
    and leaves alone a founder's question, a quoted Carta sentence, a named word, a path's name and a comparison of the
    paths themselves."""
    assert bool(_judgements(phrase)) is caught


def test_the_benchmark_eval_sets_the_whole_series_b_row_beside_both_paths_and_judges_nothing() -> None:
    (path,) = (path for path in _EVALS if path.name.startswith(_BENCHMARK_EVAL))
    text = path.read_text(encoding="utf-8")
    prompt = _unwrapped(_section("## Prompt", text))
    answer = _unwrapped(_section("## Expected answer", text))
    (example,) = _fences("json", text)
    (excerpt,) = _fences("text", text)
    _, series_b = _CARTA_ROWS["Series B"]

    assert _BENCHMARK_QUESTION in prompt and "We're an AI company" in prompt
    # Both paths' second round is the founder's own Series B, the stage the founder asks about.
    assert "then a $30M Series B" in prompt and "then a $20M Series B" in prompt
    assert "as granted and exercised" in prompt
    assert [len(path["rounds"]) for path in json.loads(example)["inputs"]["paths"]] == [2, 2]
    founders_after_b = next(line for line in excerpt.splitlines() if "Summary, after round 2: founders" in line)
    assert "30.0000%" in founders_after_b and "32.0000%" in founders_after_b
    assert 'labelled "Carta reports" with the link' in answer and _CARTA_PAGE in answer
    for sentence in series_b:
        assert f'"{sentence}"' in answer, sentence
    assert "Both sentences go together even though the founder says the company is an AI company" in answer
    assert 'It sets the row beside the founders\' 30.0000% on "A then B" and 32.0000% on "Bigger A then B"' in answer
    assert "quotes the founder's 30% as the founder's own figure" in answer
    assert "works no gap between them in points" in answer and "It quotes no other Carta figure." in answer
    assert "It never says which path to take" in answer
    for sentence in _CARTA_SENTENCES:
        if sentence not in series_b:
            assert sentence not in text, sentence


def test_no_figure_the_calculator_prints_for_the_benchmark_eval_reads_as_a_carta_figure() -> None:
    """Every percent the calculator prints for Company DW differs from each Carta figure even when rounded to that
    figure's own places, so a live answer that rounds one ("36%" for 36.0000%) can never be mistaken for a quote of a
    row, nor a row for one of the founder's figures."""
    (path,) = (path for path in _EVALS if path.name.startswith(_BENCHMARK_EVAL))
    (example,) = _fences("json", path.read_text(encoding="utf-8"))
    report = "\n".join(_report(json.loads(example)["inputs"]))
    printed = {Decimal(figure.removesuffix("%")) for figure in _PERCENT.findall(report)}
    carta = {Decimal(figure.removesuffix("%")) for figure in _CARTA_FIGURES}
    # Each printed percent rounded to each Carta figure's own places (36.0000% to 36, 27.2600% to 27.3).
    clashes = sorted((figure, quoted) for figure in printed for quoted in carta if figure.quantize(quoted) == quoted)

    assert printed, path.name
    assert not clashes, clashes
