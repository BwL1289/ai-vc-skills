"""A board checked after a round: ``compute_board_check``.

For each seat with a threshold (``equity_calculator.schemas.equity_board_check``) the designating group's holding is set
against it. A share threshold reads the group's shares of the named class; a percent threshold reads the group's
as-converted total against the outstanding capital stock on an as-converted basis (the total given, or the groups'
as-converted totals added up), and is turned into the fewest whole shares at or above that percent of it: a holding in
whole shares is at or above the percent exactly when it is at or above that count, so the difference is a whole
number of shares and a holding a single share under reads as -1, never as a percent rounded to the threshold's own.
Below 0 is flagged ``below_threshold``.

The board's arithmetic follows 8 Del. C. § 141(b): a quorum is a majority of the total number of directors, the
fewest whole directors that are more than half of them; the floor no bylaw quorum may go below is a third of them,
rounded up to whole directors (the calculator's reading); and with any number present at a meeting with a quorum, a
majority of them is the fewest whole directors that are more than half of those present. A quorum the charter or
bylaws set replaces the majority, and is flagged when it is below a majority (``quorum_below_majority``) or below the
floor (``quorum_below_floor``). Board action without a meeting under § 141(f) is counted as every director's consent.

Nothing here says a seat, a vote, a quorum or a consent is valid, or what happens to a seat whose group is below its
threshold: every flag is a question for counsel.
"""

from __future__ import annotations

from fractions import Fraction

from equity_calculator.assumptions_board_check import board_check_assumptions
from equity_calculator.exact import from_percent, quantity
from equity_calculator.schemas.equity_board_check import (
    BoardCheckInput,
    BoardCheckResult,
    BoardFlag,
    DesignatorSeats,
    Seat,
    SeatCheck,
    VotesNeeded,
)

__all__ = [
    "compute_board_check",
    "majority_of",
    "outstanding_as_converted",
    "quorum_floor",
    "shares_for_percent",
]

_FLAG_ORDER: tuple[BoardFlag, ...] = ("below_threshold", "quorum_below_majority", "quorum_below_floor")
_HALF = 2
_THIRD = 3


def majority_of(directors: int) -> int:
    """The fewest whole directors that are more than half of ``directors``."""
    return directors // _HALF + 1


def quorum_floor(directors: int) -> int:
    """A third of ``directors``, rounded up to whole directors: the fewest whole directors not less than it."""
    return -(-directors // _THIRD)


def shares_for_percent(percent: Fraction, outstanding: int) -> int:
    """The fewest whole shares at or above ``percent`` (a share of the whole, 1/10 for 10%) of ``outstanding``."""
    needed = percent * outstanding
    return -(-needed.numerator // needed.denominator)


def outstanding_as_converted(inputs: BoardCheckInput) -> int:
    """The outstanding capital stock on an as-converted basis: the total given, or the groups' totals added up."""
    if inputs.outstanding_as_converted_shares is not None:
        return inputs.outstanding_as_converted_shares

    return sum(group.as_converted_shares for group in inputs.holdings)


def _check(index: int, seat: Seat, inputs: BoardCheckInput, outstanding: int) -> SeatCheck:
    """One seat against its threshold, with the flag it raises."""
    form = seat.threshold_form
    if form is None:
        return SeatCheck(index=index)

    group = next(group for group in inputs.holdings if group.label == seat.designated_by)
    holding_percent = threshold_percent = None
    if seat.threshold_shares is not None:
        held = sum(item.shares for item in group.shares_by_class if item.share_class == seat.threshold_class)
        needed = seat.threshold_shares
    else:
        assert seat.threshold_percent is not None
        held = group.as_converted_shares
        percent = from_percent(seat.threshold_percent)
        needed = shares_for_percent(percent, outstanding)
        holding_percent = quantity("fraction", Fraction(held, outstanding))
        threshold_percent = quantity("fraction", percent)
    difference = held - needed

    return SeatCheck(
        index=index,
        threshold_form=form,
        holding=quantity("shares", Fraction(held)),
        threshold_shares=quantity("shares", Fraction(needed)),
        difference=quantity("shares", Fraction(difference)),
        holding_percent=holding_percent,
        threshold_percent=threshold_percent,
        flags=("below_threshold",) if difference < 0 else (),
    )


def _by_designator(inputs: BoardCheckInput) -> tuple[DesignatorSeats, ...]:
    """The seats each designator designates, in the order each is first named."""
    counts: dict[str, int] = {}
    for seat in inputs.seats:
        counts[seat.designated_by] = counts.get(seat.designated_by, 0) + 1

    return tuple(
        DesignatorSeats(designated_by=label, seats=quantity("count", Fraction(count)))
        for label, count in counts.items()
    )


def compute_board_check(inputs: BoardCheckInput) -> BoardCheckResult:
    """Each seat against its threshold, the seats per designator, the quorum, its floor, the votes a majority of those
    present needs and the consents action without a meeting needs, and every flag raised (see the module docstring)."""
    directors = inputs.board_size
    outstanding = outstanding_as_converted(inputs)
    percents = any(seat.threshold_form == "percent" for seat in inputs.seats)
    checks = tuple(_check(index, seat, inputs, outstanding) for index, seat in enumerate(inputs.seats, start=1))
    majority = majority_of(directors)
    floor = quorum_floor(directors)
    quorum = inputs.quorum_override if inputs.quorum_override is not None else majority
    raised = {flag for check in checks for flag in check.flags}
    if quorum < floor:
        raised.add("quorum_below_floor")
    elif quorum < majority:
        raised.add("quorum_below_majority")

    return BoardCheckResult(
        inputs=inputs,
        seats=checks,
        seats_listed=quantity("count", Fraction(len(inputs.seats))),
        seats_not_listed=quantity("count", Fraction(directors - len(inputs.seats))),
        seats_by_designator=_by_designator(inputs),
        outstanding_as_converted=quantity("shares", Fraction(outstanding)) if percents else None,
        default_quorum=quantity("count", Fraction(majority)),
        quorum_floor=quantity("count", Fraction(floor)),
        quorum=quantity("count", Fraction(quorum)),
        votes_needed=tuple(
            VotesNeeded(
                present=quantity("count", Fraction(present)), votes=quantity("count", Fraction(majority_of(present)))
            )
            for present in range(quorum, directors + 1)
        ),
        written_consents_needed=quantity("count", Fraction(directors)),
        flags=tuple(flag for flag in _FLAG_ORDER if flag in raised),
        assumptions=board_check_assumptions(inputs),
    )
