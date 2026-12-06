"""Pydantic models of the founders' own split of founder stock (``equity_calculator founder_split``).

The founders give their split one way for every founder: percents of the founder stock that add up to exactly 100,
points (``weight``) normalised to shares, or each founder's share count. With the founder stock to issue
(``founder_shares``, N) or a fully diluted target (``fully_diluted_shares``, FD) and the option-pool reserve (a percent
of the fully diluted shares, or a share count), the result gives each founder's whole shares and their share of the
founder stock and of the fully diluted shares, the equal split as an arithmetic baseline (never a recommendation),
vesting at a month on each founder's own terms (none ever filled in), and a departed founder's unvested shares
returned to the company, with the percents after it shown two ways. No factor (role, time, capital, idea) is scored.

Like ``equity_pool_plan``, this module reuses another scenario's types (``equity_vesting``'s ``Acceleration``,
``Month`` and ``ScheduleLength``); that module imports only ``equity_common``, so there is no cycle.
``equity_calculator.founder_split`` works it; the arithmetic and each convention's source are in ``README.md``.
"""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
from typing import Annotated, Literal

from equity_calculator.schemas.equity_common import (
    MODEL_CONFIG,
    ONE_HUNDRED,
    SIZE_LIMIT,
    WHOLE_PERCENT,
    BoundedDecimal,
    EquityAssumption,
    EquityQuantity,
    ShareCount,
    exactly_one,
    round_half_away_whole,
)
from equity_calculator.schemas.equity_vesting import Acceleration, Month, ScheduleLength
from pydantic import AfterValidator, BaseModel, Field, model_validator

__all__ = [
    "MAX_FOUNDERS",
    "MAX_OFFSET_MONTHS",
    "ROLE_MAX_LENGTH",
    "AfterDepartureCancelled",
    "AfterDepartureHeld",
    "Departure",
    "DepartureStatus",
    "EqualSplit",
    "Founder",
    "FounderRole",
    "FounderShareRow",
    "FounderSplitFlag",
    "FounderSplitInput",
    "FounderSplitResult",
    "FounderSplitScenario",
    "FounderVestingRow",
    "ReserveRow",
    "ReserveUnit",
    "SplitMode",
    "VestingField",
    "VestingStatus",
    "reserve_for",
    "trigger_answer_read",
]

FounderSplitScenario = Literal["founder_split"]

# How the founders give their split, the same way for every founder: ``percent`` (percent points of the founder stock,
# exactly 100 in all), ``weight`` (points, normalised: a founder's share is their points over the points in all) or
# ``shares`` (each founder's share count; their sum is the founder stock).
SplitMode = Literal["percent", "weight", "shares"]

# How the option-pool reserve is given: a percent of the fully diluted shares (founder stock plus reserve), never of
# the founder stock, or a share count.
ReserveUnit = Literal["percent_of_fully_diluted", "shares"]

# A founder's vesting row, tested in this order: ``no_shares`` (no whole share, so nothing vests), ``fully_vested``
# (the founders' word that the stock vests at issue), ``not_given`` (no vesting term given), ``field_missing`` (some
# given, and the schedule, the cliff or the start month is missing, or an acceleration term a figure reads), ``worked``.
VestingStatus = Literal["no_shares", "fully_vested", "not_given", "field_missing", "worked"]

# The departure, tested in this order: ``no_shares``, ``fully_vested``, ``not_worked`` (a term it reads is missing),
# ``worked``.
DepartureStatus = Literal["no_shares", "fully_vested", "not_worked", "worked"]

# The vesting terms that can be named missing: the schedule, the cliff and the start month always, with or without a
# month asked about; ``acceleration`` only when a change of control falls at or before the founder's end of service in
# a figure.
VestingField = Literal["vesting_months", "cliff_months", "start_offset_months", "acceleration"]

# Facts the split turns up. They never change a number and never say what split is fair; their plain words are in
# ``equity_calculator.layout_founder_split`` and in the vc-founder-split skill's flag table.
FounderSplitFlag = Literal[
    "weights_normalised",
    "founder_gets_no_stock",
    "split_rounded_to_whole_shares",
    "rounding_tie_broken_by_order",
    "founder_rounded_to_zero_shares",
    "no_reserve_given",
    "reserve_rounded",
    "vesting_not_given",
    "vesting_field_missing",
    "acceleration_not_given",
    "vesting_terms_differ",
    "founder_fully_vested_at_issue",
    "no_as_of_month_given",
    "acceleration_fired",
    "departure_before_cliff",
    "departure_after_as_of_month",
    "departure_not_worked",
]

