"""What each holder group takes home from an acquisition LOI: at close, with the escrow released, at the founder's own
part of the earn-out and at most, each point the charter's waterfall re-applied to everything paid by then.

With H the headline, D the debt repaid at close, F the fees, C_p a carve-out paid out of the price, E_in an earn-out the
headline counts, X the escrow and E the earn-out's most, the closing cash is N = H - D - F - C_p - E_in - X and the
points share S_close = N, S_none = N + X, S_part = N + X + qE (q the founder's own part, only when given) and
S_most = N + X + E. Under contingent consideration each point's payouts are the waterfall W(S) of its own amount; under
pro_rata_withheld the at-close payouts are W(S_none) × S_close / S_none, every holder bearing the escrow in proportion
(NVCA model charter, "Allocation of Escrow and Contingent Consideration"). The later points are the same either way.

W(S) is the waterfall scenario's own split (``waterfall.split_exit``) with the option lines cashed out at the spread:
the lines are brought in cheapest first while a line's strike is below the common's per-share part, each adding its
shares to the takers and its aggregate strike to the amount, so the per-share part p solves the water-filling with the
strikes added back; each line in the money takes shares × (p - strike). The convert-or-stay search is the waterfall's
own (start with none converting, visit the series in order, each converts exactly when that pays it strictly more,
stop after a pass that changes nothing, at most k + 1 passes) over that split: a private copy of
``waterfall.conversion_profile``, since that function calls ``split_exit`` itself. A result runs at most 6 waterfalls
(runs are kept by amount): one per point, one for the other convention's at-close payouts and two for what a carve-out
from the price costs each holder. Every amount is an exact ``Fraction``; each point's payouts are split to the cent by
largest remainder (``exact.money_split``) and every other money figure is rounded once.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import get_args

from equity_calculator.assumptions_acquisition_proceeds import acquisition_proceeds_assumptions
from equity_calculator.errors import EquityComputeError, NoConversionEquilibrium
from equity_calculator.exact import (
    ONE,
    ZERO,
    fraction,
    from_percent,
    given_price,
    money_split,
    price_quantity,
    quantity,
)
from equity_calculator.schemas.equity_acquisition_proceeds import (
    AcquisitionFlag,
    AcquisitionPoint,
    AcquisitionProceedsInput,
    AcquisitionProceedsResult,
    AcquisitionSummary,
    HolderKind,
    HolderProceeds,
    PointResult,
    PriceUses,
)
from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_vesting import Moneyness
from equity_calculator.schemas.equity_waterfall import PreferredClass
from equity_calculator.waterfall import Split, default_pass_limit, split_exit

__all__ = [
    "POINT_NAMES",
    "OptionsExitShape",
    "ProceedsFellBetweenPoints",
    "WaterfallRun",
    "compute_acquisition_proceeds",
    "conversion_search",
    "escrow_bearers",
    "escrow_held_series",
    "holder_name",
    "options_split",
    "options_waterfall",
]

# Series and option lines are numbered from 1, in the order given; passes are counted from 1.
_INDEX_START = 1
_FIRST_PASS = 1
# The holders' fixed order in every payout vector: the founders, the other common, each series, each option line.
_FOUNDERS = 0
_OTHER_COMMON = 1
_FIRST_SERIES_SLOT = 2
_POINT_ORDER: tuple[AcquisitionPoint, ...] = get_args(AcquisitionPoint)
# Each point in words, for a refusal and the report.
POINT_NAMES: dict[AcquisitionPoint, str] = {
    "at_close": "at close",
    "none_earned": "escrow released, none earned",
    "part_earned": "the founder's part of the earn-out earned",
    "at_most": "at most",
}
_HOLDER_WORDS: dict[HolderKind, str] = {
    "founders": "founders",
    "other_common": "other common",
    "series": "series",
    "option_line": "option line",
}


class ProceedsFellBetweenPoints(EquityComputeError):
    """The convert-or-stay choices at two points would show a holder paid less as more of the price is paid."""


@dataclass(frozen=True)
class OptionsExitShape:
    """One amount split among the common, the preferred series and the option lines: what ``waterfall.ExitTerms``
    reads, plus each option line as (shares, strike), in the order given."""

    exit_amount: Fraction
    common_shares: Fraction
    classes: tuple[PreferredClass, ...]
    options: tuple[tuple[Fraction, Fraction], ...]


@dataclass(frozen=True)
class _Augmented:
    """The waterfall's terms with the in-the-money lines' shares and strikes added: what ``split_exit`` reads."""

    exit_amount: Fraction
    common_shares: Fraction
    classes: tuple[PreferredClass, ...]


@dataclass(frozen=True)
class _Scan:
    """One profile's split with the option lines brought in: the last waterfall and the lines it brought in."""

    split: Split
    inside: frozenset[int]


