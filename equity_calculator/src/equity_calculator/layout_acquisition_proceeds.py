"""What each holder takes home from an acquisition LOI (the ``Acquisition proceeds`` sheet): one column per point.

The columns are at close, with the escrow released and none of the earn-out earned, at the founder's own part of the
earn-out (only when the founder gives one) and at most. The summary comes first (the founders' payout at each point and
their two shares of the price), then the LOI as given, how the price is used, the amount the holders share at each
point, a block per holder group (its payout at each point, per share, what is at risk, the other convention's at-close
figure and what a carve-out from the price costs it), each point's waterfall (each series' choice as a blue or grey
verdict, each option line's moneyness, the common's per-share part and the preferences paid), the total paid as a live
sum of the payouts, the carve-out, and the flags in plain words. A cell that does not apply is empty. No line carries a
formula but the totals, and no line says whether to sign.
"""

from __future__ import annotations

from decimal import Decimal

from equity_calculator.acquisition_proceeds import escrow_bearers, escrow_held_series, holder_name
from equity_calculator.schemas.equity_acquisition_proceeds import (
    AcquisitionFlag,
    AcquisitionProceedsResult,
    EscrowAllocation,
    HolderProceeds,
    PointResult,
)
from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.sheet_parts import GIVEN, Line, Sheet, given, given_percent

__all__ = ["acquisition_proceeds_sheet"]

_TITLE = "Acquisition proceeds"
_HEADING = (
    "What each holder takes home from an acquisition LOI: at close, with the escrow released, and with the earn-out "
    "earned (never a recommendation)"
)
_AT_CLOSE = "At close"
_NONE_EARNED = "Escrow released, none earned"
_AT_MOST = "At most"
_EMPTY = ""
# An optional input left out is never read as none here: a label changes no figure, and no earn-out part is picked.
_LABEL_NOT_GIVEN = "not given (a label; changes no figure)"
_PART_NOT_GIVEN = "not given: no column is worked for a part; the calculator never picks one"
_CONVERTS = "converts"
_STAYS = "stays"
_OTHER: dict[EscrowAllocation, EscrowAllocation] = {
    "contingent_consideration": "pro_rata_withheld",
    "pro_rata_withheld": "contingent_consideration",
}


def _money(value: EquityQuantity) -> str:
    """A money or price figure as the report prints it, for a flag's sentence."""
    return f"${value.rounded:,f}"


def _joined(names: list[str]) -> str:
    """``a``, ``a and b``, ``a, b and c``."""
    if len(names) <= 1:
        return _EMPTY.join(names)
    return f"{', '.join(names[:-1])} and {names[-1]}"


def _name(row: HolderProceeds) -> str:
    return holder_name(row.holder, row.index)


def _label(row: HolderProceeds) -> str:
    name = _name(row)
    return name[0].upper() + name[1:]


def _key(row: HolderProceeds) -> str:
    return row.holder if row.index is None else f"{row.holder}_{row.index}"


def _columns(result: AcquisitionProceedsResult) -> tuple[str, ...]:
    """The value columns: at close, none earned, the founder's part as typed (when given), at most."""
    inputs = result.inputs
    columns = [_AT_CLOSE, _NONE_EARNED]
    if inputs.earn_out_partial_percent is not None:
        columns.append(f"{inputs.earn_out_partial_percent}% earned")
    elif inputs.earn_out_partial_amount is not None:
        columns.append(f"${inputs.earn_out_partial_amount:,f} earned")
    columns.append(_AT_MOST)
    return tuple(columns)


class _Grid:
    """Builds a line's values for this result's columns: in every column, the first only, or the first and last."""

    def __init__(self, width: int) -> None:
        self.width = width

    def first(self, value: EquityQuantity | str) -> tuple[EquityQuantity | str, ...]:
        return (value, *([_EMPTY] * (self.width - 1)))

    def last(self, value: EquityQuantity | str) -> tuple[EquityQuantity | str, ...]:
        return (*([_EMPTY] * (self.width - 1)), value)

    def ends(self, first: EquityQuantity | str, last: EquityQuantity | str) -> tuple[EquityQuantity | str, ...]:
        return (first, *([_EMPTY] * (self.width - 2)), last)


