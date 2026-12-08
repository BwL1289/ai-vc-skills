"""Option and restricted stock grants checked against the valuations given: ``compute_option_grant_check``.

For each grant (``equity_calculator.schemas.equity_option_grant_check``) the valuation in effect is the latest one
dated on or before the grant date. Its age at the grant is the grant date less the valuation's date in days, and the
whole calendar months between them; the grant is flagged as older than 12 months when its date is after the
valuation's date plus 12 calendar months (``add_months``: the same day of the month, or the month's last day when it
has none), so a grant on that date is not flagged and one the day after is. A priced round counts when it closed after
the valuation's date and on or before the grant date. The price per share less the valuation's value per share is
exact; below 0 it is flagged, as an exercise price for an option or an early-exercised option and as a purchase price
for restricted stock. A grant with no valuation dated on or before it is flagged and has none of those figures.

Every price figure is shown to 6 places, or to every place a price it comes from is typed with when that is more
(``price_at_typed_places``): a typed price, and the difference of two, has no digit past those places, so what is
shown is the exact figure. A price $0.0000001 below the value prints as $-0.0000001 beside its flag, never as $0.000000.

Nothing here estimates a fair market value or says a grant meets section 409A: the figures are the founder's dates and
values set side by side, and every flag is a question.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from fractions import Fraction

from equity_calculator.assumptions_option_grant_check import option_grant_check_assumptions
from equity_calculator.exact import DISPLAY_PLACES, ZERO, fraction, quantity, round_to_places
from equity_calculator.rounding import typed_places
from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_option_grant_check import (
    GRANT_KINDS,
    OPTION_KINDS,
    Grant,
    GrantCheck,
    KindTotal,
    OptionGrantCheckInput,
    OptionGrantCheckResult,
    OptionGrantFlag,
    Valuation,
    add_months,
)

__all__ = ["compute_option_grant_check", "price_at_typed_places", "valuation_in_effect", "whole_months"]

# The months a valuation's age is set against: 26 CFR 1.409A-1(b)(5)(iv)(B)(2), "no more than 12 months before the
# relevant transaction".
WINDOW_MONTHS = 12
_MONTHS_PER_YEAR = 12
_FLAG_ORDER: tuple[OptionGrantFlag, ...] = (
    "no_valuation_before_grant",
    "valuation_older_than_12_months",
    "priced_round_after_valuation",
    "exercise_price_below_valuation",
    "purchase_price_below_valuation",
)


def price_at_typed_places(value: Fraction, *typed: Decimal) -> EquityQuantity:
    """A price figure, exact, rounded to the ``price`` unit's 6 places or to the most places any of ``typed`` (the
    prices it comes from, as given) is written with, whichever is more. A typed price, or the difference of two, has
    no digit past those places, so the rounded figure is the exact one: $0.4999999 stays $0.4999999, and a difference
    shown as $0.000000 is 0."""
    places = max((DISPLAY_PLACES["price"], *(typed_places(item) for item in typed)))
    return EquityQuantity(unit="price", exact=value, rounded=round_to_places(value, places))


def whole_months(start: date, end: date) -> int:
    """The whole calendar months from ``start`` to ``end`` (``end`` on or after it): the most months that, added to
    ``start`` by ``add_months``, stay on or before ``end``."""
    months = (end.year - start.year) * _MONTHS_PER_YEAR + end.month - start.month
    if add_months(start, months) > end:
        months -= 1

    return months


def valuation_in_effect(valuations: tuple[Valuation, ...], on: date) -> int | None:
    """The number (1 for the first given) of the latest valuation dated on or before ``on``, or ``None``."""
    found: int | None = None
    for number, valuation in enumerate(valuations, start=1):
        if valuation.effective_date > on:
            continue
        if found is None or valuation.effective_date > valuations[found - 1].effective_date:
            found = number

    return found


def _check(index: int, grant: Grant, inputs: OptionGrantCheckInput) -> GrantCheck:
    """One grant set beside the valuation in effect at its grant date, with the flags it raises."""
    number = valuation_in_effect(inputs.valuations, grant.grant_date)
    if number is None:
        return GrantCheck(index=index, kind=grant.kind, flags=("no_valuation_before_grant",))

    valuation = inputs.valuations[number - 1]
    start = valuation.effective_date
    limit = add_months(start, WINDOW_MONTHS)
    rounds = tuple(
        round_number
        for round_number, item in enumerate(inputs.priced_rounds, start=1)
        if start < item.closing_date <= grant.grant_date
    )
    difference = fraction(grant.exercise_price) - fraction(valuation.value_per_share)
    flags: set[OptionGrantFlag] = set()
    if grant.grant_date > limit:
        flags.add("valuation_older_than_12_months")
    if rounds:
        flags.add("priced_round_after_valuation")
    if difference < ZERO:
        flags.add("exercise_price_below_valuation" if grant.kind in OPTION_KINDS else "purchase_price_below_valuation")

    return GrantCheck(
        index=index,
        kind=grant.kind,
        valuation=number,
        valuation_date=start,
        value_per_share=price_at_typed_places(fraction(valuation.value_per_share), valuation.value_per_share),
        age_days=quantity("count", Fraction((grant.grant_date - start).days)),
        age_whole_months=quantity("count", Fraction(whole_months(start, grant.grant_date))),
        twelve_months_after=limit,
        rounds_after_valuation=rounds,
        price_minus_value=price_at_typed_places(difference, grant.exercise_price, valuation.value_per_share),
        flags=tuple(flag for flag in _FLAG_ORDER if flag in flags),
    )


def compute_option_grant_check(inputs: OptionGrantCheckInput) -> OptionGrantCheckResult:
    """Each grant beside the valuation in effect at its grant date, the totals per kind and in all, and every flag
    raised (see the module docstring)."""
    checks = tuple(_check(index, grant, inputs) for index, grant in enumerate(inputs.grants, start=1))
    totals = tuple(
        KindTotal(
            kind=kind,
            grants=quantity("count", Fraction(sum(check.kind == kind for check in checks))),
            flagged=quantity("count", Fraction(sum(check.kind == kind and bool(check.flags) for check in checks))),
        )
        for kind in GRANT_KINDS
    )
    raised = {flag for check in checks for flag in check.flags}

    return OptionGrantCheckResult(
        inputs=inputs,
        grants=checks,
        totals=totals,
        grant_count=quantity("count", Fraction(len(checks))),
        flagged_count=quantity("count", Fraction(sum(bool(check.flags) for check in checks))),
        flags=tuple(flag for flag in _FLAG_ORDER if flag in raised),
        assumptions=option_grant_check_assumptions(inputs),
    )
