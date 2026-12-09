"""The option grant check: Company OG worked grant by grant, the 12-month boundary, the price check, the rounds counted,
the refusals, the report's flag lines, prices typed past 6 places shown exactly, and seeded properties against a brute
force that shares no code with it.

Seeds are fixed (``random.Random``), so a failure names its seed and reruns the same. Pure: no network, nothing written.
"""

from __future__ import annotations

import calendar
import random
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
from typing import get_args

import pytest
from equity_calculator.layout import flag_meanings, sheet_for
from equity_calculator.layout_option_grant_check import option_grant_check_sheet
from equity_calculator.option_grant_check import whole_months
from equity_calculator.schemas.equity_option_grant_check import (
    GRANT_KINDS,
    OptionGrantCheckInput,
    OptionGrantCheckResult,
    OptionGrantFlag,
    add_months,
)
from equity_calculator.text import display, render_sheet
from pydantic import ValidationError
from tests.support import OPTION_GRANT_OG, option_grant_check

_SEED = 20261208
_INPUTS = 300
_FLAG_ORDER = get_args(OptionGrantFlag)
_FIRST_DAY = date(2019, 1, 1)
_SPAN_DAYS = 2600
_VALUES = ("0.0001", "0.05", "0.42", "1", "1.10", "3.75")
# Prices typed with up to 15 places, drawn by their own seeds so the brute force's seeds above draw the same inputs.
_TYPED_SEED = 20261209
_TYPED_INPUTS = 60
_MOST_PLACES = 15
_PRICE_FLAGS = {"exercise_price_below_valuation", "purchase_price_below_valuation"}


def _grant(grant_date: str, price: str = "0.42", kind: str = "option", **extra: object) -> dict[str, object]:
    return {
        "grant_date": grant_date,
        "holder_label": "Engineer 1",
        "shares": 10_000,
        "exercise_price": price,
        "kind": kind,
        **extra,
    }


def _one(valuation_date: str, grant_date: str, price: str = "0.42", **fields: object) -> OptionGrantCheckResult:
    """One valuation at $0.42 on ``valuation_date`` and one grant on ``grant_date``."""
    return option_grant_check(
        valuations=[{"effective_date": valuation_date, "value_per_share": "0.42"}],
        grants=[_grant(grant_date, price, **fields)],
    )


def _refused(fields: dict[str, object]) -> str:
    with pytest.raises(ValidationError) as caught:
        OptionGrantCheckInput.model_validate(fields)
    return str(caught.value)


def test_company_og_grant_by_grant() -> None:
    result = option_grant_check(**OPTION_GRANT_OG)
    first, second, third, fourth, fifth = result.grants

    assert first.valuation == 1 and first.valuation_date == date(2025, 3, 15)
    assert first.age_days is not None and first.age_days.exact == 79
    assert first.age_whole_months is not None and first.age_whole_months.exact == 2
    assert first.twelve_months_after == date(2026, 3, 15)
    assert first.price_minus_value is not None and first.price_minus_value.exact == 0
    assert first.flags == ()
    assert second.rounds_after_valuation == (1,) and second.flags == ("priced_round_after_valuation",)
    assert third.flags == ("valuation_older_than_12_months", "priced_round_after_valuation")
    assert third.age_whole_months is not None and third.age_whole_months.exact == 12
    assert third.age_days is not None and third.age_days.exact == 370
    assert fourth.valuation == 2 and fourth.rounds_after_valuation == ()
    assert fourth.price_minus_value is not None and fourth.price_minus_value.exact == Fraction(-15, 100)
    assert fourth.flags == ("exercise_price_below_valuation",)
    assert fifth.valuation is None and fifth.flags == ("no_valuation_before_grant",)
    assert fifth.age_days is None and fifth.price_minus_value is None and fifth.twelve_months_after is None
    assert result.flags == (
        "no_valuation_before_grant",
        "valuation_older_than_12_months",
        "priced_round_after_valuation",
        "exercise_price_below_valuation",
    )
    assert [(total.kind, total.grants.exact, total.flagged.exact) for total in result.totals] == [
        ("option", 3, 2),
        ("restricted_stock", 1, 1),
        ("early_exercised_option", 1, 1),
    ]
    assert result.grant_count.exact == 5 and result.flagged_count.exact == 4


