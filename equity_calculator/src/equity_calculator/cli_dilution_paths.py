"""Funding paths' flags, their one-argument terms, and how they become the nested ``DilutionPathsInput``.

Today's cap table takes ``instrument_compare``'s flags (``--founder-shares``, ``--team-shares``,
``--unissued-pool-shares``, ``--existing-series``, ``--existing-safe``, ``--existing-note``). Each path is one
``--path "NAME"``, in order (the first is path 1); each round one ``--path-round`` naming its path, a path's rounds
numbered in the order their items appear; each SAFE or note a path raises one ``--path-safe`` or ``--path-note`` naming
its path and either the round it converts in or ``unconverted`` (raised after the path's last priced round)::

    --path "Seed then A"
    --path-round "path=1 pre-money=8000000 investment=2000000 pool-percent=10 pool-definition=new_pool_share standard"
    --path-round "path=2 post-money=20000000 investment=5000000 preference-multiple=1 participation=none"
    --path-safe "1000000 path=1 round=1 valuation-cap=10000000"
    --path-note "500000 path=1 round=2 interest-rate-percent=8 compounding=simple months-outstanding=12"
    --path-safe "1000000 path=2 unconverted valuation-cap=10000000"

``dilution_paths_fields`` gathers them into the model's nested ``paths`` and records where each item came from, so a
refusal names the flag item the user typed (``--path-round #3``, ``--path-safe #2 valuation-cap``), as every other
scenario's does.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from typing import Any, get_args

from equity_calculator.cli_arguments import _today_arguments
from equity_calculator.cli_instruments import (
    _NOTE_AMOUNT,
    _NOTE_FLAGS,
    _NOTE_TERMS,
    _SAFE_AMOUNT,
    _SAFE_FLAGS,
    _SAFE_TERMS,
    _SERIES_FLAGS,
    _SERIES_TERMS,
    _checked_length,
    _choice,
    _instrument,
    _item_number,
    _named_terms,
)
from equity_calculator.cli_numbers import parse_decimal, parse_months, parse_percent, parse_whole
from equity_calculator.cli_runway_plan import Places
from equity_calculator.schemas.equity_common import PoolTiming
from equity_calculator.schemas.equity_dilution_paths import PoolDefinition
from equity_calculator.schemas.equity_instrument_compare import PoolAtExit

__all__ = [
    "dilution_paths_arguments",
    "dilution_paths_fields",
    "parse_path_note",
    "parse_path_round",
    "parse_path_safe",
]

_Reader = Callable[[str], object]
_TERMS = "TERMS"
_PATH = "path"
_ROUND = "round"
_UNCONVERTED = "unconverted"
_PREFERENCE = "preference"
_PATH_ROUND_TERMS: dict[str, _Reader] = {
    "pre_money": parse_decimal,
    "post_money": parse_decimal,
    "investment": parse_decimal,
    "pool_percent": parse_percent,
    "pool_definition": _choice(get_args(PoolDefinition)),
    "pool_timing": _choice(get_args(PoolTiming)),
    "months_after_today": parse_months,
    "pool_granted_before_round": parse_whole,
}
_PATH_NUMBER: dict[str, _Reader] = {_PATH: _item_number("path", "--path")}
_ROUND_NUMBER: dict[str, _Reader] = {_ROUND: _item_number("path round", "--path-round naming the path")}
# The terms a SAFE or note no priced round converts is listed by: an ``UnconvertedInstrument`` holds nothing else.
_LISTED_TERMS = frozenset({"valuation_cap", "discount_percent"})
_SERIES_HELP = (
    "standard (1x, non-participating: only when the founder says so) or preference-multiple=M "
    "participation=none|full|capped [cap-multiple=C], with [rank=K]"
)
_FIRST = 1


def parse_path_round(raw: str) -> dict[str, object]:
    """argparse type for ``--path-round``: ``path=P (pre-money=V | post-money=X) investment=I [pool-percent=T
    pool-definition=new_pool_share|unissued_pool_target] [pool-timing=pre_money|post_money] [months-after-today=M]
    [pool-granted-before-round=G]`` and the series' terms as ``--priced-preference`` takes them."""
    terms = _named_terms(
        _checked_length(raw).split(), {}, {**_PATH_NUMBER, **_PATH_ROUND_TERMS, **_SERIES_TERMS}, _SERIES_FLAGS
    )
    round_terms = {name: value for name, value in terms.items() if name in _PATH_ROUND_TERMS or name == _PATH}
    series = {name: value for name, value in terms.items() if name in _SERIES_TERMS or name in _SERIES_FLAGS}
    return {**round_terms, _PREFERENCE: series}


