"""One to four priced term sheets worked side by side on one cap table: price, effective pre-money, who owns what after
each round, and who gets what at each exit.

Every price comes from the round code and every payout from the waterfall code; this module only lays each sheet's cap
table out and runs it through those. Each sheet takes one path, whatever its terms:

1. **V.** The sheet's pre-money, or its post-money less its investment, worked as exact fractions.
2. **The round.** ``holder_groups.work_round`` on today's fully diluted shares FD (founders + the team's issued common
   + its granted options + the unissued pool + every existing series), the pre-money V, the investment, the pool target
   (0 with none) and its timing, and every existing SAFE and note: the ``round`` scenario's price and conversions. The
   unissued pool the round code tops up is the pool the sheet's percent counts: the unissued pool U, or U and the
   granted options G together (``target_pool_basis`` ``unissued_and_granted``). FD is the same either way.
3. **The cap table after.** The founders, the team (its issued common and G) and the pool (U + the new pool) as common;
   each existing series as given; each converted SAFE or note on the sheet's series terms, owed its multiple of the
   amount converted; the new money on the sheet's series terms, owed its multiple of the investment.
4. **Each exit.** ``waterfall.conversion_profile`` and ``split_exit`` on those classes; the common holders are the
   founders, the team's issued common, G only when the founder counts it exercised, and the pool only when the founder
   says it takes part. Payouts are split to the cent by largest remainder within each sheet, so each adds up to the
   exit.

Nothing is ranked or sorted. With a reference sheet, each other sheet less the reference is worked on the exact values
and rounded once; payouts are compared only between sheets that raise the same amount.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from typing import get_args

from equity_calculator.assumptions_term_sheet_compare import term_sheet_compare_assumptions
from equity_calculator.errors import ConversionDidNotSettle, NoConversionEquilibrium
from equity_calculator.exact import (
    DISPLAY_PLACES,
    ZERO,
    fraction,
    from_percent,
    given_price,
    money_split,
    quantity,
    round_to_places,
)
from equity_calculator.holder_groups import RoundShape, WorkedRound, work_round
from equity_calculator.rounding import round_half_away, typed_places
from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_deal_check import DealMoneyLine, PreMoneyPart
from equity_calculator.schemas.equity_term_sheet_compare import (
    ExitDifference,
    GroupDifference,
    PriceCheck,
    SheetClassExit,
    SheetDifference,
    SheetExit,
    SheetHolderGroup,
    SheetOutcome,
    SheetPayout,
    SheetStake,
    SheetSummary,
    SummaryPayout,
    TermSheet,
    TermSheetCompareInput,
    TermSheetCompareResult,
    TermSheetFlag,
    TermSheetSummary,
)
from equity_calculator.term_sheet_groups import (
    ExitSplit,
    SheetClass,
    SheetExitShape,
    exact_decimal,
    existing_series_classes,
    sheet_class,
    split_by_group,
)

__all__ = ["compute_term_sheet_compare"]

# Every holder group, in the order the result shows them.
_GROUPS: tuple[SheetHolderGroup, ...] = get_args(SheetHolderGroup)
_FIRST_INDEX = 1
# The waterfall's search bound is one pass more than the classes (``waterfall.default_pass_limit``).
_EXTRA_PASSES = 1
# The exit the assumptions are listed for: only its classes are read, never its amount.
_ZERO_AMOUNT = Decimal(0)
# A sheet with no pool target is priced with a 0% target; its timing is then never read.
_NO_TARGET = Decimal(0)
_NO_TARGET_TIMING = "pre_money"
# A stated price is compared at its typed places, and at least to the cent (as the report prints it).
_CENT_PLACES = 2
_DECIMAL_BASE = 10
_KIND_LABELS = {"safe": "SAFE", "note": "note"}
_NEW_MONEY = "new money"


@dataclass(frozen=True)
class _Worked:
    """One sheet worked exactly: V, its round's terms and its round, its classes, the cap table after it by group, and
    each exit split by group."""

    index: int
    sheet: TermSheet
    pre_money: Fraction
    investment: Fraction
    shape: RoundShape
    worked: WorkedRound
    classes: tuple[SheetClass, ...]
    shares: dict[SheetHolderGroup, Fraction]
    total: Fraction
    splits: tuple[ExitSplit, ...]

    @property
    def price(self) -> Fraction:
        return self.worked.priced.price

    @property
    def new_pool(self) -> Fraction:
        return self.worked.priced.new_pool


def _work_round(shape: RoundShape, index: int) -> WorkedRound:
    """``shape`` priced and settled, every refusal naming the sheet (``work_round`` names it for a round with no price;
    a search that does not settle is named here)."""
    try:
        return work_round(shape, f"sheet {index}")
    except ConversionDidNotSettle as error:
        raise ConversionDidNotSettle(f"sheet {index}: {error}") from None


def _split(
    index: int, common: dict[SheetHolderGroup, Fraction], classes: tuple[SheetClass, ...], amount: Decimal
) -> ExitSplit:
    """One exit split by group, a convert-or-stay search that does not settle naming the sheet and the exit."""
    try:
        return split_by_group(_GROUPS, common, classes, amount)
    except NoConversionEquilibrium as error:
        raise NoConversionEquilibrium(f"sheet {index}, exit ${amount:,f}: {error}") from None


def _converted_classes(worked: WorkedRound, terms: TermSheet) -> list[SheetClass]:
    """Each SAFE or note as a class on the sheet's series terms, owed its multiple of the amount it converted."""
    return [
        sheet_class(
            "safe_and_note_holders",
            f"{_KIND_LABELS[row.kind]} {row.index}",
            row.shares.exact,
            item.converting,
            terms.preference,
        )
        for item, row in zip(worked.items, worked.rows, strict=True)
    ]


