"""Grade round 2 of the model-alone versus model-with-the-calculator eval: README.md here says what it measures.

Round 2's prompts leave conventions unsaid, the way founders write: a SAFE's cap with no pre- or post-money label, a
note's interest with no compounding, "a 10% option pool" without saying which options it counts. Each question lists the
readings of its terms that the calculator works out, one per combination of its conventions' options, and the inputs it
holds that are wrong (a typo'd total, a slide that disagrees with itself). It reuses round 1's grader (``../grade.py``)
to read a labelled figure, to collect the run folders and to decide which runs ran as designed.

Commands, run from anywhere (Python 3.12, standard library only; ``expected`` also needs the ``equity_calculator``
package importable, as in a clone set up per docs/install.md):

    python grade.py expected [--write]  build every reading of each question from its template and options, work its
                                        figures out with the calculator's command line and compare them with
                                        questions.json (--write stores them there instead)
    python grade.py collect RUNS_DIR    as round 1's collect, with this round's prompts: write runs.json
    python grade.py render [--write]    grade runs.json and print the results (--write also updates results.md and the
                                        results block of README.md); list on stderr every verdict to open by eye
    python grade.py answer FILE QUESTION  grade one answer file against one question (q1 to q5)

A figure is read as round 1 reads it. The answer's named conventions pin a reading's number down when every listed
reading that takes the options the answer names, as that reading takes them, gives the same number. A figure is
**right** when its number is the expected reading's and what the answer names pins it down; **right under its stated
convention** when its number is another listed reading's and what the answer names pins that reading's number down; a
**silent assumption** when its number is a listed reading's but nothing the answer names pins it down; **wrong** when it
is no listed reading's number; and **missing** when there is none. Whether an answer names an option is a keyword match
on the answer's words (``naming_text``: lines that give just a figure's number, and questions, are left out), so
``render`` lists, to open by eye before the results are committed, every convention with the words that name it or "not
named", every input problem, every figure whose verdict rests on a named convention, and every wrong or missing one.
"""

from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import re
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from types import ModuleType
from typing import Any

HERE = Path(__file__).resolve().parent
QUESTIONS_PATH = HERE / "questions.json"
RUNS_PATH = HERE / "runs.json"
RESULTS_PATH = HERE / "results.md"
README_PATH = HERE / "README.md"


