"""The labelled assumptions of funding paths set side by side, each with its source.

The rounds reuse the ``round`` scenario's rows (``round_assumptions``, read on one round holding every SAFE and note
that converts in any path: the SAFE rows when a SAFE converts, the note rows when a note does, the price rule, ties,
exact shares and the search), less the three this scenario words its own way: the pool timing, which differs from round
to round here; the money split, since payouts, not values at a round price, are split to the cent; and the note
interest, since every note here names its compounding. The exits reuse the ``waterfall`` scenario's rows
(``waterfall_assumptions``). This scenario's own rows follow: how the paths are set side by side and sold at the same
exits, what a path's cash raised counts, how rounds follow one another, the two pool definitions and grants, a
post-money's reading, where SAFEs and notes convert, what is not computed, the series terms, who takes part in an exit,
ownership, the dilution rule, no probability, take-home before tax, and rounding. Only what the repository already
quotes from a source someone read is cited; the rest is marked unverified, a method, a definition or a display
convention.
"""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal
from fractions import Fraction
from typing import TYPE_CHECKING

from equity_calculator.assumptions import ALTMAN_FULLY_DILUTED_SOURCE, PG_SOURCE, UNVERIFIED
from equity_calculator.assumptions_round import YC_GUIDE_SOURCE, round_assumptions
from equity_calculator.assumptions_waterfall import waterfall_assumptions
from equity_calculator.holder_groups import RoundShape
from equity_calculator.schemas.equity_common import EquityAssumption
from equity_calculator.schemas.equity_dilution_paths import NOT_COMPUTED_TEXT, DilutionPathsInput, PathRound, PathStatus
from equity_calculator.schemas.equity_round import NoteTerms, SafeTerms

if TYPE_CHECKING:  # dilution_paths imports this module; the waterfall protocol is read for type checks only
    from equity_calculator.waterfall import ExitTerms

__all__ = ["dilution_paths_assumptions"]

# The reused round rows this scenario words its own way (see the module docstring).
_REWORDED_ROUND_ROWS = frozenset({"pool_timing", "money_split", "note_interest"})
_FIRST = 1
_COMPUTED: frozenset[PathStatus] = frozenset({"worked", "no_raise"})
_NOT_GIVEN_TIMING = "pre_money (not given: read as pre_money)"
# A round that makes no pool has no timing to give, so it is never marked as read as pre_money.
_NO_POOL = "no pool"
_NOT_GIVEN_POOL_AT_EXIT = "not given: read as as_common"
# YC's Post-Money Safe User Guide on a post-money valuation, as ``assumptions_deal_check`` quotes it.
_POST_MONEY_QUOTE = (
    '"$2 million at a $10 million pre-money valuation ... the same as saying ... $2 million at a $12 million '
    'post-money valuation"'
)
_PG_RAISE_QUOTE = (
    '"improves your average outcome enough that the (100 - n)% you have left is worth more than the whole company was '
    'before"'
)
# A round that holds every converting instrument, priced at nothing: only its instruments are read.
_ONE = Fraction(1)
_NOTHING = Decimal(0)
_SOMETHING = Decimal(1)


def _assumption(key: str, setting: str, statement: str, source: str) -> EquityAssumption:
    return EquityAssumption(key=key, setting=setting, statement=statement, source=source)


def _converting(inputs: DilutionPathsInput) -> list[SafeTerms | NoteTerms]:
    """Every SAFE and note that converts in some path: today's when any path has a round, and each round's own."""
    found: list[SafeTerms | NoteTerms] = []
    if any(path.rounds for path in inputs.paths):
        found += inputs.existing_instruments
    found += [item for path in inputs.paths for terms in path.rounds for item in terms.instruments]
    return found


def _round_rows(inputs: DilutionPathsInput) -> list[EquityAssumption]:
    """The round scenario's rows for every instrument that converts, when any path has a priced round."""
    if not any(path.rounds for path in inputs.paths):
        return []
    shape = RoundShape(_ONE, Fraction(0), _SOMETHING, _SOMETHING, _NOTHING, "pre_money", tuple(_converting(inputs)))
    return [row for row in round_assumptions(shape) if row.key not in _REWORDED_ROUND_ROWS]