def _work_sheet(
    inputs: TermSheetCompareInput, index: int, sheet: TermSheet, fully_diluted: Fraction, series: tuple[SheetClass, ...]
) -> _Worked:
    """Sheet ``index`` (from 1) worked on today's cap table: its round, its cap table after, and every exit."""
    founders = fraction(inputs.founder_shares)
    team_common = fraction(inputs.team_common_shares)
    granted = fraction(inputs.granted_option_shares)
    unissued = fraction(inputs.unissued_pool_shares)
    pre_money = sheet.pre_money_value()
    target = sheet.target_pool_percent if sheet.has_target and sheet.target_pool_percent is not None else _NO_TARGET
    counted_pool = unissued + (granted if sheet.target_pool_basis == "unissued_and_granted" else ZERO)
    shape = RoundShape(
        fully_diluted,
        counted_pool,
        exact_decimal(pre_money),
        sheet.investment,
        target,
        sheet.pool_timing or _NO_TARGET_TIMING,
        inputs.existing_instruments,
    )
    worked = _work_round(shape, index)
    investment = fraction(sheet.investment)
    classes = (
        *series,
        *_converted_classes(worked, sheet),
        sheet_class("new_money", _NEW_MONEY, worked.priced.investor_shares, investment, sheet.preference),
    )
    shares = dict.fromkeys(_GROUPS, ZERO)
    shares["founders"] = founders
    shares["team"] = team_common + granted
    shares["option_pool"] = unissued + worked.priced.new_pool
    for item in classes:
        shares[item.group] += item.shares
    common: dict[SheetHolderGroup, Fraction] = {
        "founders": founders,
        "team": team_common + (granted if inputs.granted_options_at_exit == "exercised" else ZERO),
    }
    if inputs.pool_at_exit == "as_common":
        common["option_pool"] = shares["option_pool"]
    splits = tuple(_split(index, common, classes, amount) for amount in inputs.exit_amounts)
    total = sum(shares.values(), ZERO)
    return _Worked(index, sheet, pre_money, investment, shape, worked, classes, shares, total, splits)