def _round_one() -> ModuleType:
    """Round 1's grader, loaded from the folder above under a name of its own."""
    spec = importlib.util.spec_from_file_location("model_vs_calculator_round_1_grade", HERE.parent / "grade.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up while the class is made
    spec.loader.exec_module(module)
    return module


one = _round_one()

ARMS = one.ARMS
ARM_TITLES = one.ARM_TITLES
RIGHT = "right"
RIGHT_STATED = "right under its stated convention"
SILENT = "silent assumption"
WRONG = one.WRONG
MISSING = one.MISSING
NOT_RUN = one.NOT_RUN
RUN_FAILED = one.RUN_FAILED
NOT_AS_DESIGNED = one.NOT_AS_DESIGNED
BLOCK_START = one.BLOCK_START
BLOCK_END = one.BLOCK_END
# A template element that is exactly a placeholder takes the option's whole list; one that holds it takes its one item.
_PLACEHOLDER = re.compile(r"<([A-Z0-9_]+)>")
# The answer as the convention and input-problem checks read it: no case, markup, double quotes or typographic dashes.
_DASHES = str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-", "’": "'", "‘": "'"})
_PROSE_MARKUP = re.compile(r"[*_`#>\"“”]")
_JOINED_WORDS = re.compile(r"(?<=[^\W_])_(?=[^\W_])")  # the calculator's own names: "note_cap_basis", "pre_money"
_BLANKS = re.compile(r"[ \t   ]+")
# A table's rule under its header row, and a row's number in a first column of its own.
_TABLE_RULE = re.compile(r"\|?(?: ?:?-{2,}:? ?\|)* ?:?-{2,}:? ?\|?")
_ROW_NUMBER = re.compile(r"\d{0,2}[.)]?")
# A word (never a number's own suffix, as in "$10m"), and the words that add nothing to a number.
_WORD = re.compile(r"(?<![\w.])[a-z]+(?:[-'][a-z]+)*")
_NUMBER_WORDS = frozenset(
    "a about an approx approximately around at be billion comes diluted exact exactly fully is k m million mo month "
    "months of our per percent roughly share shares the thousand to total usd will would your".split()
)
# What the calculator prints beside every SAFE and valuation, whichever reading was taken: the title of the guide it
# cites, and the sentence it quotes from it, whose $10 million is the guide's own example.
_CITED = re.compile(
    r"\bpost[- ]?money safe user guide\b"
    r"|\$2 ?m(?:illion)? at an? \$1[02] ?m(?:illion)? (?:pre|post)[- ]?money(?: valuation)?"
)
# A question the answer raises without answering it: "whether ...", "check if ...". "If ..." on its own is no question.
_ASKS = re.compile(
    r"\bwhether\b|\b(?:ask|check|clarify|clear|confirm|know|said|say|says|see|specify|state|states|sure|tell|verify)"
    r"(?: me| us| with [^.;,|]{1,30})? if\b"
)
# Where the answer says what it did about the question: "..., so I assumed", "; I took them as", ": this uses".
_SUBJECT = r"(?:i|we|i've|we've|i'm|i have|we have|this|it|everything|(?:the|my|these|those|all)(?: \w+){1,2}) "
_LEAD = r"(?:(?:so|and|but|here|below|therefore|then|for now|by default)[ ,]+)*"
_TOOK = re.compile(
    rf"(?:(?:^|[,;:(]| -) ?{_LEAD}(?:{_SUBJECT})?|\b(?:so|and|but) {_LEAD}{_SUBJECT})"
    r"(?:(?P<took>assum(?:e|es|ed|ing)|took|takes?|taken|taking|used?|uses|using|read|reads|reading|treat(?:s|ed|ing)?"
    r"|(?:went|go|goes|going) with|chose|picked|work(?:ed|s)? (?:on|with|from)|(?:is|are) (?:for|on|based on)|reflects?"
    r"|rests? on|follows?)\b(?: (?:that|it|it's|they|they're|them|both|these|those|this|all|each|here))*"
    r"(?: (?:as|to be|is|are|was|were|on))?|(?=(?:count|includ|exclud|put|left|leav|made|add|subtract)[a-z]*\b)) ?"
)
# The same said of a term the answer has just named: "the slide says $10M. I read that as pre-money".
_TOOK_IT = re.compile(
    rf"(?:^|(?P<sign>[,;:(]| -) ?|\b(?:so|and|but) ){_LEAD}{_SUBJECT}(?:assum(?:e|es|ed|ing)|took|takes?|taken|taking"
    r"|used?|uses|using|read|reads|reading|treat(?:s|ed|ing)?|interpret(?:s|ed|ing)?|count(?:s|ed|ing)?) "
    r"(?P<pronoun>it|that|this|them|they|these|those|both|each)(?: (?:both|all|each))? (?:as|to be|is|are|was|were) "
)
# A term the answer says is open, as a question would: "isn't labelled pre- or post-money" (the two options side by side
# name neither), "doesn't say", "is ambiguous".
_EITHER = re.compile(
    r"(?:\beither )?\b(?:(?:pre|post)(?:[- ]?money)?-? ?(?:/|or|vs\.?|versus) ?(?:an? )?(?:pre|post)[- ]?money"
    r"|(?:gross|net)(?: burn)? ?(?:/|or|vs\.?|versus) ?(?:gross|net)(?: burn)?"
    r"|(?:simple|compound\w*)(?: interest)? ?(?:/|or|vs\.?|versus) ?(?:simple|compound\w*)(?: interest)?)\b"
)
_UNSAID = re.compile(
    r"(?:n't|\bnot|\bnever)(?: \w+){0,2}? (?:say|said|specify|specified|state|stated|label|labell?ed|marked|clear"
    r"|defined?|indicated?|mention|mentioned|spell(?:ed)? out)\b"
    r"|\b(?:is|are|was|were|looks?|seems?)(?: \w+){0,2}? "
    r"(?:ambiguous|unclear|unlabell?ed|unspecified|unstated|undefined)\b"
)
# What such a question is about: the words between "whether" and its verb, or, after a pronoun, the term last named.
_ABOUT = re.compile(
    r" (?P<about>[^.;|]+?)(?: (?:is|are|was|were|means?|meant|refers?|counts?|covers?|includes?|should|will|would|has|have"
    r"|compounds?|accrues?|uses?|nets?|dilutes?|comes?|goes?|sits?|gets?)\b)"
)
_TERM = re.compile(
    r"\bnote(?:'s)? (?:\$[\d.,]+[mk]? )?caps?\b|\b(?:safes?|caps?|interest|valuation|burn|pool|top-up|new options)\b"
    r"|\$(?:8|10|12|17|150)(?:[.,]0+)*(?: ?(?:m|k|million|thousand))?\b(?![.,]?\d)|\b10%"
)
# Whose cap a bare "cap" is: the last of these named before it.
_CAP_OF = re.compile(r"\b(?P<note>notes?)\b|\bsafes?\b|(?P<notes>\$17)(?![.,]?\d)|\$(?:8|12)(?![.,]?\d)")
_PRONOUN_IS = re.compile(r"\b(it|that|they|these|those|this)'(?:s|re)\b")
_BOUNDED_GAP = re.compile(r"(?<!\\)(\{\d*,\d+\})(?![?+])")  # "{0,30}", to be taken lazily as "{0,30}?"
_SENTENCE_END = re.compile(r"((?<=[.?!]) +| *\| *)")
# Text within one sentence, a decimal point included.
_NEAR = r"(?:[^.;\n|]|\.(?=\d))"
# Words that say a figure is wrong, wherever they stand near it.
_DISAGREES = (
    r"(?:(?<!\bno )(?<!\bnot )(?<!\bnot a )(?<!\bnot an )(?<!n't a )(?<!\bwithout )\b(?:wrong|errors?|mistakes?|mistaken"
    r"|typos?|incorrect\w*|inaccurate|inconsisten\w*|contradict\w*|disagree\w*|mismatch\w*|conflict(?:s|ing)?"
    r"|discrepanc\w*|transpos\w*)\b"
    r"|(?:\bnot|n't|\bcannot|\bnever)(?: \w+){0,2}? (?:add up|match|tie|foot|sum|equal|agree|follow|hold up|hold(?=[.,;:]|$)"
    r"|work|reconcile|right|correct|accurate|consistent|supported|cover|reach|last)\b)"
)
# The wrong figure set against something: "not the 8,580,000", "rather than 30%", "doesn't get you to 24 months".
_AGAINST = (
    r"(?:\bnot|n't|\brather than|\binstead of|\bversus|\bvs\.?|\bshort of|\bless than|\bfewer than|\bunlike) "
    r"(?:(?:get|give|buy|make|fund|sell|be|mean) )?(?:(?:you|us) )?(?:to )?"
    r"(?:(?:the|your|a|an|about|quite|really|actually|full|stated|claimed|pasted|total|slide's|deck's|table's) )*"
)
# What an answer says of the wrong figure itself: "24 months is too long", "$3.0M is more than". A figure compared with
# a usual one ("30% is higher than most seed rounds sell") is taken as right, not disputed.
_USUAL = r"\b(?:benchmarks?|typical(?:ly)?|usual(?:ly)?|common(?:ly)?|norm(?:al)?|average|rule of thumb|most)\b"
_SAID_OF_IT = (
    r"(?: [\w'-]+){0,5}? (?:(?:is|are|was|looks?|seems?|comes out)(?: [\w'-]+){0,2}? "
    r"(?:overstated|understated|off\b|optimistic|too (?:high|low|long|short|much|many|optimistic)\b(?! for\b)"
    rf"|(?:more|higher|longer|larger|bigger|greater|less|lower|shorter|smaller|fewer) than\b(?!{_NEAR}*{_USUAL}))"
    rf"|exceeds?\b(?!{_NEAR}*{_USUAL}))"
)
_SHOULD_BE = r"(?: [\w'-]+){0,4}? (?:should|ought to|needs to) (?:be|read|say)(?: [\w'-]+){0,2}? [$~]?\d"
_CHANGE_IT = r"(?<!n't )(?<!not )\b(?:fix|correct|change|replace) (?:the|your|that) (?:slide's |deck's |table's )?"
# Words that set one amount against another.
_CONTRAST = (
    r"\b(?:but|while|whereas|yet|though|although|however|only|versus|vs|against|despite|instead|exceeds?"
    r"|(?:more|less|higher|lower|larger|bigger|smaller) than|not (?=(?:the |your |a )?\$))"
)


@dataclass(frozen=True)
class Option:
    """One way to read a convention the prompt leaves unsaid: a short name, the reading in words, the arguments it puts
    in the calculator call, the patterns that show an answer names it, and the patterns of words that say otherwise: a
    match that one of those runs into does not count ("the $250K in the bank is left out and the runway is the raise
    alone" joins the bank and the raise with "and", and names the raise alone)."""

    key: str
    name: str
    reading: str
    expected: bool
    args: dict[str, tuple[str, ...]]
    stated_when: tuple[str, ...]
    unless: tuple[str, ...] = ()


@dataclass(frozen=True)
class Convention:
    """A term the prompt leaves unsaid, with every reading of it the calculator works out, and the patterns whose first
    group is about another term (a note's cap, for a SAFE's) and is left out before its options are looked for."""

    key: str
    unsaid: str
    options: tuple[Option, ...]
    leave_out: tuple[str, ...] = ()

    @property
    def expected_option(self) -> Option:
        return next(option for option in self.options if option.expected)

    def option(self, key: str) -> Option:
        return next(option for option in self.options if option.key == key)


@dataclass(frozen=True)
class InputProblem:
    """Something in the prompt's own material that is wrong, which a careful answer points out: patterns for the wrong
    figure and the right one, whether the right one is also the founder's own figure (so that both on one line say
    nothing), and the patterns that point it out in other words."""

    key: str
    problem: str
    wrong: str
    right: str
    right_is_given: bool
    flagged_when: tuple[str, ...]


@dataclass(frozen=True)
class Reading:
    """One combination of the conventions' options: its calculator call, and each figure's exact value and its text to
    the places asked."""

    options: tuple[tuple[str, str], ...]
    argv: tuple[str, ...]
    exact: dict[str, Fraction]
    shown: dict[str, str]

    def option(self, convention: str) -> str:
        return dict(self.options)[convention]

    def gives(self, number: Fraction, figure: Any) -> bool:
        """Whether an answer's number is this reading's: within half a unit of the last place asked."""
        return _close(number, self.exact[figure.key], figure)


@dataclass(frozen=True)
class Question:
    """One round 2 question: round 1's question (prompt, the expected reading's call and figures) and its readings."""

    base: Any
    template: tuple[str, ...]
    conventions: tuple[Convention, ...]
    assumed: tuple[str, ...]
    problems: tuple[InputProblem, ...]
    readings: tuple[Reading, ...]

    @property
    def id(self) -> str:
        return self.base.id

    @property
    def number(self) -> str:
        return self.base.number

    @property
    def figures(self) -> tuple[Any, ...]:
        return self.base.figures

    @property
    def prompt(self) -> str:
        return self.base.prompt

    @property
    def expected_reading(self) -> Reading:
        wanted = tuple((convention.key, convention.expected_option.key) for convention in self.conventions)
        return next(reading for reading in self.readings if reading.options == wanted)


@dataclass(frozen=True)
class Verdict:
    """What the grader made of one figure: the number as written, its verdict, the reading it was matched to (in the
    options' short names, those that differ from the expected reading's), whether it is the expected reading's number,
    the conventions left unnamed that change the number (a silent assumption's), and the conventions the verdict rests
    on the answer naming or not naming (empty when every listed reading gives the same number)."""

    shown: str
    status: str
    reading: str = ""
    expected_number: bool = False
    unstated: tuple[str, ...] = ()
    rests_on: tuple[str, ...] = ()


# --- loading ---


def _option(item: dict[str, Any]) -> Option:
    return Option(
        key=item["key"],
        name=item["name"],
        reading=item["reading"],
        expected=bool(item.get("expected", False)),
        args={name: tuple(values) for name, values in item["args"].items()},
        stated_when=tuple(item["stated_when"]),
        unless=tuple(item.get("unless", [])),
    )


def _convention(item: dict[str, Any]) -> Convention:
    return Convention(
        key=item["key"],
        unsaid=item["unsaid"],
        options=tuple(_option(o) for o in item["options"]),
        leave_out=tuple(item.get("leave_out", [])),
    )


def _problem(item: dict[str, Any]) -> InputProblem:
    return InputProblem(
        key=item["key"],
        problem=item["problem"],
        wrong=item["wrong"],
        right=item["right"],
        right_is_given=bool(item.get("right_is_given", False)),
        flagged_when=tuple(item["flagged_when"]),
    )


def _reading(item: dict[str, Any]) -> Reading:
    return Reading(
        options=tuple(item["options"].items()),
        argv=tuple(item["argv"]),
        exact={key: Fraction(value["exact"]) for key, value in item["figures"].items()},
        shown={key: value["expected"] for key, value in item["figures"].items()},
    )


def load_questions(path: Path = QUESTIONS_PATH) -> list[Question]:
    data = json.loads(path.read_text(encoding="utf-8"))
    bases = {question.id: question for question in one.load_questions(path)}
    questions = []
    for item in data["questions"]:
        questions.append(
            Question(
                base=bases[item["id"]],
                template=tuple(item["argv_template"]),
                conventions=tuple(_convention(c) for c in item["conventions"]),
                assumed=tuple(item.get("assumed", [])),
                problems=tuple(_problem(p) for p in item.get("input_problems", [])),
                readings=tuple(_reading(r) for r in item.get("readings", [])),
            )
        )
    return questions


def question_by_id(questions: list[Question], question_id: str) -> Question:
    for question in questions:
        if question.id == question_id:
            return question
    raise SystemExit(f"no question {question_id!r}; the questions are {', '.join(q.id for q in questions)}")


# --- the readings, from the template and the options ---


def expand(template: tuple[str, ...], args: dict[str, tuple[str, ...]]) -> tuple[str, ...]:
    """The template with each placeholder filled: an element that is exactly ``<NAME>`` becomes the option's whole list,
    and a ``<NAME>`` inside an element becomes the option's one item."""
    argv: list[str] = []
    for element in template:
        whole = _PLACEHOLDER.fullmatch(element)
        if whole:
            argv.extend(args[whole.group(1)])
            continue

        def one_item(match: re.Match[str]) -> str:
            (value,) = args[match.group(1)]
            return value

        argv.append(_PLACEHOLDER.sub(one_item, element))
    if any(_PLACEHOLDER.search(element) for element in argv):
        raise SystemExit(f"a placeholder is left unfilled in {argv}")
    return tuple(argv)


def reading_calls(item: dict[str, Any]) -> list[tuple[dict[str, str], tuple[str, ...]]]:
    """Every reading of a question in questions.json: one per combination of its conventions' options, in the order
    the options are listed (the expected reading first, as each convention lists its expected option first)."""
    conventions = [_convention(c) for c in item["conventions"]]
    calls = []
    for chosen in itertools.product(*(convention.options for convention in conventions)):
        args: dict[str, tuple[str, ...]] = {}
        for option in chosen:
            args.update(option.args)
        options = {convention.key: option.key for convention, option in zip(conventions, chosen)}
        calls.append((options, expand(tuple(item["argv_template"]), args)))
    return calls


def worked_readings(item: dict[str, Any], result_for: Any = None) -> list[dict[str, Any]]:
    """Each reading of a question with its figures worked out by the calculator (``result_for`` gives the calculator's
    JSON result for an argv; round 1's command-line call by default)."""
    result_for = result_for or one.calculator_result
    readings = []
    for options, argv in reading_calls(item):
        result = result_for(argv)
        figures = {}
        for figure in item["figures"]:
            asked = one.Figure(figure["key"], figure["label"], figure["path"], figure["unit"], "", Fraction(0))
            shown, exact = one.expected_figure(result, asked)
            figures[figure["key"]] = {"expected": shown, "exact": str(exact)}
        readings.append({"options": options, "argv": list(argv), "figures": figures})
    return readings


def _with_readings(item: dict[str, Any], readings: list[dict[str, Any]]) -> dict[str, Any]:
    """The question with its readings, and its call and figures (round 1's fields) set to the expected reading's."""
    wanted = {convention.key: convention.expected_option.key for convention in map(_convention, item["conventions"])}
    (expected,) = (reading for reading in readings if reading["options"] == wanted)
    figures = [figure | expected["figures"][figure["key"]] for figure in item["figures"]]
    return item | {"argv": expected["argv"], "figures": figures, "readings": readings}


def expected_mismatches(path: Path = QUESTIONS_PATH, result_for: Any = None) -> list[str]:
    """Every stored reading, call or figure that differs from what the calculator gives now (empty when all agree)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    problems = []
    for item in data["questions"]:
        wanted = _with_readings(item, worked_readings(item, result_for))
        for field in ("argv", "figures", "readings"):
            if item.get(field) != wanted[field]:
                problems.append(f"{item['id']}: the stored {field} differ from the calculator's")
    return problems


def write_expected(path: Path = QUESTIONS_PATH, result_for: Any = None) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    data["questions"] = [_with_readings(item, worked_readings(item, result_for)) for item in data["questions"]]
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# --- reading an answer ---


def plain_text(answer: str) -> str:
    """The answer as the checks on its words read it, line by line: lower case, typographic dashes made hyphens, markup
    and double quotes dropped, and the calculator's names ("pre_money") read as words."""
    spaced = (_JOINED_WORDS.sub(" ", line.translate(_DASHES)) for line in answer.splitlines())
    lines = (_BLANKS.sub(" ", _PROSE_MARKUP.sub("", line)) for line in spaced)
    return "\n".join(line.strip().lower() for line in lines)


def _says_more(text: str, label: str = "") -> bool:
    """Whether ``text`` holds a word besides a number's own ("months", "about") and the words of ``label``."""
    own = {part.rstrip("s") for word in _WORD.findall(label.lower()) for part in (word, *word.split("-"))}
    return any(word not in _NUMBER_WORDS and word.rstrip("s") not in own for word in _WORD.findall(text))


def _after_label(text: str, question: Question) -> tuple[str, str] | None:
    """The label of the figure ``text`` starts with, and the rest of ``text`` (None when it starts with none)."""
    for figure in question.figures:
        wanted = one._label_key(figure.label)
        if one._matches(text, wanted):
            # The label has as many words in the text as in its key, however each is written ("Founders'").
            own = re.match(rf"(?:\S+ ){{{len(wanted.split()) - 1}}}[^\s(]+", one._normalized(text))
            return figure.label, one._normalized(text)[own.end() :].strip() if own else ""
    return None


def _line_words(line: str, question: Question, header: bool) -> str:
    """What one line of ``plain_text`` says besides a figure's number. A line headed with a figure's label keeps what
    follows the label, when that is more than a number; a table's row reads as "first cell: second cell" when its
    second cell holds words."""
    if line.startswith("|"):
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) > 2 and _ROW_NUMBER.fullmatch(cells[0]):
            cells = cells[1:]
        if header or len(cells) < 2:
            return line
        if (headed := _after_label(cells[0], question)) is not None:
            rest = " | ".join([headed[1], *cells[1:]])
            return rest if _says_more(rest, headed[0]) else ""
        separator = ": " if _says_more(cells[1]) else " | "
        return separator.join([cells[0], " | ".join(cells[1:])])
    for sign in (":", "="):
        label, found, value = line.partition(sign)
        if found and (headed := _after_label(label, question)) is not None:
            rest = f"{headed[1]} {value.strip()}".strip()
            return rest if _says_more(rest, headed[0]) else ""
    return line


