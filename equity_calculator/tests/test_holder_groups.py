"""The shared cap table by holder group: the table's totals, series classes, a round worked, and one exit's payouts.

Pure computation: no DB, no network, nothing written. ``instrument_compare`` works both of its options with these
helpers, and ``test_instrument_compare.py`` and ``test_instrument_compare_no_round.py`` check that scenario end to end;
here each helper is checked on its own against Company HG, made up and worked by hand as exact fractions:

- The table: founders 6M, team 1M, pool 1M, and a new-money class of 2M shares that paid $4M (a $2 price, standard:
  1x, non-participating). Total 10M.
- An exit of $5M, the pool taking part: staying, the class takes its $4M and the $1M left is 1/8 a share over the 8M
  common; converting would give it 2M × $5M / 10M = $1M, so it stays. Founders 6M/8 = $750,000, team and pool
  $125,000 each, preferences paid $4M.
- An exit of $30M: converting gives the class 2M × $30M / 10M = $6M, more than its $4M, so it converts at $3 a share:
  founders $18M, team and pool $3M each, the class $6M, no preference paid. With the pool left out, the class converts
  at $30M / 9M = 10/3 a share: founders $20M, team $10M/3, the class $20M/3.
- With 1M common shares of the new money's beside the class, at $5M: the common is 9M shares, the class stays (its
  converted part, 2M/11M of $5M, is under $4M), each common share is $1M / 9M = 1/9, and the new money takes $4M + 1/9M.
- A round on FD 9M with a $1M post-money SAFE capped at $8M, $3M at $12M pre-money, no pool top-up: sigma = 1/8, price
  = $12M × 7/8 / 9M = 7/6, Company Capitalization 9M / (7/8) = 72M/7, the investors' shares $3M / (7/6) = 18M/7. The
  SAFE's cap price 8M / (72M/7) = 7/9 is under 7/6, so it converts on its cap: $1M / (7/9) = 9M/7 shares (1/8 of the
  capitalization).
- The same round with two post-money SAFEs, $1M capped at $8M and $0.5M capped at $4M: sigma = 1/8 + 1/8 = 1/4, price
  = $12M × 3/4 / 9M = 1, capitalization 9M / (3/4) = 12M. The first's cap price is 8M / 12M = 2/3 and the second's
  4M / 12M = 1/3, both under 1, so each converts on its cap to 1.5M shares ($1M / (2/3) and $0.5M / (1/3)).
- The table with a participating class (1x, full) at $10M: the class takes its $4M, and the $6M left is $0.60 a share
  over all 10M shares: founders $3.6M, team and pool $600,000 each, the class $4M + $1.2M = $5.2M. Capped at 2x ($8M)
  the class's $5.2M is under the cap, so the payouts are the same. Capped at 2x at $50M, participating would give it
  $4M + $46M × 2M / 10M = $13.2M, over its $8M cap, and converting gives 2M × $50M / 10M = $10M, so it converts:
  founders $30M, team and pool $5M each, the class $10M, no preference paid.
- A round on FD 25M/3 (fractional) with no instruments: $10M pre-money gives a price of 10M / (25M/3) = 6/5, and $2.5M
  buys 25M/12 shares.
"""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
from typing import get_args

import pytest
from equity_calculator import instrument_compare
from equity_calculator.errors import RoundHasNoPrice
from equity_calculator.holder_groups import (
    HOLDER_GROUPS,
    ExitShape,
    GroupTable,
    RoundShape,
    SeriesClass,
    converted_classes,
    group_payouts,
    series_class,
    work_round,
)
from equity_calculator.schemas.equity_instrument_compare import HolderGroup, SeriesTerms
from equity_calculator.schemas.equity_round import SafeTerms
from equity_calculator.schemas.equity_waterfall import Participation

_M = 1_000_000
_STANDARD = SeriesTerms.model_validate({"standard": True})
_NO_SHARES = Fraction(0)


def _hg_table(note_common: Fraction = _NO_SHARES) -> GroupTable:
    """Company HG: founders 6M, team 1M, pool 1M and a standard new-money class of 2M shares that paid $4M."""
    money = series_class("new_money", Fraction(2 * _M), Fraction(4 * _M), _STANDARD)
    return GroupTable(Fraction(6 * _M), Fraction(1 * _M), Fraction(1 * _M), (money,), note_common)


def test_holder_groups_are_the_schema_groups_in_their_order() -> None:
    assert HOLDER_GROUPS == get_args(HolderGroup)
    assert HOLDER_GROUPS == (
        "founders",
        "team",
        "option_pool",
        "existing_investors",
        "new_money",
        "next_round_investors",
    )


