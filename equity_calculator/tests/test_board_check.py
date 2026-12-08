"""The board check: Company KS worked seat by seat, a threshold met exactly and missed by one share, the § 141(b)
arithmetic for every board size, a quorum given below a majority and below the floor, the refusals, the report's flag
lines, and seeded properties against a brute force that shares no code with it.

Seeds are fixed (``random.Random``), so a failure names its seed and reruns the same. Pure: no network, nothing written.
"""

from __future__ import annotations

import random
import re
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from typing import Any, get_args

import pytest
from equity_calculator.assumptions_board_check import CONSENT_OPENING, FLOOR_QUOTE, QUORUM_QUOTE, VOTE_QUOTE
from equity_calculator.board_check import majority_of, quorum_floor, shares_for_percent
from equity_calculator.layout import flag_meanings, sheet_for
from equity_calculator.schemas.equity_board_check import MAX_BOARD_SIZE, BoardCheckInput, BoardCheckResult, BoardFlag
from equity_calculator.text import display, render_sheet
from pydantic import ValidationError
from tests.support import BOARD_KS, board_check

_SEED = 20261208
_INPUTS = 300
_FLAG_ORDER = get_args(BoardFlag)
_CLASSES = ("Common", "Series Seed Preferred", "Series A Preferred", "Series B Preferred")


def _group(label: str, shares: int, share_class: str = "Common", as_converted: int | None = None) -> dict[str, Any]:
    return {
        "label": label,
        "shares_by_class": [{"share_class": share_class, "shares": shares}],
        "as_converted_shares": shares if as_converted is None else as_converted,
    }


def _seat(label: str, designated_by: str, **threshold: object) -> dict[str, Any]:
    return {"label": label, "designated_by": designated_by, **threshold}


def _one_seat(board_size: int = 5, **threshold: object) -> BoardCheckResult:
    """A board with one seat the investors designate, the investors holding 1,000,000 of 10,000,000 as converted."""
    return board_check(
        board_size=board_size,
        seats=[_seat("Preferred Director", "Investors", **threshold)],
        holdings=[
            _group("Investors", 1_000_000, "Series A Preferred"),
            _group("Founders", 9_000_000),
        ],
        outstanding_as_converted_shares=10_000_000,
    )


def _lines(result: BoardCheckResult) -> dict[str, str]:
    return {line.key: display(line.values[0]) for line in sheet_for(result).lines}


# ---- Company KS ----


def test_company_ks_seat_by_seat() -> None:
    result = board_check(**BOARD_KS)
    first, second, common, independent = result.seats

    assert (first.threshold_form, first.holding.exact, first.threshold_shares.exact) == ("shares", 2_400_000, 1_200_000)
    assert first.difference.exact == 1_200_000 and first.flags == ()
    # 12.5% of 9,200,000 is 1,150,000: the seed investors' 1,100,000 is 50,000 under it.
    assert (second.threshold_form, second.holding.exact, second.threshold_shares.exact) == (
        "percent",
        1_100_000,
        1_150_000,
    )
    assert second.difference.exact == -50_000 and second.flags == ("below_threshold",)
    assert second.holding_percent.exact == Fraction(1_100_000, 9_200_000)
    assert second.threshold_percent.exact == Fraction(1, 8)
    assert common.threshold_form is None and common.holding is None and common.flags == ()
    assert independent.threshold_form is None
    assert result.outstanding_as_converted.exact == 9_200_000
    assert result.flags == ("below_threshold",)


def test_company_ks_board_arithmetic() -> None:
    result = board_check(**BOARD_KS)

    assert (result.default_quorum.exact, result.quorum_floor.exact, result.quorum.exact) == (3, 2, 3)
    assert [(row.present.exact, row.votes.exact) for row in result.votes_needed] == [(3, 2), (4, 3), (5, 3)]
    assert result.written_consents_needed.exact == 5
    assert (result.seats_listed.exact, result.seats_not_listed.exact) == (4, 1)
    assert [(item.designated_by, item.seats.exact) for item in result.seats_by_designator] == [
        ("Series A investors", 1),
        ("Seed investors", 1),
        ("Founders", 1),
        ("Mutual agreement of the other directors", 1),
    ]


