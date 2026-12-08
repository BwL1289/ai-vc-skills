"""One entry point for every scenario: ``compute`` takes any ``EquityInput`` member and returns its result.

A new scenario adds its input and result models to ``ScenarioInput`` / ``ScenarioResult`` in
``equity_calculator.schemas.equity``, its own module here, and one overload and one ``case`` below; it also needs a
``case`` in ``layout.sheet_for``, entries in the CLI's ``_INPUT_MODELS`` and ``scenarios_help`` (``__main__``) and the
MCP server's ``_SCENARIOS``, the tool written out in full in the server's ``_add_scenario_tools`` (its text the same as
its ``_SCENARIOS`` entry: a test compares them), a row in the equity-calculator skill's field table, and the tests'
sample lists. The
documentation then catches up with the code: the count words in both READMEs and the site, the flag-table registry
(``test_flag_tables``), the calculator skill's description triggers (``test_skill``), and the MCP server's
``_INSTRUCTIONS`` and workbook tool text.
"""

from __future__ import annotations

from typing import assert_never, overload

from equity_calculator.acquisition_proceeds import compute_acquisition_proceeds
from equity_calculator.board_check import compute_board_check
from equity_calculator.cap_table_check import compute_cap_table_check
from equity_calculator.deal_check import compute_deal_check
from equity_calculator.dilution import compute_dilution
from equity_calculator.dilution_paths import compute_dilution_paths
from equity_calculator.employee import compute_employee
from equity_calculator.founder_split import compute_founder_split
from equity_calculator.instrument_compare import compute_instrument_compare
from equity_calculator.investor import compute_investor
from equity_calculator.market_sizing import compute_market_sizing
from equity_calculator.metrics_check import compute_metrics_check
from equity_calculator.option_grant_check import compute_option_grant_check
from equity_calculator.pool import compute_pool
from equity_calculator.pool_plan import compute_pool_plan
from equity_calculator.raise_pipeline import compute_raise_pipeline
from equity_calculator.round import compute_round
from equity_calculator.runway_plan import compute_runway_plan
from equity_calculator.schemas.equity import (
    AcquisitionProceedsInput,
    AcquisitionProceedsResult,
    BoardCheckInput,
    BoardCheckResult,
    CapTableCheckInput,
    CapTableCheckResult,
    DealCheckInput,
    DealCheckResult,
    DilutionInput,
    DilutionPathsInput,
    DilutionPathsResult,
    DilutionResult,
    EmployeeInput,
    EmployeeResult,
    FounderSplitInput,
    FounderSplitResult,
    InstrumentCompareInput,
    InstrumentCompareResult,
    InvestorInput,
    InvestorResult,
    MarketSizingInput,
    MarketSizingResult,
    MetricsCheckInput,
    MetricsCheckResult,
    OptionGrantCheckInput,
    OptionGrantCheckResult,
    PoolInput,
    PoolPlanInput,
    PoolPlanResult,
    PoolResult,
    RaisePipelineInput,
    RaisePipelineResult,
    RoundInput,
    RoundResult,
    RunwayPlanInput,
    RunwayPlanResult,
    ScenarioInput,
    ScenarioResult,
    TermSheetCompareInput,
    TermSheetCompareResult,
    VestingInput,
    VestingResult,
    WaterfallInput,
    WaterfallResult,
)
from equity_calculator.term_sheet_compare import compute_term_sheet_compare
from equity_calculator.vesting import compute_vesting
from equity_calculator.waterfall import compute_waterfall


@overload
def compute(inputs: InvestorInput) -> InvestorResult:
    ...


@overload
def compute(inputs: EmployeeInput) -> EmployeeResult:
    ...


@overload
def compute(inputs: PoolInput) -> PoolResult:
    ...


@overload
def compute(inputs: RoundInput) -> RoundResult:
    ...


@overload
def compute(inputs: DilutionInput) -> DilutionResult:
    ...


@overload
def compute(inputs: VestingInput) -> VestingResult:
    ...


