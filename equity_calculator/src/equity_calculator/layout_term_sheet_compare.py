"""One to four priced term sheets side by side (the ``Term sheets`` sheet): one column per sheet, in the founder's
order, and with a reference sheet one column per other sheet, that sheet less the reference.

A short summary comes first: each sheet's price, effective pre-money, the founders' ownership and the founders'
payout at each exit, each a copy of a full line below. Then today's cap table (the same in every sheet's column),
each sheet's terms as given, who is paid as common at an exit, each sheet's round (price, new shares, what the
pre-money buys, each SAFE or note converting, who owns what after it), the stated-price check when a sheet states a
price, each exit's payouts by holder group with each preferred class's choice, and the flags in plain words. A cell
that does not apply is empty; a payout difference between sheets that raise different amounts reads "not compared".
Values only: no line carries a live formula, no line ranks the sheets, and none says which sheet to sign.
"""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal

from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_deal_check import PreMoneyPart
from equity_calculator.schemas.equity_instrument_compare import SeriesTerms
from equity_calculator.schemas.equity_round import ConversionRow
from equity_calculator.schemas.equity_term_sheet_compare import (
    GroupDifference,
    SheetDifference,
    SheetHolderGroup,
    SheetOutcome,
    TermSheet,
    TermSheetCompareResult,
    TermSheetFlag,
)
from equity_calculator.schemas.equity_waterfall import Participation
from equity_calculator.sheet_parts import GIVEN, Line, Sheet, given, given_percent, yes_no

__all__ = ["term_sheet_compare_sheet"]

_TITLE = "Term sheets"
_HEADING = (
    "Priced term sheets side by side on your cap table: price, effective pre-money, who owns what after each round "
    "and who gets what at each exit, in your order; never a ranking"
)
_EMPTY = ""
_NONE_GIVEN = "none given"
_NONE_STATED = "none stated"
_NOT_COMPARED = "not compared"
_EITHER_SERIES = "the new series or an existing series"
_SUMMARY = "Summary"
_GROUP_NAMES: dict[SheetHolderGroup, str] = {
    "founders": "founders",
    "team": "team",
    "option_pool": "option pool",
    "existing_investors": "existing investors",
    "safe_and_note_holders": "SAFE and note holders",
    "new_money": "new money",
}
_PART_NAMES: dict[PreMoneyPart, tuple[str, str]] = {
    "existing_holders": ("pre-round holders (FD - U)", "(FD - U)·p"),
    "existing_pool": ("unissued pool today (U)", "U·p"),
    "new_pool": ("new pool, made in the pre-money", "P·p when the pool is made in the pre-money, else 0"),
    "conversions": ("SAFE and note shares", "converted shares·p"),
}
_BASIS_NAMES = {"cap": "its cap price", "discount": "its discount price", "round_price": "the sheet's price"}
_PARTICIPATION_NAMES = {"none": "non-participating", "full": "full participation"}
_KIND_NAMES = {"safe": "SAFE", "note": "note"}
_VALUATION_NAMES = {"pre_money": "pre-money", "post_money": "post-money"}
_POOL_AT_EXIT_WORDS = {
    "as_common": (
        "as common",
        "every unissued pool share, each sheet's top-up included, paid as if granted and exercised",
    ),
    "left_out": ("left out", "the unissued pool takes nothing"),
}
_OPTIONS_AT_EXIT_WORDS = {
    "exercised": ("exercised", "the team's granted options paid as common"),
    "left_out": ("left out", "the team's granted options take nothing"),
}


def _participation_text(participation: Participation, cap_multiple: Decimal | None) -> str:
    """A class's participation in words: non-participating, full, or up to its cap."""
    if participation == "capped":
        return f"participating up to {cap_multiple}x"
    return _PARTICIPATION_NAMES[participation]


def _series_text(terms: SeriesTerms) -> str:
    """A series' terms in words: standard, or the multiple, participation and rank given."""
    rank = "rank not given (1)" if terms.rank is None else f"rank {terms.rank}"
    if terms.standard:
        return f"standard, {rank}"
    participation = _participation_text(terms.participation or "none", terms.cap_multiple)
    return f"{terms.preference_multiple}x, {participation}, {rank}"


