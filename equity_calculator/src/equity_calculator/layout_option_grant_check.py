"""An option grant check's report lines (the ``Option grant check`` sheet): the inputs, each grant checked, the totals.

One value column. The valuations and priced rounds come first, as given, then one block per grant: its date, shares,
price and any vesting start as given, the valuation in effect (or none), that valuation's value per share, its age at
the grant in days and whole months, the date 12 calendar months after it, the priced rounds that closed after it and on
or before the grant, the price less the value, and the grant's own flag codes. Every price, as given or set against
another, is shown to 6 places or to every place it is typed with when that is more: each is the exact figure. Then the
grants and the grants flagged per kind, with live ``=SUM`` totals, and one line per flag raised, in plain words. When
restricted stock carries ``valuation_older_than_12_months``, its words add that the regulation's sentence is about
options, as the restricted stock price flag's do. There is no verdict line: a grant with no flag is not said to be in
order.
"""

from __future__ import annotations

from fractions import Fraction

from equity_calculator.exact import fraction, quantity
from equity_calculator.option_grant_check import price_at_typed_places
from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_option_grant_check import (
    OPTION_KINDS,
    GrantCheck,
    GrantKind,
    OptionGrantCheckInput,
    OptionGrantCheckResult,
    OptionGrantFlag,
)
from equity_calculator.sheet_parts import GIVEN, Line, Sheet

__all__ = ["flag_words", "option_grant_check_sheet"]

_TITLE = "Option grant check"
_HEADING = "Each grant beside the valuation in effect at its grant date: its age, rounds since, price against value"
_COLUMNS = ("These grants",)
_KIND_NAMES: dict[GrantKind, str] = {
    "option": "option",
    "restricted_stock": "restricted stock",
    "early_exercised_option": "early-exercised option",
}
_KIND_TOTAL_NAMES: dict[GrantKind, str] = {
    "option": "Options",
    "restricted_stock": "Restricted stock grants",
    "early_exercised_option": "Early-exercised options",
}
_NONE = "none"
_FLAG_LIST_JOIN = ", "
_FLAG_WORDS: dict[OptionGrantFlag, str] = {
    "no_valuation_before_grant": "No valuation given is dated on or before the grant date, so nothing is set beside "
    "the grant: ask the valuation provider and counsel which valuation, if any, the board relied on for it",
    "valuation_older_than_12_months": "The grant date is after the date 12 calendar months after the valuation in "
    'effect, and 26 CFR 1.409A-1(b)(5)(iv)(B)(2) reads "no more than 12 months before the relevant transaction": ask '
    "counsel and the valuation provider whether the valuation could be relied on for this grant",
    "priced_round_after_valuation": "A priced round closed after the valuation in effect and on or before the grant "
    "date: ask your valuation provider and counsel whether the round is a material event; the check never says whether "
    "it is",
    "exercise_price_below_valuation": "The exercise price is below the valuation's value per share, and 26 CFR "
    '1.409A-1(b)(5)(i)(A)(1) reads "exercise price may never be less than the fair market value of the underlying '
    'stock": ask counsel and the accountant about this grant',
    "purchase_price_below_valuation": "The price paid per share for restricted stock is below the valuation's value "
    "per share; the regulation's sentence on exercise prices is about options, so ask the accountant and counsel what "
    "this price means for the holder, an 83(b) election included",
}
# Added to the 12-month flag's words when restricted stock carries it: the 12-month sentence, like the exercise price
# one, is about options, so for restricted stock the flag only asks (the same caveat as
# ``purchase_price_below_valuation``).
_AGE_ON_RESTRICTED_STOCK = (
    "; for restricted stock, that sentence is about options, so ask the accountant and counsel what the valuation's "
    "age means for the holder, an 83(b) election included"
)


def flag_words(flag: OptionGrantFlag, result: OptionGrantCheckResult) -> str:
    """What a flag means for the founder, in plain words, and the question it raises (never a ruling). The 12-month
    flag adds the restricted stock caveat when a restricted stock grant in ``result`` carries it."""
    words = _FLAG_WORDS[flag]
    if flag == "valuation_older_than_12_months" and any(
        check.kind not in OPTION_KINDS and flag in check.flags for check in result.grants
    ):
        words += _AGE_ON_RESTRICTED_STOCK
    return words


def _grant_name(index: int, inputs: OptionGrantCheckInput) -> str:
    grant = inputs.grants[index - 1]
    return f"Grant {index} ({grant.holder_label}, {_KIND_NAMES[grant.kind]})"


def _valuation_name(number: int, inputs: OptionGrantCheckInput) -> str:
    label = inputs.valuations[number - 1].label
    return f"Valuation {number}" if label is None else f"Valuation {number} ({label})"


def _round_name(number: int, inputs: OptionGrantCheckInput) -> str:
    item = inputs.priced_rounds[number - 1]
    return f"Priced round {number} ({item.label}), closed {item.closing_date.isoformat()}"


def _count(value: int) -> EquityQuantity:
    return quantity("count", Fraction(value))