@pytest.mark.parametrize(
    ("valuation_date", "grant_date", "flagged", "months"),
    [
        ("2025-03-15", "2026-03-14", False, 11),
        ("2025-03-15", "2026-03-15", False, 12),
        ("2025-03-15", "2026-03-16", True, 12),
        ("2025-03-15", "2026-04-15", True, 13),
        # 29 February plus 12 calendar months is 28 February: a grant then is inside, a grant on 1 March is not.
        ("2024-02-29", "2025-02-28", False, 12),
        ("2024-02-29", "2025-03-01", True, 12),
        # 31 January plus 12 calendar months is 31 January; 31 March plus 11 is 29 February in a leap year.
        ("2025-01-31", "2026-01-31", False, 12),
        ("2025-01-31", "2026-02-01", True, 12),
        ("2023-03-31", "2024-02-29", False, 11),
    ],
)
def test_the_12_month_boundary_is_the_valuation_date_plus_12_calendar_months(
    valuation_date: str, grant_date: str, flagged: bool, months: int
) -> None:
    """A grant on the date 12 calendar months after the valuation is not flagged and one a day later is, though both are
    12 whole months on: the flag is read from the dates, never from the month count or from 365 days."""
    (check,) = _one(valuation_date, grant_date).grants

    assert ("valuation_older_than_12_months" in check.flags) is flagged
    assert check.age_whole_months is not None and check.age_whole_months.exact == months
    assert check.twelve_months_after == add_months(date.fromisoformat(valuation_date), 12)


def test_29_february_reaches_28_february_and_months_clamp_to_the_last_day() -> None:
    assert add_months(date(2024, 2, 29), 12) == date(2025, 2, 28)
    assert add_months(date(2024, 2, 29), 48) == date(2028, 2, 29)
    assert add_months(date(2025, 1, 31), 1) == date(2025, 2, 28)
    assert add_months(date(2025, 12, 31), 2) == date(2026, 2, 28)
    assert add_months(date(2026, 3, 31), -1) == date(2026, 2, 28)
    assert whole_months(date(2025, 1, 31), date(2025, 2, 28)) == 1
    assert whole_months(date(2025, 3, 31), date(2025, 4, 29)) == 0
    assert whole_months(date(2025, 3, 15), date(2025, 3, 15)) == 0


@pytest.mark.parametrize(
    ("price", "kind", "flag"),
    [
        ("0.42", "option", None),
        ("0.43", "option", None),
        ("0.419999", "option", "exercise_price_below_valuation"),
        ("0.42", "early_exercised_option", None),
        ("0.41", "early_exercised_option", "exercise_price_below_valuation"),
        ("0.42", "restricted_stock", None),
        ("0", "restricted_stock", "purchase_price_below_valuation"),
    ],
)
def test_a_price_equal_to_the_value_is_not_flagged_and_one_below_is_by_kind(
    price: str, kind: str, flag: str | None
) -> None:
    (check,) = _one("2025-03-15", "2025-06-02", price, kind=kind).grants

    assert check.price_minus_value is not None
    assert check.price_minus_value.exact == Fraction(Decimal(price)) - Fraction(42, 100)
    assert check.flags == (() if flag is None else (flag,))


