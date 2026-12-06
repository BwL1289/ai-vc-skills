"""The founders' split (the ``Founder split`` sheet): whole shares and the fully diluted share, vesting, a departure.

One value column. The inputs come first, then each founder's share of the founder stock, exact and whole shares and
their share of the fully diluted shares, then the founder stock, the reserve and the fully diluted shares (the two
totals as live ``=SUM`` formulas over whole shares), then the equal split, labelled an arithmetic baseline and never a
recommendation, then each founder's vesting at the month asked about, then the departure with the percents after it
two ways (neither called the result), then the flags in plain words. Values only, but for the two totals; no line
says what split is fair.
"""

from __future__ import annotations

from decimal import Decimal

from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_founder_split import (
    Departure,
    Founder,
    FounderSplitFlag,
    FounderSplitResult,
    FounderVestingRow,
    SplitMode,
    VestingStatus,
    trigger_answer_read,
)
from equity_calculator.sheet_parts import GIVEN, Line, Sheet, given, given_percent, yes_no

_TITLE = "Founder split"
_HEADING = (
    "The founders' split in whole shares and of the fully diluted shares, vesting at a month, a departure with the "
    "percents after it two ways, and the equal split as arithmetic, not a recommendation"
)
_COLUMNS = ("This split",)
_EQUAL = "Equal split (arithmetic baseline, not a recommendation)"
_ONE_OF_TWO = "one of two views; the stock agreement and the board decide which applies"
_MODE_WORDS: dict[SplitMode, str] = {
    "percent": "percents of the founder stock",
    "weight": "points (weights), normalised",
    "shares": "share counts",
}
_AGREED_HOW: dict[SplitMode, str] = {
    "percent": "percent given",
    "weight": "points / points in all (normalised)",
    "shares": "shares given / founder stock",
}
_RESERVE_EXACT_HOW = {True: "r·FD", False: "N·r/(1 - r): the reserve that is exactly r of N + R"}
_ACCELERATION_NAMES = {
    "none": "no acceleration",
    "single_trigger": "single trigger",
    "double_trigger": "double trigger",
}


def _month(month: int) -> str:
    return f"month {month}"


def _months(count: int) -> str:
    return f"{count} month" if count == 1 else f"{count} months"


def _name(result: FounderSplitResult, index: int) -> str:
    """``Founder i``, with the role in brackets when one is given."""
    role = result.inputs.founders[index - 1].role
    return f"Founder {index}" if role is None else f"Founder {index} ({role})"


def _given_value(founder: Founder) -> EquityQuantity:
    """What the founder gave: a percent as the fraction it names, points as a count, or a share count."""
    if founder.percent is not None:
        return given_percent(founder.percent)
    if founder.weight is not None:
        return given("count", founder.weight)
    return given("shares", Decimal(founder.shares or 0))


def _input_lines(result: FounderSplitResult) -> list[Line]:
    """The inputs, as given."""
    inputs = result.inputs
    lines = [Line("split_mode", "Split given as", (_MODE_WORDS[result.split_mode],), GIVEN)]
    for index, founder in enumerate(inputs.founders, start=1):
        lines.append(Line(f"founder_{index}_given", f"{_name(result, index)}: given", (_given_value(founder),), GIVEN))
    if result.weight_total is not None:
        lines.append(Line("weight_total", "Points in all", (result.weight_total,), "the founders' points added up"))
    if inputs.founder_shares is not None:
        lines.append(
            Line(
                "founder_shares_given",
                "Founder stock to issue (N)",
                (given("shares", Decimal(inputs.founder_shares)),),
                GIVEN,
            )
        )
    if inputs.fully_diluted_shares is not None:
        lines.append(
            Line(
                "fully_diluted_given",
                "Fully diluted target (FD)",
                (given("shares", Decimal(inputs.fully_diluted_shares)),),
                GIVEN,
            )
        )
    if inputs.reserve_percent_of_fully_diluted is not None:
        lines.append(
            Line(
                "reserve_percent_given",
                "Reserve: percent of fully diluted (r)",
                (given_percent(inputs.reserve_percent_of_fully_diluted),),
                GIVEN,
            )
        )
    if inputs.reserve_shares is not None:
        lines.append(
            Line(
                "reserve_shares_given",
                "Reserve: shares given",
                (given("shares", Decimal(inputs.reserve_shares)),),
                GIVEN,
            )
        )
    if inputs.as_of_month is not None:
        lines.append(Line("as_of_month", "Month asked about (m)", (_month(inputs.as_of_month),), GIVEN))
    if inputs.change_of_control_month is not None:
        lines.append(
            Line("change_of_control_month", "Change of control (c)", (_month(inputs.change_of_control_month),), GIVEN)
        )
    if inputs.departed_founder is not None and inputs.departure_month is not None:
        lines += [
            Line("departed_founder", "Departed founder (k)", (_name(result, inputs.departed_founder),), GIVEN),
            Line("departure_month", "Departure (t)", (_month(inputs.departure_month),), GIVEN),
        ]
    if inputs.departure_counts_as_trigger is not None:
        lines.append(
            Line(
                "departure_counts_as_trigger",
                "Departure counts as the double trigger's termination",
                (yes_no(inputs.departure_counts_as_trigger),),
                _trigger_answer_how(result),
            )
        )
    return lines


