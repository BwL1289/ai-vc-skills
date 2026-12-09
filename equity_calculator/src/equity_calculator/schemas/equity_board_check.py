"""Pydantic models of a board checked after a round (``equity_calculator board_check``).

A founder gives the board's size (the total number of directors), each seat as the voting agreement states it (a label
such as "Preferred Director 1", who designates it, and any ownership threshold for keeping it, written either as a
number of shares of a named class or as a percent of the outstanding capital stock on an as-converted basis, as the
agreement words it), each holder group's holdings after the round (its shares of each class and its as-converted
total, as the cap table states them), the outstanding capital stock on an as-converted basis as the cap table states it
(needed for a percent threshold, never added up from the groups given: a group left out would read as no share of the
whole) and, optionally, a quorum the charter or bylaws set (a number of directors). The check sets each seat's
designating group against its threshold, and works the board's own arithmetic under 8 Del. C. § 141(b) and (f): the
quorum, the floor no bylaw quorum may go below, the votes a majority of the directors present needs and the consents
board action without a meeting needs. What those figures raise is a flag, a question for counsel: the check never
says a seat, a vote, a quorum or a consent is valid, and never says what happens to a seat.

Seats and holder groups are numbered in the order given (1 is the first). This module imports only ``equity_common``,
so there is no cycle. ``equity_calculator.board_check`` works it; the arithmetic and each convention's source are in
``README.md``.
"""

from __future__ import annotations

from typing import Annotated, Literal

from equity_calculator.schemas.equity_common import (
    MODEL_CONFIG,
    BoundedDecimal,
    EquityAssumption,
    EquityQuantity,
    ShareCount,
)
from pydantic import AfterValidator, BaseModel, Field, model_validator

__all__ = [
    "LABEL_MAX_LENGTH",
    "MAX_BOARD_SIZE",
    "MAX_CLASSES",
    "MAX_HOLDER_GROUPS",
    "BoardCheckInput",
    "BoardCheckResult",
    "BoardCheckScenario",
    "BoardFlag",
    "ClassHolding",
    "DesignatorSeats",
    "HolderGroup",
    "Seat",
    "SeatCheck",
    "ThresholdForm",
    "VotesNeeded",
]

BoardCheckScenario = Literal["board_check"]

# How a seat's ownership threshold is written. ``shares``: at least a number of shares of a named class (the NVCA model
# voting agreement's first example). ``percent``: at least a percent of the outstanding capital stock on an
# as-converted basis (its second example).
ThresholdForm = Literal["shares", "percent"]

# What the figures raise; each is a question for counsel, never a ruling. Their plain words are in
# ``equity_calculator.layout_board_check``. ``below_threshold``: the designating group holds less than the seat's
# threshold. ``quorum_below_majority``: the quorum given is below a majority of the total number of directors and at or
# above the floor. ``quorum_below_floor``: the quorum given is below a third of the total number of directors, rounded
# up to whole directors.
BoardFlag = Literal["below_threshold", "quorum_below_majority", "quorum_below_floor"]

# The caps: a board of more than 50 seats, or more groups or classes than these, is past any startup's.
MAX_BOARD_SIZE = 50
MAX_HOLDER_GROUPS = 50
MAX_CLASSES = 20
_PERCENT_CEILING = 100

# A label is a few words, by the same rule as a grant's holder label (``equity_option_grant_check``): letters and
# digits in any script, spaces and a little punctuation, starting with a letter or a digit, so no label can read as a
# spreadsheet formula (=, +, -, @) or carry a control character. No colon, quote mark or equals sign: the command line
# puts a seat's or a group's label before a colon and quotes a term's words.
LABEL_MAX_LENGTH = 60
_LABEL_PUNCTUATION = frozenset(" .,&/()'-+#")
_LABEL_CHARACTERS = "letters, digits, spaces and . , & / ( ) ' - + #"


def _plain_label(value: str) -> str:
    """A label, its outer spaces dropped: refused when only spaces, starting with anything but a letter or a digit, or
    holding a character other than letters, digits, spaces and a little punctuation."""
    text = value.strip()
    if not text:
        raise ValueError("a label is empty: give it in a few words (Preferred Director 1, Series A investors)")
    if not text[0].isalnum():
        raise ValueError(f"a label starts with a letter or a digit, got {text[0]!r}")
    for character in text:
        if not (character.isalnum() or character in _LABEL_PUNCTUATION):
            raise ValueError(f"a label holds only {_LABEL_CHARACTERS}, got {character!r}")

    return text


Label = Annotated[str, Field(strict=True, min_length=1, max_length=LABEL_MAX_LENGTH), AfterValidator(_plain_label)]
Directors = Annotated[int, Field(strict=True, ge=1, le=MAX_BOARD_SIZE)]
# The classes a share threshold counts when it names more than one, each as the holdings name it.
ThresholdClasses = Annotated[tuple[Label, ...], Field(min_length=1, max_length=MAX_CLASSES)]


class ClassHolding(BaseModel):
    """A holder group's shares of one class after the round, as the cap table states them."""

    model_config = MODEL_CONFIG

    share_class: Label
    shares: ShareCount = Field(ge=0)