def _numbers_text(indexes: Sequence[int]) -> str:
    """Numbers in words: "2", "1 and 3", "1, 2 and 4"."""
    if len(indexes) == 1:
        return str(indexes[0])
    *rest, last = (str(index) for index in indexes)
    return f"{', '.join(rest)} and {last}"


def _sheets_text(indexes: Sequence[int]) -> str:
    """The sheets a flag holds on, in words: "Sheet 2", "Sheets 1 and 3", "Sheets 1, 2 and 4"."""
    return f"{'Sheet' if len(indexes) == 1 else 'Sheets'} {_numbers_text(indexes)}"


def _unranked_text(result: TermSheetCompareResult, holding: Sequence[int]) -> str:
    """The series given no rank, in words: the new series (on the sheets of ``holding`` that give it none) and each
    existing series given none; with none named (the flag holds on no sheet), either kind."""
    named = []
    new = [index for index in holding if result.inputs.sheets[index - 1].preference.rank is None]
    if new:
        on = _EMPTY if len(new) == len(holding) else f" on {_sheets_text(new).lower()}"
        named.append(f"the new series{on}")
    existing = result.inputs.unranked_series
    if existing:
        named.append(f"existing series {_numbers_text(existing)}")
    return " and ".join(named) if named else _EITHER_SERIES


class _Columns:
    """The sheet's value columns: one per sheet, then one per difference against the reference sheet."""

    def __init__(self, result: TermSheetCompareResult) -> None:
        self.sheets = result.sheets
        self.differences = result.differences

    def names(self) -> tuple[str, ...]:
        sheets = tuple(f"Sheet {outcome.index}" for outcome in self.sheets)
        return sheets + tuple(f"Sheet {item.index} - Sheet {item.reference}" for item in self.differences)

    def no_difference(self) -> tuple[str, ...]:
        return tuple(_EMPTY for _ in self.differences)

    def same(self, value: EquityQuantity | str) -> tuple[EquityQuantity | str, ...]:
        """One value in every sheet's column (an input every sheet shares), no difference."""
        return tuple(value for _ in self.sheets) + self.no_difference()

    def line(
        self,
        key: str,
        label: str,
        values: Sequence[EquityQuantity | str],
        how: str,
        differences: Sequence[EquityQuantity | str] | None = None,
    ) -> Line:
        """A line with one value per sheet and, when given, one per difference (else empty)."""
        diffs = tuple(differences) if differences is not None else self.no_difference()
        return Line(key, label, (*values, *diffs), how)


def _group_difference(items: Sequence[GroupDifference], group: SheetHolderGroup) -> EquityQuantity:
    return next(item.difference for item in items if item.group == group)


def _payout_differences(
    differences: Sequence[SheetDifference], exit_index: int, group: SheetHolderGroup
) -> list[EquityQuantity | str]:
    """One group's payout difference at one exit for each difference column; "not compared" where the amounts differ."""
    return [
        _group_difference(item.exits[exit_index].payouts, group) if item.payouts_compared else _NOT_COMPARED
        for item in differences
    ]


def _summary_lines(result: TermSheetCompareResult, columns: _Columns) -> list[Line]:
    """Each sheet's price, effective pre-money, founders' ownership and founders' payout at each exit."""
    summary = result.summary.sheets
    differences = result.differences
    lines = [
        columns.line(
            "summary_price",
            f"{_SUMMARY}: price per share",
            [item.price_per_share for item in summary],
            "as each sheet's price line below",
            [item.price_per_share for item in differences],
        ),
        columns.line(
            "summary_effective_pre_money",
            f"{_SUMMARY}: effective pre-money",
            [item.effective_pre_money for item in summary],
            "as each sheet's effective pre-money line below",
            [item.effective_pre_money for item in differences],
        ),
        columns.line(
            "summary_founders_ownership",
            f"{_SUMMARY}: founders' ownership",
            [item.founders_ownership for item in summary],
            "as each sheet's founders line below",
            [_group_difference(item.ownership, "founders") for item in differences],
        ),
    ]
    for exit_index, amount in enumerate(result.sheets[0].exits):
        lines.append(
            columns.line(
                f"summary_exit_{exit_index + 1}_founders",
                f"{_SUMMARY}, exit ${amount.exit_amount.rounded:,f}: founders' payout",
                [item.founders_payouts[exit_index].payout for item in summary],
                "as that exit's founders line below",
                _payout_differences(differences, exit_index, "founders"),
            )
        )
    return lines


