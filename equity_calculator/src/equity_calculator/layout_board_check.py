"""A board check's report lines (the ``Board check`` sheet): the inputs, each seat against its threshold, the board.

One value column. The board's size, any quorum given and any outstanding total given come first, then each holder
group's holdings and each seat as given, then one block per seat with a threshold: the designating group's holding,
for a percent threshold its share of the outstanding (rounded for display) beside the threshold's own, the threshold
in whole shares, the holding less the threshold and the seat's flag codes. Then the seats per designator, with a live
``=SUM`` of the seats named, the seats not named, the outstanding a percent threshold is set against, the quorum, its
floor, the quorum used, the votes a majority of those present needs for each number present, the consents action
without a meeting needs, and one line per flag raised, in plain words. There is no verdict line: a seat with no flag is
not said to be secure, and no line says a vote or a consent is valid.
"""

from __future__ import annotations

from fractions import Fraction

from equity_calculator.exact import fraction, quantity
from equity_calculator.schemas.equity_board_check import BoardCheckInput, BoardCheckResult, BoardFlag, Seat, SeatCheck
from equity_calculator.sheet_parts import GIVEN, Line, Sheet

__all__ = ["board_check_sheet", "flag_words"]

_TITLE = "Board check"
_HEADING = "Each seat against its threshold after the round, and the board's quorum, votes and consents"
_COLUMNS = ("This board",)
_NONE = "none"
_FLAG_LIST_JOIN = ", "
_CLASS_JOIN = " + "
# A vote row with fewer directors present than the floor: the quorum given is below it, so the row is not a meeting the
# check says can act.
_BELOW_FLOOR = "; fewer present than the floor, see quorum_below_floor"
_FLAG_WORDS: dict[BoardFlag, str] = {
    "below_threshold": "The designating group holds less than the seat's threshold as given: ask counsel what the "
    "voting agreement says happens to this seat",
    "quorum_below_majority": "The quorum given is below a majority of the total number of directors; 8 Del. C. § "
    "141(b) lets the bylaws set one unless the certificate of incorporation provides otherwise: ask counsel which "
    "document sets this quorum",
    "quorum_below_floor": "The quorum given is below a third of the total number of directors, rounded up to whole "
    'directors, and 8 Del. C. § 141(b) reads "in no case shall be less than ⅓ of the total number of directors": ask '
    "counsel what quorum the board has",
}


def flag_words(flag: BoardFlag) -> str:
    """What a flag means for the founder, in plain words, and the question it raises (never a ruling)."""
    return _FLAG_WORDS[flag]


def _seat_name(index: int, inputs: BoardCheckInput) -> str:
    return f"Seat {index} ({inputs.seats[index - 1].label})"


def _threshold_text(seat: Seat) -> str:
    """A seat's threshold in words, as given."""
    if seat.threshold_shares is not None:
        return f"at least {seat.threshold_shares:,} shares of {_CLASS_JOIN.join(seat.threshold_classes)}"
    if seat.threshold_percent is not None:
        return f"at least {seat.threshold_percent:f}% of the outstanding capital stock, as converted"
    return _NONE


def _given_lines(inputs: BoardCheckInput) -> list[Line]:
    """The board's size, any quorum and outstanding total given, each group's holdings and each seat, as given."""
    lines = [
        Line("board_size", "Board: total number of directors", (quantity("count", Fraction(inputs.board_size)),), GIVEN)
    ]
    if inputs.quorum_override is not None:
        lines.append(
            Line(
                "quorum_given",
                "Quorum the charter or bylaws set",
                (quantity("count", Fraction(inputs.quorum_override)),),
                GIVEN,
            )
        )
    if inputs.outstanding_as_converted_shares is not None:
        lines.append(
            Line(
                "outstanding_given",
                "Outstanding capital stock, as converted",
                (quantity("shares", fraction(inputs.outstanding_as_converted_shares)),),
                GIVEN,
            )
        )
    for number, group in enumerate(inputs.holdings, start=1):
        name = f"Group {number} ({group.label})"
        for place, holding in enumerate(group.shares_by_class, start=1):
            lines.append(
                Line(
                    f"group_{number}_class_{place}",
                    f"{name}: {holding.share_class}",
                    (quantity("shares", fraction(holding.shares)),),
                    GIVEN,
                )
            )
        lines.append(
            Line(
                f"group_{number}_as_converted",
                f"{name}: as-converted total",
                (quantity("shares", fraction(group.as_converted_shares)),),
                GIVEN,
            )
        )
    for index, seat in enumerate(inputs.seats, start=1):
        name = _seat_name(index, inputs)
        lines += [
            Line(f"seat_{index}_designator", f"{name}: designated by", (seat.designated_by,), GIVEN),
            Line(f"seat_{index}_threshold", f"{name}: threshold", (_threshold_text(seat),), GIVEN),
        ]

    return lines