class HolderGroup(BaseModel):
    """One holder group after the round: a label (never a person's name), its shares of each class and its total on an
    as-converted basis, both as the cap table states them (the total is never worked out here: a class may convert at
    other than one for one)."""

    model_config = MODEL_CONFIG

    label: Label
    shares_by_class: tuple[ClassHolding, ...] = Field(min_length=1, max_length=MAX_CLASSES)
    as_converted_shares: ShareCount = Field(ge=0)

    @model_validator(mode="after")
    def _one_line_per_class(self) -> HolderGroup:
        """Refuse a class listed twice in one group."""
        seen: set[str] = set()
        for holding in self.shares_by_class:
            if holding.share_class in seen:
                raise ValueError(f"{self.label!r} lists the class {holding.share_class!r} twice: give it once")
            seen.add(holding.share_class)

        return self


class Seat(BaseModel):
    """One board seat as the voting agreement states it: a label, who designates it (a holder group's label, or a
    designator in the agreement's words such as "the CEO" or "mutual agreement of the board") and, optionally, the
    ownership threshold the designating group must keep: ``threshold_shares`` of ``threshold_class``, or
    ``threshold_percent`` of the outstanding capital stock on an as-converted basis (``10`` for 10%), never both.
    ``threshold_class`` is one class, or a list of the classes the founder reads the agreement's term to count, each
    as the holdings name it, whose shares are added up; which classes the term counts is a question for counsel."""

    model_config = MODEL_CONFIG

    label: Label
    designated_by: Label
    threshold_shares: ShareCount | None = Field(default=None, gt=0)
    threshold_class: Label | ThresholdClasses | None = None
    threshold_percent: BoundedDecimal | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def _one_threshold_form(self) -> Seat:
        """Refuse a share threshold without its class (or a class without a count), a class listed twice, both forms
        at once, and a percent over 100."""
        if (self.threshold_shares is None) != (self.threshold_class is None):
            raise ValueError(
                f"seat {self.label!r}: a share threshold gives both threshold_shares and threshold_class, the class "
                "as the voting agreement names it"
            )
        if len(set(self.threshold_classes)) < len(self.threshold_classes):
            raise ValueError(f"seat {self.label!r}: threshold_class lists a class twice: give each class once")
        if self.threshold_shares is not None and self.threshold_percent is not None:
            raise ValueError(
                f"seat {self.label!r}: give the threshold as the voting agreement words it, in shares of a class or "
                "as a percent, never both"
            )
        if self.threshold_percent is not None and self.threshold_percent > _PERCENT_CEILING:
            raise ValueError(
                f"seat {self.label!r}: threshold_percent is {self.threshold_percent}, and no holding is more than "
                f"{_PERCENT_CEILING}% of the outstanding capital stock"
            )

        return self

    @property
    def threshold_classes(self) -> tuple[str, ...]:
        """The classes a share threshold counts, as given (one, or several whose shares are added up); none without."""
        if self.threshold_class is None:
            return ()
        if isinstance(self.threshold_class, str):
            return (self.threshold_class,)
        return self.threshold_class

    @property
    def threshold_form(self) -> ThresholdForm | None:
        """``shares`` or ``percent`` as the threshold is given; ``None`` for a seat with none."""
        if self.threshold_shares is not None:
            return "shares"
        if self.threshold_percent is not None:
            return "percent"
        return None