def _trigger_answer_how(result: FounderSplitResult) -> str:
    """Where the founders' answer on a double trigger comes from, and why no figure reads it when none does."""
    inputs = result.inputs
    if trigger_answer_read(inputs, result.departure):
        return "given, as the stock agreement says"
    departed, month, change = inputs.departed_founder, inputs.departure_month, inputs.change_of_control_month
    if departed is None or month is None or inputs.founders[departed - 1].acceleration != "double_trigger":
        reason = "the departed founder has no double trigger"
    elif change is None or change > month:
        reason = "no change of control falls at or before the departure"
    elif result.departure is None or result.departure.shares.exact == 0:
        reason = "the departed founder holds no whole share"
    else:
        reason = "the departure is not worked, because a term it reads is missing"
    return f"given; not read: {reason}"


def _founder_lines(result: FounderSplitResult) -> list[Line]:
    """Each founder's share of the founder stock, exact and whole shares, and of the fully diluted shares."""
    mode = result.split_mode
    lines = []
    for row in result.founders:
        name = _name(result, row.index)
        key = f"founder_{row.index}"
        lines.append(
            Line(f"{key}_agreed", f"{name}: share of founder stock", (row.agreed_fraction,), _AGREED_HOW[mode])
        )
        if mode != "shares":
            lines.append(
                Line(f"{key}_exact", f"{name}: exact shares", (row.exact_shares,), "share of founder stock · N")
            )
        whole_how = "as given" if mode == "shares" else "largest remainder; ties to the founder listed first"
        lines.append(Line(f"{key}_whole", f"{name}: whole shares", (row.whole_shares,), whole_how))
        if mode != "shares":
            lines.append(
                Line(
                    f"{key}_whole_fraction",
                    f"{name}: whole shares, of founder stock",
                    (row.whole_fraction,),
                    "whole shares / N",
                )
            )
        lines.append(Line(f"{key}_fd", f"{name}: of fully diluted", (row.fully_diluted_fraction,), "whole shares / FD"))
    return lines


def _reserve_how(result: FounderSplitResult) -> str:
    reserve = result.reserve
    if reserve is None:
        return "no reserve given"
    if reserve.given_as == "shares":
        return "given in shares"
    return "floor(r·FD)" if result.inputs.fully_diluted_shares is not None else "floor(N·r/(1 - r))"


def _total_lines(result: FounderSplitResult) -> list[Line]:
    """The founder stock and the fully diluted shares as live totals, and the reserve between them."""
    whole_keys = tuple(f"founder_{row.index}_whole" for row in result.founders)
    reserve = result.reserve
    reserve_shares = reserve.shares if reserve is not None else given("shares", Decimal(0))
    lines = [
        Line(
            "founder_stock", "Founder stock (N)", (result.founder_shares,), "every founder's whole shares", whole_keys
        ),
    ]
    fd_mode = result.inputs.fully_diluted_shares is not None
    if reserve is not None and reserve.given_as == "percent_of_fully_diluted":
        lines.append(
            Line(
                "reserve_exact",
                "Reserve: exact, before rounding down",
                (reserve.exact_shares,),
                _RESERVE_EXACT_HOW[fd_mode],
            )
        )
    lines.append(Line("reserve", "Reserve (R)", (reserve_shares,), _reserve_how(result)))
    if reserve is not None:
        lines.append(Line("reserve_fd", "Reserve: of fully diluted", (reserve.fully_diluted_fraction,), "R / FD"))
    lines.append(
        Line(
            "fully_diluted",
            "Fully diluted shares (FD)",
            (result.fully_diluted_shares,),
            "N + R",
            ("founder_stock", "reserve"),
        )
    )
    return lines


