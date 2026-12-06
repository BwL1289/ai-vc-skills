"""Pydantic models of funding paths set side by side (``equity_calculator dilution_paths``).

A founder choosing how to fund the company gives today's cap table by holder group (``founder_shares``,
``team_shares``, ``unissued_pool_shares``, the existing preferred series and today's SAFEs and notes) and up to four
funding paths (``paths``). Each path is its own priced rounds, in order (each with a pre-money or a post-money, the
investment, a pool target with its definition named, the pool's timing and the series' liquidation terms), the SAFEs and
notes it raises before a round (converting in that round), and any it raises after its last priced round
(``unconverted_instruments``, listed and never converted). Every path is then sold at each of the same
``exit_values``. The result shows, side by side, the cash each path raises, the founders' ownership after each round,
and what every holder group takes at each exit through the liquidation-preference waterfall. It never picks a path,
never weights an exit by a chance and computes nothing that hangs on a SAFE or note no priced round converts: that is
``NOT_COMPUTED_TEXT``, "not computed: set at the next priced round".

Like ``equity_instrument_compare``, this module reuses other scenarios' models (``equity_round``'s instruments and
checks, ``equity_waterfall``'s class, ``equity_instrument_compare``'s series terms, exit amount and pool-at-exit
choice); those import only ``equity_common`` and each other, so there is no cycle. ``equity_calculator.dilution_paths``
works it.
"""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal
from fractions import Fraction
from typing import Annotated, Literal

from equity_calculator.schemas.equity_common import (
    MODEL_CONFIG,
    WHOLE_PERCENT,
    BoundedDecimal,
    EquityAssumption,
    EquityQuantity,
    PoolTiming,
    ShareCount,
    exactly_one,
)
from equity_calculator.schemas.equity_instrument_compare import (
    MAX_EXISTING_INSTRUMENTS,
    MAX_EXISTING_SERIES,
    MAX_EXITS,
    ExitAmount,
    PoolAtExit,
    SeriesTerms,
)
from equity_calculator.schemas.equity_round import (
    MAX_NOTE_MONTHS,
    ConversionRow,
    Instrument,
    NoteTerms,
    SafeTerms,
    refuse_caps_over_whole,
    refuse_pool_too_large,
)
from equity_calculator.schemas.equity_waterfall import MAX_CLASSES, PreferredClass
from pydantic import AfterValidator, BaseModel, Field, model_validator

__all__ = [
    "MAX_EXIT_VALUES",
    "MAX_PATHS",
    "MAX_PATH_CLASSES",
    "MAX_PATH_ROUNDS",
    "MAX_ROUND_INSTRUMENTS",
    "MAX_UNCONVERTED_INSTRUMENTS",
    "NOT_COMPUTED_TEXT",
    "NO_SUCH_ROUND_TEXT",
    "PATH_NAME_MAX_LENGTH",
    "ConversionSource",
    "DilutionPathsFlag",
    "DilutionPathsInput",
    "DilutionPathsResult",
    "DilutionPathsScenario",
    "FundingPath",
    "GroupPayoutRow",
    "GroupStakeRow",
    "OwnershipPoint",
    "PathConversion",
    "PathExit",
    "PathGroup",
    "PathGroupKind",
    "PathResult",
    "PathRound",
    "PathRoundResult",
    "PathStatus",
    "PathsSummary",
    "PayoutPoint",
    "PoolDefinition",
    "SummaryCell",
    "SummaryPointKind",
    "UnconvertedInstrument",
    "UnconvertedKind",
    "UnconvertedRow",
    "ValuationBasis",
    "exact_decimal",
    "round_pre_money",
]

DilutionPathsScenario = Literal["dilution_paths"]

# The list caps. Four paths: the skill sets up to four funding paths side by side. Six existing series and six rounds
# make exactly twelve classes, the exit waterfall's own cap (``MAX_PATH_CLASSES``), which every path whose exits are
# worked is checked against before anything is computed.
MAX_PATHS = 4
MAX_PATH_ROUNDS = 6
MAX_ROUND_INSTRUMENTS = 4
MAX_UNCONVERTED_INSTRUMENTS = 4
MAX_EXIT_VALUES = MAX_EXITS
MAX_PATH_CLASSES = MAX_CLASSES
PATH_NAME_MAX_LENGTH = 40
# The months from today a round may sit at: the round scenario's longest note.
MAX_MONTHS_AFTER_TODAY = MAX_NOTE_MONTHS

