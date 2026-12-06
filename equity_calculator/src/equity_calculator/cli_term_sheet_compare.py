"""The ``term_sheet_compare`` command's flags and its ``--sheet`` reader.

Today's cap table is given by holder group, the team split into its issued common and its granted options (the other
comparison's ``--team-shares`` holds both, so its flags are not reused); each ``--sheet`` is one term sheet's terms in
one argument, read like ``--next-round``::

    --sheet "pre-money=10,500,000 investment=2,000,000 target-pool-percent=20 pool-timing=pre_money standard"
    --sheet "post-money=13,250,000 investment=2,000,000 preference-multiple=1 participation=full"

Its terms are ``(pre-money=V | post-money=P) investment=I [target-pool-percent=T pool-timing=pre_money|post_money
[target-pool-basis=unissued|unissued_and_granted]] [stated-price-per-share=S]`` and the series' terms as
``--priced-preference`` takes them (``standard``, or ``preference-multiple=M participation=none|full|capped
[cap-multiple=C]``, and ``[rank=K]``). A stated price keeps the places it is typed with, which its rounding test
reads. An unknown, repeated or malformed term is refused naming the term; which terms go together is the model's check
(``equity_calculator.schemas.equity_term_sheet_compare``). ``--pool-at-exit`` and ``--granted-options-at-exit`` have
no default and are not required by argparse, so a missing answer reaches the model and is refused in its own words.
"""

from __future__ import annotations

import argparse
from typing import get_args

from equity_calculator.cli_instruments import (
    _PREFERENCE,
    _SERIES_FLAGS,
    _SERIES_TERMS,
    _checked_length,
    _choice,
    _named_terms,
    _Reader,
    parse_class,
    parse_note,
    parse_safe,
)
from equity_calculator.cli_numbers import parse_count, parse_decimal, parse_percent, parse_whole
from equity_calculator.schemas.equity_common import PoolTiming
from equity_calculator.schemas.equity_instrument_compare import PoolAtExit
from equity_calculator.schemas.equity_term_sheet_compare import GrantedOptionsAtExit, TargetPoolBasis

__all__ = ["parse_sheet", "term_sheet_compare_arguments"]

_TERMS = '"TERMS"'
# A sheet's own terms; the rest of a --sheet argument is its series' terms.
_SHEET_TERMS: dict[str, _Reader] = {
    "pre_money": parse_decimal,
    "post_money": parse_decimal,
    "investment": parse_decimal,
    "target_pool_percent": parse_percent,
    "target_pool_basis": _choice(get_args(TargetPoolBasis)),
    "pool_timing": _choice(get_args(PoolTiming)),
    "stated_price_per_share": parse_decimal,
}
_SERIES_HELP = (
    "standard (only when the sheet's terms are 1x non-participating) or 'preference-multiple=M "
    "participation=none|full|capped [cap-multiple=C]', and '[rank=K]'"
)


def parse_sheet(raw: str) -> dict[str, object]:
    """argparse type for ``--sheet``: ``(pre-money=V | post-money=P) investment=I [target-pool-percent=T
    pool-timing=… [target-pool-basis=…]] [stated-price-per-share=S]`` and the series' terms."""
    terms = _named_terms(_checked_length(raw).split(), {}, {**_SHEET_TERMS, **_SERIES_TERMS}, _SERIES_FLAGS)
    sheet = {name: value for name, value in terms.items() if name in _SHEET_TERMS}
    series = {name: value for name, value in terms.items() if name not in _SHEET_TERMS}
    return {**sheet, _PREFERENCE: series}


def _cap_table_arguments(parser: argparse.ArgumentParser) -> None:
    """Today's cap table by holder group, the team split into its issued common and its granted options."""
    parser.add_argument("--founder-shares", type=parse_whole, required=True, help="The founders' shares today.")
    parser.add_argument(
        "--team-common-shares",
        type=parse_whole,
        required=True,
        help="The team's issued common today (exercised options, restricted stock; 0 for none).",
    )
    parser.add_argument(
        "--granted-option-shares",
        type=parse_whole,
        required=True,
        help="Options granted to the team and not exercised (G, 0 for none).",
    )
    parser.add_argument(
        "--unissued-pool-shares", type=parse_whole, required=True, help="The unissued pool today (U, 0 for none)."
    )
    parser.add_argument(
        "--existing-series",
        type=parse_class,
        action="append",
        dest="existing_series",
        metavar=_TERMS,
        help="An existing preferred series: 'shares=S invested=I preference-multiple=M "
        "participation=none|full|capped [cap-multiple=C] [rank=K]' (the multiple and participation are that "
        "series' own terms, always given; rank default 1, flagged). Repeat for each (at most 6).",
    )
    parser.add_argument(
        "--existing-safe",
        type=parse_safe,
        action="append",
        dest="existing_instruments",
        metavar=_TERMS,
        help="An existing post-money SAFE, as --safe takes it in a round; it converts in every sheet's round. Repeat "
        "for each.",
    )
    parser.add_argument(
        "--existing-note",
        type=parse_note,
        action="append",
        dest="existing_instruments",
        metavar=_TERMS,
        help="An existing note, as --note takes it in a round, with months-outstanding=M (or its two dates) as at the "
        "closing and compounding=simple|annual|monthly always given. Repeat for each (at most 4 SAFEs and notes in "
        "all).",
    )


def term_sheet_compare_arguments(parser: argparse.ArgumentParser) -> None:
    """One to four priced term sheets on one cap table: today's cap table, each ``--sheet``, the exits, who is paid as
    common at them, and an optional reference sheet."""
    _cap_table_arguments(parser)
    parser.add_argument(
        "--sheet",
        type=parse_sheet,
        action="append",
        dest="sheets",
        metavar=_TERMS,
        help="One term sheet: '(pre-money=V | post-money=P) investment=I [target-pool-percent=T "
        "pool-timing=pre_money|post_money [target-pool-basis=unissued|unissued_and_granted]] "
        f"[stated-price-per-share=S]' and its series' terms, {_SERIES_HELP}. Repeat for each (at most 4), numbered "
        "--sheet #1 and on in the order given, never reordered.",
    )
    parser.add_argument(
        "--exit",
        type=parse_decimal,
        action="append",
        dest="exit_amounts",
        metavar="E",
        help="What the company sells for after the round, in dollars. Repeat for each (at most 6); at least one is "
        "needed. Kept in the order given.",
    )
    parser.add_argument(
        "--pool-at-exit",
        choices=get_args(PoolAtExit),
        help="as_common (every unissued pool share paid as if granted and exercised) or left_out (the unissued pool "
        "takes nothing); always needed, never assumed.",
    )
    parser.add_argument(
        "--granted-options-at-exit",
        choices=get_args(GrantedOptionsAtExit),
        help="exercised (the team's granted options paid as common) or left_out; needed with granted options.",
    )
    parser.add_argument(
        "--reference-sheet",
        type=parse_count,
        help="The sheet every other sheet is set beside, by its number (1 for the first); with none, no differences "
        "are shown.",
    )
