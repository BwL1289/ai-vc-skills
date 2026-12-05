"""A cap table by holder group with exact, often fractional, share counts: its priced rounds and its exits.

A priced round that follows another starts from that round's exact share counts, which ``RoundInput``'s and
``PreferredClass``'s whole-number fields cannot hold. This module gives the round code and the waterfall code the same
terms with exact shares (``RoundShape``, ``SeriesClass`` and ``ExitShape``: what ``convertibles.RoundTerms``,
``waterfall.ClassTerms`` and ``waterfall.ExitTerms`` read) and lays a cap table out by holder group (``GroupTable``,
over the groups of ``schemas.equity_instrument_compare.HolderGroup``). Every price comes from the round code and every
payout from the waterfall code:

- ``work_round`` prices and settles a round (``convertibles.settle``) and gives each instrument's conversion row;
- ``series_class`` and ``converted_classes`` make preferred classes on a new series' ``SeriesTerms``;
- ``group_payouts`` splits one exit of a ``GroupTable`` through the waterfall, exactly, by holder group.

Nothing here rounds: the scenario that reads these splits payouts to the cent (``exact.money_split``) and rounds once.
``equity_calculator.instrument_compare`` works both of its options with them.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from typing import get_args

from equity_calculator.convertibles import Convertible, Priced, convertibles, settle
from equity_calculator.errors import RoundHasNoPrice
from equity_calculator.exact import ZERO, fraction
from equity_calculator.round import conversion_row
from equity_calculator.schemas.equity_common import PoolTiming
from equity_calculator.schemas.equity_instrument_compare import STANDARD_MULTIPLE, HolderGroup, SeriesTerms
from equity_calculator.schemas.equity_round import ConversionRow, NoteTerms, SafeTerms
from equity_calculator.schemas.equity_waterfall import Participation
from equity_calculator.waterfall import conversion_profile, default_pass_limit, split_exit

__all__ = [
    "HOLDER_GROUPS",
    "ExitShape",
    "GroupTable",
    "RoundShape",
    "SeriesClass",
    "WorkedRound",
    "converted_classes",
    "group_payouts",
    "series_class",
    "work_round",
]

# Every holder group, in the order ``HolderGroup`` lists them: the order a cap table's groups are shown in.
HOLDER_GROUPS: tuple[HolderGroup, ...] = get_args(HolderGroup)
# A new series' rank when its terms give none: every series side by side (``SeriesTerms``).
_STANDARD_RANK = 1


@dataclass(frozen=True)
class RoundShape:
    """One priced round's terms with exact share counts: what ``convertibles.RoundTerms`` reads."""

    fully_diluted_shares: Fraction
    unissued_pool_shares: Fraction
    pre_money: Decimal
    investment: Decimal
    target_pool_percent: Decimal
    pool_timing: PoolTiming
    instruments: tuple[SafeTerms | NoteTerms, ...]


@dataclass(frozen=True)
class SeriesClass:
    """One preferred class after a round, with exact shares: what ``waterfall.ClassTerms`` reads, and its group."""

    group: HolderGroup
    shares: Fraction
    invested: Fraction
    preference_multiple: Decimal
    rank: int
    participation: Participation
    cap_multiple: Decimal | None


@dataclass(frozen=True)
class ExitShape:
    """One exit of one cap table: what ``waterfall.ExitTerms`` reads (exact: what a note leaves of a sale)."""

    exit_amount: Decimal | Fraction
    common_shares: Fraction
    classes: tuple[SeriesClass, ...]


@dataclass(frozen=True)
class GroupTable:
    """One cap table at one point, by holder group: the common holders' shares, the preferred classes and the new
    money's common shares (``note_common``: instrument_compare's option B note converted into common at its maturity or
    at a sale; zero otherwise)."""

    founders: Fraction
    team: Fraction
    pool: Fraction
    classes: tuple[SeriesClass, ...]
    note_common: Fraction = ZERO

    def shares(self) -> dict[HolderGroup, Fraction]:
        by_group = dict.fromkeys(HOLDER_GROUPS, ZERO)
        by_group["founders"] = self.founders
        by_group["team"] = self.team
        by_group["option_pool"] = self.pool
        by_group["new_money"] = self.note_common
        for item in self.classes:
            by_group[item.group] += item.shares
        return by_group

    def total(self) -> Fraction:
        return sum(self.shares().values(), ZERO)


@dataclass(frozen=True)
class WorkedRound:
    """One round priced and settled: its price and new shares, each instrument and the row it converted to."""

    priced: Priced
    items: tuple[Convertible, ...]
    rows: tuple[ConversionRow, ...]


def work_round(shape: RoundShape, label: str) -> WorkedRound:
    """``shape`` priced and settled by the round code; a round with no price is refused naming ``label``."""
    items = convertibles(shape)
    try:
        settled = settle(shape, items)
    except RoundHasNoPrice as error:
        raise RoundHasNoPrice(f"{label}: {error}") from None
    fully_diluted = fraction(shape.fully_diluted_shares)
    rows = tuple(
        conversion_row(item, capped, settled.priced, fully_diluted)
        for item, capped in zip(items, settled.on_cap, strict=True)
    )
    return WorkedRound(settled.priced, items, rows)


def series_class(group: HolderGroup, shares: Fraction, invested: Fraction, terms: SeriesTerms) -> SeriesClass:
    """A class of ``shares`` on a new series' ``terms``, owed its multiple of ``invested``."""
    rank = _STANDARD_RANK if terms.rank is None else terms.rank
    if terms.standard:
        return SeriesClass(group, shares, invested, STANDARD_MULTIPLE, rank, "none", None)
    if terms.preference_multiple is None or terms.participation is None:
        raise ValueError("a series gives standard, or preference_multiple and participation (SeriesTerms checks this)")

    return SeriesClass(
        group, shares, invested, terms.preference_multiple, rank, terms.participation, terms.cap_multiple
    )


def converted_classes(
    worked: WorkedRound, items: Iterable[int], group: HolderGroup, terms: SeriesTerms
) -> list[SeriesClass]:
    """The instruments at ``items`` (0-based) as classes on ``terms``, each owed its multiple of what converted."""
    return [
        series_class(group, worked.rows[index].shares.exact, worked.items[index].converting, terms) for index in items
    ]


def group_payouts(
    table: GroupTable, exit_amount: Decimal | Fraction, pool_takes_part: bool
) -> tuple[dict[HolderGroup, Fraction], Fraction]:
    """Each group's exact payout from the waterfall at ``exit_amount``, and the preferences paid in all.

    The common holders (the founders, the team, the new money's common and, with ``pool_takes_part``, the pool) share
    the waterfall's common price per share; each class is paid its own payout, added to its group's.
    """
    pool = table.pool if pool_takes_part else ZERO
    shape = ExitShape(exit_amount, table.founders + table.team + pool + table.note_common, table.classes)
    converts, _ = conversion_profile(shape, default_pass_limit(shape))
    split = split_exit(shape, converts)
    paid = dict.fromkeys(HOLDER_GROUPS, ZERO)
    paid["founders"] = table.founders * split.price
    paid["team"] = table.team * split.price
    paid["option_pool"] = pool * split.price
    paid["new_money"] = table.note_common * split.price
    for index, item in enumerate(table.classes):
        paid[item.group] += split.payout(index)
    return paid, sum(split.paid, ZERO)