# What every value that hangs on a SAFE or note no priced round converts reads, never a guessed conversion.
NOT_COMPUTED_TEXT = "not computed: set at the next priced round"
# A summary cell for a round number the path does not reach.
NO_SUCH_ROUND_TEXT = "no such round in this path"

# What a round's ``pool_percent`` measures, always named and never assumed. ``new_pool_share``: the pool this round
# creates, as a share of every share after the round (the dilution scenario's p). ``unissued_pool_target``: the whole
# unissued pool after the round, as a share of every share after it (the pool and round scenarios' t).
PoolDefinition = Literal["new_pool_share", "unissued_pool_target"]

# A path's status. ``worked``: one priced round or more and nothing after the last. ``no_raise``: no round and no SAFE
# or note at all, today's cap table at each exit. ``not_computed``: no round, and a SAFE or note (the path's own or
# today's) that no round converts. ``not_computed_after_last_round``: rounds, then a SAFE or note after the last one:
# each round is shown, and nothing after the last.
PathStatus = Literal["worked", "no_raise", "not_computed", "not_computed_after_last_round"]

UnconvertedKind = Literal["safe", "note"]

# The holder groups of a path's cap table, in the order a table shows them (a round's groups after the existing
# series, round by round).
PathGroupKind = Literal["founders", "team", "option_pool", "existing_series", "round_conversions", "round_investors"]

# Which figure set a round's pre-money: the pre-money given, or the post-money given less the investment.
ValuationBasis = Literal["pre_money", "post_money"]

# Where a summary ownership row stands: today, after a round number, or after each path's last round.
SummaryPointKind = Literal["today", "after_round", "final"]

# Where a converting SAFE or note came from: today's (``existing_instruments``) or the path round's own.
ConversionSource = Literal["existing", "path"]

# Facts the paths turn up. They never change a number and never pick a path; their plain words are in
# ``equity_calculator.layout_dilution_paths`` and the skill's flag table.
DilutionPathsFlag = Literal[
    "safe_only_path",
    "existing_instruments_not_converted",
    "instruments_after_last_round",
    "no_raise_path",
    "pool_already_large_enough",
    "pool_grants_not_given",
    "pool_in_post_money_dilutes_investor",
    "post_money_read_before_pool",
    "conversions_bought_by_pre_money",
    "discount_beat_cap",
    "note_interest_converts",
    "note_interest_approximate",
    "mfn_safe_on_given_terms",
    "down_round",
    "below_existing_series_price",
    "participating_series",
    "founders_paid_nothing",
]

_TWO = 2
_FIVE = 5
_FIRST = 1
# A path's name: a label of a few words. Starting with a letter or a digit, it can never read as a spreadsheet formula.
_LABEL_PUNCTUATION = frozenset(" .,&/()'-+#:")
_LABEL_CHARACTERS = "letters, digits, spaces and . , & / ( ) ' - + # :"
_PATH_NAME_WHAT = "a path's name"
_PATH_NAME_EXAMPLE = "Seed now, A in 18 months"


def _plain_label(value: str, what: str, example: str) -> str:
    """A label, its outer spaces dropped: refused when empty, starting with anything but a letter or a digit, or holding
    a character other than letters, digits, spaces and a little punctuation (the raise pipeline's stage-name rule)."""
    text = value.strip()
    if not text:
        raise ValueError(f"{what} is empty: give it in a few words ({example})")
    if not text[0].isalnum():
        raise ValueError(f"{what} starts with a letter or a digit, got {text[0]!r}")
    for character in text:
        if not (character.isalnum() or character in _LABEL_PUNCTUATION):
            raise ValueError(f"{what} holds only {_LABEL_CHARACTERS}, got {character!r}")

    return text


