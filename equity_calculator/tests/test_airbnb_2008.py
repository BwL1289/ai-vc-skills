"""The Airbnb 2008 reading exercise: every figure it shows from the calculator is what the calculator prints today.

``examples/airbnb-2008/`` reads the early AirBed&Breakfast deck slide by slide and checks slide 7's revenue chain with
two scripts. The exercise holds no copy of the deck: its README's table lists every slide word it quotes, each row
with the copy it was read in, and every quote of the slides (in a document that shows the exercise, in the scripts'
comments and in the recording's typed comments) must be one of those words, so a reader has one list to check. A
figure written without quotation marks (an amount, a percent, a count, nights or months) must be, by value, a figure
in those words or one the scripts print, and every input a script passes must be a figure in those words, except
the one modelling choice (a price that covers 12 months). Each document that shows the exercise (the folder's README,
and any section registered in ``_DOCUMENTS``) may only show a command a script runs, rows that command prints today,
and exact figures one of the scripts prints, and no image but the recording. The recording
(``assets/demo-airbnb-2008.cast``, rendered to the two GIFs by ``examples/recording/airbnb_2008_demo.py``) must show,
after each typed filter, exactly the rows the script prints today cut where the recording cuts them.
"""

from __future__ import annotations

import json
import re
import shlex
from decimal import Decimal
from pathlib import Path

import pytest
from equity_calculator.__main__ import run

_ROOT = Path(__file__).resolve().parents[2]
_DEMO = _ROOT / "examples" / "airbnb-2008"
_EXERCISE = _DEMO / "README.md"
_TABLE_HEADING = "What the slides say"
# The copy each row of the table was read in: "2011", the slide photos Business Insider published on 27 September
# 2011, read on the article's page. The paragraph above the table defines each label it uses, in bold.
_READ_IN = {"2011"}
_SCRIPTS = ("slide-7-revenue.sh", "slide-7-fee.sh")
# (path from the repository root, the "## " heading of the section that shows the exercise, or None for the whole
# file). A README section that shows the exercise is registered here, so it is held to the same rules.
_DOCUMENTS: tuple[tuple[str, str | None], ...] = (
    ("examples/airbnb-2008/README.md", None),
    ("README.md", "See it read a real deck"),
)
_CAST = _ROOT / "assets" / "demo-airbnb-2008.cast"
_RECORDINGS = ("assets/demo-airbnb-2008-dark.gif", "assets/demo-airbnb-2008-light.gif")
_MAX_BYTES = 2_000_000
_FENCE = re.compile(r"^```(\w*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
_FIGURE = re.compile(r"-?\$-?[\d,]+\.\d\d\b|-?\d+\.\d{4}%")
_QUOTE = re.compile(r'"([^"]+)"')
_TAG = re.compile(r"<[^>]+>")
_ALT = re.compile(r'\balt="([^"]*)"')
# A figure, quoted or not: an amount ("$20", "$200M", "$212,000,000.00"), a percent ("10%", "10 percent"), a count with
# a scale or thousands separators ("10.6M", "10.6 million", "1.9 Billion+", "630,000"), or a number of nights or months.
# A number with none of those (a year, a slide number) is not one.
_AMOUNT = re.compile(
    r"(?<![\w.,/])(?P<dollar>\$)?(?P<number>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
    r"(?:(?P<scale>[KMB]\b|\s(?:thousand|million|billion)\b)|(?P<unit>%|[\s-](?:percent|nights?|months?)\b))?",
    re.IGNORECASE,
)
_SCALE = {"k": Decimal(10) ** 3, "t": Decimal(10) ** 3, "m": Decimal(10) ** 6, "b": Decimal(10) ** 9}
_KINDS = {"%": "%", "p": "%", "n": "night", "m": "month"}
# The kind of figure each input a script passes stands for, as _amounts names it.
_INPUT_KINDS = {
    "obtainable-customers": "count",
    "price": "$",
    "units-per-customer": "night",
    "take-rate-percent": "%",
    "stated-som": "$",
}
# The one input the slides do not state: each trip counts as one customer who buys once, so a price covers 12 months.
_MODELLING = {"price-period-months": Decimal(12)}
_IMAGE = re.compile(r"""(?:src|srcset)="([^"]+)"|!\[[^\]]*\]\(([^)]+)\)""")
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]|\x1b[=>78]")
_PIPE = re.compile(r"^\$ sh examples/airbnb-2008/(?P<script>[\w-]+\.sh) \|$")
_FILTER = re.compile(r"^> grep -E '(?P<pattern>[^']+)' \| cut -c1-(?P<width>\d+)$")


