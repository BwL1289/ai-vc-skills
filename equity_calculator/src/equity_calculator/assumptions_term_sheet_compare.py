"""The labelled assumptions of one to four priced term sheets compared on one cap table, each with its source.

The sheets' rounds reuse the ``round`` scenario's rows (``round_assumptions`` on sheet 1's round, which holds every
SAFE and note each sheet converts: the SAFE rows, the note rows, the price rule, exact shares and, with an instrument,
ties and the search) and the exits reuse the ``waterfall`` scenario's rows (``waterfall_assumptions``). Two rows are
``deal_check``'s, word for word: post-money = pre-money + the raise (Y Combinator's Post-Money Safe User Guide) and the
effective pre-money. The comparison's own rows follow: how each sheet is worked and shown, the one closing, the series
terms converted shares take, the rank, who is paid as common at an exit (the founder's answers, never a default), the
basis of a pool percent, what is not an input, the stated-price test and how differences and payouts are rounded. No
source was read for the comparison's own conventions, so they are marked unverified, named as the method or a display
convention, or credited to the founder's answer.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from equity_calculator.assumptions import UNVERIFIED
from equity_calculator.assumptions_round import YC_GUIDE_SOURCE, round_assumptions
from equity_calculator.assumptions_waterfall import waterfall_assumptions
from equity_calculator.convertibles import RoundTerms
from equity_calculator.schemas.equity_common import EquityAssumption
from equity_calculator.schemas.equity_term_sheet_compare import TermSheet, TermSheetCompareInput

if TYPE_CHECKING:  # term_sheet_compare imports this module, the waterfall protocol is read for type checks only
    from equity_calculator.waterfall import ExitTerms

__all__ = ["term_sheet_compare_assumptions"]

# The reused round rows this scenario words its own way: the pool timing differs from sheet to sheet, and the payouts,
# not the holders' value at a round price, are what is split to the cent.
_REWORDED_ROUND_ROWS = frozenset({"pool_timing", "money_split"})
# The round rows about converting instruments, kept only when some SAFE or note converts.
_INSTRUMENT_ROUND_ROWS = frozenset({"tie_rule", "search"})
_FIRST = 1
# deal_check's post-money row, word for word (``assumptions_deal_check``): its setting, statement and quote.
_POST_MONEY_SETTING = "post-money = V + I"
_POST_MONEY_STATEMENT = (
    "The post-money valuation is the pre-money plus the raise, and the headline share sold is I/(V + I)."
)
_POST_MONEY_QUOTE = (
    '"$2 million at a $10 million pre-money valuation ... the same as saying ... $2 million at a $12 million '
    'post-money valuation"'
)
_POST_MONEY_SHEET = " A sheet that states a post-money has the pre-money V = post-money - investment."


def _assumption(key: str, setting: str, statement: str, source: str) -> EquityAssumption:
    return EquityAssumption(key=key, setting=setting, statement=statement, source=source)


def _timing_text(sheet: TermSheet) -> str:
    """One sheet's pool timing in the setting: its timing, or no top-up."""
    return sheet.pool_timing if sheet.pool_timing is not None else "no top-up"


def _basis_text(sheet: TermSheet) -> str:
    """One sheet's pool basis in the setting: as given, none needed, or no target."""
    if not sheet.has_target:
        return "no target"
    return sheet.target_pool_basis if sheet.target_pool_basis is not None else "unissued (no granted options)"


def _per_sheet(inputs: TermSheetCompareInput, text: Callable[[TermSheet], str]) -> str:
    """A setting naming each sheet in turn, with ``text`` of it."""
    return ", ".join(f"sheet {index} {text(sheet)}" for index, sheet in enumerate(inputs.sheets, start=_FIRST))


def _price_rows(inputs: TermSheetCompareInput) -> list[EquityAssumption]:
    """The pool timing per sheet, then deal_check's post-money and effective pre-money rows."""
    post_money = _POST_MONEY_STATEMENT
    if any(sheet.valuation_basis == "post_money" for sheet in inputs.sheets):
        post_money += _POST_MONEY_SHEET
    return [
        _assumption(
            "pool_timing",
            _per_sheet(inputs, _timing_text),
            "pre_money: a sheet's new pool is made inside its pre-money valuation, before the money; post_money: it is "
            "topped up after the money, diluting that sheet's new money too. A sheet with no top-up target adds no "
            "pool.",
            UNVERIFIED,
        ),
        _assumption("post_money_rule", _POST_MONEY_SETTING, post_money, f"{YC_GUIDE_SOURCE}: {_POST_MONEY_QUOTE}"),
        _assumption(
            "effective_pre_money",
            "(FD - U) × price",
            "The effective pre-money is what the pre-round holders' shares, the unissued pool excluded, are worth "
            "at the round price; with no share counts it is the pre-money itself.",
            UNVERIFIED,
        ),
    ]