def _path_name(value: str) -> str:
    return _plain_label(value, _PATH_NAME_WHAT, _PATH_NAME_EXAMPLE)


PathName = Annotated[str, Field(strict=True, min_length=1, max_length=PATH_NAME_MAX_LENGTH), AfterValidator(_path_name)]
MonthsAfterToday = Annotated[int, Field(strict=True, ge=0, le=MAX_MONTHS_AFTER_TODAY)]


def exact_decimal(value: Fraction) -> Decimal:
    """``value`` as an exact ``Decimal`` built from text, never through the decimal context.

    Only for a value whose denominator has no prime factor but 2 and 5 (a difference of two decimals, as a round's
    post-money less its investment is): anything else is refused.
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
        raise ValueError(f"{value} is not a terminating decimal")

    places = max(twos, fives)
    scaled = value * 10**places
    return Decimal(f"{scaled.numerator}E-{places}")


def round_pre_money(pre_money: Decimal | None, post_money: Decimal | None, investment: Decimal) -> Decimal:
    """A round's pre-money V: the pre-money given, else the post-money less the investment, exactly."""
    if pre_money is not None:
        return pre_money
    if post_money is None:
        raise ValueError("give exactly one of pre_money, post_money (PathRound checks this)")

    return exact_decimal(Fraction(post_money) - Fraction(investment))


class UnconvertedInstrument(BaseModel):
    """A SAFE or note a path raises after its last priced round (with no round, at all): listed by its kind, its amount
    (a SAFE's purchase amount, a note's principal) and its cap and discount as given, and never converted, since no
    round in the path converts it. Nothing else is taken: a note no round converts has no conversion date, so its
    interest terms and age would be read by nothing."""

    model_config = MODEL_CONFIG

    kind: UnconvertedKind
    amount: BoundedDecimal = Field(gt=0)
    valuation_cap: BoundedDecimal | None = Field(default=None, gt=0)
    discount_percent: BoundedDecimal | None = Field(default=None, gt=0, lt=WHOLE_PERCENT)


class PathRound(BaseModel):
    """One priced round of a path: exactly one of ``pre_money`` and ``post_money``, the ``investment``, a pool
    (``pool_percent`` read under ``pool_definition``, counted per ``pool_timing``; not given: read as pre_money), the
    series' ``preference``, the path's own SAFEs and notes converting in it (``instruments``), its months from today
    (``months_after_today``) and the pool granted to the team since the round before it
    (``pool_granted_before_round``)."""

    model_config = MODEL_CONFIG

    pre_money: BoundedDecimal | None = Field(default=None, gt=0)
    post_money: BoundedDecimal | None = Field(default=None, gt=0)
    investment: BoundedDecimal = Field(gt=0)
    pool_percent: BoundedDecimal = Field(default=Decimal(0), ge=0, lt=WHOLE_PERCENT)
    pool_definition: PoolDefinition | None = None
    pool_timing: PoolTiming | None = None
    preference: SeriesTerms
    instruments: tuple[Instrument, ...] = Field(default=(), max_length=MAX_ROUND_INSTRUMENTS)
    months_after_today: MonthsAfterToday | None = None
    pool_granted_before_round: ShareCount | None = Field(default=None, ge=0)

    def pool_timing_used(self) -> PoolTiming:
        """The timing the round is worked with: as given, or pre_money when it is left out (the round scenario's)."""
        return "pre_money" if self.pool_timing is None else self.pool_timing

    @model_validator(mode="after")
    def _round_can_price(self) -> PathRound:
        """Refuse a valuation given both ways or neither, a post-money at or below the investment, a pool with no
        definition, a pre-money pool too large for any price, capped SAFEs over the whole company, or a note whose
        compounding would be assumed."""
        exactly_one(("pre_money", "post_money"), (self.pre_money, self.post_money))
        if self.post_money is not None and self.post_money <= self.investment:
            raise ValueError("post_money must be above investment (the pre-money would be zero or less)")
        if self.pool_percent > 0 and self.pool_definition is None:
            raise ValueError(
                "pool_definition is needed with a pool_percent above 0: new_pool_share (the pool this round creates, "
                "as a share of the shares after it) or unissued_pool_target (the whole unissued pool after the round, "
                "as a share of the shares after it); it is never assumed"
            )
        if self.pool_timing_used() == "pre_money":
            names = (
                ("pool_percent", "pre_money", "investment")
                if self.pre_money is not None
                else ("pool_percent", "(post_money - investment)", "investment")
            )
            valuation = round_pre_money(self.pre_money, self.post_money, self.investment)
            refuse_pool_too_large(valuation, self.investment, self.pool_percent, names)
        refuse_caps_over_whole(self.instruments)
        for number, item in enumerate(self.instruments, start=_FIRST):
            if isinstance(item, NoteTerms) and "compounding" not in item.model_fields_set:
                raise ValueError(
                    f"instruments item {number} is a note with no compounding (simple, annual or monthly): it is never "
                    "assumed"
                )
        return self