def _pre_money_split(worked: _Worked, fully_diluted: Fraction, unissued: Fraction) -> tuple[DealMoneyLine, ...]:
    """What V buys, to the cent: the pre-round holders, the unissued pool, the new pool (made in the pre-money only)
    and the conversions, each at the sheet's price."""
    new_pool = worked.new_pool if worked.sheet.pool_timing == "pre_money" else ZERO
    converted = sum((row.shares.exact for row in worked.worked.rows), ZERO)
    parts: tuple[tuple[PreMoneyPart, Fraction], ...] = (
        ("existing_holders", fully_diluted - unissued),
        ("existing_pool", unissued),
        ("new_pool", new_pool),
        ("conversions", converted),
    )
    values = money_split([shares * worked.price for _, shares in parts])
    return tuple(DealMoneyLine(part=part, value=value) for (part, _), value in zip(parts, values, strict=True))


def _price_check(stated: Decimal, price: Fraction, pre_money: Fraction) -> PriceCheck:
    """The sheet's stated price against the computed one, at the larger of its typed places and two."""
    typed = typed_places(stated)
    places = max(typed, _CENT_PLACES)
    value = fraction(stated)
    within = round_half_away(price, places) == value
    scale = _DECIMAL_BASE**places
    cut = Fraction(math.floor(price * scale), scale) == value
    difference = price - value
    implied, computed = pre_money / value, pre_money / price
    return PriceCheck(
        stated=given_price(stated),
        computed=quantity("price", price),
        compared_places=places,
        difference=EquityQuantity(
            unit="price", exact=difference, rounded=round_to_places(difference, max(DISPLAY_PLACES["price"], typed))
        ),
        within_rounding=within,
        rounded_down=cut,
        verdict="consistent" if within else "mismatch",
        implied_pre_money_shares=quantity("shares", implied),
        pre_money_shares=quantity("shares", computed),
        pre_money_shares_difference=quantity("shares", implied - computed),
    )


def _exit(
    amount: Decimal, split: ExitSplit, classes: Sequence[SheetClass], groups: Sequence[SheetHolderGroup]
) -> SheetExit:
    """One exit under one sheet: each shown group's payout to the cent, the preferences paid, each class's choice."""
    payouts = money_split([split.paid[group] for group in groups])
    return SheetExit(
        exit_amount=quantity("money", fraction(amount)),
        payouts=tuple(SheetPayout(group=group, payout=value) for group, value in zip(groups, payouts, strict=True)),
        preferences_paid=quantity("money", split.preferences_paid),
        classes=tuple(
            SheetClassExit(label=item.label, group=item.group, converts=converts, payout=quantity("money", payout))
            for item, converts, payout in zip(classes, split.converts, split.class_payouts, strict=True)
        ),
    )


def _sheet_flags(inputs: TermSheetCompareInput, worked: _Worked, check: PriceCheck | None) -> tuple[TermSheetFlag, ...]:
    """The sheet-level codes that hold on this sheet, in ``TermSheetFlag``'s order."""
    sheet = worked.sheet
    rows = worked.worked.rows
    topped_up = sheet.has_target and worked.new_pool > ZERO
    post_money_top_up = topped_up and sheet.pool_timing == "post_money"
    mismatch = check is not None and check.verdict == "mismatch"
    holds: dict[TermSheetFlag, bool] = {
        "pool_in_pre_money_lowers_price": topped_up and sheet.pool_timing == "pre_money",
        "pool_in_post_money_dilutes_investor": post_money_top_up,
        "post_money_excludes_pool_top_up": post_money_top_up and sheet.valuation_basis == "post_money",
        "pool_already_large_enough": sheet.has_target and worked.new_pool == ZERO,
        "conversions_bought_by_pre_money": bool(rows),
        "discount_beat_cap": any(row.cap_price is not None and row.basis == "discount" for row in rows),
        "note_interest_converts": any(
            row.kind == "note" and row.converting_amount.exact > row.amount.exact for row in rows
        ),
        "converted_below_sheet_price": any(row.conversion_price.exact < worked.price for row in rows),
        "price_below_existing_series_price": any(
            worked.price < fraction(item.invested) / fraction(item.shares) for item in inputs.existing_series
        ),
        "seniority_assumed_pari_passu": bool(inputs.existing_series)
        and (sheet.preference.rank is None or bool(inputs.unranked_series)),
        "stated_price_mismatch": mismatch,
        "stated_price_rounded_down": mismatch and check is not None and check.rounded_down,
    }
    return tuple(flag for flag in get_args(TermSheetFlag) if holds.get(flag, False))