def _equal_lines(result: FounderSplitResult) -> list[Line]:
    """The equal split, four lines, each labelled an arithmetic baseline and never a recommendation."""
    equal = result.equal_split
    return [
        Line(
            "equal_counted",
            f"{_EQUAL}: founders counted",
            (given("count", Decimal(equal.founders_counted)),),
            "founders with a share above 0",
        ),
        Line("equal_fraction", f"{_EQUAL}: share of founder stock each", (equal.fraction,), "1 / n"),
        Line("equal_shares", f"{_EQUAL}: shares each", (equal.shares,), "N / n, exact, not whole shares"),
        Line("equal_fd", f"{_EQUAL}: of fully diluted each", (equal.fully_diluted_fraction,), "N / (n·FD)"),
    ]


_STATUS_WORDS: dict[VestingStatus, str] = {
    "no_shares": "no shares",
    "fully_vested": "fully vested at issue",
    "not_given": "not given",
    "field_missing": "not worked",
    "worked": "worked",
}
_ON_SCHEDULE = "0 before the cliff, else shares·min(s, T)/T, rounded down"
# How a row's vested total is computed when no acceleration fired (only these statuses have a total).
_VESTED_HOW: dict[VestingStatus, str] = {
    "worked": _ON_SCHEDULE,
    "fully_vested": "fully vested at issue",
    "no_shares": "no shares",
}


def _missing_why(row: FounderVestingRow) -> str:
    """Why the row names its missing terms: the schedule, the cliff and the start month are asked for always, with or
    without a month asked about; the acceleration term only when a figure here reads it."""
    reasons = []
    if any(name != "acceleration" for name in row.missing):
        reasons.append("the schedule, cliff and start month are always asked for")
    if "acceleration" in row.missing:
        reasons.append("a figure here reads the acceleration term")
    return ", ".join(reasons)


def _terms_how(founder: Founder, row: FounderVestingRow) -> str:
    """A founder's vesting terms in words, or why none are worked."""
    if row.status == "no_shares":
        return "no whole share, so nothing vests"
    if row.status == "fully_vested":
        return GIVEN
    if row.status == "not_given":
        return "nothing is assumed, so nothing is worked"
    if row.status == "field_missing":
        return f"missing {', '.join(row.missing)}: {_missing_why(row)}, and nothing is filled in"
    parts = [
        _months(founder.vesting_months or 0),
        f"{founder.cliff_months}-month cliff",
        f"starts month {founder.start_offset_months}",
    ]
    if founder.acceleration is None:
        parts.append("acceleration not given")
    elif founder.acceleration == "none":
        parts.append(_ACCELERATION_NAMES["none"])
    else:
        parts.append(f"{_ACCELERATION_NAMES[founder.acceleration]} {founder.acceleration_percent}%")
    return ", ".join(parts)


def _fired_how(result: FounderSplitResult, founder: Founder, row: FounderVestingRow) -> str:
    if row.fired_month is not None:
        return f"at month {row.fired_month} (company clock)"
    inputs = result.inputs
    change, departure, month = inputs.change_of_control_month, inputs.departure_month, inputs.as_of_month
    left = inputs.departed_founder == row.index and departure is not None and month is not None and departure <= month
    if founder.acceleration is None:
        if left and change is not None and departure is not None and departure < change:
            return "acceleration not given; the change of control falls after their departure"
        return "acceleration not given; no change of control falls in this row"
    if founder.acceleration == "none":
        return "no trigger"
    if change is None:
        return "never fires: no change of control month given"
    if left and departure is not None and departure < change:
        return "never fires: they left before the change of control"
    if left and founder.acceleration == "double_trigger" and inputs.departure_counts_as_trigger is False:
        return "never fires: the founders say this departure does not count"
    if founder.acceleration == "double_trigger" and not left:
        return f"not by month {month}: a double trigger also needs a departure the founders say counts"
    return f"not by month {month}"