class FundingPath(BaseModel):
    """One funding path: its ``name`` (optional; "path k" when left out), its priced ``rounds`` in order, and the SAFEs
    and notes it raises after its last priced round (``unconverted_instruments``), listed and never converted."""

    model_config = MODEL_CONFIG

    name: PathName | None = None
    rounds: tuple[PathRound, ...] = Field(default=(), max_length=MAX_PATH_ROUNDS)
    unconverted_instruments: tuple[UnconvertedInstrument, ...] = Field(
        default=(), max_length=MAX_UNCONVERTED_INSTRUMENTS
    )

    @model_validator(mode="after")
    def _rounds_in_order(self) -> FundingPath:
        """Refuse rounds whose months go back, or a round's own note older than the time since the round before it."""
        previous: tuple[int, int] | None = None
        for number, item in enumerate(self.rounds, start=_FIRST):
            months = item.months_after_today
            if months is None:
                continue
            if previous is not None and months < previous[1]:
                raise ValueError(
                    f"rounds item {number}: months_after_today ({months}) is before the round before it "
                    f"({previous[1]}); give the rounds in order"
                )
            since = "today" if previous is None else f"rounds item {previous[0]}"
            gap = months - (0 if previous is None else previous[1])
            for place, instrument in enumerate(item.instruments, start=_FIRST):
                age = instrument.months_outstanding if isinstance(instrument, NoteTerms) else None
                if age is not None and age > gap:
                    raise ValueError(
                        f"rounds item {number} instruments item {place}: a note's months_outstanding ({age}) is more "
                        f"than the {gap} months since {since}: a round's own SAFEs and notes are raised after the "
                        "round before it"
                    )
            previous = (number, months)
        return self

    def exits_computed(self) -> bool:
        """Whether this path's exits can be worked: no SAFE or note after its last round (today's instruments with no
        round are the input's to judge, as they need ``existing_instruments``)."""
        return not self.unconverted_instruments