def _payouts(row: HolderProceeds) -> tuple[EquityQuantity | str, ...]:
    """A holder's payout in every column, the founder's part only when given."""
    middle = () if row.part_earned is None else (row.part_earned,)
    return (row.at_close, row.none_earned, *middle, row.at_most)


def _summary_lines(result: AcquisitionProceedsResult, grid: _Grid) -> list[Line]:
    summary = result.summary
    lines = [
        Line("summary_founders", "Founders take home", _payouts(result.holders[0]), "the founders' row below"),
        Line(
            "summary_share_of_headline",
            "Founders' share of the headline",
            grid.first(summary.founders_share_of_headline_at_close),
            "founders at close / headline",
        ),
        Line(
            "summary_share_of_most_price",
            "Founders' share of the most the price can reach (headline + earn-out on top)",
            grid.last(summary.founders_share_of_most_price),
            "founders at most / (headline + earn-out on top)",
        ),
    ]
    other = summary.founders_at_close_other_convention
    allocation = result.inputs.escrow_allocation
    if other is not None and allocation is not None:
        lines.append(
            Line(
                "summary_other_convention",
                f"Founders at close under {_OTHER[allocation]}",
                grid.first(other),
                "the founders' row's at-close figure under the convention not given",
            )
        )
    return lines


def _text_or_not_given(value: object) -> tuple[str, str]:
    """An optional label's value and how: the value as given, or "not given", which changes no figure."""
    return ("not given", _LABEL_NOT_GIVEN) if value is None else (str(value), GIVEN)


def _loi_lines(result: AcquisitionProceedsResult, grid: _Grid) -> list[Line]:
    """The LOI's terms as given, in the first column."""
    inputs = result.inputs
    lines = [
        Line("headline_price", "Headline price (H)", grid.first(given("money", inputs.headline_price)), GIVEN),
        Line(
            "debt_repaid_at_close",
            "Debt repaid at close (D)",
            grid.first(given("money", inputs.debt_repaid_at_close)),
            GIVEN,
        ),
        Line("transaction_fees", "Transaction fees (F)", grid.first(given("money", inputs.transaction_fees)), GIVEN),
        Line("escrow_amount", "Escrow or holdback (X)", grid.first(given("money", inputs.escrow_amount)), GIVEN),
    ]
    if inputs.escrow_amount > 0:
        months: EquityQuantity | str = (
            "not given" if inputs.escrow_months is None else given("months", Decimal(inputs.escrow_months))
        )
        allocation, allocation_how = _text_or_not_given(inputs.escrow_allocation)
        lines += [
            Line(
                "escrow_months",
                "Escrow released after",
                grid.first(months),
                _LABEL_NOT_GIVEN if inputs.escrow_months is None else GIVEN,
            ),
            Line("escrow_allocation", "Escrow convention", grid.first(allocation), allocation_how),
        ]
    if inputs.earn_out_max is not None:
        lines += [
            Line("earn_out_max", "Earn-out at most (E)", grid.first(given("money", inputs.earn_out_max)), GIVEN),
            Line("earn_out_basis", "Earn-out basis", grid.first(str(inputs.earn_out_basis)), GIVEN),
        ]
        part: EquityQuantity | str = "not given"
        if inputs.earn_out_partial_percent is not None:
            part = given_percent(inputs.earn_out_partial_percent)
        elif inputs.earn_out_partial_amount is not None:
            part = given("money", inputs.earn_out_partial_amount)
        lines.append(
            Line(
                "earn_out_part",
                "The founder's own expected part of the earn-out",
                grid.first(part),
                _PART_NOT_GIVEN if part == "not given" else "given, the founder's own; never picked by the calculator",
            )
        )
    if inputs.carve_out_amount is not None:
        lines += [
            Line("carve_out_amount", "Carve-out (C)", grid.first(given("money", inputs.carve_out_amount)), GIVEN),
            Line("carve_out_source", "Carve-out paid", grid.first(str(inputs.carve_out_source)), GIVEN),
        ]
    form, form_how = _text_or_not_given(inputs.consideration_form)
    lines.append(Line("consideration_form", "Consideration form", grid.first(form), form_how))
    if inputs.options:
        treatment, treatment_how = _text_or_not_given(inputs.option_treatment)
        lines.append(Line("option_treatment", "Option treatment", grid.first(treatment), treatment_how))
    lines.append(
        Line(
            "outstanding_safes_and_notes",
            "SAFEs and notes outstanding",
            grid.first(given("count", Decimal(inputs.outstanding_safes_and_notes))),
            GIVEN,
        )
    )
    return lines