@pytest.mark.parametrize(
    ("value", "price", "kind", "shown", "flag"),
    [
        # A price a ten-millionth below the value: flagged, and every figure beside the flag shows why.
        ("0.5", "0.4999999", "option", ("$0.500000", "$0.4999999", "$-0.0000001"), "exercise_price_below_valuation"),
        (
            "0.5",
            "0.4999999",
            "restricted_stock",
            ("$0.500000", "$0.4999999", "$-0.0000001"),
            "purchase_price_below_valuation",
        ),
        ("0.5", "0.5000001", "option", ("$0.500000", "$0.5000001", "$0.0000001"), None),
        ("0.4999999", "0.5", "option", ("$0.4999999", "$0.500000", "$0.0000001"), None),
        # Exponent form: 4.999999E-1 is typed to 7 places.
        (
            "0.5",
            "4.999999E-1",
            "early_exercised_option",
            ("$0.500000", "$0.4999999", "$-0.0000001"),
            "exercise_price_below_valuation",
        ),
        # Six places or fewer print as they always did.
        ("0.42", "0.42", "option", ("$0.420000", "$0.420000", "$0.000000"), None),
        ("0.42", "0.419999", "option", ("$0.420000", "$0.419999", "$-0.000001"), "exercise_price_below_valuation"),
    ],
)
def test_a_price_typed_past_6_places_prints_every_place_so_a_price_flag_sits_beside_a_negative_figure(
    value: str, price: str, kind: str, shown: tuple[str, str, str], flag: str | None
) -> None:
    result = option_grant_check(
        valuations=[{"effective_date": "2025-03-15", "value_per_share": value}],
        grants=[_grant("2025-06-02", price, kind)],
    )
    (check,) = result.grants
    sheet = option_grant_check_sheet(result)
    printed = {line.key: display(line.values[0]) for line in sheet.lines}
    value_shown, price_shown, difference_shown = shown

    assert (printed["valuation_1_value"], printed["grant_1_value"]) == (value_shown, value_shown)
    assert (printed["grant_1_price"], printed["grant_1_difference"]) == (price_shown, difference_shown)
    assert check.value_per_share is not None and check.price_minus_value is not None
    assert Fraction(check.value_per_share.rounded) == check.value_per_share.exact == Fraction(Decimal(value))
    assert Fraction(check.price_minus_value.rounded) == check.price_minus_value.exact
    assert check.flags == (() if flag is None else (flag,))
    assert f"{difference_shown}  below 0 is flagged" in render_sheet(sheet)


def _typed(rng: random.Random, places: int) -> str:
    """A price as a founder might type it, with ``places`` places (none: a whole number)."""
    whole = rng.randrange(0, 3)
    return f"{whole}.{rng.randrange(10**places):0{places}d}" if places else str(whole)


@pytest.mark.parametrize("seed", range(_TYPED_SEED, _TYPED_SEED + _TYPED_INPUTS))
def test_every_price_figure_shown_is_its_exact_value_and_a_price_flag_follows_the_sign_shown(seed: int) -> None:
    """Values and prices typed with 0 to 15 places, prices often a last-place step either side of the value: each
    price figure the report and the JSON show is the exact figure, so a price flag is raised exactly when the
    difference shown is below 0, and a difference shown as 0 is 0."""
    rng = random.Random(seed)
    value = _typed(rng, rng.randrange(_MOST_PLACES + 1))
    if Fraction(Decimal(value)) == 0:
        value = "1"
    prices = []
    for _ in range(rng.randrange(1, 7)):
        step = Fraction(rng.choice((-1, 0, 1)), 10 ** rng.randrange(_MOST_PLACES + 1))
        near = Fraction(Decimal(value)) + step
        exact_near = Decimal(near.numerator) / Decimal(near.denominator)
        prices.append(_typed(rng, rng.randrange(_MOST_PLACES + 1)) if near < 0 or rng.random() < 0.3 else exact_near)
    result = option_grant_check(
        valuations=[{"effective_date": "2025-03-15", "value_per_share": value}],
        grants=[_grant("2025-06-02", str(price), rng.choice(GRANT_KINDS)) for price in prices],
    )
    printed = {line.key: display(line.values[0]) for line in option_grant_check_sheet(result).lines}

    for check, price in zip(result.grants, prices, strict=True):
        key = f"grant_{check.index}"
        assert check.value_per_share is not None and check.price_minus_value is not None
        for figure in (check.value_per_share, check.price_minus_value):
            assert Fraction(figure.rounded) == figure.exact
        assert Fraction(Decimal(printed[f"{key}_price"].removeprefix("$"))) == Fraction(Decimal(str(price)))
        assert Fraction(Decimal(printed[f"{key}_difference"].removeprefix("$"))) == check.price_minus_value.exact
        assert bool(_PRICE_FLAGS & set(check.flags)) is (check.price_minus_value.rounded < 0)
        assert printed[f"{key}_difference"].startswith("$-") is (check.price_minus_value.exact < 0)


def test_a_round_counts_after_the_valuation_date_and_on_or_before_the_grant_date() -> None:
    result = option_grant_check(
        valuations=[{"effective_date": "2025-03-15", "value_per_share": "0.42"}],
        priced_rounds=[
            {"closing_date": "2025-03-15", "label": "On the valuation date"},
            {"closing_date": "2025-03-16", "label": "A day later"},
            {"closing_date": "2025-06-02", "label": "On the grant date"},
            {"closing_date": "2025-06-03", "label": "After the grant"},
            {"closing_date": "2024-12-01", "label": "Before the valuation"},
        ],
        grants=[_grant("2025-06-02")],
    )

    (check,) = result.grants
    assert check.rounds_after_valuation == (2, 3)
    assert check.flags == ("priced_round_after_valuation",)


