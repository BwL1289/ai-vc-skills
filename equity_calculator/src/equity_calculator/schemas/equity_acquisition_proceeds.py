"""Pydantic models of what each holder group takes home from an acquisition LOI (``equity_calculator
acquisition_proceeds``).

A founder holding an acquisition letter of intent sees a headline price. The price is taken apart into the debt repaid
at close, the transaction fees, any carve-out paid out of the price, any earn-out the headline already counts and the
escrow or holdback; what is left is the closing cash the holders share. Each holder group (the founders, the other
common holders, each preferred series and each option line cashed out at close) is then paid at four points: at close,
with the escrow released and none of the earn-out earned, with the founder's own part of the earn-out earned (only when
the founder gives one; the calculator never picks it) and with all of it earned. Each point re-applies the charter's
waterfall to the whole amount paid by then (the NVCA model charter's rule for contingent consideration); the escrow
convention (``escrow_allocation``) is the founder's word from their charter and merger agreement, never assumed.

Like ``equity_instrument_compare``, this module reuses other scenarios' models (``equity_waterfall``'s class,
``equity_vesting``'s moneyness words and ``equity_round``'s instrument bound), which import only ``equity_common``, so
there is no cycle. ``equity_calculator.acquisition_proceeds`` works it; the arithmetic and each convention's source are
in ``README.md``. It never says whether to sign.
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
    ShareCount,
    round_half_away_whole,
)
from equity_calculator.schemas.equity_round import MAX_INSTRUMENTS
from equity_calculator.schemas.equity_vesting import Moneyness
from equity_calculator.schemas.equity_waterfall import MAX_CLASSES, PreferredClass
from pydantic import BaseModel, Field, model_validator

__all__ = [
    "MAX_ESCROW_MONTHS",
    "MAX_OPTION_LINES",
    "MAX_SERIES",
    "AcquisitionFlag",
    "AcquisitionPoint",
    "AcquisitionProceedsInput",
    "AcquisitionProceedsResult",
    "AcquisitionScenario",
    "AcquisitionSummary",
    "CarveOutSource",
    "ConsiderationForm",
    "EarnOutBasis",
    "EscrowAllocation",
    "HolderKind",
    "HolderProceeds",
    "OptionLine",
    "OptionTreatment",
    "PointResult",
    "PriceUses",
]

AcquisitionScenario = Literal["acquisition_proceeds"]
# How the escrow is shared, as the charter and the merger agreement say (the NVCA model charter's two brackets):
# ``contingent_consideration``: the escrow is paid out after the closing cash, so the preferences come out of the
# closing cash first; ``pro_rata_withheld``: the escrow is split with the closing proceeds and withheld from every
# holder in proportion.
EscrowAllocation = Literal["contingent_consideration", "pro_rata_withheld"]
# Whether the LOI's headline price already counts the earn-out: on top of it, or inside it.
EarnOutBasis = Literal["on_top_of_price", "inside_price"]
# A carve-out paid out of the price before any holder, or by the buyer beyond the price.
CarveOutSource = Literal["from_price", "on_top"]
# A label for what the price is paid in; stock or mixed raises ``stock_consideration``.
ConsiderationForm = Literal["cash", "stock", "mixed"]
# A label for how the option lines are settled; under this calculator's reading both pay the same dollars.
OptionTreatment = Literal["cash_out", "net_exercise"]
# The points each holder is paid at, in order.
AcquisitionPoint = Literal["at_close", "none_earned", "part_earned", "at_most"]
# The holder groups, in the order the result lists them.
HolderKind = Literal["founders", "other_common", "series", "option_line"]
# Facts the result turns up. They never change a number and never say whether to sign; their plain words are in
# ``equity_calculator.layout_acquisition_proceeds``. ``nothing_paid_at_close``: the closing cash is 0, so every dollar
# depends on the escrow or the earn-out. ``common_paid_nothing_at_close`` / ``common_paid_nothing_at_most``: the
# founders take nothing at close (with closing cash to share) or even at most. ``escrow_borne_below_paid_preferences``:
# under contingent consideration a series is paid its whole preference at close and bears none of the escrow.
# ``escrow_convention_changes_payouts``: some holder's at-close payout differs under the other convention.
# ``conversion_changes_between_points``: a series stays at one point and converts at another.
# ``options_not_in_the_money_at_close`` / ``..._at_most``: an option line takes nothing there.
# ``partial_earn_out_not_given``: an earn-out with no part the founder expects. ``headline_counts_earn_out``: the
# headline includes an earn-out. ``carve_out_comes_from_price`` / ``carve_out_paid_by_buyer``: where a carve-out is paid
# from. ``stock_consideration``: some of the price is in the buyer's stock. ``no_series_given`` /
# ``no_option_lines_given``: an empty list, flagged so a left-out series or option line shows.
AcquisitionFlag = Literal[
    "nothing_paid_at_close",
    "common_paid_nothing_at_close",
    "common_paid_nothing_at_most",
    "escrow_borne_below_paid_preferences",
    "escrow_convention_changes_payouts",
    "conversion_changes_between_points",
    "options_not_in_the_money_at_close",
    "options_not_in_the_money_at_most",
    "partial_earn_out_not_given",
    "headline_counts_earn_out",
    "carve_out_comes_from_price",
    "carve_out_paid_by_buyer",
    "stock_consideration",
    "no_series_given",
    "no_option_lines_given",
]

# At most 12 series (the waterfall's own cap) and 10 option lines: a whole result then runs at most 6 waterfalls, each
# scanning the option lines inside the convert-or-stay search, in well under a second. An escrow runs at most 120
# months (the pool plan's month cap).
MAX_SERIES = MAX_CLASSES
MAX_OPTION_LINES = 10
MAX_ESCROW_MONTHS = 120

# strict: a month or a count is a real int; "12", 12.0 or True is refused, never read as one.
EscrowMonths = Annotated[int, Field(strict=True, ge=1, le=MAX_ESCROW_MONTHS)]
EarnOutPercent = Annotated[BoundedDecimal, Field(gt=0, lt=WHOLE_PERCENT)]
# A count of SAFEs and notes, not of shares.
InstrumentCount = Annotated[int, Field(strict=True, ge=0, le=MAX_INSTRUMENTS)]

_DECIMAL_BASE = 10
_FIRST_SERIES = 1
_RANK = "rank"
_SERIES_TERMS = frozenset({"preference_multiple", "participation"})


def _dollars(value: Decimal) -> str:
    """An input amount as typed, with a dollar sign and thousands separators."""
    return f"${value:,f}"


def _places(value: Decimal) -> int:
    """The decimal places ``value`` is typed with (0 for a whole number)."""
    exponent = value.as_tuple().exponent
    return max(0, -exponent) if isinstance(exponent, int) else 0


def _sum_dollars(values: Sequence[Decimal]) -> str:
    """The exact sum of ``values`` at the most places any is typed with (a sum of finite decimals is one, so this is
    exact), with a dollar sign and thousands separators; no step reads the decimal context."""
    places = max(_places(value) for value in values)
    total = sum((Fraction(value) for value in values), Fraction(0))
    scaled = round_half_away_whole(total * _DECIMAL_BASE**places)
    return f"${Decimal(f'{scaled}E-{places}'):,f}"


class OptionLine(BaseModel):
    """One line of options that take part at close (vested or accelerated): how many, and their exercise price."""

    model_config = MODEL_CONFIG

    shares: ShareCount = Field(gt=0)
    # A share with no strike is common: put it in other_common_shares.
    strike_price: BoundedDecimal = Field(gt=0)


class AcquisitionProceedsInput(BaseModel):
    """An acquisition LOI's terms and the founder's cap table, each as the founder gives it.

    ``headline_price`` (H) is the LOI's price, escrow and holdback included, taken as the price before the debt given
    here comes off (an LOI price already net of debt is given with ``debt_repaid_at_close`` 0); cash the company holds
    at close is not added. ``debt_repaid_at_close`` (D), ``transaction_fees`` (F) and ``escrow_amount`` (X) are
    dollars, 0 for none. ``escrow_months`` is a label; ``escrow_allocation`` is the founder's word, required with an
    escrow. ``earn_out_max`` (E) is the most the earn-out pays, with ``earn_out_basis`` (whether H counts it) and the
    founder's own expected part as a percent or in dollars. ``carve_out_amount`` (C) comes with ``carve_out_source``.
    The cap table: ``founder_shares``, ``other_common_shares``, ``series`` (the waterfall's preferred classes, each
    stating its own terms) and ``options`` (lines cashed out at close); ``outstanding_safes_and_notes`` above 0 is
    refused.
    """

    model_config = MODEL_CONFIG

    scenario: AcquisitionScenario = "acquisition_proceeds"
    headline_price: BoundedDecimal = Field(gt=0)
    debt_repaid_at_close: BoundedDecimal = Field(ge=0)
    transaction_fees: BoundedDecimal = Field(ge=0)
    escrow_amount: BoundedDecimal = Field(ge=0)
    escrow_months: EscrowMonths | None = None
    escrow_allocation: EscrowAllocation | None = None
    earn_out_max: BoundedDecimal | None = Field(default=None, gt=0)
    earn_out_basis: EarnOutBasis | None = None
    earn_out_partial_percent: EarnOutPercent | None = None
    earn_out_partial_amount: BoundedDecimal | None = Field(default=None, gt=0)
    carve_out_amount: BoundedDecimal | None = Field(default=None, gt=0)
    carve_out_source: CarveOutSource | None = None
    consideration_form: ConsiderationForm | None = None
    founder_shares: ShareCount = Field(gt=0)
    other_common_shares: ShareCount = Field(ge=0)
    series: tuple[PreferredClass, ...] = Field(default=(), max_length=MAX_SERIES)
    options: tuple[OptionLine, ...] = Field(default=(), max_length=MAX_OPTION_LINES)
    option_treatment: OptionTreatment | None = None
    outstanding_safes_and_notes: InstrumentCount

    @property
    def carve_out_from_price(self) -> Decimal:
        """C_p: the carve-out when it is paid out of the price, else 0."""
        if self.carve_out_source == "from_price" and self.carve_out_amount is not None:
            return self.carve_out_amount
        return Decimal(0)

    @property
    def earn_out_inside_price(self) -> Decimal:
        """E_in: the earn-out when the headline counts it, else 0."""
        if self.earn_out_basis == "inside_price" and self.earn_out_max is not None:
            return self.earn_out_max
        return Decimal(0)

    @property
    def earn_out_on_top(self) -> Decimal:
        """E_top: the earn-out when it is paid on top of the headline, else 0."""
        if self.earn_out_basis == "on_top_of_price" and self.earn_out_max is not None:
            return self.earn_out_max
        return Decimal(0)

    @model_validator(mode="after")
    def _terms_that_fit(self) -> AcquisitionProceedsInput:
        """Refuse outstanding SAFEs or notes, deductions above the price, a missing or stray companion field, a series
        whose terms or rank would be assumed, and an LOI that leaves the holders nothing."""
        self._refuse_instruments_and_debt()
        self._refuse_stray_or_missing_terms()
        self._refuse_assumed_series_terms()
        self._refuse_deductions()
        return self

    def _net_of_debt_hint(self) -> str:
        if self.debt_repaid_at_close > 0:
            return ", or whether its price is already net of debt: then give debt_repaid_at_close 0"
        return ""

    def _refuse_instruments_and_debt(self) -> None:
        """Outstanding SAFEs or notes, and debt plus fees above the price."""
        count = self.outstanding_safes_and_notes
        if count > 0:
            raise ValueError(
                f"safes_or_notes_outstanding: {count} SAFE(s) or note(s) are still outstanding; what each is paid at a "
                "sale is in its own terms (a cash-out amount, or conversion at its cap), which this scenario does not "
                "take, so it cannot show what the holders take; what each is owed at this sale is a question for the "
                "company's lawyer"
            )
        # Compared as exact fractions: a Decimal sum would round in the decimal context.
        if Fraction(self.debt_repaid_at_close) + Fraction(self.transaction_fees) > Fraction(self.headline_price):
            raise ValueError(
                "debt_and_fees_exceed_price: debt_repaid_at_close plus transaction_fees "
                f"({_sum_dollars((self.debt_repaid_at_close, self.transaction_fees))}) is more than headline_price "
                f"({_dollars(self.headline_price)}): nothing is left for the holders; check the LOI's figures"
                f"{self._net_of_debt_hint()}"
            )

    def _refuse_stray_or_missing_terms(self) -> None:
        """A companion field missing or given alone (escrow, earn-out, carve-out, option treatment), and an earn-out
        part given twice or not below the maximum."""
        escrow = self.escrow_amount > 0
        if self.escrow_months is not None and not escrow:
            raise ValueError("escrow_months goes with an escrow_amount above 0")
        if escrow and self.escrow_allocation is None:
            raise ValueError(
                "escrow_allocation_missing: give escrow_allocation, contingent_consideration (the escrow is paid out "
                "after the closing cash, so the preferences come out of the closing cash first) or pro_rata_withheld "
                "(every holder's closing cash is cut in proportion), as the charter and the merger agreement say; it "
                "changes who bears the escrow and is never assumed"
            )
        if self.escrow_allocation is not None and not escrow:
            raise ValueError("escrow_allocation goes with an escrow_amount above 0")
        if self.earn_out_max is not None and self.earn_out_basis is None:
            raise ValueError(
                "earn_out_basis_missing: give earn_out_basis, on_top_of_price or inside_price: whether the LOI's "
                "headline price already counts the earn-out; it is never assumed"
            )
        if self.earn_out_basis is not None and self.earn_out_max is None:
            raise ValueError("earn_out_basis goes with earn_out_max")
        percent, amount = self.earn_out_partial_percent, self.earn_out_partial_amount
        if self.earn_out_max is None and (percent is not None or amount is not None):
            field = "earn_out_partial_percent" if percent is not None else "earn_out_partial_amount"
            raise ValueError(f"{field} goes with earn_out_max: there is no earn-out to earn part of")
        if percent is not None and amount is not None:
            raise ValueError(
                "give earn_out_partial_percent or earn_out_partial_amount, not both: the founder's own expectation is "
                "one figure"
            )
        if amount is not None and self.earn_out_max is not None and amount >= self.earn_out_max:
            raise ValueError(
                f"earn_out_partial_amount_not_below_max: earn_out_partial_amount ({_dollars(amount)}) is not below "
                f"earn_out_max ({_dollars(self.earn_out_max)}): the at-most column already shows all of the earn-out, "
                "so give a part below it"
            )
        if self.carve_out_amount is not None and self.carve_out_source is None:
            raise ValueError(
                "carve_out_source_missing: give carve_out_source, from_price (paid out of the price before any "
                "holder) or on_top (paid by the buyer in addition to the price); it is never assumed"
            )
        if self.carve_out_source is not None and self.carve_out_amount is None:
            raise ValueError("carve_out_source goes with carve_out_amount")
        if self.option_treatment is not None and not self.options:
            raise ValueError("option_treatment goes with options")

    def _refuse_assumed_series_terms(self) -> None:
        """Each series states its own preference and participation, and its rank when more than one."""
        for number, item in enumerate(self.series, start=_FIRST_SERIES):
            if not _SERIES_TERMS <= item.model_fields_set:
                raise ValueError(
                    f"series #{number} gives preference_multiple and participation (its own terms, from the founder): "
                    "they are never assumed"
                )
        if len(self.series) > 1:
            for number, item in enumerate(self.series, start=_FIRST_SERIES):
                if _RANK not in item.model_fields_set:
                    raise ValueError(
                        f"series_rank_missing: series #{number} gives no rank; when more than one is given, each needs "
                        "its rank from the charter (1 is paid first, equal ranks are paid side by side): seniority is "
                        "never assumed"
                    )

    def _refuse_deductions(self) -> None:
        """What comes out of the price at close fits inside it, and the holders share something."""
        carve_out, earn_out_in = self.carve_out_from_price, self.earn_out_inside_price
        deductions = [self.debt_repaid_at_close, self.transaction_fees, self.escrow_amount]
        parts = [
            f"debt {_dollars(self.debt_repaid_at_close)}",
            f"fees {_dollars(self.transaction_fees)}",
            f"escrow {_dollars(self.escrow_amount)}",
        ]
        if carve_out > 0:
            deductions.append(carve_out)
            parts.append(f"carve-out {_dollars(carve_out)}")
        if earn_out_in > 0:
            deductions.append(earn_out_in)
            parts.append(f"earn-out inside the price {_dollars(earn_out_in)}")
        if sum((Fraction(value) for value in deductions), Fraction(0)) > Fraction(self.headline_price):
            raise ValueError(
                f"deductions_exceed_price: the amounts taken from headline_price at close ({', '.join(parts)}) add up "
                f"to {_sum_dollars(deductions)}, more than the price {_dollars(self.headline_price)}; check the LOI's "
                f"figures{self._net_of_debt_hint()}"
            )
        taken = (self.debt_repaid_at_close, self.transaction_fees, carve_out)
        most = Fraction(self.headline_price) - sum(map(Fraction, taken), Fraction(0)) + Fraction(self.earn_out_on_top)
        if most == 0:
            carve_out_words = " and carve-out" if carve_out > 0 else ""
            raise ValueError(
                f"nothing_for_holders: after the debt, fees{carve_out_words} the holders share nothing at close or "
                "later: check the LOI's figures"
            )


class PriceUses(BaseModel):
    """How the headline price is used: what comes out of it at close, the closing cash, and the most it can reach."""

    model_config = MODEL_CONFIG

    headline_price: EquityQuantity
    debt_repaid_at_close: EquityQuantity
    transaction_fees: EquityQuantity
    carve_out_from_price: EquityQuantity
    earn_out_inside_price: EquityQuantity
    escrow_held: EquityQuantity
    # N = H - D - F - C_p - E_in - X: what the holders share at close.
    closing_cash: EquityQuantity
    earn_out_max: EquityQuantity
    # S_most = N + X + E: what the holders share with the escrow released and the whole earn-out earned.
    net_proceeds_at_most: EquityQuantity
    # H + E_top: the most the price can reach, the headline plus any earn-out on top of it.
    most_price: EquityQuantity
    # H - E_in: the headline without an earn-out it counts (the headline itself when it counts none).
    price_less_earn_out_inside: EquityQuantity
    carve_out_on_top: EquityQuantity


class PointResult(BaseModel):
    """One point: the amount the holders share, the waterfall run behind it and that run's choices and prices.

    At the pro-rata close the run behind the point is the escrow-released one (``waterfall_amount`` S_none), its
    payouts scaled by ``pro_rata_factor`` (closing cash / (closing cash + escrow)): ``common_per_share`` is that run's
    per-share part, before the escrow is withheld (options are in or out of the money on it), and
    ``common_per_share_paid`` what each common share is paid.
    """

    model_config = MODEL_CONFIG

    point: AcquisitionPoint
    escrow_released: bool
    earn_out_percent: EquityQuantity
    amount_shared: EquityQuantity
    waterfall_amount: EquityQuantity
    pro_rata_factor: EquityQuantity
    common_per_share: EquityQuantity
    common_per_share_paid: EquityQuantity
    preferences_paid: EquityQuantity
    series_converts: tuple[bool, ...]
    # Each series that stays in this point's run and is paid its whole preference, above 0 (at the pro-rata close the
    # payouts are scaled, so a series is paid in full there only as the scaled figure shows).
    series_preferences_paid_in_full: tuple[bool, ...]
    option_lines_moneyness: tuple[Moneyness, ...]
    passes: int
    total: EquityQuantity


class HolderProceeds(BaseModel):
    """One holder group across the points: its payouts, what is at risk, and (where given) the other convention's
    at-close payout and what a carve-out from the price costs it."""

    model_config = MODEL_CONFIG

    holder: HolderKind
    # From 1 for a series or an option line, in the order given; None for the founders and the other common.
    index: int | None
    shares: EquityQuantity
    strike_price: EquityQuantity | None
    at_close: EquityQuantity
    none_earned: EquityQuantity
    part_earned: EquityQuantity | None
    at_most: EquityQuantity
    escrow_at_risk: EquityQuantity
    earn_out_at_stake: EquityQuantity
    earned_at_percent: EquityQuantity | None
    at_close_other_convention: EquityQuantity | None
    carve_out_cost_at_close: EquityQuantity | None
    carve_out_cost_at_most: EquityQuantity | None
    per_share_at_close: EquityQuantity
    per_share_at_most: EquityQuantity


class AcquisitionSummary(BaseModel):
    """The short answer, first in the report and the JSON: copies of the founders' row and the uses, never worked
    again."""

    model_config = MODEL_CONFIG

    headline_price: EquityQuantity
    closing_cash: EquityQuantity
    founders_at_close: EquityQuantity
    founders_none_earned: EquityQuantity
    founders_part_earned: EquityQuantity | None
    founders_at_most: EquityQuantity
    # The founders at close over the headline, and at most over the most the price can reach (never above 100%).
    founders_share_of_headline_at_close: EquityQuantity
    founders_share_of_most_price: EquityQuantity
    founders_at_close_other_convention: EquityQuantity | None
    escrow_allocation: EscrowAllocation | None


class AcquisitionProceedsResult(BaseModel):
    """What each holder group takes home from the LOI at each point, how the price is used, flags and assumptions."""

    model_config = MODEL_CONFIG

    scenario: AcquisitionScenario = "acquisition_proceeds"
    summary: AcquisitionSummary
    inputs: AcquisitionProceedsInput
    uses: PriceUses
    holders: tuple[HolderProceeds, ...]
    points: tuple[PointResult, ...]
    carve_out_paid: EquityQuantity | None
    flags: tuple[AcquisitionFlag, ...]
    assumptions: tuple[EquityAssumption, ...]