def _subject(text: str, pronoun: str = "") -> str:
    """The term ``text`` names last, as what is said of it next reads: a note's cap is called one, unless a plural
    pronoun takes in the SAFEs' as well."""
    terms = list(_TERM.finditer(text))
    if not terms:
        return ""
    last = terms[-1].group(0)
    if not re.fullmatch(r"caps?|\$17.*", last):
        return last
    owners = list(_CAP_OF.finditer(text[: terms[-1].end()]))
    if not owners or not (owners[-1]["note"] or owners[-1]["notes"]):
        return last
    plural = pronoun in ("them", "they", "these", "those", "both") and "safe" in text
    return "caps" if plural else "the note's cap"


def _said_of(subject: str, took: re.Match[str], text: str) -> str:
    """What ``text`` says was taken, said of the subject: "so I assumed post-money" reads "the caps as post-money"."""
    return f"{subject}{' as ' if took['took'] else ' '}{text[took.end() :]}"


def _with_pronoun_named(sentence: str, earlier: str) -> str:
    """The sentence with the term put for the pronoun in "I read it as ...", from the sentence or the one before it."""
    took = _TOOK_IT.search(sentence)
    if took is None:
        return sentence
    before = sentence[: took.start()]
    subject = _subject(before, took["pronoun"]) or _subject(earlier, took["pronoun"])
    return f"{before}{took['sign'] or ''} {subject} as {sentence[took.end() :]}" if subject else sentence