def _uses_lines(result: AcquisitionProceedsResult, grid: _Grid) -> list[Line]:
    """How the price is used, in the first column."""
    uses = result.uses
    lines = [
        Line(
            "closing_cash",
            "Closing cash the holders share (N)",
            grid.first(uses.closing_cash),
            "headline - debt - fees - carve-out from the price - earn-out inside the price - escrow",
        ),
        Line(
            "net_proceeds_at_most",
            "What the holders share at most",
            grid.first(uses.net_proceeds_at_most),
            "closing cash + escrow + earn-out",
        ),
        Line(
            "most_price",
            "The most the price can reach",
            grid.first(uses.most_price),
            "headline + earn-out on top of it",
        ),
    ]
    if uses.earn_out_inside_price.exact > 0:
        lines.append(
            Line(
                "price_less_earn_out_inside",
                "Headline without the earn-out it counts",
                grid.first(uses.price_less_earn_out_inside),
                "headline - earn-out inside the price",
            )
        )
    return lines


def _shared_line(result: AcquisitionProceedsResult) -> Line:
    """The amount the holders share at each point."""
    if result.inputs.escrow_allocation == "pro_rata_withheld":
        how = (
            "closing cash; the escrow-released column's payouts × closing cash / (closing cash + escrow); then + "
            "escrow, + the founder's part of the earn-out, + all of it"
        )
    else:
        how = "closing cash; + escrow; + the founder's part of the earn-out; + all of it"
    return Line("amount_shared", "Amount the holders share", tuple(point.amount_shared for point in result.points), how)


def _holder_lines(result: AcquisitionProceedsResult, row: HolderProceeds, grid: _Grid) -> list[Line]:
    """One holder group's block."""
    key, label = _key(row), _label(row)
    noun = "options" if row.holder == "option_line" else "shares"
    lines = [Line(f"{key}_shares", f"{label}: {noun}", grid.first(row.shares), GIVEN)]
    if row.strike_price is not None:
        lines.append(Line(f"{key}_strike", f"{label}: strike", grid.first(row.strike_price), GIVEN))
    how = (
        "shares × (the common's per-share part - strike), when the strike is below it"
        if row.holder == "option_line"
        else "the waterfall at each point's amount"
    )
    lines += [
        Line(f"{key}_payout", f"{label}: payout", _payouts(row), how),
        Line(
            f"{key}_per_share",
            f"{label}: payout per share",
            grid.ends(row.per_share_at_close, row.per_share_at_most),
            "payout / shares",
        ),
        Line(
            f"{key}_escrow_at_risk",
            f"{label}: escrow at risk",
            grid.first(row.escrow_at_risk),
            "none earned - at close",
        ),
        Line(
            f"{key}_earn_out_at_stake",
            f"{label}: earn-out at stake",
            grid.first(row.earn_out_at_stake),
            "at most - none earned",
        ),
    ]
    if row.earned_at_percent is not None:
        lines.append(
            Line(
                f"{key}_earned_at_part",
                f"{label}: earned at the founder's part",
                grid.first(row.earned_at_percent),
                "the founder's part earned - none earned",
            )
        )
    allocation = result.inputs.escrow_allocation
    if row.at_close_other_convention is not None and allocation is not None:
        lines.append(
            Line(
                f"{key}_other_convention",
                f"{label}: at close under {_OTHER[allocation]}",
                grid.first(row.at_close_other_convention),
                "the same LOI under the convention not given",
            )
        )
    if row.carve_out_cost_at_close is not None and row.carve_out_cost_at_most is not None:
        lines.append(
            Line(
                f"{key}_carve_out_cost",
                f"{label}: carve-out cost",
                grid.ends(row.carve_out_cost_at_close, row.carve_out_cost_at_most),
                "the payout with the carve-out added back to the price, less the payout as given",
            )
        )
    return lines