def parse_path_safe(raw: str) -> dict[str, object]:
    """argparse type for ``--path-safe``: ``AMOUNT path=P (round=R [valuation-cap=X] [discount-percent=D] [mfn] |
    unconverted [valuation-cap=X] [discount-percent=D])``."""
    terms = {**_SAFE_TERMS, **_PATH_NUMBER, **_ROUND_NUMBER}
    return _instrument(raw, "safe", _SAFE_AMOUNT, terms, (*_SAFE_FLAGS, _UNCONVERTED))


def parse_path_note(raw: str) -> dict[str, object]:
    """argparse type for ``--path-note``: ``PRINCIPAL path=P (round=R interest-rate-percent=R
    compounding=simple|annual|monthly (months-outstanding=M | issue-date=… conversion-date=…) … | unconverted
    [valuation-cap=X] [discount-percent=D])``."""
    terms = {**_NOTE_TERMS, **_PATH_NUMBER, **_ROUND_NUMBER}
    return _instrument(raw, "note", _NOTE_AMOUNT, terms, (*_NOTE_FLAGS, _UNCONVERTED))


def dilution_paths_arguments(parser: argparse.ArgumentParser) -> None:
    """Funding paths side by side: the cap table today, each path and its rounds and SAFEs and notes, the exits."""
    _today_arguments(parser)
    parser.add_argument(
        "--path",
        action="append",
        dest="paths",
        metavar="NAME",
        help="One funding path, by its name (a few words). Repeat for each, in order (at most 4); the first is path 1.",
    )
    parser.add_argument(
        "--path-round",
        type=parse_path_round,
        action="append",
        dest="path_rounds",
        metavar=_TERMS,
        help="A priced round of a path: 'path=P (pre-money=V | post-money=X) investment=I [pool-percent=T "
        "pool-definition=new_pool_share|unissued_pool_target] [pool-timing=pre_money|post_money] "
        "[months-after-today=M] [pool-granted-before-round=G]' and its series' terms, "
        f"{_SERIES_HELP}. A path's rounds are numbered in the order given (at most 6 a path).",
    )
    parser.add_argument(
        "--path-safe",
        type=parse_path_safe,
        action="append",
        dest="path_instruments",
        metavar=_TERMS,
        help="A post-money SAFE a path raises: 'AMOUNT path=P' then 'round=R' and the --safe terms (it converts in "
        "that round of the path), or 'unconverted [valuation-cap=X] [discount-percent=D]' (raised after the path's "
        "last priced round: listed, never converted).",
    )
    parser.add_argument(
        "--path-note",
        type=parse_path_note,
        action="append",
        dest="path_instruments",
        metavar=_TERMS,
        help="A note a path raises: 'PRINCIPAL path=P' then 'round=R' and the --note terms with compounding always "
        "given, or 'unconverted [valuation-cap=X] [discount-percent=D]'.",
    )
    parser.add_argument(
        "--exit",
        type=parse_decimal,
        action="append",
        dest="exit_values",
        metavar="E",
        help="What the company sells for after each path's last round, in dollars. Repeat for each (at most 6); at "
        "least one is needed.",
    )
    parser.add_argument(
        "--pool-at-exit",
        choices=get_args(PoolAtExit),
        help="as_common (the pool counted as exercised, as in the ownership lines; read when left out, and the report "
        "says it was not given) or left_out.",
    )