def _flat(text: str) -> str:
    return " ".join(text.split())


def _joined(lines: list[str]) -> str:
    """The first ``equity_calculator`` command in ``lines``, its continuation lines joined."""
    rest = lines[next(i for i, line in enumerate(lines) if line.startswith("equity_calculator ")) :]
    command = rest.pop(0)
    while command.endswith(" \\"):
        command = command[:-2] + " " + rest.pop(0).strip()
    return command


def _script_args(name: str) -> list[str]:
    """The script's command as arguments, without the ``"$@"`` every script ends with."""
    args = shlex.split(_joined((_DEMO / name).read_text(encoding="utf-8").splitlines()))
    assert args[0] == "equity_calculator" and args[-1] == "$@", name
    return args[:-1]


async def _printed(name: str) -> list[str]:
    return (await run(_script_args(name)[1:])).splitlines()


def _section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    assert match is not None, heading
    return match.group(1)


def _document(path: str, heading: str | None) -> str:
    text = (_ROOT / path).read_text(encoding="utf-8")
    return text if heading is None else _section(text, heading)


def _table_rows() -> list[list[str]]:
    """The cells of each body row of the exercise's table of slide words (the header and the rule left out)."""
    lines = [line for line in _section(_EXERCISE.read_text(encoding="utf-8"), _TABLE_HEADING).splitlines()]
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines if line.startswith("|")]
    assert len(rows) > 2
    return rows[2:]


def _slide_words() -> list[str]:
    """Every quote in the table, each one excerpt of a slide."""
    return [_flat(quote) for row in _table_rows() for quote in _QUOTE.findall(" ".join(row))]


def _unlisted(quotes: list[str]) -> list[str]:
    words = _slide_words()
    return [quote for quote in quotes if not any(_flat(quote) in word for word in words)]


def _amounts(text: str) -> set[tuple[str, Decimal]]:
    """Each figure in ``text`` as (kind, value): kind "$", "%", "night", "month" or "count"."""
    found: set[tuple[str, Decimal]] = set()
    for match in _AMOUNT.finditer(text):
        dollar, number, scale, unit = match.group("dollar", "number", "scale", "unit")
        if not (dollar or scale or unit or "," in number):
            continue
        value = Decimal(number.replace(",", "")) * (_SCALE[scale.strip()[0].lower()] if scale else 1)
        kind = "$" if dollar else _KINDS[unit.strip(" \n-")[0].lower()] if unit else "count"
        found.add((kind, value))
    return found


async def _unlisted_figures(text: str) -> list[tuple[str, Decimal]]:
    """The figures in ``text`` that are neither a figure in the table's slide words nor one a script prints."""
    allowed = _amounts(" ".join(_slide_words()))
    for name in _SCRIPTS:
        allowed |= _amounts("\n".join(await _printed(name)))
    return sorted(_amounts(text) - allowed)


def _inputs(name: str) -> list[tuple[str, Decimal]]:
    """Each (field, value) the script passes to the calculator, a segment's fields one by one."""
    args = _script_args(name)[2:]
    pairs: list[tuple[str, Decimal]] = []
    for flag, value in zip(args[::2], args[1::2], strict=True):
        fields = value.split() if flag == "--segment" else [f"{flag.removeprefix('--')}={value}"]
        pairs += [(key, Decimal(number)) for key, number in (field.split("=") for field in fields)]
    return pairs


def _blocks(text: str) -> list[tuple[str, str | None]]:
    """Each ``text`` block, with the script named by the closest ``sh`` block before it (None if there is none)."""
    shown, script = [], None
    for lang, body in _FENCE.findall(text):
        if lang == "sh":
            script = _named_script(body)
        elif lang == "text":
            shown.append((body, script))
    return shown