def _round_timing(terms: PathRound) -> str:
    """A round's pool timing as given; else no pool when it makes none, or pre_money marked not given."""
    if terms.pool_timing is not None:
        return terms.pool_timing
    return _NO_POOL if terms.pool_percent == 0 else _NOT_GIVEN_TIMING


def _timing_setting(inputs: DilutionPathsInput) -> str:
    """Each round's pool timing, as given, no pool, or read as pre_money and marked not given."""
    parts = [
        f"path {number} round {index} {_round_timing(terms)}"
        for number, path in enumerate(inputs.paths, start=_FIRST)
        for index, terms in enumerate(path.rounds, start=_FIRST)
    ]
    return ", ".join(parts) if parts else "no priced round in any path"


def _path_rows(inputs: DilutionPathsInput, statuses: Sequence[PathStatus]) -> list[EquityAssumption]:
    """How the paths are set side by side, what cash raised counts and how a path's rounds follow one another."""
    rows = [
        _assumption(
            "paths_side_by_side",
            "each path from today's cap table, the same exits",
            "Every path starts from today's cap table and is followed through its own rounds; every computed path is "
            "sold for each of the same exit values. The paths are shown side by side and never ranked or picked.",
            "method",
        )
    ]
    if sum(status in _COMPUTED for status in statuses) >= 2:
        rows.append(
            _assumption(
                "same_exit_whatever_raised",
                "each exit value applied to every computed path as given",
                "Every computed path is sold for the same exit values whatever it raised: a path that raises more is "
                "not assumed to sell for more. So a difference from path 1 compares the two paths at the same sale "
                "price, not at the sale each path's money might buy, and is not a verdict on either path; the cash "
                "each path raises is shown beside it. Whether a raise pays depends on whether it makes the company "
                "worth more, by enough that the share left is worth more than the whole was, which this scenario does "
                "not assume.",
                f"{PG_SOURCE}: {_PG_RAISE_QUOTE}",
            )
        )
    rows += [
        _assumption(
            "cash_raised",
            "rounds' investments + the path's own SAFEs and notes",
            "A path's cash raised is every round's investment plus the purchase amount of each SAFE and the principal "
            "of each note the path itself raises, converted or not; today's SAFEs and notes (raised before every "
            "path) and note interest (owed, not raised) are left out.",
            "definition, no source needed",
        ),
        _assumption(
            "rounds_in_order",
            "each round on the shares after the one before",
            "A path's rounds are worked one after another: each round's fully diluted shares are every share after "
            "the round before (exact, often fractional), with the unissued pool carried over. Nothing else changes "
            "between rounds: no secondary sale, buyback, exercise or cancellation.",
            f"{UNVERIFIED} (standard priced-round arithmetic)",
        ),
    ]
    return rows


def _pool_rows(inputs: DilutionPathsInput) -> list[EquityAssumption]:
    """Each round's pool timing, the pool definitions used and the grants before a round."""
    definitions = {terms.pool_definition for path in inputs.paths for terms in path.rounds}
    rows = [
        _assumption(
            "pool_timing",
            _timing_setting(inputs),
            "pre_money: a round's new pool is made inside its pre-money valuation; post_money: it is topped up after "
            "the round, diluting that round's investors too. A round with a pool that does not give its timing is "
            "read as pre_money, the round scenario's default, and its setting here says \"not given: read as "
            'pre_money"; a round with no pool (pool_percent 0) has no timing to give, and its setting says "no pool".',
            UNVERIFIED,
        )
    ]
    if "new_pool_share" in definitions:
        rows.append(
            _assumption(
                "pool_new_pool_share",
                "pool_percent = the new pool's share after the round",
                "new_pool_share: the pool the round creates is pool_percent of every share after it; the pool already "
                "there is kept and not counted toward it. The round's own pool equations are used with the unissued "
                "pool read as 0 there, which gives exactly that share.",
                f"{UNVERIFIED} (the dilution scenario's p, \"the new pool's share after the round\"; standard "
                "priced-round arithmetic)",
            )
        )
    if "unissued_pool_target" in definitions:
        rows.append(
            _assumption(
                "pool_unissued_target",
                "pool_percent = the whole unissued pool after the round",
                "unissued_pool_target: the round tops the unissued pool up so the whole unissued pool after it is "
                "pool_percent of every share after it, as the pool and round scenarios read a target; a pool already "
                "that large gets no top-up.",
                f"{UNVERIFIED} (the option-pool shuffle, as the pool scenario)",
            )
        )
    rows.append(
        _assumption(
            "pool_grants",
            "pool_granted_before_round, else none",
            "The unissued pool stays unissued until the next round unless pool_granted_before_round moves shares from "
            "it to the team before that round is priced, round 1 included (from today's pool); left out, nothing is "
            "granted, and a round with an unissued-pool target then counts the whole pool carried into it as still "
            "unissued (flag pool_grants_not_given).",
            UNVERIFIED,
        )
    )
    return rows