def _comparison_rows(inputs: TermSheetCompareInput) -> list[EquityAssumption]:
    """How the sheets are worked and shown, the one closing, the series terms and the rank."""
    rows = [
        _assumption(
            "comparison_rule",
            "each sheet on its own, in the founder's order",
            "Each term sheet is worked on its own from today's cap table, with the same SAFEs, notes, existing series "
            "and exits, and is shown in the order the founder numbered it. Nothing is ranked or sorted, and the "
            "report never says which to sign; a difference is shown only against a reference sheet the founder names.",
            "method",
        ),
        _assumption(
            "same_closing",
            "one closing for every sheet",
            "Every sheet is taken to close on the same day, so each SAFE and note converts the same amount (a note's "
            "interest the same) under every sheet; only its price and shares differ.",
            UNVERIFIED,
        ),
        _assumption(
            "series_terms",
            "converted shares take the sheet's series terms",
            "The new money and the SAFEs and notes converting in a sheet's round carry that sheet's series terms, "
            "with a preference on the amount invested or converted, not on the shares' value at the sheet's price; "
            "the existing series keep the terms given for them.",
            f"{UNVERIFIED} (shadow series and their preferences vary by deal)",
        ),
        _assumption(
            "series_rank",
            "rank 1 when not given",
            "A series given no rank is rank 1: paid first, side by side with every other rank-1 class and ahead of "
            "any class given a later rank; with an existing series present that is flagged "
            "(seniority_assumed_pari_passu).",
            "method",
        ),
    ]
    if any(sheet.preference.standard for sheet in inputs.sheets):
        rows.append(
            _assumption(
                "standard_preference",
                "1x, non-participating",
                "A series given as standard is owed 1x what it invested and does not participate; it is used only "
                "where the founder said the terms are standard.",
                f"{UNVERIFIED} (the usual preferred-stock terms; no source was read for them)",
            )
        )
    return rows


def _exit_rows(inputs: TermSheetCompareInput) -> list[EquityAssumption]:
    """Who is paid as common at an exit, each from the founder's answer, and the pool percent's basis."""
    pool_setting = "the pool takes part as common" if inputs.pool_at_exit == "as_common" else "the pool is left out"
    rows = [
        _assumption(
            "pool_at_exit",
            pool_setting,
            "as_common counts every option-pool share as granted and exercised, the same fully diluted basis as "
            "the ownership lines; left_out gives the pool nothing, as unexercised options take nothing.",
            "the founder's answer",
        )
    ]
    if inputs.granted_option_shares > 0:
        rows.append(
            _assumption(
                "granted_options_at_exit",
                inputs.granted_options_at_exit or "",
                "The team's granted options are paid at an exit as common only when the founder counts them as "
                "exercised; left_out gives them nothing, as unexercised options take nothing. The ownership lines "
                "count them either way.",
                "the founder's answer",
            )
        )
    if any(sheet.has_target for sheet in inputs.sheets):
        rows.append(
            _assumption(
                "target_pool_basis",
                _per_sheet(inputs, _basis_text),
                "A sheet's pool percent is the unissued pool's share of every share after the round, or, with "
                "unissued_and_granted, the unissued pool's and the granted options' together. With granted options on "
                "the cap table the founder gives which for each sheet with a target; without them both read the same.",
                f"{UNVERIFIED} (how term sheets word the pool percent; no source read)",
            )
        )
    return rows


def _scope_rows(inputs: TermSheetCompareInput) -> list[EquityAssumption]:
    """What is not an input, the stated-price test, and how differences and payouts are rounded."""
    rows = [
        _assumption(
            "control_terms",
            "not inputs",
            "Board seats, protective provisions, vetoes, drag-along, information and other control terms are not "
            "inputs; no figure here reflects them.",
            "method",
        ),
        _assumption(
            "terms_not_modelled",
            "not modelled",
            "Dividends, anti-dilution, redemption, pay-to-play, warrants and any debt or fees ahead of shareholders in "
            "a sale are not modelled.",
            "method",
        ),
    ]
    if any(sheet.stated_price_per_share is not None for sheet in inputs.sheets):
        rows.append(
            _assumption(
                "stated_price_rule",
                "rounded half away from zero to its places, at least two",
                "A stated price is consistent when it is the computed price rounded half away from zero to the places "
                "it is typed with, and at least two; a price cut down to those places is shown as such and flagged.",
                f"{UNVERIFIED} (the shared rounding test)",
            )
        )
    if inputs.reference_sheet is not None:
        rows.append(
            _assumption(
                "difference_rule",
                f"each sheet less sheet {inputs.reference_sheet}, exact, rounded once",
                "Each difference is the sheet less the reference, worked exactly and rounded once; payouts are "
                "compared only between sheets that raise the same amount.",
                "display convention",
            )
        )
    rows.append(
        _assumption(
            "money_split",
            "largest remainder within each sheet",
            "Each sheet's payouts at an exit are rounded to the cent by largest remainder so they add up to the exit.",
            "display convention",
        )
    )
    return rows


def term_sheet_compare_assumptions(
    inputs: TermSheetCompareInput, first_round: RoundTerms, exits: ExitTerms, pass_limit: int
) -> tuple[EquityAssumption, ...]:
    """The comparison's rows: the rounds' (from ``first_round``, sheet 1's round, which converts every SAFE and note
    each sheet converts), then the comparison's own, then the exits' (``exits`` holds every class any sheet's exit
    splits among, ``pass_limit`` the largest search bound)."""
    converts = bool(inputs.existing_instruments)
    round_rows = [
        row
        for row in round_assumptions(first_round)
        if row.key not in _REWORDED_ROUND_ROWS and (converts or row.key not in _INSTRUMENT_ROUND_ROWS)
    ]
    return (
        *round_rows,
        *_price_rows(inputs),
        *_comparison_rows(inputs),
        *_exit_rows(inputs),
        *_scope_rows(inputs),
        *waterfall_assumptions(exits, pass_limit),
    )
