"""Shared builders for the term sheet comparison's tests: two made-up companies, TA and TB, as model fields and as the
command's arguments, and the comparison worked from plain text values.

Values are strings so every number reaches the model as an exact ``Decimal`` (never a binary float).

``run_term_sheet_compare`` runs the command through ``equity_calculator.__main__.run`` itself, refusals named by flag,
for the tests that are not ``async``.
"""

from __future__ import annotations

import argparse
import asyncio

from equity_calculator.__main__ import run
from equity_calculator.cli_term_sheet_compare import term_sheet_compare_arguments
from equity_calculator.schemas.equity_term_sheet_compare import TermSheetCompareInput, TermSheetCompareResult
from equity_calculator.term_sheet_compare import compute_term_sheet_compare

STANDARD: dict[str, object] = {"standard": True}
FULL_PARTICIPATION: dict[str, object] = {"preference_multiple": "1", "participation": "full"}

# Company TA, made up: founders 7,000,000, the team's 1,000,000 issued common, no granted options, an unissued pool of
# 1,000,000 (FD 9,000,000). Sheet 1: $2M at a $10.5M pre-money with a 20% pool made in the pre-money, standard terms,
# a stated $1.00. Sheet 2: $2M at a $13.25M post-money, no pool target, 1x full participation, a stated $1.20.
TA_SHEET_1: dict[str, object] = {
    "pre_money": "10500000",
    "investment": "2000000",
    "target_pool_percent": "20",
    "pool_timing": "pre_money",
    "preference": STANDARD,
    "stated_price_per_share": "1.00",
}
TA_SHEET_2: dict[str, object] = {
    "post_money": "13250000",
    "investment": "2000000",
    "preference": FULL_PARTICIPATION,
    "stated_price_per_share": "1.20",
}
TERM_SHEETS_TA: dict[str, object] = {
    "founder_shares": 7_000_000,
    "team_common_shares": 1_000_000,
    "granted_option_shares": 0,
    "unissued_pool_shares": 1_000_000,
    "sheets": [TA_SHEET_1, TA_SHEET_2],
    "exit_amounts": ["10000000", "50000000"],
    "reference_sheet": 1,
    "pool_at_exit": "left_out",
}
TERM_SHEETS_TA_ARGV: list[str] = [
    "--founder-shares",
    "7,000,000",
    "--team-common-shares",
    "1,000,000",
    "--granted-option-shares",
    "0",
    "--unissued-pool-shares",
    "1,000,000",
    "--sheet",
    "pre-money=10,500,000 investment=2,000,000 target-pool-percent=20 pool-timing=pre_money standard "
    "stated-price-per-share=1.00",
    "--sheet",
    "post-money=13,250,000 investment=2,000,000 preference-multiple=1 participation=full stated-price-per-share=1.20",
    "--exit",
    "10,000,000",
    "--exit",
    "50,000,000",
    "--pool-at-exit",
    "left_out",
    "--reference-sheet",
    "1",
]

# Company TB, made up: founders 8,000,000, the team's 1,000,000 issued common, an unissued pool of 1,000,000, a Seed
# series of 2,000,000 shares ($2M invested, 1x non-participating, rank 1) and one post-money SAFE of $2M at a $10M cap
# (FD 12,000,000). Sheet 1: $6M at an $18M pre-money, no pool target, standard. Sheet 2: $12M at a $37.5M post-money
# with a 12% pool made in the pre-money, standard, a stated $1.50. The sheets raise different amounts.
TB_SEED: dict[str, object] = {
    "shares": 2_000_000,
    "invested": "2000000",
    "preference_multiple": "1",
    "participation": "none",
    "rank": 1,
}
# The same Seed series with no rank given (taken as rank 1).
UNRANKED_SEED: dict[str, object] = {key: value for key, value in TB_SEED.items() if key != "rank"}
TB_SAFE: dict[str, object] = {"kind": "safe", "purchase_amount": "2000000", "valuation_cap": "10000000"}
TB_SHEET_1: dict[str, object] = {"pre_money": "18000000", "investment": "6000000", "preference": STANDARD}
TB_SHEET_2: dict[str, object] = {
    "post_money": "37500000",
    "investment": "12000000",
    "target_pool_percent": "12",
    "pool_timing": "pre_money",
    "preference": STANDARD,
    "stated_price_per_share": "1.50",
}
TERM_SHEETS_TB: dict[str, object] = {
    "founder_shares": 8_000_000,
    "team_common_shares": 1_000_000,
    "granted_option_shares": 0,
    "unissued_pool_shares": 1_000_000,
    "existing_series": [TB_SEED],
    "existing_instruments": [TB_SAFE],
    "sheets": [TB_SHEET_1, TB_SHEET_2],
    "exit_amounts": ["20000000", "100000000"],
    "pool_at_exit": "as_common",
}
TERM_SHEETS_TB_ARGV: list[str] = [
    "--founder-shares",
    "8000000",
    "--team-common-shares",
    "1000000",
    "--granted-option-shares",
    "0",
    "--unissued-pool-shares",
    "1000000",
    "--existing-series",
    "shares=2000000 invested=2000000 preference-multiple=1 participation=none rank=1",
    "--existing-safe",
    "2000000 valuation-cap=10000000",
    "--sheet",
    "pre-money=18000000 investment=6000000 standard",
    "--sheet",
    "post-money=37500000 investment=12000000 target-pool-percent=12 pool-timing=pre_money standard "
    "stated-price-per-share=1.50",
    "--exit",
    "20000000",
    "--exit",
    "100000000",
    "--pool-at-exit",
    "as_common",
]


def rank_case(seed_rank: int | None, *sheet_ranks: int | None) -> dict[str, object]:
    """Company TB's cap table with the Seed series alone (no SAFE) and one standard sheet per rank in ``sheet_ranks``,
    each raising $4M at a $10M pre-money, at a $4M exit with the pool left out; a rank of ``None`` is not given."""
    seed = UNRANKED_SEED if seed_rank is None else {**UNRANKED_SEED, "rank": seed_rank}
    sheets = [
        {
            "pre_money": "10000000",
            "investment": "4000000",
            "preference": STANDARD if rank is None else {**STANDARD, "rank": rank},
        }
        for rank in sheet_ranks
    ]
    return {
        **TERM_SHEETS_TB,
        "existing_series": [seed],
        "existing_instruments": [],
        "sheets": sheets,
        "exit_amounts": ["4000000"],
        "pool_at_exit": "left_out",
    }


def term_sheet_compare(**fields: object) -> TermSheetCompareResult:
    """The term sheet comparison for ``fields`` (a ``TermSheetCompareInput``'s fields)."""
    return compute_term_sheet_compare(TermSheetCompareInput.model_validate(fields))


SCENARIO = "term_sheet_compare"


def term_sheet_compare_parser() -> argparse.ArgumentParser:
    """The command's parser with this scenario as its one subcommand, built as ``equity_calculator.__main__`` builds
    each of its subcommands."""
    parser = argparse.ArgumentParser(prog="equity_calculator")
    scenarios = parser.add_subparsers(dest="scenario", required=True)
    term_sheet_compare_arguments(scenarios.add_parser(SCENARIO))
    return parser


def run_term_sheet_compare(argv: list[str], as_json: bool = False) -> str:
    """The printout for ``term_sheet_compare`` with ``argv``, from ``__main__.run`` (``as_json``: its ``--json``); a
    refusal is the command's ``SystemExit``, naming the flag."""
    return asyncio.run(run([SCENARIO, *argv, *(["--json"] if as_json else [])]))
