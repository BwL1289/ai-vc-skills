"""Pydantic models of option and restricted stock grants checked against the valuations given
(``equity_calculator option_grant_check``).

A founder lists the company's valuations of its common stock (each with its effective date and its value per common
share, as the valuation report states it, and an optional label such as "409A by provider"), the priced rounds it has
closed (each with its closing date and a label) and its grants (each with its grant date, a holder label, the shares,
the exercise price per share, or for restricted stock the price paid per share, its kind and an optional vesting
start). For each grant the check finds the valuation in effect, the latest dated on or before the grant date, and
gives its age at the grant in days and whole calendar months, the date 12 calendar months after it, the priced rounds
that closed after it and on or before the grant, and the price less the valuation's value per share. What those
figures raise is a flag, a question for the company's valuation provider, counsel or accountant: the check never
estimates a fair market value, never says a round is a material event, and never says a grant meets section 409A or
any safe harbor.

Valuations, rounds and grants are numbered in the order given (1 is the first). This module imports only
``equity_common``, so there is no cycle. ``equity_calculator.option_grant_check`` works it; the arithmetic and each
convention's source are in ``README.md``.
"""

from __future__ import annotations

from datetime import date
from typing import Annotated, Literal

from equity_calculator.schemas.equity_common import (
    MODEL_CONFIG,
    BoundedDecimal,
    EquityAssumption,
    EquityQuantity,
    ShareCount,
)
from pydantic import AfterValidator, BaseModel, Field, model_validator

__all__ = [
    "EARLIEST_DATE",
    "GRANT_KINDS",
    "LABEL_MAX_LENGTH",
    "LATEST_DATE",
    "MAX_GRANTS",
    "MAX_ROUNDS",
    "MAX_VALUATIONS",
    "MAX_VESTING_GAP_MONTHS",
    "OPTION_KINDS",
    "Grant",
    "GrantCheck",
    "GrantKind",
    "KindTotal",
    "OptionGrantCheckInput",
    "OptionGrantCheckResult",
    "OptionGrantFlag",
    "OptionGrantScenario",
    "PricedRound",
    "Valuation",
    "add_months",
]

OptionGrantScenario = Literal["option_grant_check"]

# What was granted. ``option``: an option to buy common stock at the exercise price. ``restricted_stock``: common stock
# bought or granted outright, subject to vesting; its price is the price paid per share. ``early_exercised_option``: an
# option the holder exercised before it vested, so they hold the shares subject to vesting; its price is the exercise
# price the option was granted with.
GrantKind = Literal["option", "restricted_stock", "early_exercised_option"]
GRANT_KINDS: tuple[GrantKind, ...] = ("option", "restricted_stock", "early_exercised_option")
# The kinds granted as options, to which 26 CFR 1.409A-1(b)(5)(i)(A)(1)'s exercise price sentence is about.
OPTION_KINDS: tuple[GrantKind, ...] = ("option", "early_exercised_option")

# What a grant's figures raise; each is a question, never a ruling. Their plain words are in
# ``equity_calculator.layout_option_grant_check``. ``no_valuation_before_grant``: no valuation given is dated on or
# before the grant date, so nothing is set beside it. ``valuation_older_than_12_months``: the grant date is after the
# date 12 calendar months after the valuation in effect (26 CFR 1.409A-1(b)(5)(iv)(B)(2): "no more than 12 months
# before the relevant transaction"); that sentence is about options too, so on restricted stock the flag's words say so
# and only ask. ``priced_round_after_valuation``: a priced round closed after the valuation's date
# and on or before the grant date; whether it is a material event is for the valuation provider and counsel.
# ``exercise_price_below_valuation``: an option's (or early-exercised option's) exercise price is below the valuation's
# value per share (26 CFR 1.409A-1(b)(5)(i)(A)(1): "exercise price may never be less than the fair market value of the
# underlying stock"). ``purchase_price_below_valuation``: restricted stock's price paid per share is below it; that
# sentence is about options, so the flag only asks.
OptionGrantFlag = Literal[
    "no_valuation_before_grant",
    "valuation_older_than_12_months",
    "priced_round_after_valuation",
    "exercise_price_below_valuation",
    "purchase_price_below_valuation",
]