def test_company_ks_report_lines() -> None:
    lines = _lines(board_check(**BOARD_KS))

    assert lines["seat_2_holding"] == "1,100,000"
    assert lines["seat_2_needed"] == "1,150,000"
    assert lines["seat_2_difference"] == "-50,000"
    assert lines["seat_2_holding_percent"] == "11.9565%"
    assert lines["seat_2_threshold_percent"] == "12.5000%"
    assert lines["seat_2_flags"] == "below_threshold"
    assert lines["seat_1_flags"] == "none"
    assert lines["outstanding"] == "9,200,000"
    assert lines["seats_not_named"] == "1"
    assert "seat_3_holding" not in lines and lines["seat_3_threshold"] == "none"


# ---- thresholds at their edges ----


@pytest.mark.parametrize(
    ("threshold", "difference", "flagged"),
    [
        ({"threshold_shares": 1_000_000, "threshold_class": "Series A Preferred"}, 0, False),
        ({"threshold_shares": 1_000_001, "threshold_class": "Series A Preferred"}, -1, True),
        ({"threshold_percent": "10"}, 0, False),
        ({"threshold_percent": "10.00001"}, -1, True),
        ({"threshold_percent": "9.99999"}, 1, False),
    ],
    ids=[
        "shares-met-exactly",
        "shares-one-under",
        "percent-met-exactly",
        "percent-a-hair-over",
        "percent-a-hair-under",
    ],
)
def test_a_holding_at_the_threshold_is_not_flagged_and_one_share_under_is(
    threshold: dict[str, object], difference: int, flagged: bool
) -> None:
    (seat,) = _one_seat(**threshold).seats

    assert seat.difference.exact == difference
    assert seat.flags == (("below_threshold",) if flagged else ())


def test_a_percent_that_rounds_to_the_threshold_still_shows_the_shortfall_in_whole_shares() -> None:
    """9,999,999 of 100,000,000 shows as 10.0000% to four places; the share lines say it is one share under."""
    result = board_check(
        board_size=3,
        seats=[_seat("Seed Director", "Seed investors", threshold_percent="10")],
        holdings=[_group("Seed investors", 9_999_999, "Series Seed Preferred"), _group("Founders", 90_000_001)],
        outstanding_as_converted_shares=100_000_000,
    )
    lines = _lines(result)

    assert lines["seat_1_holding_percent"] == "10.0000%" and lines["seat_1_threshold_percent"] == "10.0000%"
    assert lines["seat_1_needed"] == "10,000,000" and lines["seat_1_difference"] == "-1"
    assert result.flags == ("below_threshold",)


def test_a_share_threshold_reads_only_the_named_class_and_a_percent_the_as_converted_total() -> None:
    holdings = [
        {
            "label": "Investors",
            "shares_by_class": [
                {"share_class": "Series A Preferred", "shares": 800_000},
                {"share_class": "Common", "shares": 400_000},
            ],
            "as_converted_shares": 1_300_000,
        },
        _group("Founders", 8_700_000),
    ]
    result = board_check(
        board_size=4,
        seats=[
            _seat("A Director", "Investors", threshold_shares=900_000, threshold_class="Series A Preferred"),
            _seat("B Director", "Investors", threshold_percent="13"),
        ],
        holdings=holdings,
        outstanding_as_converted_shares=10_000_000,
    )
    shares, percent = result.seats

    assert shares.holding.exact == 800_000 and shares.difference.exact == -100_000
    assert percent.holding.exact == 1_300_000 and percent.difference.exact == 0
    assert [(item.designated_by, item.seats.exact) for item in result.seats_by_designator] == [("Investors", 2)]