def test_the_valuation_in_effect_is_the_latest_on_or_before_the_grant_in_any_order() -> None:
    result = option_grant_check(
        valuations=[
            {"effective_date": "2026-01-10", "value_per_share": "2"},
            {"effective_date": "2025-03-15", "value_per_share": "0.42"},
            {"effective_date": "2025-11-01", "value_per_share": "0.80"},
        ],
        grants=[_grant("2025-11-01", "0.80"), _grant("2025-10-31", "0.42"), _grant("2026-01-09", "0.80")],
    )

    assert [check.valuation for check in result.grants] == [3, 2, 3]
    assert all(check.flags == () for check in result.grants)


def test_with_no_valuation_every_grant_is_flagged_and_has_no_figure() -> None:
    result = option_grant_check(grants=[_grant("2025-06-02"), _grant("2026-01-02", kind="restricted_stock")])

    assert [check.flags for check in result.grants] == [("no_valuation_before_grant",)] * 2
    assert all(check.value_per_share is None and check.age_whole_months is None for check in result.grants)
    assert result.flags == ("no_valuation_before_grant",)
    assert [key for key in (row.key for row in result.assumptions)] == [
        "valuation_in_effect",
        "value_as_given",
        "twelve_month_window",
        "exercise_price_against_value",
        "purchase_price_against_value",
        "no_ruling",
    ]


@pytest.mark.parametrize(
    ("change", "words"),
    [
        ({"grants": [_grant("2025-06-02", "-0.01")]}, "greater than or equal to 0"),
        ({"valuations": [{"effective_date": "2025-03-15", "value_per_share": "0"}]}, "greater than 0"),
        ({"valuations": [{"effective_date": "2025-03-15", "value_per_share": "-1"}]}, "greater than 0"),
        ({"grants": []}, "at least 1 item"),
        ({"grants": [{**_grant("2025-06-02"), "shares": 0}]}, "greater than 0"),
        ({"grants": [_grant("1899-12-31")]}, "from 1900-01-01 to 2199-12-31"),
        ({"grants": [_grant("2200-01-01")]}, "from 1900-01-01 to 2199-12-31"),
        ({"grants": [_grant("2025-02-30")]}, "date"),
        ({"grants": [_grant("2025-06-02", vesting_start="2035-06-03")]}, "more than 120 months from grant_date"),
        ({"grants": [_grant("2025-06-02", vesting_start="2015-06-01")]}, "more than 120 months from grant_date"),
        ({"grants": [{**_grant("2025-06-02"), "holder_label": "  "}]}, "a label is empty"),
        ({"grants": [{**_grant("2025-06-02"), "holder_label": "=SUM(A1)"}]}, "starts with a letter or a digit"),
        ({"grants": [{**_grant("2025-06-02"), "holder_label": "Eng: 1"}]}, "a label holds only"),
        ({"grants": [{**_grant("2025-06-02"), "kind": "warrant"}]}, "option"),
        ({"priced_rounds": [{"closing_date": "2025-09-01"}]}, "label"),
        (
            {
                "valuations": [
                    {"effective_date": "2025-03-15", "value_per_share": "0.42"},
                    {"effective_date": "2025-03-15", "value_per_share": "0.50"},
                ]
            },
            "valuation 1 and valuation 2 have the same effective_date, 2025-03-15",
        ),
    ],
)
def test_impossible_inputs_are_refused_with_their_reason(change: dict[str, object], words: str) -> None:
    fields: dict[str, object] = {"grants": [_grant("2025-06-02")], **change}

    assert words in _refused(fields)


def test_a_vesting_start_either_side_of_the_grant_within_120_months_is_kept_and_used_in_no_figure() -> None:
    before = _one("2025-03-15", "2025-06-02", vesting_start="2015-06-02")
    after = _one("2025-03-15", "2025-06-02", vesting_start="2035-06-02")
    none = _one("2025-03-15", "2025-06-02")

    assert before.grants == after.grants == none.grants
    assert "vesting_start" in {row.key for row in before.assumptions}
    assert "vesting_start" not in {row.key for row in none.assumptions}