def _vesting_lines(result: FounderSplitResult) -> list[Line]:
    """Each founder's terms, then their vested, unvested and returned shares at the month asked about."""
    inputs = result.inputs
    month = inputs.as_of_month
    lines = []
    for row in result.vesting:
        founder = inputs.founders[row.index - 1]
        name = _name(result, row.index)
        key = f"vesting_{row.index}"
        lines.append(
            Line(f"{key}_terms", f"{name}: vesting terms", (_STATUS_WORDS[row.status],), _terms_how(founder, row))
        )
        if month is None or row.vested is None or row.unvested is None or row.returned is None:
            continue
        schedule = _VESTED_HOW[row.status]
        if row.acceleration_fired and row.base_vested is not None and row.accelerated is not None:
            # The vesting scenario's order: on schedule, by acceleration, then the total, which is their sum.
            schedule = "on schedule + accelerated"
            lines += [
                Line(f"{key}_base_vested", f"{name}: vested on schedule", (row.base_vested,), _ON_SCHEDULE),
                Line(
                    f"{key}_accelerated",
                    f"{name}: vested by acceleration",
                    (row.accelerated,),
                    "part of the unvested when it fired",
                ),
            ]
        lines.append(Line(f"{key}_vested", f"{name}: vested at month {month}", (row.vested,), schedule))
        departed = (
            row.status == "worked"
            and inputs.departed_founder == row.index
            and inputs.departure_month is not None
            and inputs.departure_month <= month
        )
        unvested_how = "0: they have left; the rest is returned" if departed else "shares - vested"
        lines.append(Line(f"{key}_unvested", f"{name}: unvested", (row.unvested,), unvested_how))
        if departed and inputs.departure_month is not None:
            lines.append(
                Line(
                    f"{key}_returned",
                    f"{name}: returned to the company (left at month {inputs.departure_month})",
                    (row.returned,),
                    "shares - vested when they left",
                )
            )
        if row.vested_fraction is not None:
            lines.append(
                Line(f"{key}_share_vested", f"{name}: share vested", (row.vested_fraction,), "vested / shares")
            )
        if row.acceleration_fired is not None:
            lines.append(
                Line(
                    f"{key}_fired",
                    f"{name}: acceleration fired",
                    (yes_no(row.acceleration_fired),),
                    _fired_how(result, founder, row),
                )
            )
    return lines


def _served_how(departure: Departure) -> str:
    """The departure's clock: the months served on the founder's vesting clock, and, when they leave before their
    vesting starts, whether they keep nothing or keep what acceleration added."""
    served = departure.months_served
    if served is None:
        if departure.status == "fully_vested":
            return "company clock; fully vested at issue, so no vesting clock"
        return "company clock"
    if served >= 0:
        return f"company clock; {_months(served)} served on their vesting clock (t - start offset)"
    before = f"company clock; {served} months served on their vesting clock: leaves before their vesting starts"
    if departure.kept is None or departure.kept.exact == 0:
        return f"{before}; nothing has vested"
    fired = "" if departure.fired_month is None else f" at month {departure.fired_month} (company clock)"
    return f"{before}; nothing vests on schedule, and the shares kept come from acceleration that fired{fired}"