def _seat_lines(check: SeatCheck, inputs: BoardCheckInput) -> list[Line]:
    """One seat with a threshold: the group's holding, the threshold in whole shares, the difference, its flags."""
    assert check.holding is not None and check.threshold_shares is not None and check.difference is not None
    seat = inputs.seats[check.index - 1]
    name = _seat_name(check.index, inputs)
    key = f"seat_{check.index}"
    if check.threshold_form == "shares":
        classes = seat.threshold_classes
        lines = [
            Line(
                f"{key}_holding",
                f"{name}: designating group's {_CLASS_JOIN.join(classes)}",
                (check.holding,),
                "the group's shares of the class named, as given"
                if len(classes) == 1
                else "the group's shares of each class named, as given, added up",
            ),
            Line(f"{key}_needed", f"{name}: threshold, shares", (check.threshold_shares,), GIVEN),
        ]
    else:
        assert check.holding_percent is not None and check.threshold_percent is not None
        lines = [
            Line(
                f"{key}_holding",
                f"{name}: designating group's as-converted total",
                (check.holding,),
                "the group's as-converted total, as given",
            ),
            Line(
                f"{key}_holding_percent",
                f"{name}: designating group's share of the outstanding",
                (check.holding_percent,),
                "holding / outstanding, as converted; rounded, the share lines are exact",
            ),
            Line(f"{key}_threshold_percent", f"{name}: threshold, percent", (check.threshold_percent,), GIVEN),
            Line(
                f"{key}_needed",
                f"{name}: threshold, in whole shares",
                (check.threshold_shares,),
                "the fewest whole shares at or above the percent of the outstanding",
            ),
        ]
    codes = _FLAG_LIST_JOIN.join(check.flags) if check.flags else _NONE
    lines += [
        Line(f"{key}_difference", f"{name}: holding - threshold, shares", (check.difference,), "below 0 is flagged"),
        Line(f"{key}_flags", f"{name}: flags", (codes,), "this seat's codes; each Flag line below says why"),
    ]

    return lines


def _board_lines(result: BoardCheckResult) -> list[Line]:
    """The seats per designator and named, the outstanding a percent is set against, and the board's arithmetic."""
    inputs = result.inputs
    lines = [
        Line(
            f"designator_{number}",
            f"Seats designated by {item.designated_by}",
            (item.seats,),
            "counted from the seats given",
        )
        for number, item in enumerate(result.seats_by_designator, start=1)
    ]
    lines += [
        Line(
            "seats_named",
            "Seats the voting agreement names",
            (result.seats_listed,),
            "sum of the designators",
            total_of=tuple(f"designator_{number}" for number in range(1, len(result.seats_by_designator) + 1)),
        ),
        Line(
            "seats_not_named",
            "Seats it does not name",
            (result.seats_not_listed,),
            "total number of directors - seats named",
        ),
    ]
    if result.outstanding_as_converted is not None:
        lines.append(
            Line(
                "outstanding",
                "Outstanding capital stock a percent threshold reads, as converted",
                (result.outstanding_as_converted,),
                GIVEN,
            )
        )
    quorum_how = "the quorum given" if inputs.quorum_override is not None else "the majority"
    lines += [
        Line(
            "default_quorum",
            "Quorum: a majority of the total number of directors",
            (result.default_quorum,),
            "§ 141(b): the fewest whole directors more than half",
        ),
        Line(
            "quorum_floor",
            "Floor for a bylaw quorum: a third of the total, rounded up",
            (result.quorum_floor,),
            "§ 141(b); rounded up to whole directors, unverified",
        ),
        Line("quorum", "Quorum used below", (result.quorum,), quorum_how),
    ]
    lines += [
        Line(
            f"votes_with_{row.present.exact}",
            f"Votes a majority needs with {row.present.exact} present",
            (row.votes,),
            "§ 141(b): the fewest whole directors more than half of those present"
            + (_BELOW_FLOOR if row.present.exact < result.quorum_floor.exact else ""),
        )
        for row in result.votes_needed
    ]
    lines.append(
        Line(
            "written_consents",
            "Consents for board action without a meeting",
            (result.written_consents_needed,),
            "§ 141(f): every director, unverified",
        )
    )

    return lines


def board_check_sheet(result: BoardCheckResult) -> Sheet:
    """The board check's lines: the inputs, each seat with a threshold, the board's arithmetic, the flags."""
    inputs = result.inputs
    lines = _given_lines(inputs)
    for check in result.seats:
        if check.threshold_form is not None:
            lines += _seat_lines(check, inputs)
    lines += _board_lines(result)
    lines += [Line(f"flag_{flag}", "Flag", (flag,), flag_words(flag)) for flag in result.flags]

    return Sheet(_TITLE, _HEADING, _COLUMNS, tuple(lines), result.assumptions)
