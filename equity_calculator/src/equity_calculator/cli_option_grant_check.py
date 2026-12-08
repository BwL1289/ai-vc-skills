"""An option grant check's command-line flags (``equity_calculator option_grant_check``) and their readers.

Each of ``--valuation``, ``--priced-round`` and ``--grant`` is one argument: a label before the first colon (a few
words, never a name; a valuation's is optional, a round's and a grant's required by the model), then ``name=value``
terms named like the model fields, hyphens for underscores::

    --valuation "409A by provider: effective-date=2025-03-15 value-per-share=0.42"
    --valuation "effective-date=2026-02-01 value-per-share=0.95"
    --priced-round "Seed: closing-date=2025-09-01"
    --grant "Engineer 1: grant-date=2025-06-02 shares=40000 exercise-price=0.42 kind=option vesting-start=2025-05-12"
    --grant "Founder 3: grant-date=2025-04-01 shares=500000 exercise-price=0.0001 kind=restricted_stock"

With no colon the item has no label. A date is ``YYYY-MM-DD`` and numbers read as every other flag's do
(``equity_calculator.cli_numbers``); an unknown or repeated term is refused naming the term
(``equity_calculator.cli_instruments``); which terms go together is the model's check
(``equity_calculator.schemas.equity_option_grant_check``).
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from typing import get_args

from equity_calculator.cli_instruments import _checked_length, _choice, _named_terms, _parse_date
from equity_calculator.cli_numbers import parse_decimal, parse_whole
from equity_calculator.schemas.equity_option_grant_check import MAX_GRANTS, MAX_ROUNDS, MAX_VALUATIONS, GrantKind

__all__ = ["option_grant_check_arguments", "parse_grant", "parse_priced_round", "parse_valuation"]

_LABEL_SEPARATOR = ":"
_Reader = Callable[[str], object]
_VALUATION_TERMS: dict[str, _Reader] = {"effective_date": _parse_date, "value_per_share": parse_decimal}
_ROUND_TERMS: dict[str, _Reader] = {"closing_date": _parse_date}
_GRANT_TERMS: dict[str, _Reader] = {
    "grant_date": _parse_date,
    "shares": parse_whole,
    "exercise_price": parse_decimal,
    "kind": _choice(get_args(GrantKind)),
    "vesting_start": _parse_date,
}


def _labelled(raw: str, label_field: str, terms: dict[str, _Reader]) -> dict[str, object]:
    """``raw`` read as an optional label before the first colon, then named terms."""
    text = _checked_length(raw)
    label, separator, rest = text.partition(_LABEL_SEPARATOR)
    if not separator:
        return _named_terms(text.split(), {}, terms, ())

    return _named_terms(rest.split(), {label_field: label}, terms, ())


def parse_valuation(raw: str) -> dict[str, object]:
    """argparse type for ``--valuation``: ``[LABEL:] effective-date=D value-per-share=V``."""
    return _labelled(raw, "label", _VALUATION_TERMS)


def parse_priced_round(raw: str) -> dict[str, object]:
    """argparse type for ``--priced-round``: ``LABEL: closing-date=D``."""
    return _labelled(raw, "label", _ROUND_TERMS)


def parse_grant(raw: str) -> dict[str, object]:
    """argparse type for ``--grant``: ``HOLDER: grant-date=D shares=S exercise-price=P``
    ``kind=option|restricted_stock|early_exercised_option [vesting-start=D]``."""
    return _labelled(raw, "holder_label", _GRANT_TERMS)


def option_grant_check_arguments(parser: argparse.ArgumentParser) -> None:
    """An option grant check's flags: each valuation, each priced round and each grant, in order."""
    parser.add_argument(
        "--valuation",
        type=parse_valuation,
        action="append",
        dest="valuations",
        metavar='"[LABEL:] TERMS"',
        help="One valuation of the common stock: '[LABEL:] effective-date=YYYY-MM-DD value-per-share=V', the value per "
        "common share as the valuation states it (never estimated). Repeat for each, in any order (the first is "
        f"valuation 1; at most {MAX_VALUATIONS}); none at all flags every grant.",
    )
    parser.add_argument(
        "--priced-round",
        type=parse_priced_round,
        action="append",
        dest="priced_rounds",
        metavar='"LABEL: TERMS"',
        help="One priced round the company closed: 'LABEL: closing-date=YYYY-MM-DD'. Repeat for each "
        f"(at most {MAX_ROUNDS}).",
    )
    parser.add_argument(
        "--grant",
        type=parse_grant,
        action="append",
        dest="grants",
        metavar='"HOLDER: TERMS"',
        help="One grant: 'HOLDER: grant-date=YYYY-MM-DD shares=S exercise-price=P "
        "kind=option|restricted_stock|early_exercised_option [vesting-start=YYYY-MM-DD]', the holder a label, never a "
        "name; for restricted stock the price is the price paid per share. Repeat for each, in order (the first is "
        f"grant 1; at most {MAX_GRANTS}).",
    )