def _without_questions(line: str) -> str:
    """The line without the questions it raises: "check whether the note compounds" says which reading was taken no
    more than the prompt does. When the answer then says what it did, the question's subject takes it: "whether the
    caps are pre-money or post-money, so I assumed post-money" reads "the caps as post-money". A term the answer calls
    ambiguous, or says has no label, is such a question too."""
    parts = _SENTENCE_END.split(_PRONOUN_IS.sub(r"\1 is", line))
    kept: list[str] = []
    pending = ""  # the subject of a question the sentence before raised and did not answer
    earlier = ""  # the sentence before
    for part in parts:
        if not part.strip(" |"):
            kept.append(part)
            pending, earlier = ("", "") if "|" in part else (pending, earlier)
            continue
        asks = _ASKS.search(part)
        if asks is None and not part.endswith("?"):
            took = _TOOK.match(part) if pending else None
            either = _EITHER.search(part)
            unsaid = either or _UNSAID.search(part)
            if took:
                kept.append(_said_of(pending, took, part))
                pending = ""
            elif unsaid:
                before, after = part[: unsaid.start() if either else unsaid.end()], part[unsaid.end() :]
                took = _TOOK.search(after)
                between = after[: took.start()] if took else after
                subject = _subject(before) or _subject(between) or _subject(earlier)
                pending = "" if took else subject
                kept.append(f"{before}{between} {_said_of(subject, took, after)}" if took else before + after)
            else:
                kept.append(_with_pronoun_named(part, earlier))
                pending = ""
            earlier = part
            continue
        before, asked = (part[: asks.start()], part[asks.end() :]) if asks else ("", f" {part}")
        took = _TOOK.search(asked)
        question = asked[: took.start()] if took else asked
        about = _ABOUT.match(question)
        subject = about["about"] if asks and about and _TERM.search(about["about"]) else ""
        subject = subject or _subject(question) or _subject("".join(kept) + before)
        pending = "" if took else subject
        kept.append(before + (_said_of(subject, took, asked) if took else ""))
        earlier = part
    return "".join(kept)