def test_a_percent_threshold_reads_the_outstanding_given_not_the_groups_given() -> None:
    """The seed investors are the only group given: their 1,000,000 is read against the 12,000,000 outstanding, never
    as the whole of what the groups given add up to."""
    result = board_check(
        board_size=3,
        seats=[_seat("Seed Director", "Seed investors", threshold_percent="10")],
        holdings=[_group("Seed investors", 1_000_000, "Series Seed Preferred")],
        outstanding_as_converted_shares=12_000_000,
    )
    (seat,) = result.seats

    assert result.outstanding_as_converted.exact == 12_000_000
    assert seat.threshold_shares.exact == 1_200_000 and seat.flags == ("below_threshold",)
    assert _lines(result)["outstanding"] == "12,000,000"
    assert {line.key: line.how for line in sheet_for(result).lines}["outstanding"] == "given"


def test_a_percent_threshold_with_no_outstanding_total_is_refused_whatever_groups_are_given() -> None:
    """With only the designating group given, adding the groups up would read its 500,000 as 100% of the company;
    with every group given, the total is still the cap table's to state. Both are refused, naming the seat."""
    seat = _seat("Seed Director", "Seed investors", threshold_percent="10")
    alone = [_group("Seed investors", 500_000, "Series Seed Preferred")]
    every = [*alone, _group("Rest", 9_500_000)]
    for holdings in (alone, every):
        with pytest.raises(ValidationError) as caught:
            BoardCheckInput.model_validate({"board_size": 3, "seats": [seat], "holdings": holdings})
        assert "seat 1 (Seed Director) has a percent threshold" in str(caught.value)
        assert "give outstanding_as_converted_shares as the cap table states it" in str(caught.value)
    result = board_check(board_size=3, seats=[seat], holdings=alone, outstanding_as_converted_shares=10_000_000)
    assert result.seats[0].difference.exact == -500_000 and result.flags == ("below_threshold",)


def test_a_share_threshold_over_several_classes_adds_the_groups_shares_of_each() -> None:
    """A seed group that also bought Series A: a threshold the founder reads as counting both series sets their
    1,100,000 against it, where the seed series alone, 900,000, is under."""
    holdings = [
        {
            "label": "Seed investors",
            "shares_by_class": [
                {"share_class": "Series Seed Preferred", "shares": 900_000},
                {"share_class": "Series A Preferred", "shares": 200_000},
            ],
            "as_converted_shares": 1_100_000,
        },
        _group("Others", 8_000_000),
    ]
    both = ["Series Seed Preferred", "Series A Preferred"]
    several = board_check(
        board_size=3,
        seats=[_seat("Seed Director", "Seed investors", threshold_shares=1_000_000, threshold_class=both)],
        holdings=holdings,
    )
    one = board_check(
        board_size=3,
        seats=[_seat("Seed Director", "Seed investors", threshold_shares=1_000_000, threshold_class=both[0])],
        holdings=holdings,
    )
    lines = _lines(several)

    assert several.seats[0].holding.exact == 1_100_000 and several.seats[0].difference.exact == 100_000
    assert several.flags == () and one.flags == ("below_threshold",) and one.seats[0].difference.exact == -100_000
    assert lines["seat_1_threshold"] == "at least 1,000,000 shares of Series Seed Preferred + Series A Preferred"
    assert lines["seat_1_holding"] == "1,100,000"
    (row,) = (row for row in several.assumptions if row.key == "share_threshold")
    assert "one that names several classes is set against the group's shares of each, added up" in row.statement
    assert "which of the company's classes the agreement's term covers" in row.statement
    (single,) = (row for row in one.assumptions if row.key == "share_threshold")
    assert single.setting == "the group's shares of the named class against the number given"


def test_a_group_holding_none_of_the_named_class_holds_zero() -> None:
    result = board_check(
        board_size=3,
        seats=[_seat("A Director", "Founders", threshold_shares=1, threshold_class="Series A Preferred")],
        holdings=[_group("Founders", 5_000_000), _group("Investors", 1_000_000, "Series A Preferred")],
    )

    assert result.seats[0].holding.exact == 0 and result.seats[0].difference.exact == -1


def test_a_vote_row_below_the_floor_says_so_beside_its_count() -> None:
    """A board of 4 with a quorum of 1 given: the floor is 2, so the row with 1 present points to the flag, and the rows
    from the floor up do not."""
    result = board_check(board_size=4, seats=[_seat("A", "the CEO")], quorum_override=1)
    how = {line.key: line.how for line in sheet_for(result).lines}

    assert result.flags == ("quorum_below_floor",)
    assert how["votes_with_1"].endswith("; fewer present than the floor, see quorum_below_floor")
    assert all("floor" not in how[f"votes_with_{present}"] for present in (2, 3, 4))