def test_the_report_has_one_line_per_flag_with_its_words_and_no_verdict() -> None:
    result = option_grant_check(**OPTION_GRANT_OG)
    sheet = option_grant_check_sheet(result)
    printed = render_sheet(sheet)
    flag_lines = [line for line in sheet.lines if line.key.startswith("flag_")]

    assert [line.values for line in flag_lines] == [(flag,) for flag in result.flags]
    assert [(code, words) for code, words in flag_meanings(result)] == [
        (line.key.removeprefix("flag_"), line.how) for line in flag_lines
    ]
    assert not any("verdict" in line.key for line in sheet.lines)
    assert "Grant 3 (Designer 1, option): flags" in printed
    assert "valuation_older_than_12_months, priced_round_after_valuation" in printed
    assert "Grant 5 (Founder 3, restricted stock): price paid per share" in printed
    lowered = printed.lower()
    assert "compliant" not in lowered and "in compliance" not in lowered
    assert lowered.count("safe harbor") == 1  # only the no_ruling assumption, which says no flag is a ruling
    assert '"exercise price may never be less than the fair market value of the underlying stock"' in printed
    assert '"no more than 12 months before the relevant transaction"' in printed
    assert "ask your valuation provider and counsel whether the round is a material event" in printed


def test_every_flag_has_words_that_ask_and_never_rule() -> None:
    result = option_grant_check(**OPTION_GRANT_OG)
    for flag in _FLAG_ORDER:
        raised = result.model_copy(update={"flags": (flag,)})
        ((code, words),) = flag_meanings(raised)
        assert code == flag
        assert "ask" in words
        assert "is a material event" not in words.replace("whether the round is a material event", "")
        assert "compliant" not in words and "safe harbor" not in words
    assert sheet_for(result).title == "Option grant check"


# The 12-month flag's words for an options-only result, unchanged, and the caveat restricted stock adds to them.
_AGE_WORDS = (
    "The grant date is after the date 12 calendar months after the valuation in effect, and 26 CFR"
    ' 1.409A-1(b)(5)(iv)(B)(2) reads "no more than 12 months before the relevant transaction": ask counsel and the'
    " valuation provider whether the valuation could be relied on for this grant"
)
_AGE_CAVEAT = (
    "; for restricted stock, that sentence is about options, so ask the accountant and counsel what the valuation's age"
    " means for the holder, an 83(b) election included"
)
_LATE = "2026-02-23"  # 392 days after the valuation: flagged
_IN_TIME = "2025-06-02"  # inside the 12 months: not flagged


@pytest.mark.parametrize(
    ("grants", "caveat"),
    [
        ((("restricted_stock", _LATE),), True),
        ((("option", _LATE),), False),
        ((("early_exercised_option", _LATE),), False),
        ((("option", _LATE), ("restricted_stock", _LATE)), True),
        ((("option", _LATE), ("restricted_stock", _IN_TIME)), False),
    ],
    ids=["restricted-stock", "option", "early-exercised-option", "both-flagged", "only-the-option-flagged"],
)
def test_the_12_month_flag_says_its_sentence_is_about_options_when_restricted_stock_carries_it(
    grants: tuple[tuple[str, str], ...], caveat: bool
) -> None:
    """The 12-month sentence, like the exercise price one, is about options: when restricted stock carries the flag its
    words say so and ask the accountant, as purchase_price_below_valuation's do; with no restricted stock carrying it,
    the words are the same as before, in the report and in the MCP tool's What each flag means."""
    result = option_grant_check(
        valuations=[{"effective_date": "2025-01-27", "value_per_share": "0.42"}],
        grants=[_grant(grant_date, kind=kind) for kind, grant_date in grants],
    )
    words = dict(flag_meanings(result))["valuation_older_than_12_months"]

    assert words == (_AGE_WORDS + _AGE_CAVEAT if caveat else _AGE_WORDS)
    assert words in render_sheet(option_grant_check_sheet(result))


# The brute force: every rule restated over plain dates, with no code shared with the scenario.
def _brute_add_months(start: date, months: int) -> date:
    year = start.year + (start.month - 1 + months) // 12
    month = (start.month - 1 + months) % 12 + 1
    return date(year, month, min(start.day, calendar.monthrange(year, month)[1]))


