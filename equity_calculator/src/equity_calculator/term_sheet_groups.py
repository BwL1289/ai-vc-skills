"""A term sheet comparison's cap table by its own holder groups: its preferred classes and one exit's exact split.

``equity_calculator.holder_groups`` lays a cap table out over ``instrument_compare``'s holder groups
(``schemas.equity_instrument_compare.HolderGroup``), whose ``SeriesClass``, ``GroupTable`` and ``group_payouts`` key
every class by one of those groups and return the payouts by group only. A term sheet comparison shows the SAFE and
note holders as a group of their own (``safe_and_note_holders``), reads which class converts at each exit, and prices a
sheet stated by its post-money from an exact pre-money. This module gives it those pieces with the same arithmetic:

- ``exact_decimal``: a terminating ``Fraction`` (a post-money less an investment) as the exact ``Decimal`` the round
  code's terms carry, built from integers and a string, never through the decimal context;
- ``SheetClass``, ``sheet_class`` and ``existing_series_classes``: preferred classes over
  ``schemas.equity_term_sheet_compare.SheetHolderGroup``, each with a label (what ``waterfall.ClassTerms`` reads, as
  ``holder_groups.SeriesClass`` does);
- ``split_by_group``: one exit through the waterfall (``conversion_profile`` and ``split_exit``), exactly, by holder
  group, with each class's convert-or-stay choice and payout.

Every price still comes from the round code (``holder_groups.work_round``) and every payout from the waterfall code.
Nothing here rounds. These are the four changes this module would bring to ``holder_groups`` (the group order passed
in, an exact pre-money, the existing-series builder lifted, each class's choice returned); they live here until that
module takes them.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

from equity_calculator.exact import ZERO, fraction
from equity_calculator.schemas.equity_instrument_compare import STANDARD_MULTIPLE, SeriesTerms
from equity_calculator.schemas.equity_term_sheet_compare import SheetHolderGroup
from equity_calculator.schemas.equity_waterfall import Participation, PreferredClass
from equity_calculator.waterfall import conversion_profile, default_pass_limit, split_exit

__all__ = [
    "ExitSplit",
    "SheetClass",
    "SheetExitShape",
    "exact_decimal",
    "existing_series_classes",
    "sheet_class",
    "split_by_group",
]

# A new series' rank when its terms give none: every series side by side (``SeriesTerms``).
_STANDARD_RANK = 1
_DECIMAL_BASE = 10
_TWO = 2
_FIVE = 5
_FIRST = 1


def exact_decimal(value: Fraction) -> Decimal:
    """``value`` as the exact ``Decimal`` it is, built from an integer and a string (no context is read).

    ``value`` must terminate in base 10 (its denominator has no prime factor but 2 and 5), as the difference of two
    decimals always does; a value that does not terminate is refused rather than rounded.
    """
    denominator = value.denominator
    twos = fives = 0
    while denominator % _TWO == 0:
        denominator //= _TWO
        twos += 1
    while denominator % _FIVE == 0:
        denominator //= _FIVE
        fives += 1
    if denominator != 1:
        raise ValueError(f"{value} has no exact decimal form")
    places = max(twos, fives)
    scaled = value.numerator * _DECIMAL_BASE**places // value.denominator
    return Decimal(f"{scaled}E-{places}")


@dataclass(frozen=True)
class SheetClass:
    """One preferred class after a sheet's round, with exact shares, its holder group and its label: what
    ``waterfall.ClassTerms`` reads."""

    group: SheetHolderGroup
    label: str
    shares: Fraction
    invested: Fraction
    preference_multiple: Decimal
    rank: int
    participation: Participation
    cap_multiple: Decimal | None


@dataclass(frozen=True)
class SheetExitShape:
    """One exit of one sheet's cap table: what ``waterfall.ExitTerms`` reads."""

    exit_amount: Decimal | Fraction
    common_shares: Fraction
    classes: tuple[SheetClass, ...]


@dataclass(frozen=True)
class ExitSplit:
    """One exit split exactly: each group's payout (every group in the order given), the preferences paid, and each
    class's choice (True: it converts; a tie stays) and payout, in the classes' order."""

    paid: dict[SheetHolderGroup, Fraction]
    preferences_paid: Fraction
    converts: tuple[bool, ...]
    class_payouts: tuple[Fraction, ...]


def sheet_class(
    group: SheetHolderGroup, label: str, shares: Fraction, invested: Fraction, terms: SeriesTerms
) -> SheetClass:
    """A class of ``shares`` on a series' ``terms``, owed its multiple of ``invested``."""
    rank = _STANDARD_RANK if terms.rank is None else terms.rank
    if terms.standard:
        return SheetClass(group, label, shares, invested, STANDARD_MULTIPLE, rank, "none", None)
    if terms.preference_multiple is None or terms.participation is None:
        raise ValueError("a series gives standard, or preference_multiple and participation (SeriesTerms checks this)")
    return SheetClass(
        group, label, shares, invested, terms.preference_multiple, rank, terms.participation, terms.cap_multiple
    )


def existing_series_classes(series: Sequence[PreferredClass]) -> tuple[SheetClass, ...]:
    """Each existing preferred series as given, its own class in the ``existing_investors`` group, labelled
    ``existing series 1`` … in order."""
    return tuple(
        SheetClass(
            "existing_investors",
            f"existing series {index}",
            fraction(item.shares),
            fraction(item.invested),
            item.preference_multiple,
            item.rank,
            item.participation,
            item.cap_multiple,
        )
        for index, item in enumerate(series, start=_FIRST)
    )


def split_by_group(
    groups: Sequence[SheetHolderGroup],
    common: Mapping[SheetHolderGroup, Fraction],
    classes: tuple[SheetClass, ...],
    exit_amount: Decimal | Fraction,
) -> ExitSplit:
    """``exit_amount`` through the waterfall: the common holders (``common``, the shares of each group that takes part
    as common) share the common price per share, and each class is paid its own payout, added to its group's.

    ``groups`` orders the result's dict and holds every group of ``common`` and of ``classes``.
    """
    shape = SheetExitShape(exit_amount, sum(common.values(), ZERO), classes)
    converts, _ = conversion_profile(shape, default_pass_limit(shape))
    split = split_exit(shape, converts)
    paid = dict.fromkeys(groups, ZERO)
    for group, shares in common.items():
        paid[group] += shares * split.price
    payouts = tuple(split.payout(index) for index in range(len(classes)))
    for item, payout in zip(classes, payouts, strict=True):
        paid[item.group] += payout
    return ExitSplit(paid, sum(split.paid, ZERO), converts, payouts)