class DilutionPathsInput(BaseModel):
    """Today's cap table by holder group, up to four funding paths and the exit values every path is sold at; see the
    module docstring.

    Percent fields take percent points (``10`` is 10%). Today's SAFEs and notes (``existing_instruments``) convert in
    each path's first priced round, an existing note ``months_after_today`` older than today. ``pool_at_exit``
    ``as_common`` counts every share of the unissued pool after a path's last round as granted and exercised;
    ``left_out`` gives that pool nothing. Left out, it is read as ``as_common``, and the result says it was not given.
    """

    model_config = MODEL_CONFIG

    scenario: DilutionPathsScenario = "dilution_paths"
    founder_shares: ShareCount = Field(gt=0)
    # Required, 0 for none: today's fully diluted shares are built from the holder groups, so a group left out would
    # lower them without a word.
    team_shares: ShareCount = Field(ge=0)
    unissued_pool_shares: ShareCount = Field(ge=0)
    existing_series: tuple[PreferredClass, ...] = Field(default=(), max_length=MAX_EXISTING_SERIES)
    existing_instruments: tuple[Instrument, ...] = Field(default=(), max_length=MAX_EXISTING_INSTRUMENTS)
    paths: tuple[FundingPath, ...] = Field(default=(), max_length=MAX_PATHS)
    exit_values: tuple[ExitAmount, ...] = Field(default=(), max_length=MAX_EXIT_VALUES)
    pool_at_exit: PoolAtExit = "as_common"

    def pool_at_exit_given(self) -> bool:
        """False when ``pool_at_exit`` was left out and read as ``as_common``: the result marks it not given."""
        return "pool_at_exit" in self.model_fields_set

    def preferred_classes(self, path: FundingPath) -> int:
        """The classes ``path`` has at its exits: each existing series, today's SAFEs and notes when a round converts
        them, and each round's new money and each SAFE or note converted in a round."""
        existing = len(self.existing_instruments) if path.rounds else 0
        return len(self.existing_series) + existing + sum(1 + len(item.instruments) for item in path.rounds)

    def _refuse_existing_terms(self) -> None:
        """Refuse an existing series or note whose terms would be assumed, or an existing note given by dates."""
        for item in self.existing_series:
            if not {"preference_multiple", "participation"} <= item.model_fields_set:
                raise ValueError(
                    "an existing series in existing_series gives preference_multiple and participation (that "
                    "series' own terms, from the founder): they are never assumed"
                )
        for item in self.existing_instruments:
            if not isinstance(item, NoteTerms):
                continue
            if item.months_outstanding is None:
                raise ValueError(
                    "an existing note in existing_instruments gives months_outstanding as of today, not dates: each "
                    "path converts it at its own first priced round"
                )
            if "compounding" not in item.model_fields_set:
                raise ValueError(
                    "an existing note in existing_instruments gives compounding (simple, annual or monthly), as every "
                    "note here does: it is never assumed"
                )

    def _refuse_first_round_months(self, number: int, path: FundingPath) -> None:
        """Refuse a path's first round that cannot age today's notes: no months given, or an age past the cap."""
        first = path.rounds[0]
        notes = [item for item in self.existing_instruments if isinstance(item, NoteTerms)]
        if notes and first.months_after_today is None:
            raise ValueError(
                f"paths item {number} rounds item 1 needs months_after_today: an existing note converts in it, and its "
                "interest runs from today to that round (never assumed)"
            )
        for item in notes:
            if (item.months_outstanding or 0) + (first.months_after_today or 0) > MAX_NOTE_MONTHS:
                raise ValueError(
                    f"paths item {number} rounds item 1: an existing note's months_outstanding plus this round's "
                    f"months_after_today is over {MAX_NOTE_MONTHS} months"
                )

    def _refuse_first_round_caps(self, number: int, path: FundingPath) -> None:
        """Refuse a path's first round whose capped SAFEs, today's added, would own the whole company."""
        combined: Sequence[SafeTerms | NoteTerms] = (*self.existing_instruments, *path.rounds[0].instruments)
        try:
            refuse_caps_over_whole(combined)
        except ValueError as error:
            raise ValueError(f"paths item {number} rounds item 1: {error}") from None

    def _refuse_first_round_grants(self, number: int, path: FundingPath) -> None:
        """Refuse a path's first round that grants more than today's unissued pool."""
        granted = path.rounds[0].pool_granted_before_round
        if granted is not None and granted > self.unissued_pool_shares:
            raise ValueError(
                f"paths item {number} rounds item 1: pool_granted_before_round ({granted}) is more than "
                f"unissued_pool_shares ({self.unissued_pool_shares}): only the unissued pool can be granted"
            )

    def _refuse_repeated_names(self) -> None:
        """Refuse two paths with the same name, letter case and outer spaces aside."""
        seen: dict[str, int] = {}
        for number, path in enumerate(self.paths, start=_FIRST):
            if path.name is None:
                continue
            key = path.name.strip().casefold()
            if key in seen:
                raise ValueError(
                    f"paths item {number}'s name repeats paths item {seen[key]}'s ({path.name!r}): give each path its "
                    "own name, or leave it out"
                )
            seen[key] = number

    @model_validator(mode="after")
    def _paths_can_run(self) -> DilutionPathsInput:
        """Refuse no path, no exit, a repeated exit, terms that would be assumed, a first round that cannot run, a
        repeated name, or a path with more classes at its exits than the waterfall takes."""
        if not self.paths:
            raise ValueError(
                "paths is empty: give at least one funding path (up to 4), each its priced rounds and any SAFEs or "
                "notes, from the founder"
            )
        if not self.exit_values:
            raise ValueError(
                "exit_values is empty: give at least one exit value, what the company sells for after each path's "
                "last round, from the founder"
            )
        for place, value in enumerate(self.exit_values):
            if value in self.exit_values[:place]:
                raise ValueError(f"exit_values gives {value} more than once: give each exit value once")
        self._refuse_existing_terms()
        with_rounds = [(number, path) for number, path in enumerate(self.paths, start=_FIRST) if path.rounds]
        for number, path in with_rounds:
            self._refuse_first_round_months(number, path)
        self._refuse_repeated_names()
        for number, path in enumerate(self.paths, start=_FIRST):
            count = self.preferred_classes(path)
            if path.exits_computed() and count > MAX_PATH_CLASSES:
                raise ValueError(
                    f"paths item {number} has {count} preferred classes at its exits (each existing series, each "
                    "round's new money and each SAFE or note converted in a round counts as one): the exit waterfall "
                    f"takes at most {MAX_PATH_CLASSES}, so leave out a round or an instrument, or split the path in two"
                )
        for number, path in with_rounds:
            self._refuse_first_round_caps(number, path)
        for number, path in with_rounds:
            self._refuse_first_round_grants(number, path)
        return self