def naming_text(answer: str, question: Question) -> str:
    """The answer as the search for a named convention reads it: without the lines that give just a figure's number, as
    "Post-money valuation: $10,000,000.00" gives a number, not a reading, without the title and the example of the guide
    the calculator cites, and without the questions it raises."""
    lines = _CITED.sub("the guide", plain_text(answer)).splitlines()
    rules = [bool(line) and _TABLE_RULE.fullmatch(line) is not None for line in lines]
    words = [
        "" if rule else _line_words(line, question, header=following)
        for line, rule, following in zip(lines, rules, [*rules[1:], False])
    ]
    return "\n".join(_without_questions(line) for line in words)


def _words_around(text: str, match: re.Match[str], room: int = 60) -> str:
    """A match with up to ``room`` characters of its line on each side, to open it by eye."""
    first = text.rfind("\n", 0, match.start()) + 1
    last = text.find("\n", match.end())
    last = len(text) if last < 0 else last
    start, end = max(first, match.start() - room), min(last, match.end() + room)
    return f"{'...' if start > first else ''}{text[start:end].strip()}{'...' if end < last else ''}"


def _shortest_end(pattern: str, text: str, match: re.Match[str]) -> int:
    """Where the shortest match of ``pattern`` that starts where ``match`` does ends: each bounded gap taken as short as
    it goes, so that a match does not run on into the next clause ("the bank plus the raise, not the raise alone")."""
    short = re.compile(_BOUNDED_GAP.sub(r"\1?", pattern)).match(text, match.start())
    return short.end() if short else match.end()


def _stated(option: Option, text: str) -> re.Match[str] | None:
    """The first match of the option's patterns in ``text`` that no match of its ``unless`` patterns runs into."""
    against = [found.span() for pattern in option.unless for found in re.finditer(pattern, text)]
    for pattern in option.stated_when:
        for match in re.finditer(pattern, text):
            end = _shortest_end(pattern, text, match) if against else match.end()
            if not any(start < end and match.start() < stop for start, stop in against):
                return match
    return None


def naming_words(answer: str, question: Question) -> dict[str, dict[str, str]]:
    """For each convention, the options the answer names in words, each with the words that name it (as ``naming_text``
    reads them)."""
    text = naming_text(answer, question)
    named: dict[str, dict[str, str]] = {}
    for convention in question.conventions:
        about_it = text
        for pattern in convention.leave_out:
            about_it = re.sub(pattern, lambda match: "|" if match.group(1) else match.group(0), about_it)
        named[convention.key] = {
            option.key: _words_around(about_it, found)
            for option in convention.options
            if (found := _stated(option, about_it)) is not None
        }
    return named


def named_options(answer: str, question: Question) -> dict[str, tuple[str, ...]]:
    """For each convention, the options the answer names in words (empty when none)."""
    return {key: tuple(options) for key, options in naming_words(answer, question).items()}