def _point_lines(result: AcquisitionProceedsResult) -> list[Line]:
    """Each point's waterfall: the series' choices, the lines' moneyness, the per-share parts, the preferences paid."""
    points = result.points
    lines = []
    for index in range(len(result.inputs.series)):
        number = index + 1
        lines.append(
            Line(
                f"series_{number}_choice",
                f"Series {number}: choice",
                tuple(_CONVERTS if point.series_converts[index] else _STAYS for point in points),
                "converts only when that pays strictly more, at each point's amount",
                verdict=True,
            )
        )
    for index in range(len(result.inputs.options)):
        number = index + 1
        lines.append(
            Line(
                f"option_line_{number}_moneyness",
                f"Option line {number}: against the strike",
                tuple(point.option_lines_moneyness[index] for point in points),
                "the strike against the common's per-share part (waterfall)",
                verdict=True,
            )
        )
    pro_rata = result.inputs.escrow_allocation == "pro_rata_withheld"
    lines += [
        Line(
            "common_per_share",
            "Common's per-share part (waterfall)",
            tuple(point.common_per_share for point in points),
            "from the escrow-released run at close, before the escrow is withheld; options are in or out of the money "
            "on this figure"
            if pro_rata
            else "the waterfall's per-share part, the in-the-money strikes added back; options are in or out of the "
            "money on this figure",
        ),
        Line(
            "common_per_share_paid",
            "Common's per-share part paid",
            tuple(point.common_per_share_paid for point in points),
            "founders' payout / founders' shares",
        ),
        Line(
            "preferences_paid",
            "Preferences paid",
            tuple(point.preferences_paid for point in points),
            "rank by rank, pro rata in a rank" + (", × the pro-rata factor at close" if pro_rata else ""),
        ),
    ]
    return lines


def _plural(count: int, one: str, many: str) -> str:
    return one if count == 1 else many


def _founders_and_other(result: AcquisitionProceedsResult) -> str:
    others = any(row.holder == "other_common" for row in result.holders)
    return "the founders and the other common" if others else "the founders"


def _common_nothing_at_close(result: AcquisitionProceedsResult) -> str:
    """``common_paid_nothing_at_close`` in the words of the convention in use."""
    who = _founders_and_other(result)
    earn_out = result.inputs.earn_out_max is not None
    earn_out_pays = earn_out and result.holders[0].at_most.exact > 0
    only_earn_out = "; only the earn-out can pay them" if earn_out_pays else ""
    match result.inputs.escrow_allocation:
        case "contingent_consideration":
            return (
                f"At close the preferences take all of the closing cash: {who} take nothing at close, and share only "
                f"in what the escrow's release{' or the earn-out' if earn_out else ''} adds past the preferences"
            )
        case "pro_rata_withheld":
            return (
                f"Even with the escrow released the preferences take everything, so {who} take nothing at close or "
                f"when the escrow is released{only_earn_out}"
            )
        case None:
            return f"At close the preferences take all of the closing cash: {who} take nothing at close{only_earn_out}"


