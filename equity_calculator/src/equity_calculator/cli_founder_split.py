"""The founder split's command-line flags (``equity_calculator founder_split``) and its ``--founder`` reader.

A ``--founder`` is one argument: an optional role (the founder's label, never a name) before the first colon, then
``name=value`` terms named like the model fields, hyphens for underscores, and the bare flag ``fully-vested``::

    --founder "CEO: percent=50 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none"
    --founder "weight=3 vesting-months=48 cliff-months=12 start-offset-months=-6 acceleration=none"
    --founder "CTO: shares=3,000,000 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none"
    --founder "Advisor-turned-founder: weight=1 fully-vested"

With no colon the founder has no role. The text before a colon goes to the model as typed, so an empty role is refused
by its length and a role of spaces by its own words. Numbers read as every other flag's do
(``equity_calculator.cli_numbers``); an unknown or repeated term is refused naming the term
(``equity_calculator.cli_instruments``); which terms go together is the model's check
(``equity_calculator.schemas.equity_founder_split``). ``--departure-counts-as-trigger`` takes ``yes`` or ``no`` and
is left off when the founders have not said: it is never assumed, so a two-state ``store_true`` cannot express it.
"""

from __future__ import annotations

import argparse
from typing import get_args

from equity_calculator.cli_instruments import _checked_length, _choice, _item_number, _named_terms
from equity_calculator.cli_numbers import parse_decimal, parse_months, parse_percent, parse_whole
from equity_calculator.schemas.equity_founder_split import MAX_FOUNDERS
from equity_calculator.schemas.equity_vesting import Acceleration

__all__ = ["founder_number", "founder_split_arguments", "parse_founder", "parse_yes_no"]

_ROLE_SEPARATOR = ":"
_TERMS = '"[ROLE:] TERMS"'
_FOUNDER_TERMS = {
    "percent": parse_percent,
    "weight": parse_decimal,
    "shares": parse_whole,
    "vesting_months": parse_months,
    "cliff_months": parse_months,
    "start_offset_months": parse_months,
    "acceleration": _choice(get_args(Acceleration)),
    "acceleration_percent": parse_percent,
}
_FOUNDER_FLAGS = ("fully_vested",)
_ANSWERS = {"yes": True, "no": False}

# A founder's number in ``--departed-founder``: a whole number, 1 for the first ``--founder``.
founder_number = _item_number("founder", "--founder")


def parse_founder(raw: str) -> dict[str, object]:
    """argparse type for ``--founder``: ``[ROLE:] (percent=P | weight=W | shares=S) [vesting-months=T]
    [cliff-months=C] [start-offset-months=O] [acceleration=none|single_trigger|double_trigger]
    [acceleration-percent=A] [fully-vested]``, the role in the founders' words before the first colon, if any."""
    text = _checked_length(raw)
    role, separator, terms = text.partition(_ROLE_SEPARATOR)
    if not separator:
        return _named_terms(text.split(), {}, _FOUNDER_TERMS, _FOUNDER_FLAGS)

    return _named_terms(terms.split(), {"role": role}, _FOUNDER_TERMS, _FOUNDER_FLAGS)


def parse_yes_no(raw: str) -> bool:
    """argparse type for ``--departure-counts-as-trigger``: ``yes`` is true and ``no`` false; anything else is
    refused."""
    if raw not in _ANSWERS:
        raise argparse.ArgumentTypeError(f"must be one of yes, no, got {raw!r}")

    return _ANSWERS[raw]


def founder_split_arguments(parser: argparse.ArgumentParser) -> None:
    """A founder split's flags: one ``--founder`` per founder, in order, then the share base, the reserve, the month
    asked about, a change of control and one departure."""
    parser.add_argument(
        "--founder",
        type=parse_founder,
        action="append",
        dest="founders",
        metavar=_TERMS,
        help="One founder: '[ROLE:] (percent=P | weight=W | shares=S) [vesting-months=T] [cliff-months=C] "
        "[start-offset-months=O] [acceleration=none|single_trigger|double_trigger] [acceleration-percent=A] "
        "[fully-vested]', every founder's split given the same way (percents of the founder stock adding up to 100, "
        "points, or share counts). The role is a label, never a name. No vesting term is assumed: one left off is "
        f"flagged, never filled. Repeat for each founder, in order (the first is founder 1; at most {MAX_FOUNDERS}).",
    )
    parser.add_argument(
        "--founder-shares",
        type=parse_whole,
        help="The founder stock to issue (N), with percents or points; never with share counts.",
    )
    parser.add_argument(
        "--fully-diluted-shares",
        type=parse_whole,
        help="A fully diluted target (FD): founder stock plus the reserve, with percents or points; needs a reserve.",
    )
    parser.add_argument(
        "--reserve-percent-of-fully-diluted",
        type=parse_percent,
        help="The option-pool reserve as a percent of the fully diluted shares (never of the founder stock).",
    )
    parser.add_argument("--reserve-shares", type=parse_whole, help="The option-pool reserve as a share count.")
    parser.add_argument(
        "--as-of-month", type=parse_months, help="The month asked about, in months from the split (month 0)."
    )
    parser.add_argument(
        "--change-of-control-month",
        type=parse_months,
        help="One change of control for every founder, in months from the split.",
    )
    parser.add_argument(
        "--departed-founder",
        type=founder_number,
        help="The founder who leaves, by number (1 for the first --founder); with --departure-month.",
    )
    parser.add_argument("--departure-month", type=parse_months, help="The month they leave, in months from the split.")
    parser.add_argument(
        "--departure-counts-as-trigger",
        type=parse_yes_no,
        metavar="{yes,no}",
        help="Whether the departure counts as the termination the departed founder's double trigger needs, as their "
        "stock agreement says; required when it falls at or after the change of control, never assumed.",
    )