def _named_script(body: str) -> str | None:
    """The script a ``sh`` block runs: by its full command, or the last ``sh examples/airbnb-2008/<name>`` it names."""
    lines = [line for line in body.splitlines() if line.strip()]
    if any(line.startswith("equity_calculator ") for line in lines):
        command = shlex.split(_joined(lines))
        matches = [name for name in _SCRIPTS if _script_args(name) == command]
        assert matches, f"no script runs {command}"
        return matches[0]
    named = re.findall(r"^sh examples/airbnb-2008/([\w-]+\.sh)\b", body, re.MULTILINE)
    assert set(named) <= set(_SCRIPTS), named
    return named[-1] if named else None


def test_every_row_of_the_table_says_where_it_was_read() -> None:
    rows = _table_rows()

    assert all(len(row) == 4 for row in rows)
    assert [row[3] for row in rows if row[3] not in _READ_IN] == []
    assert all(_QUOTE.search(row[2]) for row in rows), "each row quotes the slide's own words"
    legend = _section(_EXERCISE.read_text(encoding="utf-8"), _TABLE_HEADING)
    assert [label for label in {row[3] for row in rows} if f"**{label}**: " not in legend] == []


@pytest.mark.parametrize("name", _SCRIPTS)
def test_every_slide_word_a_script_quotes_is_in_the_table(name: str) -> None:
    lines = (_DEMO / name).read_text(encoding="utf-8").splitlines()
    comments = [line.lstrip("#") for line in lines if line.startswith("#") and not line.startswith("#!")]
    quotes = _QUOTE.findall("\n".join(comments))

    assert quotes, name
    assert _unlisted(quotes) == []


@pytest.mark.parametrize(
    ("text", "figures"),
    [
        ("$70/night @ 3 nights", {("$", "70"), ("night", "3")}),
        ("a 3-night stay over 12\nmonths", {("night", "3"), ("month", "12")}),
        ("10.6M, 10.6 million or 10,600,000 trips", {("count", "10600000")}),
        ("1.9 Billion+ and 630K", {("count", "1900000000"), ("count", "630000")}),
        ("$200M, $200 million or $200,000,000.00", {("$", "200000000")}),
        ("10%, 10.0000% or 10 percent", {("%", "10")}),
        ("slide 7, 2008–2011, 07/09 to 07/16", set()),
    ],
)
def test_a_figure_is_read_by_kind_and_value(text: str, figures: set[tuple[str, str]]) -> None:
    assert _amounts(text) == {(kind, Decimal(value)) for kind, value in figures}


@pytest.mark.parametrize("name", _SCRIPTS)
async def test_every_figure_a_script_comment_states_is_listed_or_printed(name: str) -> None:
    lines = (_DEMO / name).read_text(encoding="utf-8").splitlines()
    comments = "\n".join(line.lstrip("#") for line in lines if line.startswith("#") and not line.startswith("#!"))

    assert _amounts(comments), name
    assert await _unlisted_figures(comments) == []


@pytest.mark.parametrize("name", _SCRIPTS)
def test_every_input_a_script_passes_is_a_figure_the_table_lists(name: str) -> None:
    listed = _amounts(" ".join(_slide_words()))
    inputs = _inputs(name)

    assert inputs, name
    assert [
        (key, value)
        for key, value in inputs
        if _MODELLING.get(key) != value and (_INPUT_KINDS.get(key), value) not in listed
    ] == []


@pytest.mark.parametrize("name", _SCRIPTS)
async def test_every_script_runs(name: str) -> None:
    printed = await _printed(name)

    assert any(line.startswith("  Overall verdict") for line in printed), name


async def test_the_revenue_is_a_mismatch_and_the_fee_states_nothing_to_check() -> None:
    def verdict(lines: list[str]) -> str:
        return next(line for line in lines if line.startswith("  Overall verdict")).split()[2]

    assert verdict(await _printed("slide-7-revenue.sh")) == "mismatch"
    assert verdict(await _printed("slide-7-fee.sh")) == "not_checked"


@pytest.mark.parametrize(("path", "heading"), _DOCUMENTS)
async def test_every_row_a_document_shows_is_printed_by_its_script(path: str, heading: str | None) -> None:
    blocks = _blocks(_document(path, heading))

    assert blocks, path
    for body, script in blocks:
        assert script is not None, f"{path}: a text block with no sh block before it to name its script"
        printed = await _printed(script)
        missing = [line for line in body.splitlines() if line not in printed]
        assert missing == [], (path, script)