def _random_inputs(rng: random.Random) -> dict[str, object]:
    def day() -> date:
        return _FIRST_DAY + timedelta(days=rng.randrange(_SPAN_DAYS))

    dates = sorted({day() for _ in range(rng.randrange(0, 5))})
    rng.shuffle(dates)
    valuations = [{"effective_date": d.isoformat(), "value_per_share": rng.choice(_VALUES)} for d in dates]
    rounds = [{"closing_date": day().isoformat(), "label": f"Round {n}"} for n in range(1, rng.randrange(0, 4) + 1)]
    grants = []
    for _ in range(rng.randrange(1, 7)):
        grant = day()
        if valuations and rng.random() < 0.3:
            # A grant on, a day before or a day after a valuation's 12-month date, or on the valuation's own date.
            anchor = date.fromisoformat(str(rng.choice(valuations)["effective_date"]))
            grant = rng.choice([anchor, *(_brute_add_months(anchor, 12) + timedelta(days=k) for k in (-1, 0, 1))])
        price = rng.choice(
            [rng.choice(_VALUES), str(rng.choice(valuations)["value_per_share"]) if valuations else "0.42"]
        )
        grants.append(
            {
                "grant_date": grant.isoformat(),
                "holder_label": "Holder",
                "shares": rng.randrange(1, 10**7),
                "exercise_price": price,
                "kind": rng.choice(GRANT_KINDS),
            }
        )
    return {"valuations": valuations, "priced_rounds": rounds, "grants": grants}


@pytest.mark.parametrize("seed", range(_SEED, _SEED + _INPUTS))
def test_each_grant_matches_a_brute_force_restatement(seed: int) -> None:
    fields = _random_inputs(random.Random(seed))
    result = option_grant_check(**fields)
    valuations, rounds_given, grants = fields["valuations"], fields["priced_rounds"], fields["grants"]
    assert isinstance(valuations, list) and isinstance(rounds_given, list) and isinstance(grants, list)

    for check, grant in zip(result.grants, grants, strict=True):
        on = date.fromisoformat(grant["grant_date"])
        before = [v for v in valuations if date.fromisoformat(v["effective_date"]) <= on]
        expected: list[str] = []
        if not before:
            assert check.valuation is None and check.flags == ("no_valuation_before_grant",)
            continue
        latest = max(before, key=lambda v: v["effective_date"])
        start = date.fromisoformat(latest["effective_date"])
        anniversary = _brute_add_months(start, 12)
        months = max(m for m in range(0, 2000) if _brute_add_months(start, m) <= on)
        difference = Fraction(Decimal(grant["exercise_price"])) - Fraction(Decimal(latest["value_per_share"]))
        rounds = tuple(
            n for n, item in enumerate(rounds_given, start=1) if start < date.fromisoformat(item["closing_date"]) <= on
        )
        if on > anniversary:
            expected.append("valuation_older_than_12_months")
        if rounds:
            expected.append("priced_round_after_valuation")
        if difference < 0:
            expected.append(
                "purchase_price_below_valuation"
                if grant["kind"] == "restricted_stock"
                else "exercise_price_below_valuation"
            )

        assert check.valuation == valuations.index(latest) + 1
        assert check.age_days is not None and check.age_days.exact == (on - start).days
        assert check.age_whole_months is not None and check.age_whole_months.exact == months
        assert check.twelve_months_after == anniversary
        assert check.rounds_after_valuation == rounds
        assert check.price_minus_value is not None and check.price_minus_value.exact == difference
        assert list(check.flags) == expected
        # A price equal to the valuation is never flagged as below it.
        if difference == 0:
            assert not {"exercise_price_below_valuation", "purchase_price_below_valuation"} & set(check.flags)
        # Not flagged as older means at most 12 whole months; 13 or more is always flagged.
        if "valuation_older_than_12_months" not in check.flags:
            assert months <= 12
        if months >= 13:
            assert "valuation_older_than_12_months" in check.flags

    raised = [flag for flag in _FLAG_ORDER if any(flag in check.flags for check in result.grants)]
    assert list(result.flags) == raised
    assert sum(total.grants.exact for total in result.totals) == result.grant_count.exact == len(result.grants)
    assert sum(total.flagged.exact for total in result.totals) == result.flagged_count.exact