@dataclass(frozen=True)
class WaterfallRun:
    """W(S) for one amount: every holder's exact payout in the fixed order (founders, other common, each series, each
    option line), the common's per-share part, each series' choice and preference paid, and each line's moneyness."""

    amount: Fraction
    payouts: tuple[Fraction, ...]
    price: Fraction
    converts: tuple[bool, ...]
    passes: int
    preferences_paid: Fraction
    moneyness: tuple[Moneyness, ...]


def _scan(shape: OptionsExitShape, converts: Sequence[bool]) -> _Scan:
    """The waterfall for one profile with the option lines brought in cheapest first (ties in the order given) while a
    line's strike is below the common's per-share part, each adding its shares to the takers and its strike to the
    amount."""
    order = sorted(range(len(shape.options)), key=lambda index: (shape.options[index][1], index))
    strikes = ZERO
    option_shares = ZERO
    split = split_exit(_Augmented(shape.exit_amount, shape.common_shares, shape.classes), converts)
    inside: set[int] = set()
    for index in order:
        shares, strike = shape.options[index]
        if strike >= split.price:
            break
        strikes += shares * strike
        option_shares += shares
        inside.add(index)
        augmented = _Augmented(shape.exit_amount + strikes, shape.common_shares + option_shares, shape.classes)
        split = split_exit(augmented, converts)
    return _Scan(split, frozenset(inside))


def options_split(shape: OptionsExitShape, converts: Sequence[bool]) -> Split:
    """The options-aware waterfall for one profile: the last ``split_exit`` of the scan, whose ``payout(i)`` is series
    i's payout and whose ``price`` is the common's per-share part (its ``common`` counts the option shares at the full
    price, so it is never read)."""
    return _scan(shape, converts).split


def _flipped(converts: Sequence[bool], index: int, choice: bool) -> list[bool]:
    profile = list(converts)
    profile[index] = choice
    return profile


def _converting_pays_more(shape: OptionsExitShape, converts: Sequence[bool], index: int) -> bool:
    """True when series ``index`` takes strictly more converting than staying, the others' choices held fixed."""
    stays = options_split(shape, _flipped(converts, index, False)).payout(index)
    converted = options_split(shape, _flipped(converts, index, True)).payout(index)
    return converted > stays


def conversion_search(shape: OptionsExitShape, pass_limit: int) -> tuple[tuple[bool, ...], int]:
    """A profile no series wants to leave over the options-aware split, and the passes it took (at most
    ``pass_limit``): the waterfall's own search. Raises ``NoConversionEquilibrium`` with the waterfall's message."""
    count = len(shape.classes)
    converts = [False] * count
    for passes in range(_FIRST_PASS, pass_limit + 1):
        changed = False
        for index in range(count):
            choice = _converting_pays_more(shape, converts, index)
            if choice != converts[index]:
                converts[index] = choice
                changed = True
        if not changed:
            return tuple(converts), passes

    raise NoConversionEquilibrium(
        f"no stable choice of which preferred classes convert was found in {pass_limit} passes (the search starts "
        "with none converting and lets each class in turn convert when that pays it strictly more); these terms may "
        "have no such choice"
    )