def test_a_board_with_no_thresholds_needs_no_holdings_and_shows_no_outstanding() -> None:
    result = board_check(board_size=3, seats=[_seat("CEO Director", "the CEO")])

    assert result.outstanding_as_converted is None and result.flags == ()
    assert "outstanding" not in _lines(result)


# ---- the board's arithmetic ----


@pytest.mark.parametrize(
    ("directors", "majority", "floor"),
    [(1, 1, 1), (2, 2, 1), (3, 2, 1), (4, 3, 2), (5, 3, 2), (6, 4, 2), (7, 4, 3), (9, 5, 3), (10, 6, 4), (50, 26, 17)],
)
def test_the_quorum_and_its_floor_for_a_board_size(directors: int, majority: int, floor: int) -> None:
    result = board_check(board_size=directors, seats=[_seat("CEO Director", "the CEO")])

    assert (result.default_quorum.exact, result.quorum_floor.exact, result.quorum.exact) == (majority, floor, majority)
    assert result.written_consents_needed.exact == directors


@pytest.mark.parametrize(
    ("directors", "quorum", "flags"),
    [
        (7, 4, ()),
        (7, 7, ()),
        (7, 3, ("quorum_below_majority",)),
        (7, 2, ("quorum_below_floor",)),
        (5, 2, ("quorum_below_majority",)),
        (5, 1, ("quorum_below_floor",)),
        (2, 1, ("quorum_below_majority",)),
        (1, 1, ()),
    ],
)
def test_a_quorum_given_is_used_and_flagged_below_a_majority_or_below_the_floor(
    directors: int, quorum: int, flags: tuple[str, ...]
) -> None:
    result = board_check(board_size=directors, seats=[_seat("CEO Director", "the CEO")], quorum_override=quorum)

    assert result.quorum.exact == quorum and result.flags == flags
    assert [row.present.exact for row in result.votes_needed] == list(range(quorum, directors + 1))


def test_the_votes_a_majority_of_those_present_needs() -> None:
    result = board_check(board_size=7, seats=[_seat("CEO Director", "the CEO")], quorum_override=2)

    assert [(row.present.exact, row.votes.exact) for row in result.votes_needed] == [
        (2, 2),
        (3, 2),
        (4, 3),
        (5, 3),
        (6, 4),
        (7, 4),
    ]


# ---- refusals ----