# The list caps; the worst case computes at once.
MAX_VALUATIONS = 50
MAX_ROUNDS = 50
MAX_GRANTS = 200
# Every date is from 1900 to 2199: no startup grant is older, and 12 months after the latest date stays a real date.
EARLIEST_DATE = date(1900, 1, 1)
LATEST_DATE = date(2199, 12, 31)
# A vesting start may fall up to ten years (120 months) before or after its grant date, the founder split's bound on a
# founder's vesting start (``equity_founder_split``): either order happens (a vesting start credited from a hire date
# before the board's grant, or a grant approved before the holder starts), so neither is refused.
MAX_VESTING_GAP_MONTHS = 120
_MONTHS_PER_YEAR = 12

# A label is a few words, by the same rule as a founder's role (``equity_founder_split``): letters and digits in any
# script, spaces and a little punctuation, starting with a letter or a digit, so no label can read as a spreadsheet
# formula (=, +, -, @) or carry a control character. No colon: the command line puts the label before one.
LABEL_MAX_LENGTH = 40
_LABEL_PUNCTUATION = frozenset(" .,&/()'-+#")
_LABEL_CHARACTERS = "letters, digits, spaces and . , & / ( ) ' - + #"


def _plain_label(value: str) -> str:
    """A label, its outer spaces dropped: refused when only spaces, starting with anything but a letter or a digit, or
    holding a character other than letters, digits, spaces and a little punctuation."""
    text = value.strip()
    if not text:
        raise ValueError("a label is empty: give it in a few words (Engineer 1, Seed, 409A by provider)")
    if not text[0].isalnum():
        raise ValueError(f"a label starts with a letter or a digit, got {text[0]!r}")
    for character in text:
        if not (character.isalnum() or character in _LABEL_PUNCTUATION):
            raise ValueError(f"a label holds only {_LABEL_CHARACTERS}, got {character!r}")

    return text


def _in_range(value: date) -> date:
    """Refuse a date before 1900 or after 2199."""
    if not EARLIEST_DATE <= value <= LATEST_DATE:
        raise ValueError(f"a date here is from {EARLIEST_DATE} to {LATEST_DATE} (got {value})")

    return value


Label = Annotated[str, Field(strict=True, min_length=1, max_length=LABEL_MAX_LENGTH), AfterValidator(_plain_label)]
GrantDate = Annotated[date, AfterValidator(_in_range)]


def add_months(start: date, months: int) -> date:
    """``start`` moved ``months`` calendar months on: the same day of the month, or the month's last day when it has no
    such day (31 January moved on by a calendar month is the last day of February, 29 February plus 12 months is 28
    February)."""
    total = start.year * _MONTHS_PER_YEAR + start.month - 1 + months
    year, month = divmod(total, _MONTHS_PER_YEAR)
    month += 1
    following = date(year + (month == _MONTHS_PER_YEAR), month % _MONTHS_PER_YEAR + 1, 1)
    last_day = (following - date(year, month, 1)).days

    return date(year, month, min(start.day, last_day))


class Valuation(BaseModel):
    """One valuation of the common stock: its effective date, its value per common share as the valuation states it
    (never estimated here) and an optional label ("409A by provider")."""

    model_config = MODEL_CONFIG

    effective_date: GrantDate
    value_per_share: BoundedDecimal = Field(gt=0)
    label: Label | None = None


class PricedRound(BaseModel):
    """One priced round the company closed: its closing date and a label ("Seed", "Series A")."""

    model_config = MODEL_CONFIG

    closing_date: GrantDate
    label: Label


class Grant(BaseModel):
    """One grant: its grant date, a holder label (never a name), the shares, the exercise price per share (for
    restricted stock, the price paid per share; 0 for stock given for no payment), its kind and an optional vesting
    start, which is shown as given and used in no figure."""

    model_config = MODEL_CONFIG

    grant_date: GrantDate
    holder_label: Label
    shares: ShareCount = Field(gt=0)
    exercise_price: BoundedDecimal = Field(ge=0)
    kind: GrantKind
    vesting_start: GrantDate | None = None

    @model_validator(mode="after")
    def _vesting_start_near_the_grant(self) -> Grant:
        """Refuse a vesting start more than 120 months before or after the grant date."""
        start = self.vesting_start
        if start is None:
            return self
        earliest = add_months(self.grant_date, -MAX_VESTING_GAP_MONTHS)
        latest = add_months(self.grant_date, MAX_VESTING_GAP_MONTHS)
        if not earliest <= start <= latest:
            raise ValueError(
                f"vesting_start {start} is more than {MAX_VESTING_GAP_MONTHS} months from grant_date "
                f"{self.grant_date}: check the two dates"
            )

        return self