def _moneyness(strike: Fraction, price: Fraction) -> Moneyness:
    if strike < price:
        return "in_the_money"
    return "at_the_money" if strike == price else "underwater"


def options_waterfall(amount: Fraction, inputs: AcquisitionProceedsInput) -> WaterfallRun:
    """W(``amount``): the stable profile over the options-aware split and every holder's exact payout under it."""
    founders, other = Fraction(inputs.founder_shares), Fraction(inputs.other_common_shares)
    options = tuple((Fraction(line.shares), fraction(line.strike_price)) for line in inputs.options)
    shape = OptionsExitShape(amount, founders + other, inputs.series, options)
    converts, passes = conversion_search(shape, default_pass_limit(shape))
    scan = _scan(shape, converts)
    price = scan.split.price
    series = tuple(scan.split.payout(index) for index in range(len(inputs.series)))
    lines = tuple(
        shares * (price - strike) if index in scan.inside else ZERO for index, (shares, strike) in enumerate(options)
    )
    return WaterfallRun(
        amount=amount,
        payouts=(founders * price, other * price, *series, *lines),
        price=price,
        converts=converts,
        passes=passes,
        preferences_paid=sum(scan.split.paid, ZERO),
        moneyness=tuple(_moneyness(strike, price) for _, strike in options),
    )


@dataclass(frozen=True)
class _Terms:
    """The LOI's amounts as exact fractions, and the founder's part of the earn-out as a share of it (or None)."""

    headline: Fraction
    debt: Fraction
    fees: Fraction
    escrow: Fraction
    earn_out: Fraction
    carve_out: Fraction
    carve_out_from_price: Fraction
    earn_out_inside: Fraction
    earn_out_on_top: Fraction
    part: Fraction | None

    @property
    def closing_cash(self) -> Fraction:
        """N = H - D - F - C_p - E_in - X."""
        return self.headline - self.debt - self.fees - self.carve_out_from_price - self.earn_out_inside - self.escrow


def _terms(inputs: AcquisitionProceedsInput) -> _Terms:
    earn_out = ZERO if inputs.earn_out_max is None else fraction(inputs.earn_out_max)
    part = None
    if inputs.earn_out_partial_percent is not None:
        part = from_percent(inputs.earn_out_partial_percent)
    elif inputs.earn_out_partial_amount is not None:
        part = fraction(inputs.earn_out_partial_amount) / earn_out
    return _Terms(
        headline=fraction(inputs.headline_price),
        debt=fraction(inputs.debt_repaid_at_close),
        fees=fraction(inputs.transaction_fees),
        escrow=fraction(inputs.escrow_amount),
        earn_out=earn_out,
        carve_out=ZERO if inputs.carve_out_amount is None else fraction(inputs.carve_out_amount),
        carve_out_from_price=fraction(inputs.carve_out_from_price),
        earn_out_inside=fraction(inputs.earn_out_inside_price),
        earn_out_on_top=fraction(inputs.earn_out_on_top),
        part=part,
    )


class _Runs:
    """W(S) kept by amount, so two points with the same amount share one run."""

    def __init__(self, inputs: AcquisitionProceedsInput) -> None:
        self._inputs = inputs
        self._kept: dict[Fraction, WaterfallRun] = {}

    def at(self, amount: Fraction) -> WaterfallRun:
        if amount not in self._kept:
            self._kept[amount] = options_waterfall(amount, self._inputs)
        return self._kept[amount]


def _scaled(values: Sequence[Fraction], factor: Fraction) -> tuple[Fraction, ...]:
    return tuple(value * factor for value in values)


def _minus(left: Sequence[Fraction], right: Sequence[Fraction]) -> tuple[Fraction, ...]:
    return tuple(a - b for a, b in zip(left, right, strict=True))