class PathGroup(BaseModel):
    """A holder group of a path's cap table: its kind, and its number (the existing series' number, or the round's
    number in the path; ``None`` for the founders, the team and the option pool)."""

    model_config = MODEL_CONFIG

    kind: PathGroupKind
    number: int | None = None


class GroupStakeRow(BaseModel):
    """One holder group's shares and ownership at one point (its shares over every share then, exactly)."""

    model_config = MODEL_CONFIG

    group: PathGroup
    shares: EquityQuantity
    ownership: EquityQuantity


class GroupPayoutRow(BaseModel):
    """One holder group's take-home at one exit: the waterfall's payout, split to the cent by largest remainder within
    the path, so a path's payouts add up to the exit."""

    model_config = MODEL_CONFIG

    group: PathGroup
    payout: EquityQuantity


class PathConversion(BaseModel):
    """One SAFE or note converting in a path's round: today's (``existing``) or the round's own (``path``), its place
    in its own list (from 1), and the round scenario's conversion row (its ``index`` is its place in the round)."""

    model_config = MODEL_CONFIG

    source: ConversionSource
    number: int
    conversion: ConversionRow


class PathRoundResult(BaseModel):
    """One priced round of a path worked: its terms as read, its price and new shares, both pool shares, each SAFE or
    note it converts, who owns what after it, and the founders' ownership before and after it with what they keep.

    ``pool_timing_given`` is false when the round left its timing out and it was read as pre_money.
    ``pool_already_large_enough`` is the round code's answer on an unissued-pool target above 0, and ``None`` otherwise.
    """

    model_config = MODEL_CONFIG

    index: int
    months_after_today: int | None = None
    valuation_basis: ValuationBasis
    pre_money: EquityQuantity
    stated_post_money: EquityQuantity | None = None
    investment: EquityQuantity
    pool_percent: EquityQuantity
    pool_definition: PoolDefinition | None = None
    pool_granted_before_round: EquityQuantity | None = None
    pool_timing: PoolTiming
    pool_timing_given: bool
    fully_diluted_before: EquityQuantity
    unissued_pool_before: EquityQuantity
    price_per_share: EquityQuantity
    new_pool_shares: EquityQuantity
    investor_shares: EquityQuantity
    total_shares: EquityQuantity
    post_money_at_round_price: EquityQuantity
    new_pool_share: EquityQuantity
    unissued_pool_share: EquityQuantity
    investors_share: EquityQuantity
    pool_already_large_enough: bool | None = None
    conversions: tuple[PathConversion, ...]
    stakes: tuple[GroupStakeRow, ...]
    founders_before: EquityQuantity
    founders_after: EquityQuantity
    founders_kept: EquityQuantity


