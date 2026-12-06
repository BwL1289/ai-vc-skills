"""Shared inputs and helpers for the ``dilution_paths`` tests (made-up companies only).

``DILUTION_PATHS_DP`` and ``DILUTION_PATHS_DQ`` are the two worked examples the tests check to the fraction: Company
DP, two priced paths with no SAFEs, and Company DQ, a SAFE converting at a Series A beside a SAFE alone.
``run_dilution_paths`` runs a ``dilution_paths`` command line through ``equity_calculator.__main__.run`` itself
(parse, gather the nested paths, validate, compute, report, refusals named by flag), for the tests that are not
``async``.
"""

from __future__ import annotations

import argparse
import asyncio
from collections.abc import Sequence

from equity_calculator import __main__ as cli_main
from equity_calculator.cli_dilution_paths import dilution_paths_arguments
from equity_calculator.dilution_paths import compute_dilution_paths
from equity_calculator.schemas.equity_dilution_paths import DilutionPathsInput, DilutionPathsResult

_SCENARIO = "dilution_paths"
_STANDARD = {"standard": True}

# Company DP: 8,000,000 founder, 1,000,000 team and 1,000,000 pool shares; "Seed then A" (a $2M seed at an
# $8M pre-money with a 10% new pool, then a $10M A at $30M pre) beside "One bigger round" ($5M at a $20M post-money with
# a 10% unissued-pool target); every series standard; exits $20M and $100M, the pool as common.
DILUTION_PATHS_DP: dict[str, object] = {
    "founder_shares": 8_000_000,
    "team_shares": 1_000_000,
    "unissued_pool_shares": 1_000_000,
    "paths": [
        {
            "name": "Seed then A",
            "rounds": [
                {
                    "pre_money": "8000000",
                    "investment": "2000000",
                    "pool_percent": "10",
                    "pool_definition": "new_pool_share",
                    "preference": _STANDARD,
                },
                {"pre_money": "30000000", "investment": "10000000", "preference": _STANDARD},
            ],
        },
        {
            "name": "One bigger round",
            "rounds": [
                {
                    "post_money": "20000000",
                    "investment": "5000000",
                    "pool_percent": "10",
                    "pool_definition": "unissued_pool_target",
                    "preference": _STANDARD,
                }
            ],
        },
    ],
    "exit_values": ["20000000", "100000000"],
}

# Company DQ: 9,000,000 founder shares, no team, 1,000,000 pool; "SAFE now, A next year" (a $1M SAFE at a
# $10M post-money cap converting in a $4M A at a $16M pre-money, 12 months out, with a 10% unissued-pool target) beside
# "SAFE alone" (the same SAFE, no round); exits $10M and $50M, the pool left out.
DILUTION_PATHS_DQ: dict[str, object] = {
    "founder_shares": 9_000_000,
    "team_shares": 0,
    "unissued_pool_shares": 1_000_000,
    "pool_at_exit": "left_out",
    "paths": [
        {
            "name": "SAFE now, A next year",
            "rounds": [
                {
                    "months_after_today": 12,
                    "pre_money": "16000000",
                    "investment": "4000000",
                    "pool_percent": "10",
                    "pool_definition": "unissued_pool_target",
                    "preference": _STANDARD,
                    "instruments": [{"kind": "safe", "purchase_amount": "1000000", "valuation_cap": "10000000"}],
                }
            ],
        },
        {
            "name": "SAFE alone",
            "unconverted_instruments": [{"kind": "safe", "amount": "1000000", "valuation_cap": "10000000"}],
        },
    ],
    "exit_values": ["10000000", "50000000"],
}

# Company DP's command line: the same inputs as ``DILUTION_PATHS_DP``, typed as a founder would type them.
DILUTION_PATHS_DP_COMMAND = (
    "equity_calculator dilution_paths --founder-shares 8,000,000 --team-shares 1,000,000 --unissued-pool-shares "
    '1,000,000 --path "Seed then A" --path "One bigger round" '
    '--path-round "path=1 pre-money=8000000 investment=2000000 pool-percent=10 '
    'pool-definition=new_pool_share standard" '
    '--path-round "path=1 pre-money=30000000 investment=10000000 standard" '
    '--path-round "path=2 post-money=20000000 investment=5000000 pool-percent=10 '
    'pool-definition=unissued_pool_target standard" '
    "--exit 20,000,000 --exit 100,000,000"
)


def dilution_paths(**fields: object) -> DilutionPathsResult:
    """The scenario worked on ``fields``, validated as the MCP tool and the command line validate them."""
    return compute_dilution_paths(DilutionPathsInput.model_validate(fields))


def parser() -> argparse.ArgumentParser:
    """A parser holding the ``dilution_paths`` subcommand as ``__main__`` builds each scenario's."""
    built = argparse.ArgumentParser(prog="equity_calculator")
    scenarios = built.add_subparsers(dest="scenario", required=True)
    command = scenarios.add_parser(_SCENARIO)
    dilution_paths_arguments(command)
    command.add_argument("--json", action="store_true")
    return built


def run_dilution_paths(argv: Sequence[str]) -> str:
    """The printout of a ``dilution_paths`` command (``argv`` without the program name), from ``__main__.run``.

    Raises ``SystemExit`` with the message ``__main__`` prints for a bad flag, a refused input or no answer.
    """
    return asyncio.run(cli_main.run(list(argv)))