@dataclass(frozen=True)
class _Point:
    """One point worked: its amount, the run behind it, the factor its payouts were scaled by, and the payouts."""

    point: AcquisitionPoint
    amount: Fraction
    run: WaterfallRun
    factor: Fraction
    payouts: tuple[Fraction, ...]


@dataclass(frozen=True)
class _Slot:
    """One holder row: its kind, number (from 1 for a series or a line), shares, strike and slot in the payouts."""

    kind: HolderKind
    index: int | None
    shares: Fraction
    strike: EquityQuantity | None
    slot: int


def _slots(inputs: AcquisitionProceedsInput) -> list[_Slot]:
    """The holder rows present: the founders, the other common (left out with no shares), each series, each line."""
    slots = [_Slot("founders", None, Fraction(inputs.founder_shares), None, _FOUNDERS)]
    if inputs.other_common_shares > 0:
        slots.append(_Slot("other_common", None, Fraction(inputs.other_common_shares), None, _OTHER_COMMON))
    for number, item in enumerate(inputs.series, start=_INDEX_START):
        slots.append(_Slot("series", number, Fraction(item.shares), None, _FIRST_SERIES_SLOT + number - _INDEX_START))
    first_line = _FIRST_SERIES_SLOT + len(inputs.series)
    for number, line in enumerate(inputs.options, start=_INDEX_START):
        slot = first_line + number - _INDEX_START
        slots.append(_Slot("option_line", number, Fraction(line.shares), given_price(line.strike_price), slot))
    return slots


def holder_name(kind: HolderKind, index: int | None) -> str:
    """A holder row as the report names it: founders, other common, series 2, option line 1."""
    words = _HOLDER_WORDS[kind]
    return words if index is None else f"{words} {index}"


def _points(inputs: AcquisitionProceedsInput, terms: _Terms, runs: _Runs) -> list[_Point]:
    """The 3 or 4 points, each with its payouts under the convention given."""
    closing = terms.closing_cash
    amounts: dict[AcquisitionPoint, Fraction] = {"at_close": closing, "none_earned": closing + terms.escrow}
    if terms.part is not None:
        amounts["part_earned"] = closing + terms.escrow + terms.part * terms.earn_out
    amounts["at_most"] = closing + terms.escrow + terms.earn_out
    points = []
    for point, amount in amounts.items():
        if point == "at_close" and inputs.escrow_allocation == "pro_rata_withheld":
            run = runs.at(amounts["none_earned"])
            factor = amount / amounts["none_earned"]
            points.append(_Point(point, amount, run, factor, _scaled(run.payouts, factor)))
        else:
            run = runs.at(amount)
            points.append(_Point(point, amount, run, ONE, run.payouts))
    return points


def _other_convention(inputs: AcquisitionProceedsInput, terms: _Terms, runs: _Runs) -> tuple[Fraction, ...] | None:
    """Every holder's at-close payout under the escrow convention not chosen; None with no escrow."""
    if terms.escrow == 0:
        return None
    closing = terms.closing_cash
    if inputs.escrow_allocation == "pro_rata_withheld":
        return runs.at(closing).payouts
    released = closing + terms.escrow
    return _scaled(runs.at(released).payouts, closing / released)


def _carve_out_costs(
    inputs: AcquisitionProceedsInput, terms: _Terms, runs: _Runs, points: list[_Point]
) -> tuple[tuple[Fraction, ...], tuple[Fraction, ...]] | None:
    """Each holder's payout with a carve-out from the price added back, less its payout as given, at close and at
    most; None unless the carve-out is from the price."""
    added = terms.carve_out_from_price
    if added == 0:
        return None
    close, most = points[0], points[-1]
    closing = terms.closing_cash
    if inputs.escrow_allocation == "pro_rata_withheld":
        released = closing + terms.escrow + added
        with_added = _scaled(runs.at(released).payouts, (closing + added) / released)
    else:
        with_added = runs.at(closing + added).payouts
    return _minus(with_added, close.payouts), _minus(runs.at(most.amount + added).payouts, most.payouts)