_REFUSED: list[tuple[dict[str, Any], str]] = [
    ({"board_size": 0, "seats": [_seat("CEO Director", "the CEO")]}, "greater than or equal to 1"),
    ({"board_size": MAX_BOARD_SIZE + 1, "seats": [_seat("CEO Director", "the CEO")]}, "less than or equal to 50"),
    (
        {"board_size": 1, "seats": [_seat("A", "x"), _seat("B", "y")]},
        "there are 2 seat lines for a board of 1 directors",
    ),
    ({"board_size": 3, "seats": [_seat("A", "x")], "quorum_override": 4}, "more than the board's 3 directors"),
    ({"board_size": 3, "seats": [_seat("A", "x"), _seat("A", "y")]}, "two of the seats are labelled 'A'"),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_percent="100.01")],
            "holdings": [_group("Investors", 1)],
        },
        "no holding is more than 100%",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_percent="0")],
            "holdings": [_group("Investors", 1)],
        },
        "greater than 0",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_shares=5, threshold_class="Common", threshold_percent="5")],
            "holdings": [_group("Investors", 1)],
        },
        "never both",
    ),
    (
        {"board_size": 3, "seats": [_seat("A", "Investors", threshold_shares=5)], "holdings": [_group("Investors", 1)]},
        "gives both threshold_shares and threshold_class",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_percent="5")],
            "holdings": [_group("Founders", 1)],
        },
        "is not a holder group given",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_shares=5, threshold_class="Series B Preferred")],
            "holdings": [_group("Investors", 1)],
        },
        "a class no holder group holds",
    ),
    (
        {"board_size": 3, "seats": [_seat("A", "x")], "holdings": [_group("Investors", -1)]},
        "greater than or equal to 0",
    ),
    (
        {"board_size": 3, "seats": [_seat("A", "x")], "holdings": [_group("Investors", 5, as_converted=-5)]},
        "greater than or equal to 0",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "x")],
            "holdings": [_group("Investors", 5), _group("Investors", 6)],
        },
        "two of the holder groups are labelled 'Investors'",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "x")],
            "holdings": [
                {
                    "label": "Investors",
                    "shares_by_class": [{"share_class": "Common", "shares": 1}, {"share_class": "Common", "shares": 2}],
                    "as_converted_shares": 3,
                }
            ],
        },
        "lists the class 'Common' twice",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "x")],
            "holdings": [_group("Investors", 5)],
            "outstanding_as_converted_shares": 4,
        },
        "less than the 5 the holder groups hold",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_percent="5")],
            "holdings": [_group("Investors", 0)],
        },
        "give outstanding_as_converted_shares as the cap table states it",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_shares=5, threshold_class=["Common", "Common"])],
            "holdings": [_group("Investors", 5)],
        },
        "threshold_class lists a class twice",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_shares=5, threshold_class=["Common", "Preferred Stock"])],
            "holdings": [_group("Investors", 5)],
        },
        "counts shares of 'Preferred Stock', a class no holder group holds",
    ),
    (
        {
            "board_size": 3,
            "seats": [_seat("A", "Investors", threshold_shares=5, threshold_class=[])],
            "holdings": [_group("Investors", 5)],
        },
        "at least 1 item",
    ),
    ({"board_size": 3, "seats": [_seat("=A", "x")]}, "starts with a letter or a digit"),
    ({"board_size": 3, "seats": [_seat("A: B", "x")]}, "a label holds only"),
    ({"board_size": 3, "seats": []}, "at least 1 item"),
]


@pytest.mark.parametrize(("fields", "words"), _REFUSED, ids=[words[:40] for _, words in _REFUSED])
def test_an_impossible_board_is_refused_saying_why(fields: dict[str, Any], words: str) -> None:
    with pytest.raises(ValidationError) as caught:
        BoardCheckInput.model_validate(fields)

    assert words in str(caught.value)


# ---- the report ----


def test_every_flag_raised_has_one_flag_line_with_its_words() -> None:
    result = board_check(**{**BOARD_KS, "quorum_override": 1})
    printed = render_sheet(sheet_for(result))

    assert result.flags == ("below_threshold", "quorum_below_floor")
    for code, words in flag_meanings(result):
        assert [line for line in printed.splitlines() if code in line and line.endswith(f"  {words}")], code
    assert (
        "ask counsel what the voting agreement says happens to this seat"
        in dict(flag_meanings(result))["below_threshold"]
    )


def test_the_assumptions_quote_the_statute_word_for_word_and_appear_only_when_used() -> None:
    plain = board_check(board_size=3, seats=[_seat("CEO Director", "the CEO")])
    full = board_check(**{**BOARD_KS, "quorum_override": 3})
    keys = [row.key for row in plain.assumptions]
    sources = " ".join(row.source for row in full.assumptions)

    assert keys == [
        "total_number_of_directors",
        "default_quorum",
        "quorum_floor",
        "majority_of_those_present",
        "action_without_a_meeting",
        "no_ruling",
    ]
    assert {"thresholds_as_given", "at_the_threshold", "share_threshold", "percent_threshold", "quorum_given"} <= {
        row.key for row in full.assumptions
    }
    for quote in (QUORUM_QUOTE, FLOOR_QUOTE, VOTE_QUOTE, CONSENT_OPENING):
        assert f'"{quote}' in sources, quote[:40]
    assert "https://delcode.delaware.gov/title8/c001/sc04/index.html" in sources
    assert "https://nvca.org/model-legal-documents/" in sources


