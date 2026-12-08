"""The labelled assumptions of an option grant check, each with its source.

Two rows quote the regulation they rest on (26 CFR 1.409A-1, the Code of Federal Regulations, 2025 edition): the 12
months a valuation's age is set against, and the exercise price compared with the value per share. How the 12 months
are counted, which valuation is in effect, which rounds count and what a restricted stock price below the value means
are marked unverified: each is for the company's valuation provider, counsel or accountant. The last row says no flag
is a ruling. A row appears only when the input uses it.
"""

from __future__ import annotations

from equity_calculator.assumptions import UNVERIFIED
from equity_calculator.schemas.equity_common import EquityAssumption
from equity_calculator.schemas.equity_option_grant_check import OPTION_KINDS, OptionGrantCheckInput

__all__ = ["EXERCISE_PRICE_SOURCE", "TWELVE_MONTHS_SOURCE", "option_grant_check_assumptions"]

_CFR = "Code of Federal Regulations, 2025 edition, govinfo.gov"
TWELVE_MONTHS_SOURCE = (
    f'26 CFR 1.409A-1(b)(5)(iv)(B)(2) ({_CFR}): "no more than 12 months before the relevant transaction"'
)
EXERCISE_PRICE_SOURCE = (
    f'26 CFR 1.409A-1(b)(5)(i)(A)(1) ({_CFR}): "exercise price may never be less than the fair market value of the '
    'underlying stock"'
)
_PROVIDER = f"{UNVERIFIED} (the company's valuation provider and counsel decide)"


def _assumption(key: str, setting: str, statement: str, source: str) -> EquityAssumption:
    return EquityAssumption(key=key, setting=setting, statement=statement, source=source)


def option_grant_check_assumptions(inputs: OptionGrantCheckInput) -> tuple[EquityAssumption, ...]:
    """The check's assumptions: the valuation in effect, the value as given, the 12 months, then the rows the input
    uses (rounds, option prices, restricted stock prices, vesting starts), then that no flag is a ruling."""
    kinds = {grant.kind for grant in inputs.grants}
    rows = [
        _assumption(
            "valuation_in_effect",
            "the latest valuation dated on or before the grant date",
            "Each grant is set beside the latest valuation given whose effective date is on or before its grant date; "
            "a valuation dated after the grant is never used for it, and a grant with none before it has no figure "
            "beside it. Which valuation the company relied on for a grant is a question for its valuation provider and "
            "counsel.",
            _PROVIDER,
        ),
        _assumption(
            "value_as_given",
            "the value per common share as the valuation states it",
            "The valuation's value per common share is used as given. The check never estimates a fair market value "
            "and never says a valuation is reasonable.",
            "the valuation as the founder gives it",
        ),
        _assumption(
            "twelve_month_window",
            "flagged when the grant date is after the valuation's date plus 12 calendar months",
            "The 12 months are counted in calendar months: the same day of the month a year after the valuation's "
            "date, or that month's last day when it has no such day (a valuation of 29 February reaches 28 February). "
            "A grant on that date is not flagged; one a day later is. The age is also given in days and in whole "
            "calendar months. Whether a grant at or near that date is within the regulation's 12 months is a question "
            "for counsel.",
            f"{TWELVE_MONTHS_SOURCE}; counted in calendar months here, {UNVERIFIED}",
        ),
    ]
    if inputs.priced_rounds:
        rows.append(
            _assumption(
                "round_after_valuation",
                "closed after the valuation's date and on or before the grant date",
                "A priced round counts for a grant when it closed after the date of the valuation in effect and on or "
                "before the grant date; one that closed on the valuation's own date is not counted. Whether such a "
                "round is a material event the valuation should take into account is a question for the valuation "
                "provider and counsel; the check never says either way.",
                _PROVIDER,
            )
        )
    if kinds & set(OPTION_KINDS):
        rows.append(
            _assumption(
                "exercise_price_against_value",
                "exercise price - value per share, flagged below 0",
                "For an option or an early-exercised option the exercise price is set against the valuation's value "
                "per share as given; a price equal to it is not flagged. The regulation compares the exercise price "
                "with the fair market value; the check compares it with the value given, which is no ruling on fair "
                "market value.",
                EXERCISE_PRICE_SOURCE,
            )
        )
    if "restricted_stock" in kinds:
        rows.append(
            _assumption(
                "purchase_price_against_value",
                "price paid - value per share, flagged below 0",
                "For restricted stock the price paid per share is set against the valuation's value per share as "
                "given; a price equal to it is not flagged. The regulation's sentence on exercise prices is about "
                "options: what a price below the value means for restricted stock, an 83(b) election included, is a "
                "question for the accountant and counsel.",
                UNVERIFIED,
            )
        )
    if any(grant.vesting_start is not None for grant in inputs.grants):
        rows.append(
            _assumption(
                "vesting_start",
                "shown as given",
                "A grant's vesting start is shown as given and used in no figure; it may fall before or after the "
                "grant date.",
                "the grant as the founder gives it",
            )
        )
    rows.append(
        _assumption(
            "no_ruling",
            "flags only, no verdict",
            "No flag, and no absence of one, says a grant meets section 409A or a safe harbor, or that it does not: "
            "each flag is a question for the company's valuation provider, counsel or accountant.",
            "method",
        )
    )

    return tuple(rows)