def test_a_table_counts_each_group_and_adds_each_class_to_its_own() -> None:
    existing = series_class("existing_investors", Fraction(3, 2), Fraction(1), _STANDARD)
    table = GroupTable(Fraction(6 * _M), Fraction(1 * _M), Fraction(1, 3), (existing,), Fraction(5, 2))

    shares = table.shares()

    assert list(shares) == list(HOLDER_GROUPS)
    assert shares == {
        "founders": 6 * _M,
        "team": 1 * _M,
        "option_pool": Fraction(1, 3),
        "existing_investors": Fraction(3, 2),
        "new_money": Fraction(5, 2),
        "next_round_investors": 0,
    }
    assert table.total() == 7 * _M + Fraction(1, 3) + Fraction(3, 2) + Fraction(5, 2)
    assert _hg_table().shares()["new_money"] == 2 * _M
    assert _hg_table().total() == 10 * _M


@pytest.mark.parametrize(
    ("terms", "multiple", "rank", "participation", "cap"),
    [
        ({"standard": True}, Decimal(1), 1, "none", None),
        ({"standard": True, "rank": 2}, Decimal(1), 2, "none", None),
        (
            {"preference_multiple": "2", "participation": "capped", "cap_multiple": "3"},
            Decimal(2),
            1,
            "capped",
            Decimal(3),
        ),
        ({"preference_multiple": "1.5", "participation": "full", "rank": 3}, Decimal("1.5"), 3, "full", None),
    ],
)
def test_a_series_class_takes_its_terms_and_rank_one_when_none_is_given(
    terms: dict[str, object], multiple: Decimal, rank: int, participation: Participation, cap: Decimal | None
) -> None:
    item = series_class("next_round_investors", Fraction(7, 3), Fraction(11), SeriesTerms.model_validate(terms))

    assert item == SeriesClass("next_round_investors", Fraction(7, 3), Fraction(11), multiple, rank, participation, cap)


def test_a_series_class_refuses_terms_the_model_would_have_refused() -> None:
    unchecked = SeriesTerms.model_construct(standard=False, preference_multiple=None, participation=None)

    with pytest.raises(ValueError, match=r"^a series gives standard, or preference_multiple and participation"):
        series_class("new_money", Fraction(1), Fraction(1), unchecked)


def test_a_round_with_no_instruments_prices_fractional_shares_exactly() -> None:
    shape = RoundShape(
        Fraction(25 * _M, 3), _NO_SHARES, Decimal(10 * _M), Decimal("2500000"), Decimal(0), "pre_money", ()
    )

    worked = work_round(shape, "Company HG's round")

    assert worked.priced.price == Fraction(6, 5)
    assert worked.priced.investor_shares == Fraction(25 * _M, 12)
    assert worked.priced.new_pool == 0
    assert worked.items == () and worked.rows == ()


def test_a_capped_safe_converts_and_becomes_a_class_on_the_series_terms() -> None:
    safe = SafeTerms.model_validate({"purchase_amount": "1000000", "valuation_cap": "8000000"})
    shape = RoundShape(
        Fraction(9 * _M), _NO_SHARES, Decimal(12 * _M), Decimal(3 * _M), Decimal(0), "pre_money", (safe,)
    )

    worked = work_round(shape, "Company HG's round")

    assert worked.priced.price == Fraction(7, 6)
    assert worked.priced.capitalization == Fraction(72 * _M, 7)
    assert worked.priced.investor_shares == Fraction(18 * _M, 7)
    (row,) = worked.rows
    assert row.basis == "cap"
    assert row.conversion_price.exact == Fraction(7, 9)
    assert row.shares.exact == Fraction(9 * _M, 7)
    assert converted_classes(worked, range(1), "existing_investors", _STANDARD) == [
        SeriesClass("existing_investors", Fraction(9 * _M, 7), Fraction(1 * _M), Decimal(1), 1, "none", None)
    ]


def test_two_safes_become_classes_in_the_order_their_indexes_are_given() -> None:
    first = SafeTerms.model_validate({"purchase_amount": "1000000", "valuation_cap": "8000000"})
    second = SafeTerms.model_validate({"purchase_amount": "500000", "valuation_cap": "4000000"})
    shape = RoundShape(
        Fraction(9 * _M), _NO_SHARES, Decimal(12 * _M), Decimal(3 * _M), Decimal(0), "pre_money", (first, second)
    )
    terms = SeriesTerms.model_validate({"preference_multiple": "2", "participation": "capped", "cap_multiple": "3"})

    worked = work_round(shape, "Company HG's round")

    assert worked.priced.price == 1
    assert worked.priced.capitalization == 12 * _M
    assert worked.priced.investor_shares == 3 * _M
    assert [(row.basis, row.conversion_price.exact, row.shares.exact) for row in worked.rows] == [
        ("cap", Fraction(2, 3), Fraction(3 * _M, 2)),
        ("cap", Fraction(1, 3), Fraction(3 * _M, 2)),
    ]
    assert converted_classes(worked, (1, 0), "new_money", terms) == [
        SeriesClass("new_money", Fraction(3 * _M, 2), Fraction(_M, 2), Decimal(2), 1, "capped", Decimal(3)),
        SeriesClass("new_money", Fraction(3 * _M, 2), Fraction(1 * _M), Decimal(2), 1, "capped", Decimal(3)),
    ]
    assert converted_classes(worked, (), "new_money", terms) == []