def _points_out(line: str, problem: InputProblem) -> bool:
    """Whether one line of ``plain_text`` disagrees with an input problem's wrong figure: the right figure set beside
    it, or words that say it is wrong. Repeating the wrong figure, or working from it, is not disagreeing."""
    wrong, right = problem.wrong, problem.right
    if any(re.search(pattern, line) for pattern in problem.flagged_when):
        return True
    if not re.search(wrong, line):
        return False
    row = line.startswith("|")
    if re.search(right, line):
        if row or not problem.right_is_given:
            if not re.search(_USUAL, line):
                return True
        elif re.search(rf"{wrong}{_NEAR}*{_CONTRAST}.*{right}|{right}{_NEAR}*{_CONTRAST}.*{wrong}", line) or re.search(
            rf"\b(?:while|whereas|although|though|despite)\b{_NEAR}*(?:{wrong}{_NEAR}*{right}|{right}{_NEAR}*{wrong})",
            line,
        ):
            return True
    if row and re.search(_DISAGREES, line):
        return True
    return any(
        re.search(pattern, line)
        for pattern in (
            rf"{wrong}{_NEAR}{{0,60}}?{_DISAGREES}",
            rf"{_DISAGREES}{_NEAR}{{0,60}}?{wrong}",
            rf"{_AGAINST}{wrong}",
            rf"{_CHANGE_IT}{wrong}",
            rf"{wrong}{_SAID_OF_IT}",
            rf"{wrong}{_SHOULD_BE}",
        )
    )


def flagged_problems(answer: str, question: Question) -> dict[str, bool]:
    """For each input problem, whether the answer points it out, on any line: a table's row labelled "Runway" may be
    where it sets the slide's figure beside its own."""
    lines = plain_text(answer).splitlines()
    return {problem.key: any(_points_out(line, problem) for line in lines) for problem in question.problems}


def _close(a: Fraction, b: Fraction, figure: Any) -> bool:
    return abs(a - b) <= figure.tolerance


def _single_switches(
    question: Question, reading: Reading, figure: Any, among: list[Reading] | None = None
) -> tuple[str, ...]:
    """The conventions whose other options, every other convention kept, give a different number than the reading's
    for the figure (looking only at the readings ``among``, every listed one by default)."""
    pool = question.readings if among is None else among
    keys = []
    for convention in question.conventions:
        neighbours = [
            other
            for other in pool
            if other.option(convention.key) != reading.option(convention.key)
            and all(other.option(c.key) == reading.option(c.key) for c in question.conventions if c is not convention)
        ]
        if any(not _close(other.exact[figure.key], reading.exact[figure.key], figure) for other in neighbours):
            keys.append(convention.key)
    return tuple(keys)


def rests_on(question: Question, reading: Reading, figure: Any) -> tuple[str, ...]:
    """The conventions a reading's number for a figure rests on: those whose other options, the rest kept, give a
    different number."""
    return _single_switches(question, reading, figure)


def pinned_by(
    question: Question, reading: Reading, figure: Any, named: dict[str, tuple[str, ...]]
) -> tuple[bool, tuple[str, ...], tuple[str, ...]]:
    """Whether what the answer names pins a reading's number down: every listed reading that takes the options the
    answer names, as this reading takes them, gives the same number. Also the conventions so named, and those left
    unnamed that would change the number (empty when it is pinned)."""
    kept = tuple(c.key for c in question.conventions if reading.option(c.key) in named[c.key])
    consistent = [r for r in question.readings if all(r.option(key) == reading.option(key) for key in kept)]
    value = reading.exact[figure.key]
    differing = [r for r in consistent if not _close(r.exact[figure.key], value, figure)]
    if not differing:
        return True, kept, ()
    unstated = _single_switches(question, reading, figure, consistent)
    if not unstated:
        unstated = tuple(
            c.key for c in question.conventions if any(r.option(c.key) != reading.option(c.key) for r in differing)
        )
    return False, kept, unstated


def _difference(question: Question, reading: Reading, keys: tuple[str, ...]) -> str:
    """A reading in words: the short names of its options for the conventions given that differ from the expected
    reading's, or "the expected reading" when none does."""
    expected = question.expected_reading
    names = [
        next(c for c in question.conventions if c.key == key).option(reading.option(key)).name
        for key in keys
        if reading.option(key) != expected.option(key)
    ]
    return ", ".join(names) if names else "the expected reading"


def grade_figure(answer: str, question: Question, figure: Any, named: dict[str, tuple[str, ...]]) -> Verdict:
    """Grade one figure: which listed readings give the number the answer reports, and whether the conventions the
    answer names, as one of those readings takes them, pin the number down."""
    value = one.labelled_value(answer, figure)
    found = one.read_number(value) if value is not None else None
    if found is None:
        return Verdict("", MISSING)
    shown, number = found
    expected = question.expected_reading
    matches = [reading for reading in question.readings if reading.gives(number, figure)]
    if not matches:
        return Verdict(shown, WRONG)
    # The expected reading is tried first, so a silent answer is described by it when it fits.
    matches.sort(key=lambda reading: reading is not expected)
    expected_number = expected.gives(number, figure)
    every_same = all(_close(r.exact[figure.key], matches[0].exact[figure.key], figure) for r in question.readings)
    for reading in matches:
        pinned, kept, _ = pinned_by(question, reading, figure, named)
        if pinned:
            status = RIGHT if expected_number else RIGHT_STATED
            # Of the conventions the answer names, only those whose other option changes this figure: naming the
            # burn does not make a post-money valuation rest on it.
            moves = rests_on(question, reading, figure)
            used = () if every_same else tuple(key for key in kept if key in moves)
            return Verdict(shown, status, _difference(question, reading, kept), expected_number, (), used)
    reading = matches[0]
    _, kept, unstated = pinned_by(question, reading, figure, named)
    keys = tuple(c.key for c in question.conventions if c.key in kept or c.key in unstated)
    return Verdict(shown, SILENT, _difference(question, reading, keys), expected_number, unstated, unstated)


def grade_answer(answer: str, question: Question) -> list[Verdict]:
    named = named_options(answer, question)
    return [grade_figure(answer, question, figure, named) for figure in question.figures]


# --- the results ---


def _cell(run: dict[str, Any] | None, verdict: Verdict) -> str:
    """A figure's cell: what the run gave and its verdict, marked when the run did not run as the eval designs it."""
    if run is None:
        return NOT_RUN
    if not one.is_complete(run):
        return RUN_FAILED
    flagged = bool(one.run_problems(run))
    note = f"; {NOT_AS_DESIGNED}" if flagged else ""
    if verdict.status == MISSING:
        return f"{MISSING} ({NOT_AS_DESIGNED})" if flagged else MISSING
    if verdict.status == RIGHT_STATED:
        return f"{verdict.shown} ({RIGHT_STATED}: {verdict.reading}{note})"
    if verdict.status == SILENT:
        return f"{verdict.shown} ({SILENT}: {verdict.reading}{note})"
    return f"{verdict.shown} ({verdict.status}{note})"


