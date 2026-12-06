"""The founder split's shared test inputs (made-up Companies FA, FB and FC) and its command-line reader.

``founder_split_inputs`` reads a ``founder_split`` command line the way ``equity_calculator.__main__.run`` does: the
scenario's own flags (``equity_calculator.cli_founder_split``), every flag left off dropped, then the model
(``tests/test_founder_split_cli.py`` checks that ``run`` gives the same result).
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from equity_calculator.cli_founder_split import founder_split_arguments
from equity_calculator.founder_split import compute_founder_split
from equity_calculator.schemas.equity_founder_split import FounderSplitInput, FounderSplitResult

STANDARD: dict[str, object] = {
    "vesting_months": 48,
    "cliff_months": 12,
    "start_offset_months": 0,
    "acceleration": "none",
}
DOUBLE: dict[str, object] = {"acceleration": "double_trigger", "acceleration_percent": "100"}
_FB_TERMS: dict[str, object] = {**STANDARD, "start_offset_months": -6, **DOUBLE}
_FC_SCHEDULE: dict[str, object] = {"vesting_months": 48, "cliff_months": 12, "start_offset_months": 0}

# Company FA (made up): percents inside a fully diluted target with a 10% reserve, vesting at month 18, founder 3
# leaving at month 15.
FOUNDER_SPLIT_FA: dict[str, object] = {
    "fully_diluted_shares": 10_000_000,
    "reserve_percent_of_fully_diluted": "10",
    "founders": [
        {"role": "CEO", "percent": "50", **STANDARD},
        {"role": "CTO", "percent": "30", **STANDARD},
        {"percent": "20", **STANDARD},
    ],
    "as_of_month": 18,
    "departed_founder": 3,
    "departure_month": 15,
}
FOUNDER_SPLIT_FA_ARGV = [
    "--fully-diluted-shares",
    "10,000,000",
    "--reserve-percent-of-fully-diluted",
    "10",
    "--founder",
    "CEO: percent=50 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none",
    "--founder",
    "CTO: percent=30 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none",
    "--founder",
    "percent=20 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none",
    "--as-of-month",
    "18",
    "--departed-founder",
    "3",
    "--departure-month",
    "15",
]
# Company FB (made up): points with a tie for the last share, a reserve that rounds down, time credited before the
# split, a missing start offset, and a departure after the month asked about.
FOUNDER_SPLIT_FB: dict[str, object] = {
    "founder_shares": 10_000_000,
    "reserve_percent_of_fully_diluted": "10",
    "founders": [
        {"role": "CEO", "weight": "3", **_FB_TERMS},
        {"role": "CTO", "weight": "3", **_FB_TERMS},
        {"role": "Head of product", "weight": "2", **_FB_TERMS},
        {"weight": "1", "vesting_months": 48, "cliff_months": 12, "acceleration": "none"},
    ],
    "as_of_month": 6,
    "departed_founder": 2,
    "departure_month": 24,
}
_FB_DOUBLE = (
    "vesting-months=48 cliff-months=12 start-offset-months=-6 acceleration=double_trigger acceleration-percent=100"
)
FOUNDER_SPLIT_FB_ARGV = [
    "--founder-shares",
    "10,000,000",
    "--reserve-percent-of-fully-diluted",
    "10",
    "--founder",
    f"CEO: weight=3 {_FB_DOUBLE}",
    "--founder",
    f"CTO: weight=3 {_FB_DOUBLE}",
    "--founder",
    f"Head of product: weight=2 {_FB_DOUBLE}",
    "--founder",
    "weight=1 vesting-months=48 cliff-months=12 acceleration=none",
    "--as-of-month",
    "6",
    "--departed-founder",
    "2",
    "--departure-month",
    "24",
]
# Company FC (made up): share counts, a reserve in shares, a single trigger that fires at a sale, and a double trigger
# that does not, for a founder whose resignation after the sale the founders say does not count.
FOUNDER_SPLIT_FC: dict[str, object] = {
    "reserve_shares": 1_000_000,
    "founders": [
        {"role": "CEO", "shares": 4_000_000, **_FC_SCHEDULE, **DOUBLE},
        {"role": "CTO", "shares": 3_000_000, **_FC_SCHEDULE, **DOUBLE},
        {"shares": 1_000_000, **_FC_SCHEDULE, "acceleration": "single_trigger", "acceleration_percent": "50"},
    ],
    "as_of_month": 36,
    "change_of_control_month": 30,
    "departed_founder": 2,
    "departure_month": 33,
    "departure_counts_as_trigger": False,
}
_FC_DOUBLE = (
    "vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=double_trigger acceleration-percent=100"
)
FOUNDER_SPLIT_FC_ARGV = [
    "--reserve-shares",
    "1,000,000",
    "--founder",
    f"CEO: shares=4,000,000 {_FC_DOUBLE}",
    "--founder",
    f"CTO: shares=3,000,000 {_FC_DOUBLE}",
    "--founder",
    "shares=1,000,000 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=single_trigger "
    "acceleration-percent=50",
    "--as-of-month",
    "36",
    "--change-of-control-month",
    "30",
    "--departed-founder",
    "2",
    "--departure-month",
    "33",
    "--departure-counts-as-trigger",
    "no",
]


def founder_split(**fields: object) -> FounderSplitResult:
    """The founder split for ``fields`` (a ``FounderSplitInput``'s fields)."""
    return compute_founder_split(FounderSplitInput.model_validate(fields))


def founder_split_parser() -> argparse.ArgumentParser:
    """The ``founder_split`` subcommand's flags on a parser of their own."""
    parser = argparse.ArgumentParser(prog="equity_calculator founder_split")
    founder_split_arguments(parser)
    return parser


def founder_split_fields(argv: Sequence[str]) -> dict[str, object]:
    """The model fields a ``founder_split`` command line gives, every flag left off dropped, as ``run`` builds them."""
    return {name: value for name, value in vars(founder_split_parser().parse_args(argv)).items() if value is not None}


def founder_split_inputs(argv: Sequence[str]) -> FounderSplitInput:
    """The ``FounderSplitInput`` a ``founder_split`` command line gives."""
    return FounderSplitInput.model_validate(founder_split_fields(argv))