def _given_lines(inputs: OptionGrantCheckInput) -> list[Line]:
    """Each valuation and priced round as given."""
    lines: list[Line] = []
    for number, valuation in enumerate(inputs.valuations, start=1):
        name = _valuation_name(number, inputs)
        lines += [
            Line(f"valuation_{number}_date", f"{name}: effective date", (valuation.effective_date.isoformat(),), GIVEN),
            Line(
                f"valuation_{number}_value",
                f"{name}: value per common share",
                (price_at_typed_places(fraction(valuation.value_per_share), valuation.value_per_share),),
                GIVEN,
            ),
        ]
    for number, item in enumerate(inputs.priced_rounds, start=1):
        lines.append(
            Line(
                f"round_{number}_date",
                f"Priced round {number} ({item.label}): closing date",
                (item.closing_date.isoformat(),),
                GIVEN,
            )
        )

    return lines


def _grant_lines(check: GrantCheck, inputs: OptionGrantCheckInput) -> list[Line]:
    """One grant: its inputs as given, then each figure set beside the valuation in effect, then its flag codes."""
    grant = inputs.grants[check.index - 1]
    name = _grant_name(check.index, inputs)
    key = f"grant_{check.index}"
    price_label = "exercise price per share" if grant.kind in OPTION_KINDS else "price paid per share"
    lines = [
        Line(f"{key}_date", f"{name}: grant date", (grant.grant_date.isoformat(),), GIVEN),
        Line(f"{key}_shares", f"{name}: shares", (quantity("shares", fraction(grant.shares)),), GIVEN),
        Line(
            f"{key}_price",
            f"{name}: {price_label}",
            (price_at_typed_places(fraction(grant.exercise_price), grant.exercise_price),),
            GIVEN,
        ),
    ]
    if grant.vesting_start is not None:
        lines.append(
            Line(
                f"{key}_vesting_start",
                f"{name}: vesting start",
                (grant.vesting_start.isoformat(),),
                "given; in no figure",
            )
        )
    if check.valuation is None:
        lines.append(
            Line(
                f"{key}_valuation",
                f"{name}: valuation in effect",
                (_NONE,),
                "no valuation dated on or before the grant",
            )
        )
    else:
        lines += _against_lines(check, inputs, name, key)
    codes = _FLAG_LIST_JOIN.join(check.flags) if check.flags else _NONE
    lines.append(Line(f"{key}_flags", f"{name}: flags", (codes,), "this grant's codes; each Flag line below says why"))

    return lines


def _against_lines(check: GrantCheck, inputs: OptionGrantCheckInput, name: str, key: str) -> list[Line]:
    """The figures of a grant that has a valuation in effect."""
    assert check.valuation is not None and check.valuation_date is not None and check.twelve_months_after is not None
    assert check.value_per_share is not None and check.price_minus_value is not None
    assert check.age_days is not None and check.age_whole_months is not None
    valuation = f"{_valuation_name(check.valuation, inputs)}, {check.valuation_date.isoformat()}"
    rounds = "; ".join(_round_name(number, inputs) for number in check.rounds_after_valuation) or _NONE
    return [
        Line(
            f"{key}_valuation", f"{name}: valuation in effect", (valuation,), "the latest dated on or before the grant"
        ),
        Line(
            f"{key}_value", f"{name}: its value per common share", (check.value_per_share,), "as the valuation states"
        ),
        Line(f"{key}_age_days", f"{name}: valuation's age at the grant, days", (check.age_days,), "grant - valuation"),
        Line(
            f"{key}_age_months",
            f"{name}: valuation's age at the grant, whole months",
            (check.age_whole_months,),
            "whole calendar months from the valuation's date",
        ),
        Line(
            f"{key}_twelve_months",
            f"{name}: 12 calendar months after the valuation",
            (check.twelve_months_after.isoformat(),),
            "a grant after this date is flagged; one on it is not",
        ),
        Line(
            f"{key}_rounds",
            f"{name}: priced rounds closed after the valuation, by the grant",
            (rounds,),
            "closed after the valuation's date and on or before the grant date",
        ),
        Line(f"{key}_difference", f"{name}: price - value per share", (check.price_minus_value,), "below 0 is flagged"),
    ]


def _total_lines(result: OptionGrantCheckResult) -> list[Line]:
    """The grants and the grants flagged per kind, then in all (live sums of the kinds)."""
    lines: list[Line] = []
    for total in result.totals:
        name = _KIND_TOTAL_NAMES[total.kind]
        lines += [
            Line(f"total_{total.kind}", f"{name}: grants", (total.grants,), "counted"),
            Line(f"flagged_{total.kind}", f"{name}: grants flagged", (total.flagged,), "with at least one flag"),
        ]
    kinds = tuple(total.kind for total in result.totals)
    lines += [
        Line(
            "total_grants",
            "All grants",
            (result.grant_count,),
            "sum of the kinds",
            total_of=tuple(f"total_{k}" for k in kinds),
        ),
        Line(
            "flagged_grants",
            "All grants flagged",
            (result.flagged_count,),
            "sum of the kinds",
            total_of=tuple(f"flagged_{k}" for k in kinds),
        ),
    ]

    return lines


def option_grant_check_sheet(result: OptionGrantCheckResult) -> Sheet:
    """The option grant check's lines: the valuations and rounds, each grant, the totals, the flags."""
    inputs = result.inputs
    lines = _given_lines(inputs)
    for check in result.grants:
        lines += _grant_lines(check, inputs)
    lines += _total_lines(result)
    lines += [Line(f"flag_{flag}", "Flag", (flag,), flag_words(flag, result)) for flag in result.flags]

    return Sheet(_TITLE, _HEADING, _COLUMNS, tuple(lines), result.assumptions)
