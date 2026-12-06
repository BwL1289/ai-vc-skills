"""Pydantic models of one to four priced term sheets compared on one cap table (``equity_calculator
term_sheet_compare``).

A founder holding priced term sheets gives today's cap table once, by holder group (``founder_shares``,
``team_common_shares``, ``granted_option_shares``, ``unissued_pool_shares``, the ``existing_series`` and the SAFEs and
notes outstanding, ``existing_instruments``), then each sheet as it states its economics (``sheets``: its pre-money or
its post-money, its investment, any pool target with the shares that target counts and where the pool is made, its
series' liquidation terms and, if the sheet states one, its price per share), and the exits to look at
(``exit_amounts``). Each sheet is worked on its own from today's cap table; the result sets them side by side in the
order the founder numbered them, never ranked and never sorted, and shows a difference only against a sheet the
founder names (``reference_sheet``). Who is paid as common at an exit is asked, never assumed: whether the unissued
pool takes part (``pool_at_exit``) and, with granted options, whether they count as exercised
(``granted_options_at_exit``). Control terms (board seats, protective provisions, vetoes, drag-along, information
rights) are no input: a sheet has no field for them, so none is ever read as a number.

Like ``equity_instrument_compare``, this module reuses other scenarios' models (``equity_round``'s instruments and
checks, ``equity_waterfall``'s class, ``equity_instrument_compare``'s series terms and exit rule,
``equity_deal_check``'s pre-money line and verdict words), which import only ``equity_common`` and one another, so no
cycle.
``equity_calculator.term_sheet_compare`` works it; the arithmetic and each convention's source are in ``README.md``.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Annotated, Literal

from equity_calculator.schemas.equity_common import (
    AS_WRITTEN,
    MODEL_CONFIG,
    ONE_HUNDRED,
    WHOLE_PERCENT,
    BoundedDecimal,
    EquityAssumption,
    EquityQuantity,
    PoolTiming,
    ShareCount,
    WrittenDecimal,
    exactly_one,
    percent_text,
)
from equity_calculator.schemas.equity_deal_check import CheckVerdict, DealMoneyLine
from equity_calculator.schemas.equity_instrument_compare import (
    MAX_EXISTING_INSTRUMENTS,
    MAX_EXISTING_SERIES,
    MAX_EXITS,
    PoolAtExit,
    SeriesTerms,
)
from equity_calculator.schemas.equity_round import (
    ConversionRow,
    Instrument,
    NoteTerms,
    refuse_caps_over_whole,
    refuse_pool_too_large,
)
from equity_calculator.schemas.equity_waterfall import PreferredClass
from pydantic import BaseModel, Field, model_validator

__all__ = [
    "MAX_SHEETS",
    "ExitAmount",
    "ExitDifference",
    "GrantedOptionsAtExit",
    "GroupDifference",
    "NotComparedReason",
    "PriceCheck",
    "SheetClassExit",
    "SheetDifference",
    "SheetExit",
    "SheetHolderGroup",
    "SheetOutcome",
    "SheetPayout",
    "SheetStake",
    "SheetSummary",
    "SummaryPayout",
    "TargetPoolBasis",
    "TermSheet",
    "TermSheetCompareInput",
    "TermSheetCompareResult",
    "TermSheetCompareScenario",
    "TermSheetFlag",
    "TermSheetSummary",
    "ValuationBasis",
]

TermSheetCompareScenario = Literal["term_sheet_compare"]

# A line of the cap table by who holds it: the founders, the team (its issued common and its granted options), the
# option pool (unissued, each sheet's top-up included), the existing investors (their preferred series), the SAFE and
# note holders once converted in a sheet's round, and the sheet's new money. A group is shown when any sheet gives it a
# share, and then for every sheet.
SheetHolderGroup = Literal[
    "founders", "team", "option_pool", "existing_investors", "safe_and_note_holders", "new_money"
]

# Whether the team's granted options are paid at an exit: ``exercised`` (as common) or ``left_out`` (they take
# nothing, as unexercised options take nothing). The ownership lines count them either way.
GrantedOptionsAtExit = Literal["exercised", "left_out"]

# Which shares a sheet's pool percent counts, as the sheet words it: the unissued pool alone, or the unissued pool and
# the team's granted options together, each over every share after the round.
TargetPoolBasis = Literal["unissued", "unissued_and_granted"]

# Which valuation a sheet states: its pre-money, or its post-money (then V = post-money - investment, exactly).
ValuationBasis = Literal["pre_money", "post_money"]

# Why payouts are not compared against the reference sheet: the two sheets raise different amounts.
NotComparedReason = Literal["amounts_differ"]

# Facts the comparison turns up. They never change a number and never say which sheet to sign; their plain words are in
# ``equity_calculator.layout_term_sheet_compare``. The first three are about the comparison, the rest about one sheet
# (a sheet's ``flags``; the result's ``flags`` is every code that holds on any sheet, after the comparison's).
# ``one_sheet_only``: one sheet, nothing set beside it. ``amounts_differ``: the sheets raise different amounts, so a
# payout at one exit value is not like for like. ``different_pools_paid_at_exit``: with the pool paid as common, the
# sheets leave different unissued pools. ``pool_in_pre_money_lowers_price`` / ``pool_in_post_money_dilutes_investor`` /
# ``pool_already_large_enough`` / ``conversions_bought_by_pre_money`` / ``discount_beat_cap`` /
# ``note_interest_converts``: ``deal_check``'s codes, on this sheet. ``post_money_excludes_pool_top_up``: a stated
# post-money with the pool topped up after the money. ``converted_below_sheet_price``: a SAFE or note converts below the
# sheet's price. ``price_below_existing_series_price``: a down round for an existing series.
# ``seniority_assumed_pari_passu``: with an existing series present, the new series or an existing series was given
# no rank and is taken as rank 1 (paid first, beside every other rank-1 class). ``stated_price_mismatch`` /
# ``stated_price_rounded_down``: the sheet's stated price is not the computed one rounded to its places (cut down to
# them, for the second).
TermSheetFlag = Literal[
    "one_sheet_only",
    "amounts_differ",
    "different_pools_paid_at_exit",
    "pool_in_pre_money_lowers_price",
    "pool_in_post_money_dilutes_investor",
    "post_money_excludes_pool_top_up",
    "pool_already_large_enough",
    "conversions_bought_by_pre_money",
    "discount_beat_cap",
    "note_interest_converts",
    "converted_below_sheet_price",
    "price_below_existing_series_price",
    "seniority_assumed_pari_passu",
    "stated_price_mismatch",
    "stated_price_rounded_down",
]

# The list caps. At most four sheets, each with at most 6 existing series, 4 converted SAFEs and notes and its new
# series: 11 classes at an exit, within the waterfall's own cap (``equity_waterfall.MAX_CLASSES``, 12). The series,
# instrument and exit caps are ``equity_instrument_compare``'s.
MAX_SHEETS = 4

# An exit: what the shareholders share after the round, zero or more (``equity_instrument_compare``'s alias).
ExitAmount = Annotated[BoundedDecimal, Field(ge=0)]
# A sheet's number, from 1 in the founder's order.
SheetNumber = Annotated[int, Field(strict=True, ge=1, le=MAX_SHEETS)]

_NO_VALUATION = (
    "give exactly one of pre_money, post_money (got 0): a sheet that states only a price per share, with no valuation, "
    "cannot be run here yet; give the valuation the sheet states"
)
_POST_NOT_ABOVE = "post_money must be above investment (the pre-money would be zero or less)"
_TIMING_NEEDED = (
    "target_pool_percent needs pool_timing: pre_money (the new pool is made inside the valuation, before the money) or "
    "post_money (topped up after the money), as the term sheet says; it is never assumed"
)
_TIMING_WITHOUT_TARGET = (
    "pool_timing is given, but this sheet sets no pool target (target_pool_percent is missing or 0): with no top-up "
    "the timing changes nothing; leave it out, or give the sheet's target"
)
_BASIS_WITHOUT_TARGET = (
    "target_pool_basis is given, but this sheet sets no pool target (target_pool_percent is missing or 0): leave it "
    "out, or give the sheet's target"
)
_NO_SHEET = (
    "no_term_sheet_given: give at least one term sheet in sheets (its pre_money or post_money, investment and "
    "preference, as the sheet states them), numbered in the founder's order"
)
_NO_EXIT = "exit_amounts is empty: give at least one exit, what the company sells for after the round, from the founder"
_POOL_AT_EXIT_NEEDED = (
    "pool_at_exit is needed: as_common (every unissued pool share, each sheet's top-up included, is paid at an exit as "
    "if granted and exercised) or left_out (the unissued pool takes nothing), from the founder; it is never assumed, "
    "because it moves every payout wherever an unissued pool is left"
)
_OPTIONS_AT_EXIT_NEEDED = (
    "granted_options_at_exit is needed with granted options: exercised (the team's granted options are paid at an exit "
    "as common) or left_out (they take nothing, as unexercised options take nothing), as the founder says; it is never "
    "assumed"
)
_OPTIONS_AT_EXIT_WITHOUT_OPTIONS = (
    "granted_options_at_exit is given, but granted_option_shares is 0: there are no granted options for it to apply to"
)
_REFERENCE_ALONE = "reference_sheet needs at least two sheets: with one sheet there is nothing to set beside it"
_SERIES_TERMS_NEEDED = (
    "an existing series in existing_series gives preference_multiple and participation (that series' own terms, from "
    "the founder): they are never assumed"
)
_NOTE_COMPOUNDING_NEEDED = (
    "an existing note in existing_instruments gives compounding (simple, annual or monthly): it is never assumed"
)


def _has_target(target: BoundedDecimal | None) -> bool:
    """Whether a sheet sets a pool target above 0 (``None`` and ``0`` both set none)."""
    return target is not None and target > 0


class TermSheet(BaseModel):
    """One priced term sheet as it states its economics: exactly one of ``pre_money`` and ``post_money``, the
    ``investment``, any pool target (``target_pool_percent`` of every share after the round, counted per
    ``target_pool_basis``, made per ``pool_timing``), the series' liquidation terms (``preference``) and the price per
    share the sheet states, if any (``stated_price_per_share``, as text with the sheet's places).

    A sheet has no name and no control term: sheets are numbers only, so no investor's name enters the model, and a key
    such as ``board`` is refused as an extra input.
    """

    model_config = MODEL_CONFIG

    pre_money: BoundedDecimal | None = Field(default=None, gt=0)
    post_money: BoundedDecimal | None = Field(default=None, gt=0)
    investment: BoundedDecimal = Field(gt=0)
    target_pool_percent: BoundedDecimal | None = Field(default=None, ge=0, lt=WHOLE_PERCENT)
    target_pool_basis: TargetPoolBasis | None = None
    pool_timing: PoolTiming | None = None
    preference: SeriesTerms
    stated_price_per_share: WrittenDecimal | None = Field(
        default=None, gt=0, description=AS_WRITTEN.format(examples='"1.2345", "0.85"')
    )

    @property
    def has_target(self) -> bool:
        """Whether this sheet sets a pool target above 0."""
        return _has_target(self.target_pool_percent)

    @property
    def valuation_basis(self) -> ValuationBasis:
        """Which valuation the sheet states."""
        return "pre_money" if self.pre_money is not None else "post_money"

    def pre_money_value(self) -> Fraction:
        """V, exactly: the stated pre-money, or the stated post-money less the investment (never a ``Decimal``
        subtraction, which would read the decimal context)."""
        if self.pre_money is not None:
            return Fraction(self.pre_money)
        if self.post_money is None:
            raise ValueError("a sheet gives pre_money or post_money (TermSheet checks this)")
        return Fraction(self.post_money) - Fraction(self.investment)

    @model_validator(mode="after")
    def _sheet_can_run(self) -> TermSheet:
        """Refuse a sheet with no valuation or two, a post-money not above the money, a pool target with no timing, a
        timing or a basis with no target, or a pool made in the pre-money too large for any positive price."""
        if self.pre_money is None and self.post_money is None:
            raise ValueError(_NO_VALUATION)
        exactly_one(("pre_money", "post_money"), (self.pre_money, self.post_money))
        if self.post_money is not None and Fraction(self.post_money) <= Fraction(self.investment):
            raise ValueError(_POST_NOT_ABOVE)
        if self.has_target and self.pool_timing is None:
            raise ValueError(_TIMING_NEEDED)
        if self.pool_timing is not None and not self.has_target:
            raise ValueError(_TIMING_WITHOUT_TARGET)
        if self.target_pool_basis is not None and not self.has_target:
            raise ValueError(_BASIS_WITHOUT_TARGET)
        target = self.target_pool_percent
        if target is None or not self.has_target or self.pool_timing != "pre_money":
            return self
        if self.pre_money is not None:
            refuse_pool_too_large(self.pre_money, self.investment, target)
            return self
        post = Fraction(self.post_money) if self.post_money is not None else Fraction(0)
        holders_share = (post - Fraction(self.investment)) / post
        if Fraction(target) / ONE_HUNDRED >= holders_share:
            raise ValueError(
                "target_pool_percent must be below (post_money - investment) / post_money = "
                f"{percent_text(holders_share)}: a larger pool leaves no positive share price"
            )
        return self


class TermSheetCompareInput(BaseModel):
    """Today's cap table, one to four term sheets, the exits and who is paid as common at them; see the module
    docstring.

    Share counts are whole numbers, every one required (0 for none): the fully diluted shares FD are built from the
    groups, ``founder_shares + team_common_shares + granted_option_shares + unissued_pool_shares`` plus every existing
    series' shares, so a group left out would lower FD, and every price, without a word. Percent fields take percent
    points (``20`` is 20%). Each existing note converts the same amount under every sheet: its ``months_outstanding``
    (or its two dates) run to the one closing every sheet is taken to share.
    """

    model_config = MODEL_CONFIG

    scenario: TermSheetCompareScenario = "term_sheet_compare"
    founder_shares: ShareCount = Field(gt=0)
    team_common_shares: ShareCount = Field(ge=0)
    granted_option_shares: ShareCount = Field(ge=0)
    unissued_pool_shares: ShareCount = Field(ge=0)
    existing_series: tuple[PreferredClass, ...] = Field(default=(), max_length=MAX_EXISTING_SERIES)
    existing_instruments: tuple[Instrument, ...] = Field(default=(), max_length=MAX_EXISTING_INSTRUMENTS)
    # Refused by name when empty (``no_term_sheet_given``), not by a minimum length, whose message names no input.
    sheets: tuple[TermSheet, ...] = Field(default=(), max_length=MAX_SHEETS)
    exit_amounts: tuple[ExitAmount, ...] = Field(default=(), max_length=MAX_EXITS)
    reference_sheet: SheetNumber | None = None
    # Required, refused by name when missing: typed optional only so that a missing answer reaches its own words.
    pool_at_exit: PoolAtExit | None = None
    granted_options_at_exit: GrantedOptionsAtExit | None = None

    @property
    def unranked_series(self) -> tuple[int, ...]:
        """The existing series given no rank, each by its number from 1 (``existing series 1`` …): each is taken as
        rank 1, ``PreferredClass``'s default."""
        return tuple(
            index for index, item in enumerate(self.existing_series, start=1) if "rank" not in item.model_fields_set
        )

    def _who_is_paid_as_common(self) -> None:
        """Refuse a missing ``pool_at_exit``, and a ``granted_options_at_exit`` missing with granted options or given
        with none."""
        if self.pool_at_exit is None:
            raise ValueError(_POOL_AT_EXIT_NEEDED)
        if self.granted_option_shares > 0 and self.granted_options_at_exit is None:
            raise ValueError(_OPTIONS_AT_EXIT_NEEDED)
        if self.granted_option_shares == 0 and self.granted_options_at_exit is not None:
            raise ValueError(_OPTIONS_AT_EXIT_WITHOUT_OPTIONS)

    def _reference_names_a_sheet(self) -> None:
        """Refuse a reference sheet with one sheet, or one past the last sheet."""
        reference = self.reference_sheet
        if reference is None:
            return
        if len(self.sheets) == 1:
            raise ValueError(_REFERENCE_ALONE)
        if reference > len(self.sheets):
            raise ValueError(
                f"reference_sheet is {reference}, but only {len(self.sheets)} sheets are given: name a sheet by its "
                "number, 1 for the first"
            )

    def _existing_terms_given(self) -> None:
        """Refuse an existing series or note whose terms would be assumed."""
        for item in self.existing_series:
            if not {"preference_multiple", "participation"} <= item.model_fields_set:
                raise ValueError(_SERIES_TERMS_NEEDED)
        for item in self.existing_instruments:
            if isinstance(item, NoteTerms) and "compounding" not in item.model_fields_set:
                raise ValueError(_NOTE_COMPOUNDING_NEEDED)

    @model_validator(mode="after")
    def _comparison_can_run(self) -> TermSheetCompareInput:
        """Refuse no sheet or no exit, a missing answer on who is paid as common, a reference that names no other
        sheet, a pool percent whose basis would be assumed, existing terms that would be assumed, and capped SAFEs
        that would own the whole company."""
        if not self.sheets:
            raise ValueError(_NO_SHEET)
        if not self.exit_amounts:
            raise ValueError(_NO_EXIT)
        self._who_is_paid_as_common()
        self._reference_names_a_sheet()
        for index, sheet in enumerate(self.sheets, start=1):
            if sheet.has_target and self.granted_option_shares > 0 and sheet.target_pool_basis is None:
                raise ValueError(
                    f"sheet {index} needs target_pool_basis: the cap table has granted options, so say whether the "
                    "sheet's pool percent counts the unissued pool alone (unissued) or the granted options too "
                    "(unissued_and_granted), as the sheet words it; it is never assumed"
                )
        self._existing_terms_given()
        refuse_caps_over_whole(self.existing_instruments)
        return self


class SheetStake(BaseModel):
    """One holder group's shares after a sheet's round and its ownership (its shares over the total)."""

    model_config = MODEL_CONFIG

    group: SheetHolderGroup
    shares: EquityQuantity
    ownership: EquityQuantity


class SheetPayout(BaseModel):
    """One holder group's payout at one exit under one sheet, cents by largest remainder within the sheet."""

    model_config = MODEL_CONFIG

    group: SheetHolderGroup
    payout: EquityQuantity


class SheetClassExit(BaseModel):
    """One preferred class at one exit under one sheet: whether it converts (a tie stays) and its exact payout.

    ``label`` names the class: ``existing series 1`` … in ``existing_series`` order, ``SAFE 1`` / ``note 2`` by the
    instrument's place in ``existing_instruments``, then ``new money``.
    """

    model_config = MODEL_CONFIG

    label: str
    group: SheetHolderGroup
    converts: bool
    payout: EquityQuantity


class SheetExit(BaseModel):
    """One exit under one sheet: each group's payout (adding up to the exit to the cent), the preferences paid, and
    each preferred class's choice and payout."""

    model_config = MODEL_CONFIG

    exit_amount: EquityQuantity
    payouts: tuple[SheetPayout, ...]
    preferences_paid: EquityQuantity
    classes: tuple[SheetClassExit, ...]


class PriceCheck(BaseModel):
    """A sheet's stated price per share checked against the computed one.

    ``compared_places`` is the larger of the places the stated price is typed with and 2. ``within_rounding``: the
    computed price rounded half away from zero to those places is the stated one (the verdict ``consistent``);
    ``rounded_down``: cut down to those places it is. ``difference`` is computed - stated, shown at the larger of 6
    places and the stated price's own. ``implied_pre_money_shares`` is V / stated, ``pre_money_shares`` V / computed.
    """

    model_config = MODEL_CONFIG

    stated: EquityQuantity
    computed: EquityQuantity
    compared_places: int
    difference: EquityQuantity
    within_rounding: bool
    rounded_down: bool
    verdict: CheckVerdict
    implied_pre_money_shares: EquityQuantity
    pre_money_shares: EquityQuantity
    pre_money_shares_difference: EquityQuantity


class SheetOutcome(BaseModel):
    """One sheet worked on today's cap table.

    ``pre_money`` is V (stated, or the post-money less the investment) and ``post_money`` V + I, the headline.
    ``company_capitalization`` is YC's C (FD with no SAFE or note); ``total_shares`` T = C + new pool + new money;
    ``post_money_at_round_price`` T × price, which is V + I unless the pool is topped up after the money;
    ``effective_pre_money`` (FD - U) × price. ``pre_money_split`` is what V buys, to the cent. ``stakes`` follow the
    result's ``groups``, one row each (0 where this sheet gives a group none).
    """

    model_config = MODEL_CONFIG

    index: int
    valuation_basis: ValuationBasis
    pre_money: EquityQuantity
    post_money: EquityQuantity
    investment: EquityQuantity
    target_pool: EquityQuantity | None = None
    target_pool_basis: TargetPoolBasis | None = None
    pool_timing: PoolTiming | None = None
    price_per_share: EquityQuantity
    company_capitalization: EquityQuantity
    new_pool_shares: EquityQuantity
    investor_shares: EquityQuantity
    total_shares: EquityQuantity
    post_money_at_round_price: EquityQuantity
    effective_pre_money: EquityQuantity
    pre_money_split: tuple[DealMoneyLine, ...]
    conversions: tuple[ConversionRow, ...]
    stakes: tuple[SheetStake, ...]
    price_check: PriceCheck | None = None
    exits: tuple[SheetExit, ...]
    flags: tuple[TermSheetFlag, ...]


class GroupDifference(BaseModel):
    """One holder group's figure under a sheet less the reference sheet's, worked exactly and rounded once."""

    model_config = MODEL_CONFIG

    group: SheetHolderGroup
    difference: EquityQuantity


class ExitDifference(BaseModel):
    """One exit's payouts, a sheet less the reference sheet, group by group."""

    model_config = MODEL_CONFIG

    exit_amount: EquityQuantity
    payouts: tuple[GroupDifference, ...]


class SheetDifference(BaseModel):
    """Sheet ``index`` less sheet ``reference``, each figure worked exactly and rounded once.

    Payouts are compared only between sheets that raise the same amount (``payouts_compared``); otherwise ``exits`` is
    empty and ``not_compared_reason`` says why, while the price, valuation and ownership differences are still shown.
    """

    model_config = MODEL_CONFIG

    index: int
    reference: int
    pre_money: EquityQuantity
    price_per_share: EquityQuantity
    effective_pre_money: EquityQuantity
    post_money: EquityQuantity
    investment: EquityQuantity
    ownership: tuple[GroupDifference, ...]
    payouts_compared: bool
    exits: tuple[ExitDifference, ...] = ()
    not_compared_reason: NotComparedReason | None = None


class SummaryPayout(BaseModel):
    """The founders' payout at one exit under one sheet: a copy of that exit's founders row."""

    model_config = MODEL_CONFIG

    exit_amount: EquityQuantity
    payout: EquityQuantity


class SheetSummary(BaseModel):
    """One sheet in short: its price, its effective pre-money, the founders' ownership and the founders' payout at
    each exit, each a copy of a full row of its ``SheetOutcome``."""

    model_config = MODEL_CONFIG

    index: int
    price_per_share: EquityQuantity
    effective_pre_money: EquityQuantity
    founders_ownership: EquityQuantity
    founders_payouts: tuple[SummaryPayout, ...]


class TermSheetSummary(BaseModel):
    """The comparison in short, one entry per sheet in the founder's order."""

    model_config = MODEL_CONFIG

    sheets: tuple[SheetSummary, ...]


class TermSheetCompareResult(BaseModel):
    """The sheets worked side by side: the summary, today's FD, the groups shown, each sheet's outcome in the
    founder's order, the differences against the reference sheet (none without one), the flags and the assumptions.

    ``summary`` comes first, so a reader meets the short answer before the detail; every value in it is a copy of a
    full row's. Nothing is ranked or sorted, and nothing says which sheet to sign.
    """

    model_config = MODEL_CONFIG

    scenario: TermSheetCompareScenario = "term_sheet_compare"
    summary: TermSheetSummary
    inputs: TermSheetCompareInput
    fully_diluted_shares: EquityQuantity
    groups: tuple[SheetHolderGroup, ...]
    sheets: tuple[SheetOutcome, ...]
    reference_sheet: int | None = None
    differences: tuple[SheetDifference, ...] = ()
    flags: tuple[TermSheetFlag, ...]
    assumptions: tuple[EquityAssumption, ...]