def _outcome(
    inputs: TermSheetCompareInput,
    worked: _Worked,
    groups: Sequence[SheetHolderGroup],
    fully_diluted: Fraction,
) -> SheetOutcome:
    """One sheet's full rows, every figure from its exact working, each rounded once."""
    sheet = worked.sheet
    unissued = fraction(inputs.unissued_pool_shares)
    priced = worked.worked.priced
    check = (
        None
        if sheet.stated_price_per_share is None
        else _price_check(sheet.stated_price_per_share, worked.price, worked.pre_money)
    )
    return SheetOutcome(
        index=worked.index,
        valuation_basis=sheet.valuation_basis,
        pre_money=quantity("money", worked.pre_money),
        post_money=quantity("money", worked.pre_money + worked.investment),
        investment=quantity("money", worked.investment),
        target_pool=None
        if sheet.target_pool_percent is None
        else quantity("fraction", from_percent(sheet.target_pool_percent)),
        target_pool_basis=sheet.target_pool_basis,
        pool_timing=sheet.pool_timing,
        price_per_share=quantity("price", worked.price),
        company_capitalization=quantity("shares", priced.capitalization),
        new_pool_shares=quantity("shares", priced.new_pool),
        investor_shares=quantity("shares", priced.investor_shares),
        total_shares=quantity("shares", worked.total),
        post_money_at_round_price=quantity("money", worked.total * worked.price),
        effective_pre_money=quantity("money", (fully_diluted - unissued) * worked.price),
        pre_money_split=_pre_money_split(worked, fully_diluted, unissued),
        conversions=worked.worked.rows,
        stakes=tuple(
            SheetStake(
                group=group,
                shares=quantity("shares", worked.shares[group]),
                ownership=quantity("fraction", worked.shares[group] / worked.total),
            )
            for group in groups
        ),
        price_check=check,
        exits=tuple(
            _exit(amount, split, worked.classes, groups)
            for amount, split in zip(inputs.exit_amounts, worked.splits, strict=True)
        ),
        flags=_sheet_flags(inputs, worked, check),
    )


def _difference(
    inputs: TermSheetCompareInput,
    worked: _Worked,
    reference: _Worked,
    groups: Sequence[SheetHolderGroup],
    holders: Fraction,
) -> SheetDifference:
    """Sheet ``worked`` less sheet ``reference``: each figure worked exactly and rounded once; payouts only when the
    two raise the same amount. ``holders`` is FD - U, the shares the effective pre-money counts."""
    same_amount = worked.investment == reference.investment
    exits = tuple(
        ExitDifference(
            exit_amount=quantity("money", fraction(amount)),
            payouts=tuple(
                GroupDifference(group=group, difference=quantity("money", mine.paid[group] - theirs.paid[group]))
                for group in groups
            ),
        )
        for amount, mine, theirs in zip(inputs.exit_amounts, worked.splits, reference.splits, strict=True)
    )
    return SheetDifference(
        index=worked.index,
        reference=reference.index,
        pre_money=quantity("money", worked.pre_money - reference.pre_money),
        price_per_share=quantity("price", worked.price - reference.price),
        effective_pre_money=quantity("money", holders * (worked.price - reference.price)),
        post_money=quantity("money", worked.pre_money + worked.investment - reference.pre_money - reference.investment),
        investment=quantity("money", worked.investment - reference.investment),
        ownership=tuple(
            GroupDifference(
                group=group,
                difference=quantity(
                    "fraction", worked.shares[group] / worked.total - reference.shares[group] / reference.total
                ),
            )
            for group in groups
        ),
        payouts_compared=same_amount,
        exits=exits if same_amount else (),
        not_compared_reason=None if same_amount else "amounts_differ",
    )


