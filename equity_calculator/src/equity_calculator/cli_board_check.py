"""A board check's command-line flags (``equity_calculator board_check``) and their readers.

``--board-size``, ``--quorum-override`` and ``--outstanding-as-converted-shares`` are whole numbers. Each of
``--holder-group`` and ``--seat`` is one argument: a label before the first colon (a few words, never a person's
name), then ``name=value`` terms named like the model fields, hyphens for underscores. A term whose words hold spaces
is quoted inside the argument, as a shell quotes, so the whole argument goes in single quotes::

    --holder-group 'Series A investors: as-converted-shares=2,500,000 holding="Series A Preferred=2,500,000"'
    --holder-group 'Founders: as-converted-shares=6,000,000 holding="Common=6,000,000"'
    --seat 'Preferred Director 1: designated-by="Series A investors" threshold-shares=1,000,000
           threshold-class="Series A Preferred"'
    --seat 'Seed Director: designated-by="Seed investors" threshold-percent=5'
    --seat 'CEO Director: designated-by="the CEO"'
    --outstanding-as-converted-shares 12,000,000

A group's ``holding`` term is ``CLASS=SHARES``, its last ``=`` splitting the two, repeated once per class. A seat's
``threshold-class`` term may be repeated, once per class, when the threshold counts several classes. Numbers read
as every other flag's do (``equity_calculator.cli_numbers``); an unknown or repeated term is refused naming the term
(``equity_calculator.cli_instruments``); which terms go together is the model's check
(``equity_calculator.schemas.equity_board_check``).
"""

from __future__ import annotations

import argparse
import shlex
from collections.abc import Callable

from equity_calculator.cli_instruments import _checked_length, _named_terms
from equity_calculator.cli_numbers import parse_count, parse_percent, parse_whole
from equity_calculator.schemas.equity_board_check import MAX_BOARD_SIZE, MAX_HOLDER_GROUPS

__all__ = ["board_check_arguments", "parse_holder_group", "parse_seat"]

_LABEL_SEPARATOR = ":"
_TERM_SEPARATOR = "="
_HOLDING = "holding"
_THRESHOLD_CLASS = "threshold-class"
_Reader = Callable[[str], object]
_SEAT_TERMS: dict[str, _Reader] = {
    "designated_by": str,
    "threshold_shares": parse_whole,
    "threshold_class": str,
    "threshold_percent": parse_percent,
}
_GROUP_TERMS: dict[str, _Reader] = {"as_converted_shares": parse_whole}


def _labelled(raw: str) -> tuple[str, list[str]]:
    """``raw`` read as a label before the first colon, then its terms split as a shell splits words."""
    text = _checked_length(raw)
    label, separator, rest = text.partition(_LABEL_SEPARATOR)
    if not separator:
        raise argparse.ArgumentTypeError(f"starts with a label and a colon ('LABEL: TERMS'), got {raw!r}")
    try:
        tokens = shlex.split(rest)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{error}: quote a term's words as a shell does, got {raw!r}") from None

    return label, tokens


def _holding(value: str) -> dict[str, object]:
    """A ``holding`` term's value, ``CLASS=SHARES``, as one class line."""
    share_class, separator, shares = value.rpartition(_TERM_SEPARATOR)
    if not separator:
        raise argparse.ArgumentTypeError(f"a holding is 'CLASS=SHARES', got {value!r}")

    return {"share_class": share_class, "shares": parse_whole(shares)}


def parse_holder_group(raw: str) -> dict[str, object]:
    """argparse type for ``--holder-group``: ``LABEL: as-converted-shares=S holding="CLASS=S"...``."""
    label, tokens = _labelled(raw)
    holdings = [token for token in tokens if token.startswith(f"{_HOLDING}{_TERM_SEPARATOR}")]
    others = [token for token in tokens if not token.startswith(f"{_HOLDING}{_TERM_SEPARATOR}")]
    item = _named_terms(others, {"label": label}, _GROUP_TERMS, ())
    item["shares_by_class"] = [_holding(token.partition(_TERM_SEPARATOR)[2]) for token in holdings]

    return item


def parse_seat(raw: str) -> dict[str, object]:
    """argparse type for ``--seat``: ``LABEL: designated-by=WORDS [threshold-shares=S threshold-class=CLASS... |``
    ``threshold-percent=P]``; ``threshold-class`` given more than once is a list of the classes the threshold counts."""
    label, tokens = _labelled(raw)
    prefix = f"{_THRESHOLD_CLASS}{_TERM_SEPARATOR}"
    classes = [token.removeprefix(prefix) for token in tokens if token.startswith(prefix)]
    item = _named_terms([token for token in tokens if not token.startswith(prefix)], {"label": label}, _SEAT_TERMS, ())
    if len(classes) == 1:
        item["threshold_class"] = classes[0]
    elif classes:
        item["threshold_class"] = classes

    return item


def board_check_arguments(parser: argparse.ArgumentParser) -> None:
    """A board check's flags: the board's size, each seat and each holder group, in order, and the optional totals."""
    parser.add_argument(
        "--board-size",
        type=parse_count,
        required=True,
        help=f"The total number of directors, as the charter or bylaws fix it (at most {MAX_BOARD_SIZE}).",
    )
    parser.add_argument(
        "--seat",
        type=parse_seat,
        action="append",
        dest="seats",
        required=True,
        metavar="'LABEL: TERMS'",
        help='One seat as the voting agreement states it: \'LABEL: designated-by="WORDS" '
        "[threshold-shares=S threshold-class=\"CLASS\"... | threshold-percent=P]', the designator a holder group's "
        "label or the agreement's words; threshold-class once per class the threshold counts, their shares added "
        "up; a percent is of the outstanding capital stock on an as-converted basis, which "
        "--outstanding-as-converted-shares then gives. Repeat for each, in the agreement's order (the first is seat "
        "1; at most the board's size).",
    )
    parser.add_argument(
        "--holder-group",
        type=parse_holder_group,
        action="append",
        dest="holdings",
        metavar="'LABEL: TERMS'",
        help="One holder group after the round: 'LABEL: as-converted-shares=S holding=\"CLASS=S\" ...', a holding "
        "per class, as the cap table states them. Repeat for each group (the first is group 1; at most "
        f"{MAX_HOLDER_GROUPS}).",
    )
    parser.add_argument(
        "--outstanding-as-converted-shares",
        type=parse_whole,
        help="The outstanding capital stock on an as-converted basis, as the cap table states it; needed for a "
        "percent threshold (the holder groups given are never added up in its place).",
    )
    parser.add_argument(
        "--quorum-override",
        type=parse_count,
        help="A quorum the charter or bylaws set, as a number of directors; left out, a majority of the board.",
    )
