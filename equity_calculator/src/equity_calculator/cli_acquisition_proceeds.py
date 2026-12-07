"""An acquisition LOI's flags (``equity_calculator acquisition_proceeds``) and its ``--option`` reader.

Every flag fills its model field directly: the money flags read as every amount does (``$``, ``_`` and thousands
commas), ``--earn-out-partial-percent`` as a percent, ``--escrow-months`` as months, the share counts as whole shares
and ``--outstanding-safes-and-notes`` as a count of instruments. A ``--series`` is ``--class``'s terms, unchanged
(``cli_instruments.parse_class``), and an ``--option`` is ``shares=S strike-price=K``; each is one argument, repeated.
Which flags go together is the model's check (``equity_calculator.schemas.equity_acquisition_proceeds``).
"""

from __future__ import annotations

import argparse
from typing import get_args

from equity_calculator.cli_instruments import _checked_length, _named_terms, _Reader, parse_class
from equity_calculator.cli_numbers import parse_count, parse_decimal, parse_months, parse_percent, parse_whole
from equity_calculator.schemas.equity_acquisition_proceeds import (
    CarveOutSource,
    ConsiderationForm,
    EarnOutBasis,
    EscrowAllocation,
    OptionTreatment,
)

__all__ = ["acquisition_proceeds_arguments", "parse_option_line"]

_TERMS = '"TERMS"'
# An option line's terms, named like the model's fields, hyphens for underscores; no bare flags.
_OPTION_TERMS: dict[str, _Reader] = {"shares": parse_whole, "strike_price": parse_decimal}


def parse_option_line(raw: str) -> dict[str, object]:
    """argparse type for ``--option``: ``shares=S strike-price=K``, one line of options cashed out at close."""
    return _named_terms(_checked_length(raw).split(), {}, _OPTION_TERMS, ())


def acquisition_proceeds_arguments(parser: argparse.ArgumentParser) -> None:
    """An acquisition LOI: the price and what comes out of it, the escrow, the earn-out, the carve-out, the
    consideration, then the cap table (one ``--series`` per preferred series, one ``--option`` per option line)."""
    parser.add_argument(
        "--headline-price",
        type=parse_decimal,
        required=True,
        help="The LOI's price (H), escrow included, taken as the price before the debt given here comes off.",
    )
    parser.add_argument(
        "--debt-repaid-at-close",
        type=parse_decimal,
        required=True,
        help="Debt paid off out of the price at close (D); 0 when the LOI's price is already net of debt.",
    )
    parser.add_argument(
        "--transaction-fees", type=parse_decimal, required=True, help="Deal fees paid out of the price (F), 0 for none."
    )
    parser.add_argument(
        "--escrow-amount",
        type=parse_decimal,
        required=True,
        help="Escrow or holdback withheld at close (X), 0 for none.",
    )
    parser.add_argument("--escrow-months", type=parse_months, help="When the escrow is released (a label).")
    parser.add_argument(
        "--escrow-allocation",
        choices=get_args(EscrowAllocation),
        help="How the charter and the merger agreement share the escrow; required with an escrow, never assumed.",
    )
    parser.add_argument("--earn-out-max", type=parse_decimal, help="The most the earn-out can pay (E).")
    parser.add_argument(
        "--earn-out-basis",
        choices=get_args(EarnOutBasis),
        help="Whether the headline already counts the earn-out; required with --earn-out-max, never assumed.",
    )
    parser.add_argument(
        "--earn-out-partial-percent",
        type=parse_percent,
        help="The founder's own expected part of the earn-out, as a percent (never picked by the calculator).",
    )
    parser.add_argument(
        "--earn-out-partial-amount",
        type=parse_decimal,
        help="The same part in dollars, below --earn-out-max; give the percent or the amount, not both.",
    )
    parser.add_argument("--carve-out-amount", type=parse_decimal, help="A management or retention carve-out (C).")
    parser.add_argument(
        "--carve-out-source",
        choices=get_args(CarveOutSource),
        help="from_price (paid out of the price before any holder) or on_top (paid by the buyer); required with it.",
    )
    parser.add_argument(
        "--consideration-form", choices=get_args(ConsiderationForm), help="What the price is paid in (a label)."
    )
    parser.add_argument(
        "--founder-shares", type=parse_whole, required=True, help="The founders' common shares (above 0)."
    )
    parser.add_argument(
        "--other-common-shares",
        type=parse_whole,
        required=True,
        help="Every other common share that takes part, 0 for none.",
    )
    parser.add_argument(
        "--series",
        type=parse_class,
        action="append",
        dest="series",
        metavar=_TERMS,
        help="One preferred series: 'shares=S invested=I preference-multiple=M participation=none|full|capped "
        "[rank=K] [cap-multiple=C]', its own terms (never assumed; with two or more series each gives its rank, 1 "
        "paid first). Repeat for each (at most 12).",
    )
    parser.add_argument(
        "--option",
        type=parse_option_line,
        action="append",
        dest="options",
        metavar=_TERMS,
        help="One line of options cashed out at close (vested or accelerated): 'shares=S strike-price=K'. Repeat for "
        "each (at most 10).",
    )
    parser.add_argument(
        "--option-treatment",
        choices=get_args(OptionTreatment),
        help="How the options are settled (a label); only with --option.",
    )
    parser.add_argument(
        "--outstanding-safes-and-notes",
        type=parse_count,
        required=True,
        help="SAFEs and notes not yet converted, a count of instruments (above 0 is refused), 0 for none.",
    )