class OptionGrantCheckInput(BaseModel):
    """The grants and valuations as the founder gives them; see the module docstring.

    ``grants`` (at least one) are checked one by one; ``valuations`` (none, for a company with none, and then every
    grant is flagged) and ``priced_rounds`` may come in any order. Two valuations with the same effective date are
    refused: which one is in effect would be a guess.
    """

    model_config = MODEL_CONFIG

    scenario: OptionGrantScenario = "option_grant_check"
    valuations: tuple[Valuation, ...] = Field(default=(), max_length=MAX_VALUATIONS)
    priced_rounds: tuple[PricedRound, ...] = Field(default=(), max_length=MAX_ROUNDS)
    grants: tuple[Grant, ...] = Field(min_length=1, max_length=MAX_GRANTS)

    @model_validator(mode="after")
    def _one_valuation_per_date(self) -> OptionGrantCheckInput:
        """Refuse two valuations with the same effective date."""
        seen: dict[date, int] = {}
        for number, valuation in enumerate(self.valuations, start=1):
            earlier = seen.get(valuation.effective_date)
            if earlier is not None:
                raise ValueError(
                    f"valuation {earlier} and valuation {number} have the same effective_date, "
                    f"{valuation.effective_date}: which one is in effect cannot be told; give the one the company uses"
                )
            seen[valuation.effective_date] = number

        return self


class GrantCheck(BaseModel):
    """One grant set beside the valuation in effect at its grant date.

    ``valuation`` is that valuation's number (1 for the first given), none when no valuation is dated on or before the
    grant date; the figures that read it are then none too. ``age_days`` is the grant date less the valuation's date;
    ``age_whole_months`` the whole calendar months between them (the most months that, added to the valuation's date,
    stay on or before the grant date); ``twelve_months_after`` the valuation's date plus 12 calendar months, the last
    grant date that is not flagged as older than 12 months. ``rounds_after_valuation`` are the numbers of the priced
    rounds that closed after the valuation's date and on or before the grant date. ``price_minus_value`` is the
    grant's price per share less the valuation's value per share (below 0 when the price is below it). Both prices are
    rounded to 6 places, or to every place a price they come from is typed with when that is more, so each rounded
    value is the exact one.
    """

    model_config = MODEL_CONFIG

    index: int
    kind: GrantKind
    valuation: int | None = None
    valuation_date: date | None = None
    value_per_share: EquityQuantity | None = None
    age_days: EquityQuantity | None = None
    age_whole_months: EquityQuantity | None = None
    twelve_months_after: date | None = None
    rounds_after_valuation: tuple[int, ...] = ()
    price_minus_value: EquityQuantity | None = None
    flags: tuple[OptionGrantFlag, ...]


class KindTotal(BaseModel):
    """One kind of grant: how many were given and how many raise at least one flag."""

    model_config = MODEL_CONFIG

    kind: GrantKind
    grants: EquityQuantity
    flagged: EquityQuantity


class OptionGrantCheckResult(BaseModel):
    """Each grant checked, the totals per kind (every kind, in ``GRANT_KINDS``' order) and in all, and every flag any
    grant raises, in the order of ``OptionGrantFlag``. No verdict: a grant with no flag is not said to be in order."""

    model_config = MODEL_CONFIG

    scenario: OptionGrantScenario = "option_grant_check"
    inputs: OptionGrantCheckInput
    grants: tuple[GrantCheck, ...]
    totals: tuple[KindTotal, ...]
    grant_count: EquityQuantity
    flagged_count: EquityQuantity
    flags: tuple[OptionGrantFlag, ...]
    assumptions: tuple[EquityAssumption, ...]