def test_no_line_or_assumption_says_valid_or_tells_anyone_how_to_vote() -> None:
    """Every sentence of the report's own words that names validity, enforceability, approval or how to vote denies a
    ruling or asks: it holds never, no, not or whether."""
    result = board_check(**{**BOARD_KS, "quorum_override": 2})
    sheet = sheet_for(result)
    own = [line.label + ". " + line.how for line in sheet.lines] + [
        row.setting + ". " + row.statement for row in sheet.assumptions
    ]
    ruling = re.compile(r"\b(?:valid|invalid|void|enforceable|approved|curable|should vote|how to vote)\b", re.I)
    checked = 0
    for text in own:
        for sentence in re.split(r"(?<=[.?!:;])\s+", text):
            if ruling.search(sentence):
                checked += 1
                assert re.search(r"\b(?:never|no|not|none|whether)\b", sentence, re.I), sentence
    assert checked >= 2


# ---- seeded properties against a brute force ----


def _brute_majority(count: int) -> int:
    return next(k for k in range(1, count + 1) if 2 * k > count)


def _brute_floor(count: int) -> int:
    return next(k for k in range(0, count + 1) if 3 * k >= count)


def _brute_shares(percent: Fraction, outstanding: int) -> int:
    """The fewest whole shares at or above ``percent`` (in points) of ``outstanding``, by stepping from below."""
    guess = int(percent * outstanding / 100)
    while 100 * guess < percent * outstanding:
        guess += 1
    while guess > 0 and 100 * (guess - 1) >= percent * outstanding:
        guess -= 1
    return guess


def _random_inputs(rng: random.Random) -> dict[str, Any]:
    directors = rng.randint(1, 15)
    groups = []
    for number in range(1, rng.randint(1, 5) + 1):
        classes = rng.sample(_CLASSES, rng.randint(1, 3))
        lines = [{"share_class": name, "shares": rng.choice((0, rng.randint(1, 10**7)))} for name in classes]
        total = sum(line["shares"] for line in lines)
        groups.append(
            {
                "label": f"Group {number}",
                "shares_by_class": lines,
                "as_converted_shares": rng.choice((total, total + rng.randint(0, 10**6))),
            }
        )
    held_classes = sorted({line["share_class"] for group in groups for line in group["shares_by_class"]})
    held = sum(group["as_converted_shares"] for group in groups)
    seats = []
    for number in range(1, rng.randint(1, directors) + 1):
        kind = rng.choice(("none", "shares", "percent"))
        if kind == "none":
            seats.append(_seat(f"Seat {number}", rng.choice(("the CEO", "Group 1", "Mutual agreement"))))
            continue
        group = rng.choice(groups)["label"]
        if kind == "shares":
            seats.append(
                _seat(
                    f"Seat {number}",
                    group,
                    threshold_shares=rng.randint(1, 10**7),
                    threshold_class=rng.choice(
                        (rng.choice(held_classes), rng.sample(held_classes, rng.randint(1, len(held_classes))))
                    ),
                )
            )
        else:
            places = rng.randint(0, 4)
            points = Decimal(rng.randint(1, 100 * 10**places)).scaleb(-places)
            seats.append(_seat(f"Seat {number}", group, threshold_percent=str(points)))
    fields: dict[str, Any] = {"board_size": directors, "seats": seats, "holdings": groups}
    percents = any("threshold_percent" in seat for seat in seats)
    if rng.random() < 0.3 or percents:
        fields["outstanding_as_converted_shares"] = held + rng.randint(0 if held else 1, 10**6)
    if rng.random() < 0.5:
        fields["quorum_override"] = rng.randint(1, directors)
    return fields