def _conversion_rows(inputs: DilutionPathsInput, statuses: Sequence[PathStatus]) -> list[EquityAssumption]:
    """A post-money's reading, where SAFEs and notes convert, note interest, and what is not computed."""
    rounds = [terms for path in inputs.paths for terms in path.rounds]
    rows = []
    if any(terms.post_money is not None for terms in rounds):
        rows.append(
            _assumption(
                "valuation_from_post_money",
                "V = post_money - investment",
                "A round given by its post-money valuation has pre-money V = post_money - investment, worked exactly. "
                "With its pool in the post-money, the stated post-money is read as the value before the pool top-up: "
                "the round's own post-money at its price is above the stated figure by the new pool's value, and the "
                "round's investors hold less than investment / post-money (flag post_money_read_before_pool).",
                f"{YC_GUIDE_SOURCE}: {_POST_MONEY_QUOTE} (the pool clause: {UNVERIFIED})",
            )
        )
    if inputs.existing_instruments:
        rows.append(
            _assumption(
                "existing_instruments_convert_first",
                "in each path's first priced round",
                "Today's SAFEs and notes convert in each path's first priced round, an existing note "
                "months_after_today older than today; a path with no priced round leaves them outstanding, holding no "
                "shares.",
                UNVERIFIED,
            )
        )
    if any(terms.instruments for terms in rounds):
        rows.append(
            _assumption(
                "instruments_convert_in_their_round",
                "each round's SAFEs and notes convert in it",
                "A round's own instruments are the SAFEs and notes the path raised before it, and they convert in "
                "that round by the round scenario's rules (the rows above); a note's months are counted to that round.",
                "method",
            )
        )
    notes = [item for item in _converting(inputs) if isinstance(item, NoteTerms)]
    if notes:
        rows.append(
            _assumption(
                "note_interest",
                "each note's own compounding, as given; stub rule as given, else fractional_power",
                "Every note here names its compounding (simple, annual or monthly); nothing is assumed for it. A "
                "compounding note whose months are not a whole number of periods has a stub: worked by the note's stub "
                "rule, or by the fractional-power rule when it names none, P(1 + r/n)^(whole + stub) (approximate, 50 "
                "digits; flag note_interest_approximate); the simple stub rule is exact, P(1 + r/n)^whole·(1 + "
                "(r/n)·stub). Simple interest is P(1 + r·years).",
                f"{UNVERIFIED}, as the round scenario's note_interest row",
            )
        )
    if any(status not in _COMPUTED for status in statuses):
        rows.append(
            _assumption(
                "not_computed",
                NOT_COMPUTED_TEXT,
                "A SAFE or note that no priced round in the path converts holds no shares: how many it gets is set at "
                "the next priced round, which the path does not give, so whatever depends on it is not computed rather "
                "than guessed. What it is paid at a sale before it converts is in its own terms and is not modelled.",
                "scope of this scenario",
            )
        )
    return rows