def _departure_lines(result: FounderSplitResult, departure: Departure) -> list[Line]:
    """The departure: months served, kept (on schedule and by acceleration first, when it fired) and returned, and the
    percents after it with the returned shares held and cancelled, side by side, neither called the result."""
    k, t = departure.founder, departure.departure_month
    name = _name(result, k)
    if departure.status == "not_worked":
        missing = ", ".join(departure.missing)
        return [
            Line(
                "departure", f"{name} leaves at month {t}: not worked", (f"missing {missing}",), "nothing is filled in"
            )
        ]

    kept, returned = departure.kept, departure.returned
    held, cancelled = departure.held, departure.cancelled
    if kept is None or returned is None or held is None:
        return []
    lines = [
        Line("departure", f"{name} leaves at month {t}: shares held", (departure.shares,), _served_how(departure)),
    ]
    kept_how = "vested when they leave, rounded down"
    on_schedule, by_acceleration = departure.kept_on_schedule, departure.kept_by_acceleration
    if departure.acceleration_fired and on_schedule is not None and by_acceleration is not None:
        # The vesting rows' order: on schedule, by acceleration, then the total kept, which is their sum.
        kept_how = "on schedule + accelerated"
        lines += [
            Line("departure_kept_on_schedule", f"{name}: vested on schedule, kept", (on_schedule,), _ON_SCHEDULE),
            Line(
                "departure_kept_by_acceleration",
                f"{name}: vested by acceleration, kept",
                (by_acceleration,),
                "part of the unvested when it fired",
            ),
        ]
    lines += [
        Line("departure_kept", f"{name}: vested, kept", (kept,), kept_how),
        Line(
            "departure_returned",
            f"{name}: unvested, returned to the company",
            (returned,),
            "back to the company, never to another founder",
        ),
    ]
    if departure.returned_fully_diluted_fraction is not None:
        lines.append(
            Line(
                "departure_returned_fd",
                "Returned shares: of fully diluted",
                (departure.returned_fully_diluted_fraction,),
                "returned / FD",
            )
        )
    if departure.acceleration_fired:
        lines.append(
            Line(
                "departure_fired",
                f"{name}: acceleration fired",
                (yes_no(True),),
                f"at month {departure.fired_month} (company clock)",
            )
        )
    for index, share in enumerate(held.founders_fraction, start=1):
        lines.append(
            Line(
                f"held_{index}",
                f"Returned shares held (FD unchanged): {_name(result, index)}, of fully diluted",
                (share,),
                _ONE_OF_TWO if index == 1 else "shares after / FD",
            )
        )
    lines += [
        Line("held_returned", "Returned shares held: by the company", (held.returned_fraction,), "returned / FD"),
        Line("held_reserve", "Returned shares held: reserve", (held.reserve_fraction,), "R / FD"),
        Line(
            "held_reserve_with_returned",
            "Returned shares held: reserve with the returned shares added (if the board adds them to the pool)",
            (held.reserve_with_returned_fraction,),
            "(R + returned) / FD",
        ),
    ]
    if cancelled is None:
        lines.append(Line("cancelled", "Returned shares cancelled: no shares remain", ("none",), _ONE_OF_TWO))
        return lines
    left = cancelled.total_shares
    for index, share in enumerate(cancelled.founders_fraction, start=1):
        lines.append(
            Line(
                f"cancelled_{index}",
                f"Returned shares cancelled (FD - returned = {left.exact.numerator:,}): {_name(result, index)}, "
                "of the shares left",
                (share,),
                _ONE_OF_TWO if index == 1 else "shares after / (FD - returned)",
            )
        )
    lines.append(
        Line(
            "cancelled_reserve",
            "Returned shares cancelled: reserve",
            (cancelled.reserve_fraction,),
            "R / (FD - returned)",
        )
    )
    return lines


_NO_MONTH = (
    "Vesting is given for at least one founder but no month is asked about, so vested and unvested shares are not "
    "worked"
)
_NO_MONTH_NOT_WORKED = (
    f"{_NO_MONTH}. The departure is not worked either, because a term it reads is missing (departure_not_worked)"
)
_AFTER_MONTH_NOT_WORKED = (
    "The departed founder leaves after the month asked about. Their row there shows vesting so far with nothing "
    "returned; the departure itself is not worked, because a term it reads is missing (departure_not_worked)"
)


def _acceleration_unread(result: FounderSplitResult) -> str:
    """``acceleration_not_given``'s words. With a change of control at or before the month asked about, the only
    founder worked without the term is the departed founder, who left before it (a founder in service then reads the
    term, so theirs is missing, not unread); the reason is their departure, and a sale is already in the run."""
    month, change = result.inputs.as_of_month, result.inputs.change_of_control_month
    if month is not None and change is not None and change <= month:
        return (
            "The departed founder's vesting is worked without an acceleration term: the change of control falls after "
            "their departure, so no figure here reads one. Give it (none, single_trigger or double_trigger) before "
            "working a sale that falls before they leave"
        )
    unread = (
        "no month is asked about and no departure reads it"
        if month is None
        else "no change of control falls at or before the month asked about or their departure"
    )
    return (
        f"A founder's vesting is worked without an acceleration term, because no figure here reads one: {unread}. "
        "Give it (none, single_trigger or double_trigger) before working a sale"
    )