def _cap_table_lines(result: TermSheetCompareResult, columns: _Columns) -> list[Line]:
    """Today's cap table, the same under every sheet."""
    inputs = result.inputs
    lines = [
        Line(
            "founder_shares",
            "Founders' shares today",
            columns.same(given("shares", Decimal(inputs.founder_shares))),
            GIVEN,
        ),
        Line(
            "team_common_shares",
            "Team's issued common today",
            columns.same(given("shares", Decimal(inputs.team_common_shares))),
            GIVEN,
        ),
        Line(
            "granted_option_shares",
            "Team's granted options today (G)",
            columns.same(given("shares", Decimal(inputs.granted_option_shares))),
            GIVEN,
        ),
        Line(
            "unissued_pool_shares",
            "Unissued pool today (U)",
            columns.same(given("shares", Decimal(inputs.unissued_pool_shares))),
            GIVEN,
        ),
    ]
    for index, item in enumerate(inputs.existing_series, start=1):
        participation = _participation_text(item.participation, item.cap_multiple)
        terms = f"{item.preference_multiple}x of ${item.invested:,f} invested, {participation}, rank {item.rank}"
        shares = given("shares", Decimal(item.shares))
        lines.append(Line(f"existing_series_{index}", f"Existing series {index}: shares", columns.same(shares), terms))
    lines += [
        Line(
            "existing_instruments",
            "SAFEs and notes outstanding",
            columns.same(str(len(inputs.existing_instruments))),
            "each converts in every sheet's round, the same amount under every sheet",
        ),
        Line(
            "fully_diluted",
            "Fully diluted shares today (FD)",
            columns.same(result.fully_diluted_shares),
            "founders + team common + G + U + existing series",
        ),
    ]
    return lines


def _basis_text(sheet: TermSheet) -> str:
    """Which shares a sheet's pool target counts: as given, the unissued pool when no basis is needed, or empty with
    no target."""
    if not sheet.has_target:
        return _EMPTY
    if sheet.target_pool_basis is None:
        return "unissued (no granted options)"
    return sheet.target_pool_basis.replace("_", " ")


def _target_text(sheet: TermSheet) -> EquityQuantity | str:
    return _NONE_GIVEN if sheet.target_pool_percent is None else given_percent(sheet.target_pool_percent)


def _terms_lines(result: TermSheetCompareResult, columns: _Columns) -> list[Line]:
    """Each sheet's terms as given, then who is paid as common at an exit."""
    inputs = result.inputs
    sheets = inputs.sheets
    outcomes = result.sheets
    differences = result.differences
    basis_how = "pre-money: V as given; post-money: V = post-money - investment, exactly"
    lines = [
        columns.line(
            "valuation_basis",
            "Valuation the sheet states",
            [_VALUATION_NAMES[sheet.valuation_basis] for sheet in sheets],
            GIVEN,
        ),
        columns.line(
            "pre_money",
            "Pre-money valuation (V)",
            [outcome.pre_money for outcome in outcomes],
            basis_how,
            [item.pre_money for item in differences],
        ),
        columns.line(
            "post_money",
            "Post-money, headline (V + I)",
            [outcome.post_money for outcome in outcomes],
            "V + I",
            [item.post_money for item in differences],
        ),
        columns.line(
            "investment",
            "Investment (I)",
            [outcome.investment for outcome in outcomes],
            GIVEN,
            [item.investment for item in differences],
        ),
        columns.line(
            "target_pool", "Pool target after the round (t)", [_target_text(sheet) for sheet in sheets], GIVEN
        ),
        columns.line(
            "target_pool_basis",
            "Pool target counts",
            [_basis_text(sheet) for sheet in sheets],
            "unissued: U + P over T; unissued and granted: U + G + P over T",
        ),
        columns.line(
            "pool_timing",
            "Pool made",
            [sheet.pool_timing.replace("_", "-") if sheet.pool_timing else "no top-up" for sheet in sheets],
            "pre-money: inside the valuation; post-money: after the money",
        ),
        columns.line(
            "series_terms",
            "Series terms",
            [_series_text(sheet.preference) for sheet in sheets],
            "given (standard: 1x, non-participating)",
        ),
        columns.line(
            "stated_price",
            "Price per share the sheet states",
            [_NONE_STATED if outcome.price_check is None else outcome.price_check.stated for outcome in outcomes],
            "given, as typed",
        ),
    ]
    pool_value, pool_how = _POOL_AT_EXIT_WORDS[inputs.pool_at_exit or "left_out"]
    lines.append(Line("pool_at_exit", "Unissued pool at an exit", columns.same(pool_value), f"given: {pool_how}"))
    if inputs.granted_options_at_exit is not None:
        options_value, options_how = _OPTIONS_AT_EXIT_WORDS[inputs.granted_options_at_exit]
        lines.append(
            Line(
                "granted_options_at_exit",
                "Granted options at an exit",
                columns.same(options_value),
                f"given: {options_how}",
            )
        )
    return lines