def _possessive(name: str) -> str:
    """``founders'``, ``series 2's``."""
    return f"{name}'" if name.endswith("s") else f"{name}'s"


def _refuse_a_fall(slots: list[_Slot], points: list[_Point]) -> None:
    """Refuse a payout that falls from one point to the next (``ProceedsFellBetweenPoints``)."""
    for earlier, later in zip(points, points[1:], strict=False):
        for slot in slots:
            if later.payouts[slot.slot] < earlier.payouts[slot.slot]:
                raise ProceedsFellBetweenPoints(
                    "proceeds_fell_between_points: the convert-or-stay choices found at two points lower "
                    f"{_possessive(holder_name(slot.kind, slot.index))} payout from {POINT_NAMES[earlier.point]} to "
                    f"{POINT_NAMES[later.point]}; these terms may have more than one stable choice, so the calculator "
                    "refuses rather than show a payout that falls as more is paid"
                )


def _point_result(item: _Point, inputs: AcquisitionProceedsInput, terms: _Terms) -> PointResult:
    percents: dict[AcquisitionPoint, Fraction] = {
        "at_close": ZERO,
        "none_earned": ZERO,
        "part_earned": ZERO if terms.part is None else terms.part,
        "at_most": ONE,
    }
    return PointResult(
        point=item.point,
        escrow_released=item.point != "at_close",
        earn_out_percent=quantity("fraction", percents[item.point]),
        amount_shared=quantity("money", item.amount),
        waterfall_amount=quantity("money", item.run.amount),
        pro_rata_factor=quantity("fraction", item.factor),
        common_per_share=price_quantity(item.run.price),
        common_per_share_paid=price_quantity(item.payouts[_FOUNDERS] / inputs.founder_shares),
        preferences_paid=quantity("money", item.run.preferences_paid * item.factor),
        series_converts=item.run.converts,
        series_preferences_paid_in_full=_preferences_in_full(item, inputs),
        option_lines_moneyness=item.run.moneyness,
        passes=item.run.passes,
        total=quantity("money", sum(item.payouts, ZERO)),
    )


def _optional(values: tuple[EquityQuantity, ...] | None, row: int) -> EquityQuantity | None:
    return None if values is None else values[row]


def _holders(
    slots: list[_Slot],
    points: list[_Point],
    other: tuple[Fraction, ...] | None,
    costs: tuple[tuple[Fraction, ...], tuple[Fraction, ...]] | None,
) -> tuple[HolderProceeds, ...]:
    """Every holder row across the points, each point's payouts split to the cent over the rows present."""
    by_point = {item.point: item for item in points}
    rounded = {item.point: money_split([item.payouts[slot.slot] for slot in slots]) for item in points}
    other_rounded = None if other is None else money_split([other[slot.slot] for slot in slots])
    close, released, most = by_point["at_close"], by_point["none_earned"], by_point["at_most"]
    part = by_point.get("part_earned")
    rows = []
    for row, slot in enumerate(slots):
        at = slot.slot
        rows.append(
            HolderProceeds(
                holder=slot.kind,
                index=slot.index,
                shares=quantity("shares", slot.shares),
                strike_price=slot.strike,
                at_close=rounded["at_close"][row],
                none_earned=rounded["none_earned"][row],
                part_earned=None if part is None else rounded["part_earned"][row],
                at_most=rounded["at_most"][row],
                escrow_at_risk=quantity("money", released.payouts[at] - close.payouts[at]),
                earn_out_at_stake=quantity("money", most.payouts[at] - released.payouts[at]),
                earned_at_percent=None if part is None else quantity("money", part.payouts[at] - released.payouts[at]),
                at_close_other_convention=_optional(other_rounded, row),
                carve_out_cost_at_close=None if costs is None else quantity("money", costs[0][at]),
                carve_out_cost_at_most=None if costs is None else quantity("money", costs[1][at]),
                per_share_at_close=price_quantity(close.payouts[at] / slot.shares),
                per_share_at_most=price_quantity(most.payouts[at] / slot.shares),
            )
        )
    return tuple(rows)