# At most 10 founders; a founder's vesting may start up to ten years before or after the split (month 0).
MAX_FOUNDERS = 10
MAX_OFFSET_MONTHS = 120
# A founder's role is a label of a few words, by the same rule as a pool plan's hire role (``equity_pool_plan``):
# letters and digits in any script, spaces and a little punctuation, starting with a letter or a digit, so no label
# can read as a spreadsheet formula (=, +, -, @) or carry a control character. No colon: the command line puts the
# role before one.
ROLE_MAX_LENGTH = 40
_ROLE_PUNCTUATION = frozenset(" .,&/()'-+#")
_ROLE_CHARACTERS = "letters, digits, spaces and . , & / ( ) ' - + #"

# strict: a month offset or a founder's number is a real int; 1.0 or "6" is refused, never read as one.
OffsetMonth = Annotated[int, Field(strict=True, ge=-MAX_OFFSET_MONTHS, le=MAX_OFFSET_MONTHS)]
FounderNumber = Annotated[int, Field(strict=True, ge=1, le=MAX_FOUNDERS)]
# strict: a yes-or-no is a real bool; 1 or "true" is refused, never read as one.
StrictFlag = Annotated[bool, Field(strict=True)]

_TRIGGERS: tuple[Acceleration, ...] = ("single_trigger", "double_trigger")
_VESTING_TERMS = ("vesting_months", "cliff_months", "start_offset_months", "acceleration", "acceleration_percent")


def _plain_role(value: str) -> str:
    """A founder's role, its outer spaces dropped: refused when only spaces, starting with anything but a letter or a
    digit, or holding a character other than letters, digits, spaces and a little punctuation (the hire-role rule of
    ``equity_pool_plan``, in a founder's words)."""
    text = value.strip()
    if not text:
        raise ValueError("a founder's role is empty: give it in a few words (CEO)")
    if not text[0].isalnum():
        raise ValueError(f"a founder's role starts with a letter or a digit, got {text[0]!r}")
    for character in text:
        if not (character.isalnum() or character in _ROLE_PUNCTUATION):
            raise ValueError(f"a founder's role holds only {_ROLE_CHARACTERS}, got {character!r}")

    return text


FounderRole = Annotated[str, Field(strict=True, min_length=1, max_length=ROLE_MAX_LENGTH), AfterValidator(_plain_role)]


class Founder(BaseModel):
    """One founder, numbered by position (1 first): an optional role label (never a name), exactly one of a percent of
    the founder stock, points or a share count, and the founder's own vesting terms, none of them ever filled in.

    ``start_offset_months`` places the founder's vesting start against the split (month 0): negative when it started
    before the split (time credited). ``acceleration`` ``none`` is given; ``None`` is not. ``acceleration_percent`` is
    a percent of the shares still unvested when the trigger fires, never of the whole grant (the vesting scenario's
    ``acceleration_base`` ``unvested``). ``fully_vested`` is the founders' word that this stock vests at issue, with no
    schedule.
    """

    model_config = MODEL_CONFIG

    role: FounderRole | None = None
    percent: BoundedDecimal | None = Field(default=None, ge=0, le=WHOLE_PERCENT)
    weight: BoundedDecimal | None = Field(default=None, ge=0)
    shares: ShareCount | None = Field(default=None, ge=0)
    vesting_months: ScheduleLength | None = None
    cliff_months: Month | None = None
    start_offset_months: OffsetMonth | None = None
    acceleration: Acceleration | None = None
    acceleration_percent: BoundedDecimal | None = Field(default=None, gt=0, le=WHOLE_PERCENT)
    fully_vested: StrictFlag = False

    @model_validator(mode="after")
    def _one_split_and_whole_terms(self) -> Founder:
        """Refuse a founder with no split or two, a cliff past the schedule, vesting terms beside fully_vested, or
        acceleration terms that do not go together."""
        exactly_one(("percent", "weight", "shares"), (self.percent, self.weight, self.shares))
        if (
            self.cliff_months is not None
            and self.vesting_months is not None
            and self.cliff_months > self.vesting_months
        ):
            raise ValueError("cliff_months must be at most vesting_months")
        if self.fully_vested and any(getattr(self, name) is not None for name in _VESTING_TERMS):
            raise ValueError(
                "fully_vested is a founder's word that the stock vests at issue: leave vesting_months, cliff_months, "
                "start_offset_months, acceleration and acceleration_percent off"
            )
        if self.acceleration_percent is not None and self.acceleration not in _TRIGGERS:
            raise ValueError("acceleration_percent goes with acceleration single_trigger or double_trigger")
        if self.acceleration in _TRIGGERS and self.acceleration_percent is None:
            raise ValueError(f"acceleration {self.acceleration} needs acceleration_percent")

        return self

    @property
    def unit(self) -> SplitMode:
        """How this founder's split is given."""
        if self.percent is not None:
            return "percent"
        return "weight" if self.weight is not None else "shares"

    @property
    def agreed(self) -> Decimal | int:
        """The founder's percent, points or share count, whichever is given."""
        if self.percent is not None:
            return self.percent
        if self.weight is not None:
            return self.weight
        return self.shares if self.shares is not None else 0