def _conversion_lines(outcomes: Sequence[SheetOutcome], columns: _Columns) -> list[Line]:
    """Each SAFE or note converting under each sheet: what converts, the price it took and its shares."""
    lines = []
    for position, first in enumerate(outcomes[0].conversions):
        rows: list[ConversionRow] = [outcome.conversions[position] for outcome in outcomes]
        name = f"{_KIND_NAMES[first.kind]} {first.index}"
        converting_how = "plus interest unless paid in cash" if first.kind == "note" else "the purchase amount"
        bases = ", ".join(
            f"sheet {outcome.index}: {_BASIS_NAMES[row.basis]}" for outcome, row in zip(outcomes, rows, strict=True)
        )
        lines += [
            columns.line(
                f"{first.kind}_{first.index}_converting",
                f"{name}: amount converting",
                [row.converting_amount for row in rows],
                converting_how,
            ),
            columns.line(
                f"{first.kind}_{first.index}_price",
                f"{name}: converts at",
                [row.conversion_price for row in rows],
                bases,
            ),
            columns.line(
                f"{first.kind}_{first.index}_shares",
                f"{name}: shares",
                [row.shares for row in rows],
                "amount converting / price",
            ),
        ]
    return lines


def _round_lines(result: TermSheetCompareResult, columns: _Columns) -> list[Line]:
    """Each sheet's round: its price and new shares, what the pre-money buys, the conversions, who owns what after."""
    outcomes = result.sheets
    differences = result.differences
    lines = [
        columns.line(
            "price_per_share",
            "Price per share (p)",
            [outcome.price_per_share for outcome in outcomes],
            "the round code: p = V/(C + P) with the pool made in the pre-money, V/C after the money",
            [item.price_per_share for item in differences],
        ),
        columns.line(
            "company_capitalization",
            "Company Capitalization (C)",
            [outcome.company_capitalization for outcome in outcomes],
            "FD + every converted share",
        ),
        columns.line(
            "new_pool_shares", "New pool shares (P)", [outcome.new_pool_shares for outcome in outcomes], "to the target"
        ),
        columns.line(
            "investor_shares", "New money's shares (N)", [outcome.investor_shares for outcome in outcomes], "I/p"
        ),
        columns.line(
            "total_shares", "Total shares after (T)", [outcome.total_shares for outcome in outcomes], "C + P + N"
        ),
        columns.line(
            "post_money_at_round_price",
            "Every share at the sheet's price",
            [outcome.post_money_at_round_price for outcome in outcomes],
            "T·p: V + I, plus P·p when the pool is topped up after the money",
        ),
        columns.line(
            "effective_pre_money",
            "Effective pre-money",
            [outcome.effective_pre_money for outcome in outcomes],
            "(FD - U)·p: the pre-round holders' shares at the sheet's price",
            [item.effective_pre_money for item in differences],
        ),
    ]
    for position, (part, (label, how)) in enumerate(_PART_NAMES.items()):
        lines.append(
            columns.line(
                f"pre_money_{part}",
                f"Pre-money buys: {label}",
                [outcome.pre_money_split[position].value for outcome in outcomes],
                f"{how}; the four add up to V to the cent",
            )
        )
    lines += _conversion_lines(outcomes, columns)
    for position, group in enumerate(result.groups):
        lines.append(
            columns.line(
                f"shares_{group}",
                f"Shares after: {_GROUP_NAMES[group]}",
                [outcome.stakes[position].shares for outcome in outcomes],
                "the group's shares after the round",
            )
        )
    for position, group in enumerate(result.groups):
        lines.append(
            columns.line(
                f"ownership_{group}",
                f"Ownership after: {_GROUP_NAMES[group]}",
                [outcome.stakes[position].ownership for outcome in outcomes],
                "group's shares / T",
                [_group_difference(item.ownership, group) for item in differences],
            )
        )
    return lines