def _comparison_flags(inputs: TermSheetCompareInput, sheets: Sequence[_Worked]) -> set[TermSheetFlag]:
    """The comparison-level codes that hold."""
    pools = {fraction(inputs.unissued_pool_shares) + item.new_pool for item in sheets}
    holds: dict[TermSheetFlag, bool] = {
        "one_sheet_only": len(sheets) == 1,
        "amounts_differ": len({item.investment for item in sheets}) > 1,
        "different_pools_paid_at_exit": inputs.pool_at_exit == "as_common" and len(sheets) > 1 and len(pools) > 1,
    }
    return {flag for flag, held in holds.items() if held}


def _summary(outcomes: Sequence[SheetOutcome]) -> TermSheetSummary:
    """Each sheet in short, every value copied from its full rows."""
    return TermSheetSummary(
        sheets=tuple(
            SheetSummary(
                index=outcome.index,
                price_per_share=outcome.price_per_share,
                effective_pre_money=outcome.effective_pre_money,
                founders_ownership=next(stake.ownership for stake in outcome.stakes if stake.group == "founders"),
                founders_payouts=tuple(
                    SummaryPayout(
                        exit_amount=item.exit_amount,
                        payout=next(payout.payout for payout in item.payouts if payout.group == "founders"),
                    )
                    for item in outcome.exits
                ),
            )
            for outcome in outcomes
        )
    )


def compute_term_sheet_compare(inputs: TermSheetCompareInput) -> TermSheetCompareResult:
    """Every sheet worked on today's cap table, side by side in the founder's order, with the differences against the
    reference sheet when one is named.

    Raises ``RoundHasNoPrice`` or ``ConversionDidNotSettle`` naming the sheet when its round has no answer, and
    ``NoConversionEquilibrium`` naming the sheet and the exit when an exit's convert-or-stay search does not settle.
    """
    series = existing_series_classes(inputs.existing_series)
    fully_diluted = (
        fraction(inputs.founder_shares)
        + fraction(inputs.team_common_shares)
        + fraction(inputs.granted_option_shares)
        + fraction(inputs.unissued_pool_shares)
        + sum((item.shares for item in series), ZERO)
    )
    worked = [
        _work_sheet(inputs, index, sheet, fully_diluted, series)
        for index, sheet in enumerate(inputs.sheets, start=_FIRST_INDEX)
    ]
    groups: tuple[SheetHolderGroup, ...] = tuple(
        group for group in _GROUPS if any(item.shares[group] != ZERO for item in worked)
    )
    outcomes = [_outcome(inputs, item, groups, fully_diluted) for item in worked]
    reference = None if inputs.reference_sheet is None else worked[inputs.reference_sheet - _FIRST_INDEX]
    holders = fully_diluted - fraction(inputs.unissued_pool_shares)
    differences = (
        ()
        if reference is None
        else tuple(_difference(inputs, item, reference, groups, holders) for item in worked if item is not reference)
    )
    held = _comparison_flags(inputs, worked) | {flag for outcome in outcomes for flag in outcome.flags}
    classes = tuple(item for sheet in worked for item in sheet.classes)
    return TermSheetCompareResult(
        summary=_summary(outcomes),
        inputs=inputs,
        fully_diluted_shares=quantity("shares", fully_diluted),
        groups=groups,
        sheets=tuple(outcomes),
        reference_sheet=inputs.reference_sheet,
        differences=differences,
        flags=tuple(flag for flag in get_args(TermSheetFlag) if flag in held),
        assumptions=term_sheet_compare_assumptions(
            inputs,
            worked[0].shape,
            SheetExitShape(_ZERO_AMOUNT, ZERO, classes),
            max(len(sheet.classes) for sheet in worked) + _EXTRA_PASSES,
        ),
    )