def _series_rows(inputs: DilutionPathsInput) -> list[EquityAssumption]:
    """Which preference each class carries, the standard row when the founder said standard, who takes part."""
    rows = [
        _assumption(
            "series_terms",
            "converted shares take their round's series terms",
            "Shares a SAFE or note converts into carry the terms of the series sold in the round they convert in, with "
            "a preference on the amount converted (not on the shares' value at the round price), one class per "
            "instrument; the existing series keep the terms given for them.",
            f"{UNVERIFIED} (shadow series and their preferences vary by deal)",
        ),
        _assumption(
            "series_rank",
            "rank 1 when not given",
            "A series with no rank given is rank 1: it shares its preference pro rata with every other rank-1 class.",
            "method",
        ),
    ]
    if any(terms.preference.standard for path in inputs.paths for terms in path.rounds):
        rows.append(
            _assumption(
                "standard_preference",
                "1x, non-participating",
                "A series given as standard is owed 1x what it invested and does not participate; it is used only "
                "where the founder said the terms are standard.",
                f"{UNVERIFIED} (the usual preferred-stock terms; no source was read for them)",
            )
        )
    setting = "the pool takes part as common" if inputs.pool_at_exit == "as_common" else "the pool is left out"
    if not inputs.pool_at_exit_given():
        setting = f"{setting} ({_NOT_GIVEN_POOL_AT_EXIT})"
    rows.append(
        _assumption(
            "pool_at_exit",
            setting,
            "as_common counts every share of the unissued pool after a path's last round as granted and exercised, the "
            "same fully diluted basis as the ownership lines; left_out gives that pool nothing, as unexercised options "
            "take nothing. No grant between a path's last round and the sale is modelled: with left_out the founders' "
            "and the team's take-home are shown as if none of that pool is ever granted, with as_common as if all of "
            "it is. Left out of the inputs, it is read as as_common, and its setting here says "
            f'"{_NOT_GIVEN_POOL_AT_EXIT}".',
            "method" if inputs.pool_at_exit_given() else UNVERIFIED,
        )
    )
    return rows


def _answer_rows(inputs: DilutionPathsInput) -> list[EquityAssumption]:
    """Ownership, the dilution rule, no probability, take-home before tax, and rounding."""
    rows = [
        _assumption(
            "ownership_basis",
            "a group's shares / every share",
            "Ownership is each group's shares over every share at that point: fully diluted, the unissued pool "
            "included, SAFEs and notes not yet converted left out.",
            ALTMAN_FULLY_DILUTED_SOURCE,
        ),
        _assumption(
            "dilution_rule",
            "founders keep T(k-1)/T(k) per round",
            "The founders buy nothing in any round, so after round k they keep every share before it over every share "
            "after it; with no SAFE or note converting and the pool in the pre-money as a new pool's share, that is "
            "the dilution scenario's 1 - n - p.",
            f'{PG_SOURCE}: "the (100 - n)% you have left" (the pool, SAFE and note terms: {UNVERIFIED})',
        ),
        _assumption(
            "no_probability",
            "every exit as if it happens",
            "Each exit value is shown as if the company sells for it: no exit is weighted by a chance, discounted for "
            "time or added into an expected value, and no path is ranked.",
            "scope of this scenario",
        ),
        _assumption(
            "take_home_before_tax",
            "the founders' payout from the waterfall",
            "The founders' take-home is their payout from the exit waterfall, all in cash at the sale: before tax, "
            "fees, escrow, earn-outs or any shares the founders have not yet vested.",
            "scope of this scenario",
        ),
        _assumption(
            "money_split",
            "largest remainder within each path",
            "Each path's payouts at an exit are rounded to the cent so they add up to the exit.",
            "display convention",
        ),
    ]
    if len(inputs.paths) >= 2:
        rows.append(
            _assumption(
                "difference_rounding",
                "path - path 1 of the exact values, rounded once",
                "Every difference from path 1 is worked on the exact values and rounded once, so it can differ by a "
                "cent (or 0.0001%) from the difference of the two rounded figures.",
                "display convention",
            )
        )
    return rows


def dilution_paths_assumptions(
    inputs: DilutionPathsInput, statuses: Sequence[PathStatus], exits: ExitTerms, pass_limit: int
) -> tuple[EquityAssumption, ...]:
    """The paths' rows: the rounds' (when any path has one) and the exits' (``exits`` holds every class any computed
    path's exits split among, ``pass_limit`` the largest search bound), then this scenario's own."""
    return (
        *_round_rows(inputs),
        *waterfall_assumptions(exits, pass_limit),
        *_path_rows(inputs, statuses),
        *_pool_rows(inputs),
        *_conversion_rows(inputs, statuses),
        *_series_rows(inputs),
        *_answer_rows(inputs),
    )