def _price_check_lines(result: TermSheetCompareResult, columns: _Columns) -> list[Line]:
    """The stated-price check, when any sheet states a price; an empty cell for a sheet that states none."""
    checks = [outcome.price_check for outcome in result.sheets]
    if all(check is None for check in checks):
        return []

    def cells(read: str) -> list[EquityQuantity | str]:
        values: list[EquityQuantity | str] = []
        for check in checks:
            if check is None:
                values.append(_EMPTY)
                continue
            value = getattr(check, read)
            values.append(value if isinstance(value, EquityQuantity) else str(value))
        return values

    verdicts: list[EquityQuantity | str] = [_EMPTY if check is None else check.verdict for check in checks]
    places: list[EquityQuantity | str] = [
        _EMPTY if check is None else given("count", Decimal(check.compared_places)) for check in checks
    ]
    cut: list[EquityQuantity | str] = [_EMPTY if check is None else yes_no(check.rounded_down) for check in checks]
    return [
        columns.line(
            "price_check_places", "Stated price: places compared", places, "the places it is typed with, at least 2"
        ),
        columns.line(
            "price_check_difference",
            "Stated price: computed - stated",
            cells("difference"),
            "exact, shown to its places",
        ),
        columns.line(
            "price_check_verdict",
            "Stated price: verdict",
            verdicts,
            "consistent when the computed price rounded half away from zero to those places is the stated one",
        ),
        columns.line(
            "price_check_rounded_down", "Stated price: the computed one cut down", cut, "floor to those places"
        ),
        columns.line(
            "price_check_implied_shares",
            "Pre-money shares the stated price implies",
            cells("implied_pre_money_shares"),
            "V / stated price",
        ),
        columns.line(
            "price_check_shares", "Pre-money shares at the computed price", cells("pre_money_shares"), "V / p"
        ),
        columns.line(
            "price_check_shares_difference",
            "Implied - computed pre-money shares",
            cells("pre_money_shares_difference"),
            "above 0: the sheet's price counts more pre-money shares than this cap table; below 0, fewer",
        ),
    ]


def _exit_lines(result: TermSheetCompareResult, columns: _Columns) -> list[Line]:
    """Each exit: each group's payout (and the difference where compared), the preferences paid, each class's choice."""
    outcomes = result.sheets
    lines = []
    for exit_index, first in enumerate(outcomes[0].exits):
        label = f"Exit ${first.exit_amount.rounded:,f}: "
        prefix = f"exit_{exit_index + 1}"
        for position, group in enumerate(result.groups):
            lines.append(
                columns.line(
                    f"{prefix}_{group}",
                    f"{label}{_GROUP_NAMES[group]}",
                    [outcome.exits[exit_index].payouts[position].payout for outcome in outcomes],
                    "the waterfall, every preference honoured; cents by largest remainder",
                    _payout_differences(result.differences, exit_index, group),
                )
            )
        lines.append(
            columns.line(
                f"{prefix}_preferences",
                f"{label}preferences paid",
                [outcome.exits[exit_index].preferences_paid for outcome in outcomes],
                "classes that stay",
            )
        )
        for position, item in enumerate(first.classes):
            lines.append(
                columns.line(
                    f"{prefix}_class_{position + 1}",
                    f"{label}{item.label} converts",
                    [yes_no(outcome.exits[exit_index].classes[position].converts) for outcome in outcomes],
                    "only when converting pays strictly more; a tie stays",
                )
            )
    return lines