class UnconvertedRow(BaseModel):
    """A SAFE or note after a path's last priced round, as given, with ``status`` always ``NOT_COMPUTED_TEXT``."""

    model_config = MODEL_CONFIG

    number: int
    kind: UnconvertedKind
    amount: EquityQuantity
    valuation_cap: EquityQuantity | None = None
    discount: EquityQuantity | None = None
    status: str


class PathExit(BaseModel):
    """One exit of one computed path: each group's take-home, the preferences paid, and the founders' take-home (a
    copy of their row)."""

    model_config = MODEL_CONFIG

    exit_value: EquityQuantity
    payouts: tuple[GroupPayoutRow, ...]
    preferences_paid: EquityQuantity
    founders_payout: EquityQuantity


class PathResult(BaseModel):
    """One funding path worked: its status, each round, any SAFE or note after its last round, the cash it raises, its
    final cap table and its exits, and the flags that hold for it.

    ``not_computed`` is ``NOT_COMPUTED_TEXT`` exactly when the status is ``not_computed`` or
    ``not_computed_after_last_round``; then ``final_stakes`` is ``()``, ``founders_final`` is ``None`` and ``exits`` is
    ``()``. ``preferred_classes`` counts the classes the path has at its exits, as the 12-class check does.
    """

    model_config = MODEL_CONFIG

    index: int
    name: str | None = None
    status: PathStatus
    not_computed: str | None = None
    rounds: tuple[PathRoundResult, ...]
    unconverted_instruments: tuple[UnconvertedRow, ...]
    cash_raised: EquityQuantity
    final_stakes: tuple[GroupStakeRow, ...]
    founders_final: EquityQuantity | None = None
    preferred_classes: int
    exits: tuple[PathExit, ...]
    flags: tuple[DilutionPathsFlag, ...]


class SummaryCell(BaseModel):
    """One path's figure at one summary point: its value, or a ``note`` (``NOT_COMPUTED_TEXT`` or
    ``NO_SUCH_ROUND_TEXT``) where there is none, and for paths 2 to 4 the difference from path 1 where one is shown
    (always on the cash raised; on the final ownership and each take-home only when both paths are computed)."""

    model_config = MODEL_CONFIG

    path: int
    value: EquityQuantity | None = None
    note: str | None = None
    difference_from_first: EquityQuantity | None = None


class OwnershipPoint(BaseModel):
    """The founders' ownership at one point in every path: today, after round ``round``, or after each path's last."""

    model_config = MODEL_CONFIG

    point: SummaryPointKind
    round: int | None = None
    cells: tuple[SummaryCell, ...]


class PayoutPoint(BaseModel):
    """The founders' take-home at one exit value in every path."""

    model_config = MODEL_CONFIG

    exit_value: EquityQuantity
    cells: tuple[SummaryCell, ...]


class PathsSummary(BaseModel):
    """The paths in short: the cash each raises, then the founders' ownership at each point, then their take-home at
    each exit, so the cash a path raises is read before the ownership and take-home it buys. Every value is a copy of a
    full row's."""

    model_config = MODEL_CONFIG

    cash_raised: tuple[SummaryCell, ...]
    founders_ownership: tuple[OwnershipPoint, ...]
    founders_payouts: tuple[PayoutPoint, ...]


class DilutionPathsResult(BaseModel):
    """The paths worked side by side: the summary first, today's cap table, each path, the flags and assumptions.

    ``fully_diluted_shares_today`` is founders + team + unissued pool + existing series; today's SAFEs and notes hold
    no shares. ``flags`` is the union of every path's, in the order ``DilutionPathsFlag`` lists them.
    """

    model_config = MODEL_CONFIG

    scenario: DilutionPathsScenario = "dilution_paths"
    summary: PathsSummary
    inputs: DilutionPathsInput
    fully_diluted_shares_today: EquityQuantity
    stakes_today: tuple[GroupStakeRow, ...]
    paths: tuple[PathResult, ...]
    flags: tuple[DilutionPathsFlag, ...]
    assumptions: tuple[EquityAssumption, ...]