class BoardCheckInput(BaseModel):
    """The board, its seats and the holdings after the round, as the founder gives them; see the module docstring.

    ``board_size`` is the total number of directors. ``seats`` (at least one, at most the board's size) are the seats
    the voting agreement names, in its order; seats it does not name are counted, not guessed at. ``holdings`` are the
    holder groups after the round, at least each one a threshold names: a share threshold is set against its group's
    shares of the class or classes it names, a percent threshold against its group's as-converted total as a share of
    ``outstanding_as_converted_shares``, the outstanding capital stock on an as-converted basis as the cap table states
    it, which a percent threshold needs: the groups given are never added up in its place, since a group left out would
    make the ones given read as the whole. ``quorum_override`` is a quorum the charter or bylaws set, as a number of
    directors.
    """

    model_config = MODEL_CONFIG

    scenario: BoardCheckScenario = "board_check"
    board_size: Directors
    seats: tuple[Seat, ...] = Field(min_length=1, max_length=MAX_BOARD_SIZE)
    holdings: tuple[HolderGroup, ...] = Field(default=(), max_length=MAX_HOLDER_GROUPS)
    outstanding_as_converted_shares: ShareCount | None = Field(default=None, gt=0)
    quorum_override: Directors | None = None

    @model_validator(mode="after")
    def _a_board_that_can_be(self) -> BoardCheckInput:
        """Refuse more seats than directors, a quorum larger than the board, a label used twice, a threshold whose
        group or class is not among the holdings, a percent threshold with no outstanding total, and an outstanding
        total below what the groups hold."""
        if len(self.seats) > self.board_size:
            raise ValueError(
                f"there are {len(self.seats)} seat lines for a board of {self.board_size} directors: give the board's "
                "size as the charter or bylaws fix it, and each seat once"
            )
        if self.quorum_override is not None and self.quorum_override > self.board_size:
            raise ValueError(
                f"quorum_override is {self.quorum_override}, more than the board's {self.board_size} directors"
            )
        _unique("seat", [seat.label for seat in self.seats])
        _unique("holder group", [group.label for group in self.holdings])
        groups = {group.label: group for group in self.holdings}
        classes = {holding.share_class for group in self.holdings for holding in group.shares_by_class}
        for number, seat in enumerate(self.seats, start=1):
            if seat.threshold_form is None:
                continue
            if seat.designated_by not in groups:
                raise ValueError(
                    f"seat {number} ({seat.label}) has a threshold, and its designator, {seat.designated_by!r}, is not "
                    "a holder group given: give what that group holds after the round, under the same label"
                )
            for share_class in seat.threshold_classes:
                if share_class not in classes:
                    raise ValueError(
                        f"seat {number} ({seat.label}) counts shares of {share_class!r}, a class no holder group "
                        "holds: give the class as the holdings name it, and for a threshold that counts several "
                        "classes, each of them"
                    )
        held = sum(group.as_converted_shares for group in self.holdings)
        outstanding = self.outstanding_as_converted_shares
        if outstanding is not None and outstanding < held:
            raise ValueError(
                f"outstanding_as_converted_shares is {outstanding:,}, less than the {held:,} the holder groups hold "
                "as converted: check both against the cap table"
            )
        percents = [number for number, seat in enumerate(self.seats, start=1) if seat.threshold_form == "percent"]
        if percents and outstanding is None:
            raise ValueError(
                f"seat {percents[0]} ({self.seats[percents[0] - 1].label}) has a percent threshold, which reads the "
                "group's as-converted total against the outstanding capital stock on an as-converted basis: give "
                "outstanding_as_converted_shares as the cap table states it (the holder groups given are never added "
                "up in its place)"
            )

        return self


def _unique(kind: str, labels: list[str]) -> None:
    """Refuse a label given to two items of one kind."""
    seen: set[str] = set()
    for label in labels:
        if label in seen:
            raise ValueError(f"two of the {kind}s are labelled {label!r}: give each its own label")
        seen.add(label)


class SeatCheck(BaseModel):
    """One seat set against its threshold.

    ``holding`` is the designating group's shares of the named class (a share threshold) or its as-converted total (a
    percent threshold). ``threshold_shares`` is the threshold in whole shares: as given for a share threshold, and for
    a percent threshold the fewest whole shares at or above that percent of the outstanding capital stock on an
    as-converted basis, which a whole-share holding reaches exactly when its percent does. ``difference`` is the
    holding less that threshold, in whole shares, below 0 when the holding is under it. ``holding_percent`` and
    ``threshold_percent`` are the as-converted shares of the outstanding (a percent threshold only). A seat with no
    threshold has none of these figures.
    """

    model_config = MODEL_CONFIG

    index: int
    threshold_form: ThresholdForm | None = None
    holding: EquityQuantity | None = None
    threshold_shares: EquityQuantity | None = None
    difference: EquityQuantity | None = None
    holding_percent: EquityQuantity | None = None
    threshold_percent: EquityQuantity | None = None
    flags: tuple[BoardFlag, ...] = ()


class DesignatorSeats(BaseModel):
    """How many of the seats given one designator designates, by its label as given."""

    model_config = MODEL_CONFIG

    designated_by: str
    seats: EquityQuantity


class VotesNeeded(BaseModel):
    """With ``present`` directors at a meeting with a quorum, the votes a majority of them needs."""

    model_config = MODEL_CONFIG

    present: EquityQuantity
    votes: EquityQuantity


class BoardCheckResult(BaseModel):
    """Each seat against its threshold, the seats per designator, and the board's arithmetic under § 141(b) and (f).

    ``default_quorum`` is a majority of the total number of directors; ``quorum_floor`` a third of it, rounded up to
    whole directors; ``quorum`` the one the rest uses, ``quorum_override`` when given. ``votes_needed`` gives, for each
    number of directors present from the quorum to the whole board, the votes a majority of them needs.
    ``written_consents_needed`` is every director. ``outstanding_as_converted`` is the outstanding capital stock on an
    as-converted basis a percent threshold is set against, none when no seat has one. No verdict: a seat with no flag
    is not said to be secure, and no figure says a vote or a consent is valid.
    """

    model_config = MODEL_CONFIG

    scenario: BoardCheckScenario = "board_check"
    inputs: BoardCheckInput
    seats: tuple[SeatCheck, ...]
    seats_listed: EquityQuantity
    seats_not_listed: EquityQuantity
    seats_by_designator: tuple[DesignatorSeats, ...]
    outstanding_as_converted: EquityQuantity | None = None
    default_quorum: EquityQuantity
    quorum_floor: EquityQuantity
    quorum: EquityQuantity
    votes_needed: tuple[VotesNeeded, ...]
    written_consents_needed: EquityQuantity
    flags: tuple[BoardFlag, ...]
    assumptions: tuple[EquityAssumption, ...]
