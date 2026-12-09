"""The report of any scenario's result, shared by the printed report (``text``) and the workbook (``workbook``).

``sheet_for`` picks the scenario's sheet builder (``layout_pg``, ``layout_pool``, …, ``layout_deal_check``,
``layout_runway_plan``, ``layout_metrics_check``, ``layout_market_sizing``, ``layout_instrument_compare``,
``layout_pool_plan``, ``layout_raise_pipeline``, ``layout_cap_table_check``, ``layout_dilution_paths``,
``layout_term_sheet_compare``, ``layout_founder_split``, ``layout_acquisition_proceeds``,
``layout_option_grant_check``, ``layout_board_check``); the parts a sheet is built from (``Line``, ``Sheet``) live in
``sheet_parts`` and are re-exported here for callers that read a report.

``flag_meanings`` gives each flag a result raises with the words its report prints beside the code: the flag line's
how-it-is-computed text, so the MCP server's tools hand a client the report's own meanings and no second table of
them exists.
"""

from __future__ import annotations

from typing import assert_never

from equity_calculator.layout_acquisition_proceeds import acquisition_proceeds_sheet
from equity_calculator.layout_board_check import board_check_sheet
from equity_calculator.layout_cap_table_check import cap_table_check_sheet
from equity_calculator.layout_deal_check import deal_check_sheet
from equity_calculator.layout_dilution import dilution_sheet
from equity_calculator.layout_dilution_paths import dilution_paths_sheet
from equity_calculator.layout_founder_split import founder_split_sheet
from equity_calculator.layout_instrument_compare import instrument_compare_sheet
from equity_calculator.layout_market_sizing import market_sizing_sheet
from equity_calculator.layout_metrics_check import metrics_check_sheet
from equity_calculator.layout_option_grant_check import option_grant_check_sheet
from equity_calculator.layout_pg import employee_sheet, investor_sheet
from equity_calculator.layout_pool import pool_sheet
from equity_calculator.layout_pool_plan import pool_plan_sheet
from equity_calculator.layout_raise_pipeline import raise_pipeline_sheet
from equity_calculator.layout_round import round_sheet
from equity_calculator.layout_runway_plan import runway_plan_sheet
from equity_calculator.layout_term_sheet_compare import term_sheet_compare_sheet
from equity_calculator.layout_vesting import vesting_sheet
from equity_calculator.layout_waterfall import waterfall_sheet
from equity_calculator.schemas.equity import (
    AcquisitionProceedsResult,
    BoardCheckResult,
    CapTableCheckResult,
    DealCheckResult,
    DilutionPathsResult,
    DilutionResult,
    EmployeeResult,
    FounderSplitResult,
    InstrumentCompareResult,
    InvestorResult,
    MarketSizingResult,
    MetricsCheckResult,
    OptionGrantCheckResult,
    PoolPlanResult,
    PoolResult,
    RaisePipelineResult,
    RoundResult,
    RunwayPlanResult,
    ScenarioResult,
    TermSheetCompareResult,
    VestingResult,
    WaterfallResult,
)
from equity_calculator.sheet_parts import GIVEN, Line, Sheet

__all__ = ["GIVEN", "Line", "Sheet", "flag_meanings", "sheet_for"]

# A flag line's key: this prefix, then the flag's code (each scenario's sheet builder writes one line per flag raised).
_FLAG_KEY = "flag_"


def sheet_for(result: ScenarioResult) -> Sheet:
    """The report of any scenario's result (a new scenario adds one ``case``)."""
    match result:
        case InvestorResult():
            return investor_sheet(result)
        case EmployeeResult():
            return employee_sheet(result)
        case PoolResult():
            return pool_sheet(result)
        case RoundResult():
            return round_sheet(result)
        case DilutionResult():
            return dilution_sheet(result)
        case VestingResult():
            return vesting_sheet(result)
        case WaterfallResult():
            return waterfall_sheet(result)
        case DealCheckResult():
            return deal_check_sheet(result)
        case RunwayPlanResult():
            return runway_plan_sheet(result)
        case MetricsCheckResult():
            return metrics_check_sheet(result)
        case MarketSizingResult():
            return market_sizing_sheet(result)
        case InstrumentCompareResult():
            return instrument_compare_sheet(result)
        case PoolPlanResult():
            return pool_plan_sheet(result)
        case RaisePipelineResult():
            return raise_pipeline_sheet(result)
        case CapTableCheckResult():
            return cap_table_check_sheet(result)
        case DilutionPathsResult():
            return dilution_paths_sheet(result)
        case TermSheetCompareResult():
            return term_sheet_compare_sheet(result)
        case FounderSplitResult():
            return founder_split_sheet(result)
        case AcquisitionProceedsResult():
            return acquisition_proceeds_sheet(result)
        case OptionGrantCheckResult():
            return option_grant_check_sheet(result)
        case BoardCheckResult():
            return board_check_sheet(result)
        case _:
            assert_never(result)


def flag_meanings(result: ScenarioResult) -> tuple[tuple[str, str], ...]:
    """Each flag ``result`` raises, in the result's order, with the words its printed report gives beside the code.

    The words are the report's own: the ``how`` of the sheet's ``flag_<code>`` line, which the printed report shows
    in its last column and the workbook in its last cell. A result with no ``flags``, or none raised, has none, and
    its sheet is not built. A raised flag with no line in the report is a ``KeyError``: every scenario's sheet writes
    one line per flag in ``result.flags``.
    """
    raised: tuple[str, ...] = getattr(result, "flags", ())
    if not raised:
        return ()
    words = {
        line.key.removeprefix(_FLAG_KEY): line.how for line in sheet_for(result).lines if line.key.startswith(_FLAG_KEY)
    }
    return tuple((flag, words[flag]) for flag in raised)