@overload
def compute(inputs: WaterfallInput) -> WaterfallResult:
    ...


@overload
def compute(inputs: DealCheckInput) -> DealCheckResult:
    ...


@overload
def compute(inputs: RunwayPlanInput) -> RunwayPlanResult:
    ...


@overload
def compute(inputs: MetricsCheckInput) -> MetricsCheckResult:
    ...


@overload
def compute(inputs: MarketSizingInput) -> MarketSizingResult:
    ...


@overload
def compute(inputs: InstrumentCompareInput) -> InstrumentCompareResult:
    ...


@overload
def compute(inputs: PoolPlanInput) -> PoolPlanResult:
    ...


@overload
def compute(inputs: RaisePipelineInput) -> RaisePipelineResult:
    ...


@overload
def compute(inputs: CapTableCheckInput) -> CapTableCheckResult:
    ...


@overload
def compute(inputs: DilutionPathsInput) -> DilutionPathsResult:
    ...


@overload
def compute(inputs: TermSheetCompareInput) -> TermSheetCompareResult:
    ...


@overload
def compute(inputs: FounderSplitInput) -> FounderSplitResult:
    ...


@overload
def compute(inputs: AcquisitionProceedsInput) -> AcquisitionProceedsResult:
    ...


@overload
def compute(inputs: OptionGrantCheckInput) -> OptionGrantCheckResult:
    ...


@overload
def compute(inputs: BoardCheckInput) -> BoardCheckResult:
    ...


def compute(inputs: ScenarioInput) -> ScenarioResult:
    """The worked result of ``inputs``' scenario.

    Raises an ``equity_calculator.errors.EquityComputeError`` (a ``ValueError``) when a valid input has no answer: a
    round (or a deal check's or comparison's nested round) with no positive price or whose conversions never settle
    (``RoundHasNoPrice``, ``ConversionDidNotSettle``; a cap table check's conversion preview too), or
    an exit waterfall (or a comparison's exit) whose convert-or-stay search finds no stable choice
    (``NoConversionEquilibrium``), or a dilution path whose round grants more from the pool than it carries in
    (``PoolGrantsExceedPool``), or an acquisition LOI's convert-or-stay search that does not settle
    (``NoConversionEquilibrium``) or whose payouts would fall from one point to the next
    (``ProceedsFellBetweenPoints``). A dilution path's round and exit errors name the path
    (``path 2 (One bigger round), round 1: …``, ``…, exit 20000000: …``), and a term sheet comparison's name the
    sheet (and the exit).
    """
    match inputs:
        case InvestorInput():
            return compute_investor(inputs)
        case EmployeeInput():
            return compute_employee(inputs)
        case PoolInput():
            return compute_pool(inputs)
        case RoundInput():
            return compute_round(inputs)
        case DilutionInput():
            return compute_dilution(inputs)
        case VestingInput():
            return compute_vesting(inputs)
        case WaterfallInput():
            return compute_waterfall(inputs)
        case DealCheckInput():
            return compute_deal_check(inputs)
        case RunwayPlanInput():
            return compute_runway_plan(inputs)
        case MetricsCheckInput():
            return compute_metrics_check(inputs)
        case MarketSizingInput():
            return compute_market_sizing(inputs)
        case InstrumentCompareInput():
            return compute_instrument_compare(inputs)
        case PoolPlanInput():
            return compute_pool_plan(inputs)
        case RaisePipelineInput():
            return compute_raise_pipeline(inputs)
        case CapTableCheckInput():
            return compute_cap_table_check(inputs)
        case DilutionPathsInput():
            return compute_dilution_paths(inputs)
        case TermSheetCompareInput():
            return compute_term_sheet_compare(inputs)
        case FounderSplitInput():
            return compute_founder_split(inputs)
        case AcquisitionProceedsInput():
            return compute_acquisition_proceeds(inputs)
        case OptionGrantCheckInput():
            return compute_option_grant_check(inputs)
        case BoardCheckInput():
            return compute_board_check(inputs)
        case _:
            assert_never(inputs)