def _trigger_answer_needed(founders: tuple[Founder, ...], departed: int, change: int | None, departure: int) -> bool:
    """Whether the departed founder's split depends on the founders' word on a double trigger: their acceleration is
    ``double_trigger``, their agreed share is above 0, and a change of control falls at or before the departure.

    The test reads the agreed share, not whole shares, because the input works no split: a founder whose share is above
    0 but rounds to no whole share is still asked, and ``trigger_answer_read`` then marks the answer not read, since a
    departure with no shares has nothing for it to change.
    """
    founder = founders[departed - 1]
    return (
        founder.acceleration == "double_trigger"
        and Fraction(founder.agreed) > 0
        and change is not None
        and change <= departure
    )


def _places(value: Decimal) -> int:
    """The decimal places ``value`` is typed with (0 for a whole number)."""
    exponent = value.as_tuple().exponent
    return max(0, -exponent) if isinstance(exponent, int) else 0


def _typed_sum(values: list[Decimal]) -> str:
    """The exact sum of ``values`` printed with the most places any of them is typed with (33.33 three times prints
    ``99.99``), by integers as ``exact.round_to_places`` does (that module imports the schemas, so it is not imported
    here); the sum of numbers with at most p places has at most p places, so nothing is lost."""
    places = max(_places(value) for value in values)
    total = sum((Fraction(value) for value in values), Fraction(0))
    return str(Decimal(f"{round_half_away_whole(total * 10**places)}E-{places}"))