def test_a_round_with_no_price_is_refused_naming_its_label() -> None:
    safe = SafeTerms.model_validate({"purchase_amount": "12000000", "discount_percent": "20"})
    shape = RoundShape(
        Fraction(9 * _M), _NO_SHARES, Decimal(10 * _M), Decimal(3 * _M), Decimal(0), "pre_money", (safe,)
    )

    with pytest.raises(RoundHasNoPrice) as refused:
        work_round(shape, "Company HG's round")

    assert str(refused.value) == (
        "Company HG's round: the SAFEs and notes converting off their cap take the whole pre-money valuation: no "
        "positive price"
    )


@pytest.mark.parametrize(
    ("exit_amount", "pool_takes_part", "founders", "team", "pool", "class_paid", "preferences"),
    [
        (Decimal(5 * _M), True, Fraction(750_000), Fraction(125_000), Fraction(125_000), Fraction(4 * _M), 4 * _M),
        (Decimal(30 * _M), True, Fraction(18 * _M), Fraction(3 * _M), Fraction(3 * _M), Fraction(6 * _M), 0),
        (Decimal(30 * _M), False, Fraction(20 * _M), Fraction(10 * _M, 3), _NO_SHARES, Fraction(20 * _M, 3), 0),
    ],
)
def test_an_exit_pays_each_group_exactly_through_the_waterfall(
    exit_amount: Decimal,
    pool_takes_part: bool,
    founders: Fraction,
    team: Fraction,
    pool: Fraction,
    class_paid: Fraction,
    preferences: int,
) -> None:
    paid, preferences_paid = group_payouts(_hg_table(), exit_amount, pool_takes_part)

    assert paid == {
        "founders": founders,
        "team": team,
        "option_pool": pool,
        "existing_investors": 0,
        "new_money": class_paid,
        "next_round_investors": 0,
    }
    assert preferences_paid == preferences
    assert sum(paid.values()) == exit_amount


@pytest.mark.parametrize(
    ("terms", "exit_amount", "founders", "team_and_pool", "class_paid", "preferences"),
    [
        ({"preference_multiple": "1", "participation": "full"}, 10 * _M, 3_600_000, 600_000, 5_200_000, 4 * _M),
        (
            {"preference_multiple": "1", "participation": "capped", "cap_multiple": "2"},
            10 * _M,
            3_600_000,
            600_000,
            5_200_000,
            4 * _M,
        ),
        (
            {"preference_multiple": "1", "participation": "capped", "cap_multiple": "2"},
            50 * _M,
            30 * _M,
            5 * _M,
            10 * _M,
            0,
        ),
    ],
)
def test_a_participating_class_takes_its_preference_and_its_share_of_the_rest(
    terms: dict[str, object], exit_amount: int, founders: int, team_and_pool: int, class_paid: int, preferences: int
) -> None:
    money = series_class("new_money", Fraction(2 * _M), Fraction(4 * _M), SeriesTerms.model_validate(terms))
    table = GroupTable(Fraction(6 * _M), Fraction(1 * _M), Fraction(1 * _M), (money,))

    paid, preferences_paid = group_payouts(table, Decimal(exit_amount), True)

    assert paid == {
        "founders": founders,
        "team": team_and_pool,
        "option_pool": team_and_pool,
        "existing_investors": 0,
        "new_money": class_paid,
        "next_round_investors": 0,
    }
    assert preferences_paid == preferences
    assert sum(paid.values()) == exit_amount


def test_the_new_moneys_common_shares_take_the_common_price_beside_its_class() -> None:
    paid, preferences_paid = group_payouts(_hg_table(note_common=Fraction(1 * _M)), Fraction(5 * _M), True)

    assert paid["founders"] == Fraction(2 * _M, 3)
    assert paid["team"] == paid["option_pool"] == Fraction(1 * _M, 9)
    assert paid["new_money"] == 4 * _M + Fraction(1 * _M, 9)
    assert preferences_paid == 4 * _M
    assert sum(paid.values()) == 5 * _M


def test_instrument_compare_still_offers_its_public_names() -> None:
    assert instrument_compare.RoundShape is RoundShape
    assert instrument_compare.SeriesClass is SeriesClass
    assert instrument_compare.ExitShape is ExitShape
    assert instrument_compare.ZERO_AMOUNT == Decimal(0)
    assert set(instrument_compare.__all__) == {"NOTE_EXIT_REFUSALS", "compute_instrument_compare", "option_b_note"}
