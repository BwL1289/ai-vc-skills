"""The labelled assumptions of a board check, each with its source.

Four rows quote the Delaware statute word for word with its section and its page (8 Del. C. § 141(b) on the quorum,
its floor and the vote of the directors present, and the opening of § 141(f) on action without a meeting), and the
threshold rows quote the NVCA model voting agreement's two forms of a seat's ownership threshold in short attributed
phrases with the page of NVCA's model documents. How the floor is rounded, what the outstanding capital stock counts,
how a holding equal to a threshold reads and how many consents action without a meeting needs are the calculator's
own reading, marked unverified: each is for the company's counsel. The last row says no figure or flag is a ruling. A
row appears only when the input uses it.
"""

from __future__ import annotations

from equity_calculator.assumptions import UNVERIFIED
from equity_calculator.schemas.equity_board_check import BoardCheckInput
from equity_calculator.schemas.equity_common import EquityAssumption

__all__ = [
    "CONSENT_OPENING",
    "CONSENT_SOURCE",
    "DGCL_SUBCHAPTER_IV",
    "FLOOR_QUOTE",
    "NVCA_DOCUMENTS",
    "QUORUM_QUOTE",
    "VOTE_QUOTE",
    "board_check_assumptions",
]

DGCL_SUBCHAPTER_IV = "https://delcode.delaware.gov/title8/c001/sc04/index.html"
NVCA_DOCUMENTS = "https://nvca.org/model-legal-documents/"
QUORUM_QUOTE = (
    "A majority of the total number of directors shall constitute a quorum for the transaction of business unless the "
    "certificate of incorporation or the bylaws require a greater number."
)
FLOOR_QUOTE = (
    "Unless the certificate of incorporation provides otherwise, the bylaws may provide that a number less than a "
    "majority shall constitute a quorum which in no case shall be less than ⅓ of the total number of directors."
)
VOTE_QUOTE = (
    "The vote of the majority of the directors present at a meeting at which a quorum is present shall be the act of "
    "the board of directors unless the certificate of incorporation or the bylaws shall require a vote of a greater "
    "number."
)
CONSENT_OPENING = (
    "Unless otherwise restricted by the certificate of incorporation or bylaws, (1) any action required or permitted "
    "to be taken at any meeting of the board of directors or of any committee thereof"
)
_DGCL = f"8 Del. C. § 141(b), {DGCL_SUBCHAPTER_IV}"
CONSENT_SOURCE = f'8 Del. C. § 141(f), its opening, {DGCL_SUBCHAPTER_IV}: "{CONSENT_OPENING}"'
_NVCA = f"NVCA model Voting Agreement (Last Updated November 2026), § 1.2(a), {NVCA_DOCUMENTS}"
_SHARES_FORM = "continue to beneficially own an aggregate of at least [______] shares of Preferred Stock"
_PERCENT_FORM = "[_____]% of the outstanding capital stock of the Company on an as-converted basis"
_ADJUSTMENT = (
    "which number is subject to appropriate adjustment for any stock splits, stock dividends, combinations, "
    "recapitalizations and the like"
)
_COUNSEL = f"{UNVERIFIED} (the company's counsel decides)"


def _assumption(key: str, setting: str, statement: str, source: str) -> EquityAssumption:
    return EquityAssumption(key=key, setting=setting, statement=statement, source=source)