def _uses(inputs: AcquisitionProceedsInput, terms: _Terms) -> PriceUses:
    closing = terms.closing_cash
    on_top = terms.carve_out if inputs.carve_out_source == "on_top" else ZERO
    return PriceUses(
        headline_price=quantity("money", terms.headline),
        debt_repaid_at_close=quantity("money", terms.debt),
        transaction_fees=quantity("money", terms.fees),
        carve_out_from_price=quantity("money", terms.carve_out_from_price),
        earn_out_inside_price=quantity("money", terms.earn_out_inside),
        escrow_held=quantity("money", terms.escrow),
        closing_cash=quantity("money", closing),
        earn_out_max=quantity("money", terms.earn_out),
        net_proceeds_at_most=quantity("money", closing + terms.escrow + terms.earn_out),
        most_price=quantity("money", terms.headline + terms.earn_out_on_top),
        price_less_earn_out_inside=quantity("money", terms.headline - terms.earn_out_inside),
        carve_out_on_top=quantity("money", on_top),
    )


def escrow_bearers(holders: Sequence[HolderProceeds]) -> tuple[HolderProceeds, ...]:
    """The holder rows whose exact escrow at risk is above 0."""
    return tuple(row for row in holders if row.escrow_at_risk.exact > 0)


def escrow_held_series(holders: Sequence[HolderProceeds], points: Sequence[PointResult]) -> tuple[int, ...]:
    """The series (numbered from 1) that stay at close and with the escrow released, are paid their whole preference,
    above 0, at close, and bear none of the escrow: under contingent consideration the escrow falls below them."""
    close, released = points[0], points[1]
    at_risk = {row.index: row.escrow_at_risk.exact for row in holders if row.holder == "series"}
    return tuple(
        number
        for number, paid in enumerate(close.series_preferences_paid_in_full, start=_INDEX_START)
        if paid
        and not close.series_converts[number - _INDEX_START]
        and not released.series_converts[number - _INDEX_START]
        and at_risk[number] == 0
    )


def _flags(
    inputs: AcquisitionProceedsInput,
    uses: PriceUses,
    holders: tuple[HolderProceeds, ...],
    points: tuple[PointResult, ...],
) -> tuple[AcquisitionFlag, ...]:
    """The flags that hold, in the order ``AcquisitionFlag`` lists them."""
    founders = holders[0]
    closing = uses.closing_cash.exact
    escrow = uses.escrow_held.exact > 0
    contingent = inputs.escrow_allocation == "contingent_consideration"
    close, most = points[0], points[-1]
    holds: dict[AcquisitionFlag, bool] = {
        "nothing_paid_at_close": closing == 0 and uses.net_proceeds_at_most.exact > 0,
        "common_paid_nothing_at_close": founders.at_close.exact == 0 and closing > 0,
        "common_paid_nothing_at_most": founders.at_most.exact == 0,
        "escrow_borne_below_paid_preferences": contingent
        and escrow
        and bool(escrow_held_series(holders, points))
        and bool(escrow_bearers(holders)),
        "escrow_convention_changes_payouts": escrow
        and any(
            row.at_close_other_convention is not None and row.at_close_other_convention.exact != row.at_close.exact
            for row in holders
        ),
        "conversion_changes_between_points": len({item.series_converts for item in points}) > 1,
        "options_not_in_the_money_at_close": any(word != "in_the_money" for word in close.option_lines_moneyness),
        "options_not_in_the_money_at_most": any(word != "in_the_money" for word in most.option_lines_moneyness),
        "partial_earn_out_not_given": inputs.earn_out_max is not None
        and inputs.earn_out_partial_percent is None
        and inputs.earn_out_partial_amount is None,
        "headline_counts_earn_out": inputs.earn_out_basis == "inside_price",
        "carve_out_comes_from_price": inputs.carve_out_source == "from_price",
        "carve_out_paid_by_buyer": inputs.carve_out_source == "on_top",
        "stock_consideration": inputs.consideration_form in ("stock", "mixed"),
        "no_series_given": not inputs.series,
        "no_option_lines_given": not inputs.options,
    }
    return tuple(flag for flag in get_args(AcquisitionFlag) if holds[flag])