@pytest.mark.parametrize(("path", "heading"), _DOCUMENTS)
async def test_every_exact_figure_a_document_quotes_is_printed(path: str, heading: str | None) -> None:
    prose = _FENCE.sub("", _document(path, heading))
    printed = "\n".join([line for name in _SCRIPTS for line in await _printed(name)])

    quoted = set(_FIGURE.findall(prose))
    assert {"$212,000,000.00", "$12,000,000.00", "$21.00"} <= quoted
    missing = sorted(figure for figure in quoted if figure not in printed)
    assert missing == []


@pytest.mark.parametrize(("path", "heading"), _DOCUMENTS)
def test_every_slide_word_a_document_quotes_is_in_the_table(path: str, heading: str | None) -> None:
    """HTML tags are left out, whose attribute values (an image's alt text) are quoted too, and so is the table."""
    text = _TAG.sub("", _FENCE.sub("", _document(path, heading)))
    prose = "\n".join(line for line in text.splitlines() if not line.startswith("|"))

    quotes = _QUOTE.findall(prose)
    assert quotes, path
    assert _unlisted(quotes) == []


@pytest.mark.parametrize(("path", "heading"), _DOCUMENTS)
async def test_every_figure_a_document_states_is_listed_or_printed(path: str, heading: str | None) -> None:
    """Quoted or not, in the prose or an image's alt text, each figure is compared by value with the figures in the
    table's slide words and the figures the scripts print; the table itself is left out."""
    text = _FENCE.sub("", _document(path, heading))
    prose = "\n".join(line for line in _TAG.sub("", text).splitlines() if not line.startswith("|"))
    stated = "\n".join([prose, *_ALT.findall(text)])

    assert _amounts(stated), path
    assert await _unlisted_figures(stated) == []


@pytest.mark.parametrize(("path", "heading"), _DOCUMENTS)
def test_a_document_shows_no_image_but_the_recording(path: str, heading: str | None) -> None:
    images = {next(group for group in match if group) for match in _IMAGE.findall(_document(path, heading))}

    assert images, path
    assert {image.removeprefix("../../") for image in images} <= set(_RECORDINGS)


def test_both_recordings_exist_and_stay_small() -> None:
    for recording in _RECORDINGS:
        size = (_ROOT / recording).stat().st_size
        assert 0 < size < _MAX_BYTES, (recording, size)


def _recorded() -> list[str]:
    """What the recorded session printed, escape codes removed, one entry per line."""
    header, *events = _CAST.read_text(encoding="utf-8").splitlines()
    assert json.loads(header)["version"] == 2
    printed = _ANSI.sub("", "".join(json.loads(event)[2] for event in events))
    return [line.strip("\r") for line in printed.replace("\r\n", "\n").split("\n")]


async def test_the_recording_shows_the_rows_each_script_prints_today() -> None:
    recorded = _recorded()
    shown = []
    for at, line in enumerate(recorded):
        pipe = _PIPE.match(line)
        if pipe is None:
            continue
        typed = _FILTER.match(recorded[at + 1])
        assert typed is not None, recorded[at + 1]
        keep, width = re.compile(typed["pattern"]), int(typed["width"])
        expected = [row[:width] for row in await _printed(pipe["script"]) if keep.search(row)]

        assert expected, pipe["script"]
        assert recorded[at + 2 : at + 2 + len(expected)] == expected, pipe["script"]
        assert recorded[at + 2 + len(expected)].startswith("$")
        shown.append(pipe["script"])

    assert shown == list(_SCRIPTS)


def test_every_slide_word_the_recording_quotes_is_in_the_table() -> None:
    comments = [line for line in _recorded() if line.startswith("$ # ")]
    quotes = _QUOTE.findall("\n".join(comments))

    assert len(quotes) >= 5
    assert _unlisted(quotes) == []


async def test_every_figure_the_recording_types_is_listed_or_printed() -> None:
    comments = "\n".join(line for line in _recorded() if line.startswith("$ # "))

    assert _amounts(comments)
    assert await _unlisted_figures(comments) == []


async def test_every_exact_figure_the_recording_types_is_printed() -> None:
    comments = "\n".join(line for line in _recorded() if line.startswith("$ # "))
    printed = "\n".join([line for name in _SCRIPTS for line in await _printed(name)])

    typed = set(_FIGURE.findall(comments))
    assert typed
    assert sorted(figure for figure in typed if figure not in printed) == []