def _threshold_rows(inputs: BoardCheckInput) -> list[EquityAssumption]:
    """The rows for the seats' thresholds, each only when a seat uses its form."""
    forms = {seat.threshold_form for seat in inputs.seats}
    rows: list[EquityAssumption] = []
    if forms == {None}:
        return rows
    rows.append(
        _assumption(
            "thresholds_as_given",
            "each threshold, designator and holding as the founder gives them",
            "Each seat's threshold and designator are used as the founder reads them from the voting agreement, and "
            "each group's holdings as the cap table states them; the check reads no agreement. Whose shares count "
            "toward a group (its affiliates, funds under common management) is a question for counsel; the group's "
            "holding here is what the founder gives for it.",
            "the voting agreement and the cap table as the founder gives them",
        )
    )
    rows.append(
        _assumption(
            "at_the_threshold",
            "a holding equal to the threshold is not flagged; one share under is",
            "A holding at or above its threshold is not flagged and one below it is, as a threshold of at least a "
            "number reads. Whether the founder's voting agreement reads the same way, and what it says happens to a "
            "seat whose group is below its threshold, are questions for counsel.",
            f'{_NVCA}: "{_SHARES_FORM}"; read here as at or above, {UNVERIFIED}',
        )
    )
    if "shares" in forms:
        several = any(len(seat.threshold_classes) > 1 for seat in inputs.seats)
        rows.append(
            _assumption(
                "share_threshold",
                "the group's shares of the named class against the number given"
                + ("; of several classes named, their shares added up" if several else ""),
                "A share threshold is set against the designating group's shares of the class it names, as given"
                + (
                    "; one that names several classes is set against the group's shares of each, added up. "
                    if several
                    else ". "
                )
                + "Whether the number has been adjusted since the agreement was signed (a split, say), and which of "
                "the company's classes the agreement's term covers, are questions for counsel.",
                f'{_NVCA}: "{_ADJUSTMENT}"; {UNVERIFIED}',
            )
        )
    if "percent" in forms:
        rows.append(
            _assumption(
                "percent_threshold",
                "the group's as-converted total against that percent of the outstanding, in whole shares",
                "A percent threshold is set against the designating group's as-converted total as a share of the "
                "outstanding capital stock on an as-converted basis, the total the founder gives from the cap table; "
                "the holder groups given are never added up in its place. It is turned into the fewest whole shares "
                "at or above that percent of the outstanding: a holding in whole shares reaches the percent exactly "
                "when it reaches that count, so the difference is exact. Which shares the agreement counts as "
                "outstanding (options, warrants, the unissued pool, SAFEs not yet converted) is a question for "
                "counsel.",
                f'{_NVCA}: "{_PERCENT_FORM}"; what it counts, {UNVERIFIED}',
            )
        )

    return rows


def board_check_assumptions(inputs: BoardCheckInput) -> tuple[EquityAssumption, ...]:
    """The check's assumptions: the thresholds the seats use, then the quorum, its floor, any quorum given, the vote,
    action without a meeting, and that no figure or flag is a ruling."""
    rows = _threshold_rows(inputs)
    rows += [
        _assumption(
            "total_number_of_directors",
            "the board's size as given",
            "The board's size is read as the total number of directors, the seats the charter or bylaws fix, filled "
            "or vacant. Seats the voting agreement does not name are counted, never assigned to a designator. Who "
            "counts toward the total with a seat vacant is a question for counsel.",
            f"the charter or bylaws as the founder gives them; {UNVERIFIED}",
        ),
        _assumption(
            "default_quorum",
            "a majority of the total number of directors: more than half, in whole directors",
            "With no quorum given from the charter or bylaws, the quorum is a majority of the total number of "
            "directors: the fewest whole directors that are more than half of them (3 of 5, 3 of 4).",
            f'{_DGCL}: "{QUORUM_QUOTE}"',
        ),
        _assumption(
            "quorum_floor",
            "a third of the total number of directors, rounded up to whole directors",
            "The floor no bylaw quorum may go below is read as the fewest whole directors not less than a third of "
            "the total number (2 of 5, 3 of 7). Whether a quorum below a majority applies to this company (the "
            "charter may provide otherwise) is a question for counsel.",
            f'{_DGCL}: "{FLOOR_QUOTE}"; rounded up to whole directors here, {UNVERIFIED}',
        ),
    ]
    if inputs.quorum_override is not None:
        rows.append(
            _assumption(
                "quorum_given",
                "the quorum the charter or bylaws set, as given",
                "The quorum the founder gives from the charter or bylaws replaces the majority in the vote counts. It "
                "is flagged below a majority (ask counsel which document sets it) and below the floor (ask counsel "
                "what quorum the board has); the check never says a quorum is valid or void.",
                f"the charter or bylaws as the founder gives them; {_COUNSEL}",
            )
        )
    rows += [
        _assumption(
            "majority_of_those_present",
            "more than half of the directors present, in whole directors",
            "At a meeting with a quorum, a majority of the directors present is the fewest whole directors that are "
            "more than half of those present; it is given for each number present from the quorum to the whole "
            "board. A charter or bylaw that requires a greater vote, a director who abstains or one with an interest "
            "in the matter are not worked here: each is a question for counsel.",
            f'{_DGCL}: "{VOTE_QUOTE}"',
        ),
        _assumption(
            "action_without_a_meeting",
            "every director",
            "Board action without a meeting is counted as needing every director's consent, in writing or by "
            "electronic transmission. Whether the charter or bylaws restrict it, and who must consent with a seat "
            "vacant, are questions for counsel.",
            f"{CONSENT_SOURCE}; counted as every director here, {UNVERIFIED}",
        ),
        _assumption(
            "no_ruling",
            "figures and flags only, no verdict",
            "No figure or flag says a seat, a designation, a vote, a quorum or a consent is valid, or what happens to "
            "a seat whose group is below its threshold, and none says how anyone should vote: each flag is a "
            "question for the company's counsel.",
            "method",
        ),
    ]

    return tuple(rows)
