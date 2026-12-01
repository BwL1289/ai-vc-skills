"""The root README's "See it catch a trap" recording: its inputs file, its command and every line it shows are real.

The recording runs ``examples/option-pool-shuffle.sh``, so that file's command must be the one the README's details
block gives, and every line the block shows after the command must appear in what that command prints today. Both
recordings the section shows, dark and light, must be in ``assets/`` and stay small enough for a README.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path

from equity_calculator.__main__ import run

_ROOT = Path(__file__).resolve().parents[2]
_README = _ROOT / "README.md"
_EXAMPLE = _ROOT / "examples" / "option-pool-shuffle.sh"
_SECTION = re.compile(r"^## See it catch a trap\n(.*?)^## ", re.MULTILINE | re.DOTALL)
_FENCE = re.compile(r"^```\n(.*?)^```$", re.MULTILINE | re.DOTALL)
_RECORDINGS = ("assets/demo-trap-dark.gif", "assets/demo-trap-light.gif")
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
    (body,) = _FENCE.findall(_section())
    return _joined(body.splitlines())


def test_the_example_file_runs_the_command_the_readme_gives() -> None:
    command, _ = _readme_example()
    script = shlex.split(_joined(_EXAMPLE.read_text(encoding="utf-8").splitlines())[0])

    assert script[-1] == "$@"
    assert script[:-1] == shlex.split(command)


async def test_the_readme_example_prints_every_line_it_shows() -> None:
    command, shown = _readme_example()
    printed = (await run(shlex.split(command)[1:])).splitlines()

    assert shown
    missing = [line for line in shown if line not in printed]
    assert missing == []


def test_both_recordings_are_shown_and_stay_small() -> None:
    section = _section()

    for recording in _RECORDINGS:
        assert recording in section, recording
        size = (_ROOT / recording).stat().st_size
        assert 0 < size < _MAX_BYTES, (recording, size)