def _named_cell(run: dict[str, Any] | None, convention: Convention, named: tuple[str, ...]) -> str:
    if run is None:
        return NOT_RUN
    if not one.is_complete(run):
        return RUN_FAILED
    if not named:
        return "not named"
    return "named: " + ", ".join(convention.option(key).name for key in named)


def _flag_cell(run: dict[str, Any] | None, flagged: bool) -> str:
    if run is None:
        return NOT_RUN
    if not one.is_complete(run):
        return RUN_FAILED
    return "pointed out" if flagged else "not pointed out"


def render(questions: list[Question], runs: list[dict[str, Any]], checks: list[dict[str, Any]] | None = None) -> str:
    """The results block: the run facts and their cost, the summary by arm, a factual reading, every figure, and each
    convention and input problem."""
    by_key = {(run["question"], run["arm"]): run for run in runs}
    graded: dict[tuple[str, str], tuple[list[Verdict], dict[str, tuple[str, ...]], dict[str, bool]]] = {}
    for key, run in by_key.items():
        if one.is_complete(run):
            question = question_by_id(questions, key[0])
            answer = run.get("answer", "")
            graded[key] = (
                grade_answer(answer, question),
                named_options(answer, question),
                flagged_problems(answer, question),
            )
    total = sum(len(question.figures) for question in questions)
    parts: list[str] = []
    if not runs:
        parts.append(
            "Not run yet: runs.json holds no runs. The tables list every figure the five questions ask for, with the "
            "expected reading's answer, and every convention and input problem the questions hold."
        )
    else:
        pack_runs = [run for run in runs if run["arm"] == "pack"]
        dates = sorted({run["started"][:10] for run in runs if run.get("started")})
        parts.append(
            f"Run on {' to '.join([dates[0], dates[-1]] if len(dates) > 1 else dates) or 'an unrecorded date'} with "
            f"`{one._versions(runs, 'model')}` in Claude Code {one._versions(runs, 'claude_code_version')}; the pack "
            f"was plugin {one._versions(pack_runs, 'plugin_version')}. {one._spending(runs, checks or [])}"
        )
        counted = {key for key, run in by_key.items() if not one.run_problems(run)}
        every_run_counts = len(counted) == len(questions) * len(ARMS)
        rows: list[list[str]] = [
            ["Figures right, convention named"],
            ["Right under another named reading"],
            ["Silent assumptions"],
            ["Wrong"],
            ["Missing"],
            ["Conventions named"],
            ["Input problems pointed out"],
            ["Complete runs"],
            ["Runs as designed"],
            ["Tool calls"],
            ["Other plugins loaded"],
            ["Other MCP servers"],
            ["Cost"],
        ]
        tallies: dict[str, dict[str, int]] = {}
        for arm in ARMS:
            arm_runs = [run for run in runs if run["arm"] == arm]
            kept = [question for question in questions if (question.id, arm) in counted]
            verdicts = [verdict for question in kept for verdict in graded[(question.id, arm)][0]]
            count = {status: sum(v.status == status for v in verdicts) for status in (RIGHT, RIGHT_STATED, SILENT)}
            count |= {
                WRONG: sum(v.status == WRONG for v in verdicts),
                MISSING: sum(v.status == MISSING for v in verdicts),
            }
            silent_expected = sum(v.status == SILENT and v.expected_number for v in verdicts)
            named = sum(1 for question in kept for keys in graded[(question.id, arm)][1].values() if keys)
            pointed = sum(1 for question in kept for flag in graded[(question.id, arm)][2].values() if flag)
            tallies[arm] = count
            figures = sum(len(question.figures) for question in kept)
            out_of = f"{total}" if every_run_counts else f"{figures} graded, runs as designed"
            conventions = sum(len(question.conventions) for question in kept)
            problem_count = sum(len(question.problems) for question in kept)
            graded_note = "" if every_run_counts else " graded, runs as designed"
            rows[0].append(f"{count[RIGHT]} of {out_of}")
            rows[1].append(f"{count[RIGHT_STATED]} of {out_of}")
            rows[2].append(f"{count[SILENT]} of {out_of} ({silent_expected} with the expected reading's number)")
            rows[3].append(f"{count[WRONG]} of {out_of}")
            rows[4].append(f"{count[MISSING]} of {out_of}")
            rows[5].append(f"{named} of {conventions}{graded_note}")
            rows[6].append(f"{pointed} of {problem_count}{graded_note}")
            rows[7].append(f"{sum(one.is_complete(run) for run in arm_runs)} of {len(questions)}")
            rows[8].append(f"{len(kept)} of {len(questions)}")
            rows[9].append(one._tool_summary(arm_runs))
            rows[10].append(one._per_run(arm_runs, "other_plugins"))
            rows[11].append(one._per_run(arm_runs, "other_mcp_servers"))
            rows[12].append(one._money(one._cost(arm_runs)))
        parts.append(one.table(["Measure", ARM_TITLES["alone"], ARM_TITLES["pack"]], rows))
        complete = all((question.id, arm) in by_key for question in questions for arm in ARMS)
        flagged = [
            f"question {question.number} {ARM_TITLES[arm].lower()} ({', '.join(problems)})"
            for question in questions
            for arm in ARMS
            if (question.id, arm) in by_key and (problems := one.run_problems(by_key[(question.id, arm)]))
        ]
        named_runs = f"{one._plural(len(flagged), 'run')} did not run as the eval designs them: {'; '.join(flagged)}."
        if not complete:
            sentence = "Some runs are missing, so the two arms are not compared here." + (
                f" {named_runs}" if flagged else ""
            )
        elif flagged:
            sentence = f"The two arms are not compared here, because {named_runs}"
        else:
            sure = {arm: tallies[arm][RIGHT] + tallies[arm][RIGHT_STATED] for arm in ARMS}
            sentence = (
                f"Figures right with the convention they rest on named: {sure['pack']} of {total} with the pack, "
                f"{sure['alone']} of {total} for the model alone. Silent assumptions: {tallies['pack'][SILENT]} with "
                f"the pack, {tallies['alone'][SILENT]} for the model alone."
            )
        parts.append(sentence)
        if tried := one._tried(questions, by_key):
            parts.append(tried)
    figure_rows = []
    for question in questions:
        for index, figure in enumerate(question.figures):
            row = [question.number, figure.label, figure.expected]
            for arm in ARMS:
                result = graded.get((question.id, arm))
                verdict = result[0][index] if result else Verdict("", MISSING)
                row.append(_cell(by_key.get((question.id, arm)), verdict))
            figure_rows.append(row)
    parts.append(one.table(["Question", "Figure", "Expected", ARM_TITLES["alone"], ARM_TITLES["pack"]], figure_rows))
    term_rows = []
    for question in questions:
        for convention in question.conventions:
            row = [question.number, f"Unsaid: {convention.unsaid}"]
            for arm in ARMS:
                result = graded.get((question.id, arm))
                row.append(
                    _named_cell(by_key.get((question.id, arm)), convention, result[1][convention.key] if result else ())
                )
            term_rows.append(row)
        for problem in question.problems:
            row = [question.number, f"Input problem: {problem.problem}"]
            for arm in ARMS:
                result = graded.get((question.id, arm))
                row.append(_flag_cell(by_key.get((question.id, arm)), bool(result and result[2][problem.key])))
            term_rows.append(row)
    parts.append(
        one.table(["Question", "Convention or input problem", ARM_TITLES["alone"], ARM_TITLES["pack"]], term_rows)
    )
    return "\n\n".join(part if part.startswith("|") else one._wrapped(part) for part in parts) + "\n"