def _path_index(item: dict[str, Any], flag: str, paths: list[dict[str, Any]]) -> int:
    """The 0-based path an item names; refused when no such ``--path`` was given."""
    number = item.pop(_PATH, None)
    if number is None:
        raise SystemExit(f"{flag}: give path=P (1 for the first --path)")
    if not isinstance(number, int) or not _FIRST <= number <= len(paths):
        given = f"only {len(paths)} were given" if paths else "no --path was given"
        raise SystemExit(f"{flag}: there is no --path #{number} ({given})")
    return number - _FIRST


def _instrument_item(item: dict[str, Any], flag: str, paths: list[dict[str, Any]], places: Places) -> None:
    """One ``--path-safe`` or ``--path-note`` item, attached to its path's round or to its path's unconverted list."""
    index = _path_index(item, flag, paths)
    round_number = item.pop(_ROUND, None)
    unconverted = item.pop(_UNCONVERTED, False)
    if (round_number is None) == (not unconverted):
        raise SystemExit(
            f"{flag}: give round=R (the path's priced round it converts in) or unconverted (raised after the path's "
            "last priced round), not both and not neither"
        )
    path = paths[index]
    rounds = path.setdefault("rounds", [])
    if round_number is not None:
        if not isinstance(round_number, int) or not _FIRST <= round_number <= len(rounds):
            raise SystemExit(
                f"{flag}: path {index + _FIRST} has no round {round_number} ({len(rounds)} --path-round items name it)"
            )
        listed = rounds[round_number - _FIRST].setdefault("instruments", [])
        place: tuple[int | str, ...] = ("paths", index, "rounds", round_number - _FIRST, "instruments", len(listed))
        listed.append(item)
        places[place] = flag
        # A union's items carry their kind in a failure's location (``instruments.0.safe.valuation_cap``): the kind is
        # the flag's own, so it is named by the flag alone.
        places[(*place, item["kind"])] = flag
        return

    kind = item.pop("kind")
    amount = item.pop(_SAFE_AMOUNT if kind == "safe" else _NOTE_AMOUNT)
    for name in item:
        if name not in _LISTED_TERMS:
            raise SystemExit(
                f"{flag}: {name.replace('_', '-')} is not taken with unconverted: a SAFE or note no priced round "
                "converts is listed by its amount, valuation-cap and discount-percent only"
            )
    unlisted = path.setdefault("unconverted_instruments", [])
    places[("paths", index, "unconverted_instruments", len(unlisted))] = flag
    unlisted.append({"kind": kind, "amount": amount, **item})


def dilution_paths_fields(given: dict[str, Any]) -> tuple[dict[str, object], Places]:
    """The ``DilutionPathsInput`` fields the flags in ``given`` (argparse's names, ``None`` dropped) describe, and the
    flag item each nested path, round and instrument came from.

    Raises ``SystemExit`` for an item that names no ``--path`` given, a SAFE or note with neither or both of ``round=``
    and ``unconverted``, a ``round=`` past the path's rounds, or a term ``unconverted`` does not take.
    """
    fields: dict[str, object] = {
        name: value for name, value in given.items() if name not in ("paths", "path_rounds", "path_instruments")
    }
    places: Places = {}
    paths: list[dict[str, Any]] = [{"name": name} for name in given.get("paths", [])]
    for index in range(len(paths)):
        places[("paths", index)] = f"--path #{index + _FIRST}"
    for number, raw in enumerate(given.get("path_rounds", []), start=_FIRST):
        item = dict(raw)
        flag = f"--path-round #{number}"
        index = _path_index(item, flag, paths)
        rounds = paths[index].setdefault("rounds", [])
        place = ("paths", index, "rounds", len(rounds))
        places[place] = flag
        places[(*place, _PREFERENCE)] = flag
        rounds.append(item)
    numbers: dict[str, int] = {}
    for raw in given.get("path_instruments", []):
        item = dict(raw)
        name = "--path-safe" if item.get("kind") == "safe" else "--path-note"
        numbers[name] = numbers.get(name, 0) + _FIRST
        _instrument_item(item, f"{name} #{numbers[name]}", paths, places)
    fields["paths"] = paths
    return fields, places