class FounderSplitInput(BaseModel):
    """The founders' split, the share base, the month asked about, a change of control and one departure.

    ``founders`` are numbered in the order given. In percent and points modes the share base is ``founder_shares``
    (N, the founder stock to issue) or ``fully_diluted_shares`` (FD, founder stock plus reserve), exactly one; in share
    count mode N is the founders' counts added up and neither is given. The reserve (the option pool) is
    ``reserve_percent_of_fully_diluted`` (r, of FD) or ``reserve_shares`` (R), at most one, and one is required with
    FD. ``as_of_month``, ``change_of_control_month`` and ``departure_month`` are months from the split, on one clock.
    ``departure_counts_as_trigger`` is the founders' answer to whether the departure counts as the termination a double
    trigger needs; it is never assumed.
    """

    model_config = MODEL_CONFIG

    scenario: FounderSplitScenario = "founder_split"
    founders: tuple[Founder, ...] = Field(default=(), max_length=MAX_FOUNDERS)
    founder_shares: ShareCount | None = Field(default=None, gt=0)
    fully_diluted_shares: ShareCount | None = Field(default=None, gt=0)
    reserve_percent_of_fully_diluted: BoundedDecimal | None = Field(default=None, ge=0, lt=WHOLE_PERCENT)
    reserve_shares: ShareCount | None = Field(default=None, ge=0)
    as_of_month: Month | None = None
    change_of_control_month: Month | None = None
    departed_founder: FounderNumber | None = None
    departure_month: Month | None = None
    departure_counts_as_trigger: StrictFlag | None = None

    @model_validator(mode="after")
    def _a_split_that_works(self) -> FounderSplitInput:
        """Refuse a split that cannot be worked: no founders, mixed modes, percents off 100, nothing to split, a share
        base given twice or not at all, a reserve given twice or missing, shares past the bounds, or a departure
        that is incomplete, names no founder, or leaves a double trigger's answer unsaid."""
        if not self.founders:
            raise ValueError(
                "no_founders_given: the split is worked founder by founder, so give each founder (a percent, points or "
                "a share count, and their vesting terms), from the founders"
            )
        modes = {founder.unit for founder in self.founders}
        if len(modes) > 1:
            raise ValueError(
                "split_modes_mixed: give every founder a percent, every founder points (weight), or every founder a "
                "share count (shares), never a mix"
            )
        mode = self.founders[0].unit
        self._refuse_nothing_to_split(mode)
        self._refuse_share_base(mode)
        self._refuse_departure()
        return self

    def _refuse_nothing_to_split(self, mode: SplitMode) -> None:
        """Refuse percents off 100, every weight 0, or every share count 0."""
        if mode == "percent":
            percents = [founder.percent for founder in self.founders if founder.percent is not None]
            if sum((Fraction(value) for value in percents), Fraction(0)) != ONE_HUNDRED:
                raise ValueError(
                    f"percents_do_not_add_to_100: the founders' percents add up to {_typed_sum(percents)}, not 100: "
                    "give percents of the founder stock that add up to exactly 100, or give each founder points "
                    "(weight) instead, which are normalised (1, 1, 1 for three equal founders). Percents of the whole "
                    "company, with the reserve counted in them, go in as points, with the reserve as "
                    "reserve_percent_of_fully_diluted"
                )
        if mode == "weight" and all(founder.weight == 0 for founder in self.founders):
            raise ValueError(
                "weights_all_zero: every founder's points (weight) are 0, so there is nothing to split: give each "
                "founder's points, at least one above 0"
            )
        if mode == "shares" and all(founder.shares == 0 for founder in self.founders):
            raise ValueError(
                "shares_all_zero: every founder's share count is 0, so there is no founder stock: give each "
                "founder's shares, at least one above 0"
            )

    def _refuse_share_base(self, mode: SplitMode) -> None:
        """Refuse a share base given beside share counts, given twice or missing; a reserve given twice, missing
        beside a fully diluted target or not below it; and shares past the bounds."""
        if mode == "shares" and (self.founder_shares is not None or self.fully_diluted_shares is not None):
            raise ValueError(
                "share_total_not_needed: the founders' share counts add up to the founder stock, so leave "
                "founder_shares and fully_diluted_shares off; give an option-pool reserve, if any, as reserve_shares "
                "or reserve_percent_of_fully_diluted"
            )
        if mode != "shares":
            exactly_one(("founder_shares", "fully_diluted_shares"), (self.founder_shares, self.fully_diluted_shares))
        if self.reserve_percent_of_fully_diluted is not None and self.reserve_shares is not None:
            raise ValueError(
                "reserve_given_twice: give the option-pool reserve once, as reserve_shares or as "
                "reserve_percent_of_fully_diluted, never both"
            )
        if self.fully_diluted_shares is not None:
            if self.reserve_percent_of_fully_diluted is None and self.reserve_shares is None:
                raise ValueError(
                    "reserve_missing: fully_diluted_shares needs the option-pool reserve, as "
                    "reserve_percent_of_fully_diluted (a percent of the fully diluted shares) or as reserve_shares (0 "
                    "for none), to know how many shares the founders get; none is assumed"
                )
            if self.reserve_shares is not None and self.reserve_shares >= self.fully_diluted_shares:
                raise ValueError(
                    f"reserve_not_below_fully_diluted: reserve_shares ({self.reserve_shares:,}) must be below "
                    f"fully_diluted_shares ({self.fully_diluted_shares:,}), so the founders hold at least one share"
                )
            return
        stock = sum(founder.shares or 0 for founder in self.founders) if mode == "shares" else self.founder_shares or 0
        if stock + reserve_for(stock, self.reserve_percent_of_fully_diluted, self.reserve_shares) >= SIZE_LIMIT:
            raise ValueError(
                "shares_past_bounds: the founder stock and the reserve add up to 1e16 or more, past the calculator's "
                "bounds"
            )

    def _refuse_departure(self) -> None:
        """Refuse a departure that is incomplete or names no founder, and a double trigger's answer given with no
        departure or left unsaid when the departure needs it."""
        if (self.departed_founder is None) != (self.departure_month is None):
            raise ValueError(
                "departure_incomplete: give departed_founder and departure_month (the month they leave, in months "
                "from the split) together"
            )
        if self.departed_founder is not None and self.departed_founder > len(self.founders):
            raise ValueError(
                f"departed_founder_unknown: departed_founder {self.departed_founder} names a founder past the last of "
                f"the {len(self.founders)} given"
            )
        if self.departed_founder is None or self.departure_month is None:
            if self.departure_counts_as_trigger is not None:
                raise ValueError(
                    "departure_trigger_without_departure: departure_counts_as_trigger goes with departed_founder and "
                    "departure_month"
                )
            return
        change = self.change_of_control_month
        needed = _trigger_answer_needed(self.founders, self.departed_founder, change, self.departure_month)
        if needed and self.departure_counts_as_trigger is None:
            raise ValueError(
                f"departure_trigger_missing: founder {self.departed_founder} has a double trigger and leaves at month "
                f"{self.departure_month}, at or after the change of control at month {change}, so what they keep "
                "depends on whether this departure counts as the termination their double trigger needs: give "
                "departure_counts_as_trigger true or false, as that founder's stock agreement says; it is never "
                "assumed"
            )


