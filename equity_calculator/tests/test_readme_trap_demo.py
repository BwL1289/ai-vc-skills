"""The root README's "See it catch a trap" recording: its inputs file, its command and every line it shows are real.

The recording runs ``examples/option-pool-shuffle.sh``, so that file's command must be the one the README's details
block gives, in a code block of its own so it copies cleanly, and every line the next block shows must appear in what
that command prints today, as must every figure the section quotes to the cent or to four places. Both recordings the
section shows, dark and light, must be in ``assets/`` and stay small enough for a README. They are rendered from
``assets/demo-trap.cast`` (``examples/recording/trap_demo.py``), and that recorded session must show the example file
as it is and, after the typed ``grep``, exactly the rows the command prints today, cut where the recording cuts them.

The README's "Quick start" is the smallest run that prints a visible result: the pip line, then this same command, its
code block's lines byte for byte the section's, and the lines it shows are lines the section shows, each one printed by
the command today.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path

from equity_calculator.__main__ import run

_ROOT = Path(__file__).resolve().parents[2]
_README = _ROOT / "README.md"
_EXAMPLE = _ROOT / "examples" / "option-pool-shuffle.sh"
_SECTION = re.compile(r"^## See it catch a trap\n(.*?)^## ", re.MULTILINE | re.DOTALL)
_QUICK_START = re.compile(r"^## Quick start\n(.*?)^## ", re.MULTILINE | re.DOTALL)
_PIP_LINE = "pip install equity_calculator"
_FENCE = re.compile(r"^```(\w*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
_FIGURE = re.compile(r"-?\$[\d,]+\.\d\d\b|-?\d+\.\d{4}%")
_RECORDINGS = ("assets/demo-trap-dark.gif", "assets/demo-trap-light.gif")
_CAST = _ROOT / "assets" / "demo-trap.cast"
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]|\x1b[=>78]")
_FILTER = re.compile(r"^> grep -E '(?P<pattern>[^']+)' \| cut -c1-(?P<width>\d+)$")
_MAX_BYTES = 2_000_000


def _joined(lines: list[str]) -> tuple[str, list[str]]:
    """The first ``equity_calculator`` command in ``lines``, continuations joined, and the lines after it."""
    rest = lines[next(i for i, line in enumerate(lines) if line.startswith("equity_calculator ")) :]
    command = rest.pop(0)
    while command.endswith(" \\"):
        command = command[:-2] + " " + rest.pop(0).strip()
    return command, rest


def _section() -> str:
    match = _SECTION.search(_README.read_text(encoding="utf-8"))
    assert match is not None
    return match.group(1)


def _readme_example() -> tuple[str, list[str]]:
    """The details block's command and the report lines it shows: a ``sh`` block, then a ``text`` block."""
    (command_lang, command_body), (shown_lang, shown_body) = _FENCE.findall(_section())
    assert (command_lang, shown_lang) == ("sh", "text")
    command, rest = _joined(command_body.splitlines())
    assert rest == [], "the command's code block holds the command and nothing else, so it copies cleanly"
    return command, shown_body.splitlines()


async def _printed() -> list[str]:
    command, _ = _readme_example()
    return (await run(shlex.split(command)[1:])).splitlines()


def test_the_example_file_runs_the_command_the_readme_gives() -> None:
    command, _ = _readme_example()
    script = shlex.split(_joined(_EXAMPLE.read_text(encoding="utf-8").splitlines())[0])

    assert script[-1] == "$@"
    assert script[:-1] == shlex.split(command)


async def test_the_readme_example_prints_every_line_it_shows() -> None:
    _, shown = _readme_example()
    printed = await _printed()

    assert shown
    missing = [line for line in shown if line not in printed]
    assert missing == []


async def test_the_quick_start_installs_the_package_and_runs_the_trap_s_command_with_lines_it_prints() -> None:
    quick_start = _QUICK_START.search(_README.read_text(encoding="utf-8"))
    assert quick_start is not None
    (command_lang, command_body), (shown_lang, shown_body) = _FENCE.findall(quick_start.group(1))
    ((_, trap_body), _) = _FENCE.findall(_section())
    _, trap_shown = _readme_example()
    shown = shown_body.splitlines()
    printed = await _printed()

    assert (command_lang, shown_lang) == ("sh", "text")
    assert command_body == f"{_PIP_LINE}\n{trap_body}"
    script = shlex.split(_joined(_EXAMPLE.read_text(encoding="utf-8").splitlines())[0])
    assert script[:-1] == shlex.split(_joined(command_body.splitlines())[0])
    assert shown
    assert [line for line in shown if line not in trap_shown] == []
    assert [line for line in shown if line not in printed] == []


async def test_every_exact_figure_the_section_quotes_is_printed() -> None:
    prose = _FENCE.sub("", _section())
    printed = "\n".join(await _printed())

    quoted = set(_FIGURE.findall(prose))
    assert {"$10,058,823.53", "60.0000%", "-8.0000%"} <= quoted
    missing = sorted(figure for figure in quoted if figure not in printed)
    assert missing == []


def test_both_recordings_are_shown_and_stay_small() -> None:
    section = _section()

    for recording in _RECORDINGS:
        assert recording in section, recording
        size = (_ROOT / recording).stat().st_size
        assert 0 < size < _MAX_BYTES, (recording, size)


def _recorded() -> list[str]:
    """What the recorded session printed, escape codes removed, one entry per line."""
    header, *events = _CAST.read_text(encoding="utf-8").splitlines()
    assert json.loads(header)["version"] == 2
    printed = _ANSI.sub("", "".join(json.loads(event)[2] for event in events))
    return [line.strip("\r") for line in printed.replace("\r\n", "\n").split("\n")]


def test_the_recording_shows_the_example_file_as_it_is() -> None:
    recorded = _recorded()
    start = recorded.index("$ cat examples/option-pool-shuffle.sh") + 1
    expected = _EXAMPLE.read_text(encoding="utf-8").splitlines()

    assert recorded[start : start + len(expected)] == expected


async def test_the_recording_shows_the_rows_the_command_prints_today() -> None:
    recorded = _recorded()
    at, typed = next((i, match) for i, line in enumerate(recorded) if (match := _FILTER.match(line)))
    keep, width = re.compile(typed["pattern"]), int(typed["width"])
    expected = [line[:width] for line in await _printed() if keep.search(line)]
    _, shown = _readme_example()

    assert recorded[at - 1] == "$ sh examples/option-pool-shuffle.sh |"
    assert recorded[at + 1 : at + 1 + len(expected)] == expected
    assert recorded[at + 1 + len(expected)].startswith("$")
    assert [line[:width] for line in shown] == expected, "the README shows, in full, the rows the recording keeps"