def _brute(fields: dict[str, Any]) -> dict[str, Any]:
    """Every figure the check gives, worked here by counting and comparing fractions directly."""
    directors = fields["board_size"]
    groups = {group["label"]: group for group in fields["holdings"]}
    outstanding = fields.get("outstanding_as_converted_shares")
    seats = []
    for seat in fields["seats"]:
        if "threshold_shares" in seat:
            group = groups[seat["designated_by"]]
            named = seat["threshold_class"]
            named = [named] if isinstance(named, str) else named
            held = sum(line["shares"] for line in group["shares_by_class"] if line["share_class"] in named)
            seats.append((held, seat["threshold_shares"], held < seat["threshold_shares"]))
        elif "threshold_percent" in seat:
            held = groups[seat["designated_by"]]["as_converted_shares"]
            points = Fraction(Decimal(seat["threshold_percent"]))
            seats.append((held, _brute_shares(points, outstanding), Fraction(held, outstanding) < points / 100))
        else:
            seats.append(None)
    majority = _brute_majority(directors)
    floor = _brute_floor(directors)
    quorum = fields.get("quorum_override") or majority
    flags = []
    if any(seat is not None and seat[2] for seat in seats):
        flags.append("below_threshold")
    if quorum < majority and quorum >= floor:
        flags.append("quorum_below_majority")
    if quorum < floor:
        flags.append("quorum_below_floor")
    return {
        "seats": seats,
        "majority": majority,
        "floor": floor,
        "quorum": quorum,
        "votes": [(present, _brute_majority(present)) for present in range(quorum, directors + 1)],
        "designators": Counter(seat["designated_by"] for seat in fields["seats"]),
        "flags": tuple(flags),
    }


def test_three_hundred_seeded_boards_match_a_brute_force() -> None:
    rng = random.Random(_SEED)
    for case in range(_INPUTS):
        fields = _random_inputs(rng)
        result = board_check(**fields)
        expected = _brute(fields)
        where = (_SEED, case)

        for check, seat in zip(result.seats, expected["seats"], strict=True):
            if seat is None:
                assert check.threshold_form is None and check.flags == (), where
                continue
            held, needed, below = seat
            assert (check.holding.exact, check.threshold_shares.exact) == (held, needed), where
            assert check.difference.exact == held - needed, where
            assert (check.flags == ("below_threshold",)) == below, where
        assert (result.default_quorum.exact, result.quorum_floor.exact) == (expected["majority"], expected["floor"])
        assert result.quorum.exact == expected["quorum"], where
        assert [(row.present.exact, row.votes.exact) for row in result.votes_needed] == expected["votes"], where
        assert {item.designated_by: item.seats.exact for item in result.seats_by_designator} == expected["designators"]
        assert result.flags == expected["flags"], where
        assert result.written_consents_needed.exact == fields["board_size"], where


def test_seeded_properties_of_the_counts_hold() -> None:
    """Whatever the board: the seats named and not named make the board, the designators' seats make the seats named,
    each majority is more than half and one fewer is not, the floor is a third or more and one fewer is not, and the
    flags come in their own order."""
    rng = random.Random(_SEED + 1)
    for case in range(_INPUTS):
        fields = _random_inputs(rng)
        result = board_check(**fields)
        directors = fields["board_size"]
        where = (_SEED + 1, case)

        assert result.seats_listed.exact + result.seats_not_listed.exact == directors, where
        assert sum(item.seats.exact for item in result.seats_by_designator) == result.seats_listed.exact, where
        majority, floor = result.default_quorum.exact, result.quorum_floor.exact
        assert 2 * majority > directors >= 2 * (majority - 1), where
        assert 3 * floor >= directors > 3 * (floor - 1), where
        assert floor <= majority <= directors, where
        for row in result.votes_needed:
            assert 2 * row.votes.exact > row.present.exact >= 2 * (row.votes.exact - 1), where
        assert list(result.flags) == [flag for flag in _FLAG_ORDER if flag in result.flags], where
        for check in result.seats:
            if check.threshold_form == "percent":
                outstanding = result.outstanding_as_converted.exact
                needed = check.threshold_shares.exact
                assert needed / outstanding >= check.threshold_percent.exact, where
                assert needed == 0 or (needed - 1) / outstanding < check.threshold_percent.exact, where


@pytest.mark.parametrize("count", range(1, 31))
def test_the_helpers_agree_with_counting(count: int) -> None:
    assert majority_of(count) == _brute_majority(count)
    assert quorum_floor(count) == _brute_floor(count)
    for points in (Fraction(1), Fraction(25, 2), Fraction(100, 3), Fraction(100)):
        assert shares_for_percent(points / 100, count * 1_000 + 7) == _brute_shares(points, count * 1_000 + 7)