def _common_nothing_at_most(result: AcquisitionProceedsResult) -> str:
    """``common_paid_nothing_at_most``, opening with what the LOI holds back: escrow, earn-out, both or neither."""
    escrow = result.inputs.escrow_amount > 0
    earn_out = result.inputs.earn_out_max is not None
    match escrow, earn_out:
        case True, True:
            opening = "Even with the escrow released and the whole earn-out earned, the preferences take everything"
        case True, False:
            opening = "Even with the escrow released, the preferences take everything"
        case False, True:
            opening = "Even with the whole earn-out earned, the preferences take everything"
        case _:
            opening = "At this price the preferences take everything"
    return f"{opening}: {_founders_and_other(result)} take nothing from this LOI"


def _convention_words(result: AcquisitionProceedsResult) -> str:
    """``escrow_convention_changes_payouts``: the other convention, who differs, and who sets it."""
    allocation = result.inputs.escrow_allocation
    other = _OTHER[allocation] if allocation is not None else _EMPTY
    differ = [
        row
        for row in result.holders
        if row.at_close_other_convention is not None and row.at_close_other_convention.exact != row.at_close.exact
    ]
    founders = result.holders[0]
    founders_words = ""
    if founders in differ and founders.at_close_other_convention is not None:
        founders_words = (
            f": the founders would take {_money(founders.at_close_other_convention)} instead of "
            f"{_money(founders.at_close)}"
        )
    who_sets = (
        "Which convention applies is set by the charter's escrow provision and the merger agreement"
        if result.inputs.series
        else "With no preferred stock the two differ only through the option lines; how the escrow is withheld from a "
        "cashed-out option is set by the merger agreement, not the charter"
    )
    return (
        f"Under {other} the at-close payouts would differ for {_joined([_name(row) for row in differ])}"
        f'{founders_words} (each holder\'s figure is in its "at close under {other}" line). {who_sets}'
    )


def _lines_out(point: PointResult) -> list[int]:
    return [number for number, word in enumerate(point.option_lines_moneyness, start=1) if word != "in_the_money"]


def _option_lines_text(numbers: list[int]) -> str:
    return f"{_plural(len(numbers), 'option line', 'option lines')} {_joined([str(number) for number in numbers])}"