def trigger_answer_read(inputs: FounderSplitInput, departure: Departure | None) -> bool:
    """Whether a figure reads the founders' answer on a double trigger: the input needs it (the departed founder has a
    double trigger, an agreed share above 0 and a change of control at or before the departure) and the departure is
    worked, so it has at least one whole share and every term it reads is given. The input's test and this one agree
    but for a share that rounds to no whole share, or a departure not worked for a missing term: either is asked for
    and not read."""
    departed, month = inputs.departed_founder, inputs.departure_month
    if departed is None or month is None or departure is None:
        return False
    needed = _trigger_answer_needed(inputs.founders, departed, inputs.change_of_control_month, month)
    return needed and departure.status == "worked"


def reserve_for(stock: int, percent: Decimal | None, shares: int | None) -> int:
    """The whole reserve beside founder stock ``stock``: ``shares`` as given, or floor(N·r/(1 - r)) for a percent r of
    the fully diluted shares, or 0 with neither."""
    if shares is not None:
        return shares
    if percent is None:
        return 0
    share = Fraction(percent) / ONE_HUNDRED
    exact = stock * share / (1 - share)
    return exact.numerator // exact.denominator


class ReserveRow(BaseModel):
    """The option-pool reserve: how it was given, the target percent (``None`` when given in shares), the exact
    reserve before rounding, the whole reserve R and its share of the fully diluted shares, R/FD."""

    model_config = MODEL_CONFIG

    given_as: ReserveUnit
    target: EquityQuantity | None
    exact_shares: EquityQuantity
    shares: EquityQuantity
    fully_diluted_fraction: EquityQuantity


class FounderShareRow(BaseModel):
    """One founder's split: what was given (a percent as a fraction, points as a count, or shares), the agreed share
    of the founder stock s, the exact shares s·N, the whole shares q, and q over N and over FD."""

    model_config = MODEL_CONFIG

    index: int
    role: str | None
    given: EquityQuantity
    agreed_fraction: EquityQuantity
    exact_shares: EquityQuantity
    whole_shares: EquityQuantity
    whole_fraction: EquityQuantity
    fully_diluted_fraction: EquityQuantity


class EqualSplit(BaseModel):
    """The equal split, an arithmetic baseline and never a recommendation: 1/n of the founder stock for each of the n
    founders with a share above 0, N/n exact shares (not whole shares) and N/(n·FD) of the fully diluted shares."""

    model_config = MODEL_CONFIG

    founders_counted: int
    fraction: EquityQuantity
    shares: EquityQuantity
    fully_diluted_fraction: EquityQuantity