def _flag_words(flag: FounderSplitFlag, result: FounderSplitResult) -> str:
    """What a flag means for the founders, in plain words; none says what split is fair. A sentence about the month
    asked about or the departure is said only when that month or departure is given."""
    departure = result.departure
    not_worked = departure is not None and departure.status == "not_worked"
    if flag == "departure_after_as_of_month" and not_worked:
        return _AFTER_MONTH_NOT_WORKED
    if flag == "no_as_of_month_given" and not_worked:
        return _NO_MONTH_NOT_WORKED
    words: dict[FounderSplitFlag, str] = {
        "weights_normalised": "The split was given as points: each founder's share is their points over the points in "
        "all, normalised, not a percent anyone typed",
        "founder_gets_no_stock": "A founder's percent, points or share count is 0, so they receive no founder stock. "
        "The equal split counts only the founders with a share above 0",
        "split_rounded_to_whole_shares": "At least one founder's exact share is not a whole number of shares. Whole "
        "shares come by largest remainder, so a founder's shares can differ from the exact split by less than one "
        "share",
        "rounding_tie_broken_by_order": "In the agreed split, founders tied for the shares left over after rounding "
        "down, and the order the founders are listed in decided which of the tied founders got them: those listed "
        "first",
        "founder_rounded_to_zero_shares": "A founder with a share above 0 gets no whole share at this founder stock",
        "no_reserve_given": "No option-pool reserve is given, so the fully diluted shares are the founder stock alone. "
        "A pool created later dilutes every founder by the same factor (the dilution scenario works it)",
        "reserve_rounded": "The reserve, given as a percent, is not a whole number of shares. It is rounded down; the "
        "exact and the whole counts are both shown. Its percent of the fully diluted shares is then just below the "
        "target, though the two can print the same at four places",
        "vesting_not_given": "A founder gives no vesting terms and is not marked fully vested. Nothing is assumed, so "
        "their vested and unvested shares are not worked",
        "vesting_field_missing": "A founder gives some vesting terms but not every term asked for: the schedule, the "
        "cliff and the start month always, with or without a month asked about, and the acceleration term when a "
        "change of control falls at or before the month asked about or their departure. Nothing is filled in, and "
        "their row or the departure lines name the missing term",
        "acceleration_not_given": _acceleration_unread(result),
        "vesting_terms_differ": "The founders whose vesting is worked are not all on the same terms (schedule, cliff, "
        "start month, acceleration term or acceleration percent)",
        "founder_fully_vested_at_issue": "A founder's stock is marked fully vested at issue, so none of it returns to "
        "the company if they leave",
        "no_as_of_month_given": _NO_MONTH if departure is None else f"{_NO_MONTH}. A departure is still worked",
        "acceleration_fired": "Acceleration fired for at least one founder by the month asked about, or at the "
        "departure. Their row or the departure lines show the shares it added, which can be 0 when nothing was left "
        "unvested or the part added is under one whole share",
        "departure_before_cliff": "The departed founder leaves before their cliff or their vesting start and keeps "
        "nothing, so all of their shares return to the company",
        "departure_after_as_of_month": "The departed founder leaves after the month asked about. Their row there shows "
        "vesting so far with nothing returned, and the departure lines show what returns when they leave",
        "departure_not_worked": "The departed founder's vesting terms that the departure reads are not all given, so "
        "the shares that return to the company are not worked. The departure lines name the missing terms; give them "
        "from that founder's stock agreement. If this founder's stock has no vesting, the founders say so with "
        "fully_vested",
    }
    return words[flag]


def founder_split_sheet(result: FounderSplitResult) -> Sheet:
    """The founder split's lines: the inputs, each founder, the totals, the equal split, vesting, the departure, then
    the flags."""
    lines = _input_lines(result) + _founder_lines(result) + _total_lines(result) + _equal_lines(result)
    lines += _vesting_lines(result)
    if result.departure is not None:
        lines += _departure_lines(result, result.departure)
    lines += [Line(f"flag_{flag}", "Flag", (flag,), _flag_words(flag, result)) for flag in result.flags]
    return Sheet(_TITLE, _HEADING, _COLUMNS, tuple(lines), result.assumptions)