def _flag_words(flag: TermSheetFlag, result: TermSheetCompareResult) -> str:
    """What a flag means for the founder, in plain words, naming the sheets it holds on; none ranks the sheets."""
    holding = [outcome.index for outcome in result.sheets if flag in outcome.flags]
    on = f"{_sheets_text(holding)}: " if holding else ""
    words: dict[TermSheetFlag, str] = {
        "one_sheet_only": "One term sheet was given: it is worked on its own and nothing is set beside it",
        "amounts_differ": "The sheets raise different amounts, so a payout at one exit value is not like for like "
        "between them: the company that raised more holds more cash, and no exit value here counts it. Payout "
        "differences are shown only between sheets that raise the same amount",
        "different_pools_paid_at_exit": "The sheets leave different unissued pools, and as_common pays every unissued "
        "share at an exit as if granted and exercised, so part of each payout difference is the larger pool being "
        "paid; with left_out the unissued pool takes nothing",
        "pool_in_pre_money_lowers_price": "the new pool is made inside the pre-money, so the existing holders pay for "
        "it: the effective pre-money and the price are below the headline",
        "pool_in_post_money_dilutes_investor": "the pool is topped up after the money, so the new money owns less than "
        "investment / post-money",
        "post_money_excludes_pool_top_up": "the sheet states a post-money and tops the pool up after the money, so "
        "every share at the sheet's price comes to more than that post-money, by the new pool's value at that price; "
        "which one the sheet means is a question for the lawyer",
        "pool_already_large_enough": "today's pool, as the sheet's percent counts it, already meets the sheet's "
        "target, so no new pool shares are made",
        "conversions_bought_by_pre_money": "the SAFE and note shares come out of the pre-money, so the pre-round "
        "holders' stake falls by more than the share sold",
        "discount_beat_cap": "a discount gave a lower price than the cap under this sheet",
        "note_interest_converts": "note interest converts too, so a note gets more than its principal's worth of "
        "shares",
        "converted_below_sheet_price": "a SAFE or note converts below the sheet's price. Its preference here is its "
        "multiple of the amount converted, which is less than its shares' value at the sheet's price; a sheet whose "
        "series gives the converted shares a preference on that value owes them more at a low exit, and the other "
        "holders less. Which one the sheet means is a question for the lawyer",
        "price_below_existing_series_price": "the sheet prices below what an existing series paid per share, a down "
        "round for that series. No anti-dilution adjustment is applied (not modelled); if that series has "
        "anti-dilution protection, its conversion would be adjusted and this sheet's ownership and payouts would "
        "differ from those shown",
        "seniority_assumed_pari_passu": f"a rank was not given for {_unranked_text(result, holding)}, and a series "
        "given no rank is taken as rank 1: paid first, side by side (pari passu) with every other rank-1 class and "
        "ahead of any class given a later rank. Another rank changes who is paid first at a low exit, and every "
        "payout there",
        "stated_price_mismatch": "the price the sheet states is not the computed one rounded to the places it is "
        "typed with (at least two). The sheet may count a different fully diluted total (SAFEs, the pool or granted "
        "options counted another way, or a pool percent on another basis); the implied pre-money shares line shows "
        "how many shares its price implies",
        "stated_price_rounded_down": "the sheet's price is the computed one cut down to its places, not rounded, so "
        "the new money gets slightly more shares than the valuation gives; how the price is rounded is a question for "
        "the lawyer",
    }
    return f"{on}{words[flag]}"


def term_sheet_compare_sheet(result: TermSheetCompareResult) -> Sheet:
    """The comparison's lines: the summary, today's cap table, each sheet's terms, its round, the stated-price check,
    each exit, then the flags."""
    columns = _Columns(result)
    lines = (
        _summary_lines(result, columns)
        + _cap_table_lines(result, columns)
        + _terms_lines(result, columns)
        + _round_lines(result, columns)
        + _price_check_lines(result, columns)
        + _exit_lines(result, columns)
    )
    blank = tuple(_EMPTY for _ in columns.names())[1:]
    lines += [Line(f"flag_{flag}", "Flag", (flag, *blank), _flag_words(flag, result)) for flag in result.flags]
    return Sheet(_TITLE, _HEADING, columns.names(), tuple(lines), result.assumptions)