class FounderVestingRow(BaseModel):
    """One founder's vesting at the month asked about.

    ``missing`` names the terms not given that the row asks for: the schedule, the cliff and the start month always,
    with or without a month asked about, and the acceleration term when a change of control falls at or before the
    founder's end of service by the month asked about (``not_given`` and ``field_missing`` only).
    ``vesting_month`` is the month on the founder's own clock (the month asked about less the start offset, clamped to
    0..600). The share figures are given only with ``as_of_month`` and a status of ``worked``, ``fully_vested`` or
    ``no_shares``; vested + unvested + returned is the founder's whole shares, and ``returned`` is above 0 only for the
    departed founder, from their departure on. ``base_vested`` is the part vested without acceleration, rounded down
    (the vesting scenario's ``base_vested``; all of it when fully vested at issue), so base_vested + accelerated is
    vested. ``fired_month`` is the company month of the event that fired the acceleration.
    """

    model_config = MODEL_CONFIG

    index: int
    status: VestingStatus
    missing: tuple[VestingField, ...]
    vesting_month: int | None
    vested_exact: EquityQuantity | None
    vested: EquityQuantity | None
    base_vested: EquityQuantity | None
    accelerated: EquityQuantity | None
    unvested: EquityQuantity | None
    returned: EquityQuantity | None
    vested_fraction: EquityQuantity | None
    acceleration_fired: bool | None
    fired_month: int | None


class AfterDepartureHeld(BaseModel):
    """After the departure, the returned shares held by the company: every percent on the unchanged FD."""

    model_config = MODEL_CONFIG

    total_shares: EquityQuantity
    founders_fraction: tuple[EquityQuantity, ...]
    returned_fraction: EquityQuantity
    reserve_fraction: EquityQuantity
    reserve_with_returned_fraction: EquityQuantity


class AfterDepartureCancelled(BaseModel):
    """After the departure, the returned shares cancelled: every percent on FD less the returned shares."""

    model_config = MODEL_CONFIG

    total_shares: EquityQuantity
    founders_fraction: tuple[EquityQuantity, ...]
    reserve_fraction: EquityQuantity


class Departure(BaseModel):
    """The departed founder: their months served on their own vesting clock (the departure month less their start
    offset; ``None`` when fully vested or the offset is missing), what they keep and what returns to the company, and
    the percents after it two ways, neither called the result. ``kept_on_schedule`` is the part kept without
    acceleration, rounded down (the vesting scenario's ``base_vested``; all of the shares when fully vested at issue),
    and ``kept_by_acceleration`` the part acceleration added, so the two add up to ``kept``. Every figure from ``kept``
    on is ``None`` when the status is ``not_worked``."""

    model_config = MODEL_CONFIG

    founder: int
    departure_month: int
    months_served: int | None
    status: DepartureStatus
    missing: tuple[VestingField, ...]
    shares: EquityQuantity
    kept: EquityQuantity | None
    kept_on_schedule: EquityQuantity | None
    kept_by_acceleration: EquityQuantity | None
    returned: EquityQuantity | None
    kept_fully_diluted_fraction: EquityQuantity | None
    returned_fully_diluted_fraction: EquityQuantity | None
    acceleration_fired: bool | None
    fired_month: int | None
    shares_after: tuple[EquityQuantity, ...] | None
    held: AfterDepartureHeld | None
    cancelled: AfterDepartureCancelled | None


class FounderSplitResult(BaseModel):
    """The split in whole shares, of the founder stock and of FD, the equal baseline, vesting, the departure, flags and
    assumptions."""

    model_config = MODEL_CONFIG

    scenario: FounderSplitScenario = "founder_split"
    inputs: FounderSplitInput
    split_mode: SplitMode
    weight_total: EquityQuantity | None
    founder_shares: EquityQuantity
    reserve: ReserveRow | None
    fully_diluted_shares: EquityQuantity
    equal_split: EqualSplit
    founders: tuple[FounderShareRow, ...]
    vesting: tuple[FounderVestingRow, ...]
    departure: Departure | None
    flags: tuple[FounderSplitFlag, ...]
    assumptions: tuple[EquityAssumption, ...]