def _flag_words(flag: AcquisitionFlag, result: AcquisitionProceedsResult) -> str:
    """What a flag means for the founder, in plain words; none says whether to sign."""
    inputs, uses, points = result.inputs, result.uses, result.points
    founders = result.holders[0]
    close, most = points[0], points[-1]
    held = escrow_held_series(result.holders, points)
    changed = [
        number
        for number in range(1, len(inputs.series) + 1)
        if len({point.series_converts[number - 1] for point in points}) > 1
    ]
    out_close, out_most = _lines_out(close), _lines_out(most)
    pro_rata = inputs.escrow_allocation == "pro_rata_withheld"
    carve_out = _EMPTY if result.carve_out_paid is None else _money(result.carve_out_paid)
    cost_close = founders.carve_out_cost_at_close
    cost_most = founders.carve_out_cost_at_most
    words: dict[AcquisitionFlag, str] = {
        "nothing_paid_at_close": "The holders share nothing at close: every dollar they take depends on the escrow "
        "being released or the earn-out being earned",
        "common_paid_nothing_at_close": _common_nothing_at_close(result),
        "common_paid_nothing_at_most": _common_nothing_at_most(result),
        "escrow_borne_below_paid_preferences": "Under the contingent-consideration convention the closing cash pays "
        f"series {_joined([str(number) for number in held])}'s "
        f"{_plural(len(held), 'preference', 'preferences')} in full, so if the escrow is lost, all of the loss falls "
        f"on {_joined([_name(row) for row in escrow_bearers(result.holders)])}, as the NVCA model charter's footnote "
        "shows",
        "escrow_convention_changes_payouts": _convention_words(result),
        "conversion_changes_between_points": (
            f"Series {_joined([str(number) for number in changed])} "
            f"{_plural(len(changed), 'stays at one point and converts', 'each stay at one point and convert')} at "
            "another: each point re-applies the waterfall to the whole amount paid by then, so whether a series takes "
            "its preference or converts depends on how much of the escrow and earn-out is paid"
        ),
        "options_not_in_the_money_at_close": (
            f"At close the common's per-share part{' before the escrow is withheld' if pro_rata else ''} "
            f"({_money(close.common_per_share)}) is at or below the strike of {_option_lines_text(out_close)}: "
            f"{_plural(len(out_close), 'it is', 'they are')} at the money or underwater and "
            f"{_plural(len(out_close), 'takes', 'take')} nothing at close; what happens to such an option is in the "
            "plan's terms"
        ),
        "options_not_in_the_money_at_most": (
            f"Even at most the common's per-share part ({_money(most.common_per_share)}) is at or below the strike of "
            f"{_option_lines_text(out_most)}: {_plural(len(out_most), 'it takes', 'they take')} nothing from this LOI"
        ),
        "partial_earn_out_not_given": "An earn-out is given with no part the founder expects: only none and all of it "
        "are shown; the calculator never picks a part, so give the founder's own, as a percent or in dollars, to see "
        "one",
        "headline_counts_earn_out": f"The headline price counts an earn-out of {_money(uses.earn_out_inside_price)} "
        f"that may never be paid: the price without it is {_money(uses.price_less_earn_out_inside)}",
        "carve_out_comes_from_price": (
            f"A carve-out of {carve_out} is paid out of the price before any holder, so the holders share {carve_out} "
            "less at every point. Who bears it depends on where the price sits against the preferences: the founders "
            f"bear {_money(cost_close) if cost_close is not None else _EMPTY} of it at close and "
            f"{_money(cost_most) if cost_most is not None else _EMPTY} in the at-most column; each holder's part is "
            'in its "carve-out cost" lines. It is shown paid in full at close; investors and buyers often seek to '
            "subject carve-out payments to the same escrow and earn-out as the stockholders, which is not modelled"
        ),
        "carve_out_paid_by_buyer": f"The carve-out of {carve_out} is paid by the buyer beyond the price: it lowers no "
        "holder's take and is in no total; whether and when it is paid is in its plan's terms, often continued "
        "employment",
        "stock_consideration": "Some or all of the price is in the buyer's stock: its dollars here are the LOI's "
        "figure, and the stock's value at close and later can differ",
        "no_series_given": "No preferred series is given, so every dollar is shared as common: if the company has sold "
        "preferred stock, give each series, since its preference is paid first",
        "no_option_lines_given": "No option line is given, so no option holder takes part: if vested or accelerated "
        "options will be cashed out at close, give each line, since they share the common's part",
    }
    return words[flag]


def acquisition_proceeds_sheet(result: AcquisitionProceedsResult) -> Sheet:
    """The acquisition proceeds lines: the summary, the LOI, the uses, each holder's block, each point's waterfall, the
    live total, the carve-out and the flags."""
    columns = _columns(result)
    grid = _Grid(len(columns))
    lines = _summary_lines(result, grid) + _loi_lines(result, grid) + _uses_lines(result, grid)
    lines.append(_shared_line(result))
    for row in result.holders:
        lines += _holder_lines(result, row, grid)
    lines += _point_lines(result)
    lines.append(
        Line(
            "total",
            "Total paid to the holders",
            tuple(point.total for point in result.points),
            "every payout, cents by largest remainder (= the amount shared)",
            tuple(f"{_key(row)}_payout" for row in result.holders),
        )
    )
    if result.carve_out_paid is not None:
        how = (
            "paid by the buyer, outside every total"
            if result.inputs.carve_out_source == "on_top"
            else "paid out of the price at close, before any holder"
        )
        lines.append(Line("carve_out_paid", "Carve-out", grid.first(result.carve_out_paid), how))
    lines += [Line(f"flag_{flag}", "Flag", grid.first(flag), _flag_words(flag, result)) for flag in result.flags]
    return Sheet(_TITLE, _HEADING, columns, tuple(lines), result.assumptions)