def _summary(
    inputs: AcquisitionProceedsInput, uses: PriceUses, founders: HolderProceeds, terms: _Terms
) -> AcquisitionSummary:
    """The founders' row and the uses, copied; the two shares of the price over the headline and the most price."""
    return AcquisitionSummary(
        headline_price=uses.headline_price,
        closing_cash=uses.closing_cash,
        founders_at_close=founders.at_close,
        founders_none_earned=founders.none_earned,
        founders_part_earned=founders.part_earned,
        founders_at_most=founders.at_most,
        founders_share_of_headline_at_close=quantity("fraction", founders.at_close.exact / terms.headline),
        founders_share_of_most_price=quantity("fraction", founders.at_most.exact / uses.most_price.exact),
        founders_at_close_other_convention=founders.at_close_other_convention,
        escrow_allocation=inputs.escrow_allocation,
    )


def _preferences_in_full(item: _Point, inputs: AcquisitionProceedsInput) -> tuple[bool, ...]:
    """Each series that stays in the point's run with its whole preference, above 0, paid (scaled at the pro-rata
    close, so none is then paid in full unless the escrow is 0)."""
    flags = []
    for index, series in enumerate(inputs.series):
        owed = fraction(series.preference_multiple) * fraction(series.invested)
        payout = item.payouts[_FIRST_SERIES_SLOT + index]
        flags.append(not item.run.converts[index] and owed > 0 and payout >= owed)
    return tuple(flags)


def compute_acquisition_proceeds(inputs: AcquisitionProceedsInput) -> AcquisitionProceedsResult:
    """Every holder group's take at each point, how the price is used, the flags and the assumptions; never a
    recommendation.

    Raises ``NoConversionEquilibrium`` when a convert-or-stay search does not settle, and
    ``ProceedsFellBetweenPoints`` when a holder's payout would fall from one point to the next.
    """
    terms = _terms(inputs)
    runs = _Runs(inputs)
    points = _points(inputs, terms, runs)
    slots = _slots(inputs)
    _refuse_a_fall(slots, points)
    other = _other_convention(inputs, terms, runs)
    costs = _carve_out_costs(inputs, terms, runs, points)
    holders = _holders(slots, points, other, costs)
    point_results = tuple(_point_result(item, inputs, terms) for item in points)
    uses = _uses(inputs, terms)
    founders = holders[0]
    return AcquisitionProceedsResult(
        summary=_summary(inputs, uses, founders, terms),
        inputs=inputs,
        uses=uses,
        holders=holders,
        points=point_results,
        carve_out_paid=None if inputs.carve_out_amount is None else quantity("money", terms.carve_out),
        flags=_flags(inputs, uses, holders, point_results),
        assumptions=acquisition_proceeds_assumptions(inputs, default_pass_limit(_shape_of(inputs))),
    )


def _shape_of(inputs: AcquisitionProceedsInput) -> OptionsExitShape:
    """The cap table's shape at no amount, for the search bound and the waterfall's assumption rows."""
    options = tuple((Fraction(line.shares), fraction(line.strike_price)) for line in inputs.options)
    common = Fraction(inputs.founder_shares + inputs.other_common_shares)
    return OptionsExitShape(ZERO, common, inputs.series, options)