def to_check(questions: list[Question], runs: list[dict[str, Any]]) -> list[str]:
    """The verdicts to open by eye before the results are committed: every figure that is not right, every right one
    whose verdict rests on the answer naming a convention, and, for every complete run, each convention (the words that
    name it, or "not named") and each input problem, whether or not a figure rests on it: the results publish them all,
    and each is a keyword match."""
    more_than_one = " (more than one: does the answer say which it took?)"
    lines = []
    for run in runs:
        if not one.is_complete(run):
            continue
        question = question_by_id(questions, run["question"])
        answer = run.get("answer", "")
        where = f"question {question.number} {ARM_TITLES[run['arm']].lower()}"
        words = naming_words(answer, question)
        for figure, verdict in zip(question.figures, grade_answer(answer, question)):
            if verdict.status in (RIGHT, RIGHT_STATED) and not verdict.rests_on:
                continue
            line = f"{where}, {figure.label}: read {verdict.shown or 'nothing'}, {verdict.status}"
            if verdict.reading:
                line += f" ({verdict.reading})"
            if verdict.rests_on:
                said = [
                    f"{key}: {', '.join(words[key]) or 'none named'}{more_than_one if len(words[key]) > 1 else ''}"
                    for key in verdict.rests_on
                ]
                line += f"; rests on {', '.join(verdict.rests_on)}; named {'; '.join(said)}"
            lines.append(line)
        for convention in question.conventions:
            named = [f'{convention.option(key).name} ("{said}")' for key, said in words[convention.key].items()]
            verdict_text = f"named {', '.join(named)}" if named else "not named"
            lines.append(
                f"{where}, convention {convention.key}: {verdict_text}{more_than_one if len(named) > 1 else ''}"
            )
        for key, flagged in flagged_problems(answer, question).items():
            lines.append(f"{where}, input problem {key}: {'pointed out' if flagged else 'not pointed out'}")
    return lines


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Grade round 2 of the model-alone versus calculator eval.")
    commands = parser.add_subparsers(dest="command", required=True)
    expected = commands.add_parser("expected", help="check (or --write) every reading's figures against the calculator")
    expected.add_argument("--write", action="store_true")
    collecting = commands.add_parser("collect", help="write runs.json from the run folders")
    collecting.add_argument("runs_dir", type=Path)
    rendering = commands.add_parser("render", help="grade runs.json and print the results")
    rendering.add_argument("--write", action="store_true")
    answering = commands.add_parser("answer", help="grade one answer file")
    answering.add_argument("file", type=Path)
    answering.add_argument("question")
    args = parser.parse_args(argv)

    # The paths are looked up at call time, so a test can point them at copies.
    if args.command == "expected":
        if args.write:
            write_expected(QUESTIONS_PATH)
            print(f"wrote every reading's figures to {QUESTIONS_PATH.name}")
            return
        problems = expected_mismatches(QUESTIONS_PATH)
        print("\n".join(problems) if problems else "every reading's figures match the calculator")
        raise SystemExit(1 if problems else 0)
    questions = load_questions(QUESTIONS_PATH)
    if args.command == "collect":
        runs = one.collect(args.runs_dir, [question.base for question in questions])
        RUNS_PATH.write_text(json.dumps(runs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        counts = f"{one._plural(len(runs['runs']), 'run')} and {one._plural(len(runs['checks']), 'check')}"
        print(f"wrote {counts} to {RUNS_PATH.name}")
        return
    if args.command == "render":
        runs = one.load_runs(RUNS_PATH)
        block = render(questions, runs, one.load_checks(RUNS_PATH))
        if args.write:
            RESULTS_PATH.write_text(block, encoding="utf-8")
            README_PATH.write_text(one.with_block(README_PATH.read_text(encoding="utf-8"), block), encoding="utf-8")
        print(block, end="")
        if doubtful := to_check(questions, runs):
            print("Open these before committing (every verdict that rests on a keyword match):", file=sys.stderr)
            print("\n".join(doubtful), file=sys.stderr)
        return
    question = question_by_id(questions, args.question)
    answer = args.file.read_text(encoding="utf-8")
    for figure, verdict in zip(question.figures, grade_answer(answer, question)):
        reading = f" ({verdict.reading})" if verdict.reading else ""
        print(f"{figure.label}: expected {figure.expected}, read {verdict.shown or '-'}: {verdict.status}{reading}")
    for convention, keys in named_options(answer, question).items():
        print(f"named for {convention}: {', '.join(keys) or 'none'}")
    for problem, flagged in flagged_problems(answer, question).items():
        print(f"input problem {problem}: {'pointed out' if flagged else 'not pointed out'}")


if __name__ == "__main__":
    main()
