"""The deck demo: a made-up seed deck whose every checked figure is what the calculator prints today.

``examples/deck-demo/`` holds Company DV's made-up seed deck and one script per calculator check (the ask, the ARR,
the cap table). Each script's comments quote the slides its inputs come from, and each quote must be in the deck, so
an input cannot drift from the slide it stands for. Each document that shows the demo (the folder's README, and any
section registered in ``_DOCUMENTS``) may only show a command a script runs, rows that command prints today, and exact
figures one of the scripts prints. The recording (``assets/demo-deck.cast``, rendered to the two GIFs by
``examples/recording/deck_demo.py``) must show, after each typed filter, exactly the rows the script prints today cut
where the recording cuts them, and each quote its typed comments make must be in the deck.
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
_DEMO = _ROOT / "examples" / "deck-demo"
_DECK = _DEMO / "company-dv-seed-deck.md"
_SCRIPTS = ("the-ask.sh", "arr.sh", "cap-table.sh")
# (path from the repository root, the "## " heading of the section that shows the demo, or None for the whole file).
# A README section that shows the demo is registered here, so it is held to the same rules.
_DOCUMENTS: tuple[tuple[str, str | None], ...] = (
    ("examples/deck-demo/README.md", None),
    ("README.md", "See it review a deck"),
)
_CAST = _ROOT / "assets" / "demo-deck.cast"
_RECORDINGS = ("assets/demo-deck-dark.gif", "assets/demo-deck-light.gif")
_MAX_BYTES = 2_000_000
_FENCE = re.compile(r"^```(\w*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
_FIGURE = re.compile(r"-?\$-?[\d,]+\.\d\d\b|-?\d+\.\d{4}%|\b\d+\.\d\d months\b")
# A number with decimals in a recorded run's words, which may drop the "$", "," and "%" a script prints; "2.5M" and
# the like (an amount in millions or thousands) are not exact figures.
_DECIMAL = re.compile(r"-?\$?-?\d[\d,]*\.\d+(?![\dMBk])")
_NUMBER = re.compile(r"-?\$?-?\d[\d,]*(?:\.\d+)?")
_QUOTE = re.compile(r'"([^"]+)"')
_TAG = re.compile(r"<[^>]+>")
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]|\x1b[=>78]")
_PIPE = re.compile(r"^\$ sh examples/deck-demo/(?P<script>[\w-]+\.sh) \|$")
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


def _document(path: str, heading: str | None) -> str:
    text = (_ROOT / path).read_text(encoding="utf-8")
    if heading is None:
        return text
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    assert match is not None, (path, heading)
    return match.group(1)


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
    """The script a ``sh`` block runs: by its full command, or the last ``sh examples/deck-demo/<script>`` it names."""
    lines = [line for line in body.splitlines() if line.strip()]
    if any(line.startswith("equity_calculator ") for line in lines):
        command = shlex.split(_joined(lines))
        matches = [name for name in _SCRIPTS if _script_args(name) == command]
        assert matches, f"no script runs {command}"
        return matches[0]
    named = re.findall(r"^sh examples/deck-demo/([\w-]+\.sh)\b", body, re.MULTILINE)
    assert set(named) <= set(_SCRIPTS), named
    return named[-1] if named else None


def test_the_deck_says_at_the_top_that_it_is_made_up() -> None:
    head = _DECK.read_text(encoding="utf-8").split("---", 1)[0]

    assert "made up" in head
    assert "fictional" in head


@pytest.mark.parametrize("name", _SCRIPTS)
def test_every_slide_a_script_quotes_is_in_the_deck(name: str) -> None:
    deck = _flat(_DECK.read_text(encoding="utf-8"))
    lines = (_DEMO / name).read_text(encoding="utf-8").splitlines()
    comments = [line.lstrip("#") for line in lines if line.startswith("#") and not line.startswith("#!")]
    quotes = _QUOTE.findall("\n".join(comments))

    assert quotes, name
    missing = [quote for quote in quotes if _flat(quote) not in deck]
    assert missing == []


@pytest.mark.parametrize("name", _SCRIPTS)
async def test_every_script_runs(name: str) -> None:
    printed = await _printed(name)

    assert any(line.startswith("  Overall verdict") for line in printed), name


async def test_the_ask_and_the_arr_are_mismatches_and_the_cap_table_ties_out() -> None:
    def verdict(lines: list[str]) -> str:
        return next(line for line in lines if line.startswith("  Overall verdict")).split()[2]

    assert verdict(await _printed("the-ask.sh")) == "mismatch"
    assert verdict(await _printed("arr.sh")) == "mismatch"
    assert verdict(await _printed("cap-table.sh")) == "consistent"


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
    assert quoted, path
    missing = sorted(figure for figure in quoted if figure not in printed)
    assert missing == []


def _value(figure: str) -> Decimal:
    return Decimal(figure.replace("$", "").replace(",", ""))


@pytest.mark.parametrize(("path", "heading"), _DOCUMENTS)
async def test_every_number_a_recorded_run_quotes_is_printed(path: str, heading: str | None) -> None:
    """A blockquote (a recorded run's own words) may print a figure bare, so each number with decimals in one is
    compared by value with the numbers the scripts print."""
    text = _FENCE.sub("", _document(path, heading))
    quoted = "\n".join(line for line in text.splitlines() if line.startswith(">"))
    printed = {_value(number) for name in _SCRIPTS for line in await _printed(name) for number in _NUMBER.findall(line)}

    numbers = _DECIMAL.findall(quoted)
    assert numbers, path
    missing = sorted(number for number in numbers if _value(number) not in printed)
    assert missing == []


@pytest.mark.parametrize(("path", "heading"), _DOCUMENTS)
def test_every_slide_a_document_quotes_is_in_the_deck(path: str, heading: str | None) -> None:
    """Every quote of four words or more is the deck's, or a pattern the vc-claims-check skill names.

    A blockquote (a recorded run's own words) is left out: its quotes are the run's, checked when it is recorded. So
    are HTML tags, whose attribute values (an image's alt text) are quoted too.
    """
    text = _TAG.sub("", _FENCE.sub("", _document(path, heading)))
    prose = "\n".join(line for line in text.splitlines() if not line.startswith(">"))
    deck = _flat(_DECK.read_text(encoding="utf-8"))
    skills = _flat((_ROOT / "skills" / "vc-claims-check" / "SKILL.md").read_text(encoding="utf-8"))

    quotes = [quote for quote in _QUOTE.findall(prose) if len(quote.split()) >= 4]
    assert quotes, path
    missing = [quote for quote in quotes if _flat(quote) not in deck and _flat(quote).lower() not in skills.lower()]
    assert missing == []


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


def test_every_slide_the_recording_quotes_is_in_the_deck() -> None:
    deck = _flat(_DECK.read_text(encoding="utf-8"))
    comments = [line for line in _recorded() if line.startswith("$ # ")]
    quotes = _QUOTE.findall("\n".join(comments))

    assert len(quotes) >= 5
    missing = [quote for quote in quotes if _flat(quote) not in deck]
    assert missing == []
