"""``equity_calculator mcp`` and ``equity_calculator_mcp`` — the calculator as an MCP server over stdio, one tool per
scenario.

    equity_calculator mcp [--output-dir DIR]
    equity_calculator_mcp [--output-dir DIR]

Both commands start this same server (``serve``), with the same flag (``cli_arguments.server_arguments``). The MCP SDK
is one of the package's dependencies, so every install can start it.

Each scenario is one tool, ``equity_<scenario>`` (``equity_investor``, ``equity_employee``, ``equity_pool``,
``equity_round``, ``equity_dilution``, ``equity_vesting``, ``equity_waterfall``, ``equity_deal_check``,
``equity_runway_plan``, ``equity_metrics_check``, ``equity_market_sizing``, ``equity_instrument_compare``,
``equity_pool_plan``, ``equity_raise_pipeline``, ``equity_cap_table_check``, ``equity_dilution_paths``,
``equity_term_sheet_compare``, ``equity_founder_split``, ``equity_acquisition_proceeds``, ``equity_option_grant_check``,
``equity_board_check``), each written out in full in ``_add_scenario_tools``: its name, title, description and four
safety hints (read-only, not destructive, idempotent, closed world) as literals, so a reader of the code sees every tool
as a client lists it. A tool takes one argument, ``inputs``: that scenario's input model
(``equity_calculator.schemas``). It returns two texts, or three when the result raises a flag. The first is exactly the
text ``equity_calculator <scenario> --json`` prints: the result model as JSON, exact fractions and labelled assumptions
included. When the result's ``flags`` holds a code, the next text, ``What each flag means``, gives each code with the
words the printed report shows beside it (``equity_calculator.layout``'s ``flag_meanings``, read from the report's own
flag lines, so the tool and the report never word a flag differently). The last, ``Check it yourself``, names the
calculator's version and gives the command line that prints the same result (``equity_calculator <scenario> --inputs
'<the inputs as JSON>'``), what that command needs and, when the browser playground has a tab for the scenario whose
form takes every input given, a link that opens that tab with exactly those inputs (``equity_calculator.reproduce``).
The server's instructions ask, before anything else, for an answer to end with that part, so a client that shows only
their first 2,048 characters still asks for it. An input the model refuses, or one it accepts that has no answer
(``equity_calculator.errors``), comes back as a tool error that says why. The arithmetic runs on a worker thread, so a
large round never stalls the server.

With ``--output-dir DIR`` the server adds one more tool, ``equity_workbook``: it works a scenario and writes its
formatted workbook as a NEW ``.xlsx`` file inside DIR. The file name must be a bare name (no folder, no ``..``, no
leading dot, no control, format or surrogate character); a name that would land outside DIR, an existing file and a
link are refused, and so is a scenario whose answer is too large for a workbook (no file is made). While it saves,
the Excel library (openpyxl) also writes and then deletes a short-lived file in the system's temporary folder
(``TMPDIR`` if set), so that folder must be writable too; DIR receives only the new workbook. Without
``--output-dir`` the server writes nothing at all.

The package's own code reads no network, database or settings; all it takes from the environment is ``HOME``, to
expand a leading ``~`` in ``--output-dir``. The MCP SDK it runs on (``mcp`` 1.30.0) reads ``FASTMCP_*`` environment
variables, in any letter case, and a ``.env`` file in the folder the server starts in. No value there changes this
server's settings, but three things stop it at start-up: a ``.env`` the server has no permission to read, or that is
not valid text in the system's encoding (UTF-8 on most systems); any value of ``FASTMCP_DEPENDENCIES`` that is not
valid JSON, an empty one included; and a non-empty value that is not valid JSON (a bare word, say) in
``FASTMCP_TRANSPORT_SECURITY__ALLOWED_HOSTS`` or ``FASTMCP_TRANSPORT_SECURITY__ALLOWED_ORIGINS``.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import unicodedata
import warnings
from collections.abc import Awaitable, Callable, Sequence
from pathlib import Path

from openpyxl import Workbook

try:
    from mcp.server.fastmcp import FastMCP
    from mcp.server.fastmcp.exceptions import ToolError
    from mcp.types import ToolAnnotations
except ModuleNotFoundError as error:  # a dependency, so missing only from an environment changed by hand
    if (error.name or "").partition(".")[0] != "mcp":
        raise
    raise SystemExit("The equity calculator's MCP server needs the MCP SDK: pip install 'mcp==1.30.0'") from None

from equity_calculator.cli_arguments import server_arguments
from equity_calculator.errors import EquityComputeError
from equity_calculator.layout import flag_meanings, sheet_for
from equity_calculator.reproduce import check_it_yourself
from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import (
    AcquisitionProceedsInput,
    BoardCheckInput,
    CapTableCheckInput,
    DealCheckInput,
    DilutionInput,
    DilutionPathsInput,
    EmployeeInput,
    EquityInput,
    FounderSplitInput,
    InstrumentCompareInput,
    InvestorInput,
    MarketSizingInput,
    MetricsCheckInput,
    OptionGrantCheckInput,
    PoolInput,
    PoolPlanInput,
    RaisePipelineInput,
    RoundInput,
    RunwayPlanInput,
    ScenarioInput,
    TermSheetCompareInput,
    VestingInput,
    WaterfallInput,
)
from equity_calculator.workbook import build_workbook

_PROG = "equity_calculator_mcp"
_SERVER_NAME = "equity_calculator"
_JSON_INDENT = 2
# The SDK's settings class warns about its own ``lifespan`` field each time a server is made (pydantic-settings 2.16).
_LIFESPAN_WARNING = "Field 'lifespan' has an incomplete definition"
_WORKBOOK_SUFFIX = ".xlsx"
# A file name longer than this is refused (most file systems stop at 255 bytes).
_MAX_NAME_LENGTH = 255
_PATH_SEPARATORS = ("/", "\\")
# Unicode categories refused in a file name: control (Cc: U+0000 to U+001F and U+007F to U+009F, such as NUL, a line
# break or escape), format (Cf: invisible marks such as U+202E, which shows the text after it reversed) and surrogate
# (Cs: half of a UTF-16 pair, which no file system can store on its own).
_REFUSED_CATEGORIES = frozenset({"Cc", "Cf", "Cs"})
# New file only: fail on an existing name (a link included) and never follow a link in the last part.
_CREATE_FLAGS = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
_FILE_MODE = 0o666
_OUT_OF_RANGE = "a number is outside the range the calculator can work with: use a smaller magnitude"
_DIGITS_ADVICE = (
    'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number with a '
    "decimal point reaches the calculator as a binary float, which keeps about 15 digits."
)
_RESULT_NOTE = (
    "Returns the exact result as JSON text, the same text `equity_calculator {scenario} --json` prints: every value, "
    "the exact fractions, and the labelled assumptions with their sources. When the result raises a flag, a text, What "
    "each flag means, follows it: each code in `flags` with the words the command line's report prints beside it. The "
    "last text, Check it yourself, gives the calculator's version, the command line that prints the same result and, "
    "when the browser playground's form takes these inputs, a link that opens its tab with them. An input with no "
    "answer comes back as a tool error that says why."
)
_FLAGS_HEADING = (
    "What each flag means. The result's flags, each code with the words the command line's report prints beside it; "
    "quote these words for a flag, by its code. Where the words point to a line, row or column of the report, the "
    "same figure is the matching field of the JSON above:"
)

# Each scenario: its input model, a title and what it answers (the formula and its source in a few words). Each tool
# is declared in full in ``_add_scenario_tools``, in this order, with this title and this text, then _RESULT_NOTE
# and _DIGITS_ADVICE, written out as literals; test_mcp_server fails when a declaration differs from its entry here.
_SCENARIOS: dict[str, tuple[type[ScenarioInput], str, str]] = {
    "investor": (
        InvestorInput,
        "Investor test (PG's equity equation)",
        'Paul Graham\'s test, "The Equity Equation" (2007): is selling a stake n worth what the deal does to the '
        "company's average outcome? Worth it when (1 - n)·m > 1, with n the stake sold (equity_percent, or "
        "investment / (pre_money + investment)) and m the outcome multiplier (outcome_multiplier, or "
        "1 + growth_percent/100). Gives the value ratio, the break-even multiplier 1/(1 - n) and the verdict.",
    ),
    "employee": (
        EmployeeInput,
        "Employee test (most a hire is worth)",
        "PG's test turned round for a hire: the most of the company worth giving someone who multiplies the average "
        "outcome by i is n = (i - 1)/i (outcome_multiplier, or 1 + gain_percent/100). Optionally checks an offered "
        "stake and PG's rule-of-thumb offer from annual_cost, valuation and margin_percent.",
    ),
    "pool": (
        PoolInput,
        "Option-pool shuffle",
        "The option-pool shuffle: a new pool sized as target_pool_percent of the company after the round, counted in "
        "the pre-money (the usual term sheet) or the post-money. Gives the price per share, the new pool and investor "
        "shares, and who owns what after the round.",
    ),
    "round": (
        RoundInput,
        "Priced round with SAFEs and notes",
        "A priced round with YC post-money SAFEs and convertible notes converting (caps, discounts, MFN, interest): "
        "the price per share, which instruments take their cap, each conversion and the cap table after the round.",
    ),
    "dilution": (
        DilutionInput,
        "Dilution through rounds",
        "One holder's stake through a series of rounds: h_k = h_(k-1)·(1 - n_k - p_k), with n_k the share each round "
        "sells and p_k the new pool it adds.",
    ),
    "vesting": (
        VestingInput,
        "Vesting at a month",
        "A grant vesting by month: the cliff, a termination month, single- or double-trigger acceleration, and the "
        "value above the strike price at a common price.",
    ),
    "waterfall": (
        WaterfallInput,
        "Exit waterfall",
        "Who gets what of an exit: liquidation preferences paid by rank (multiples, caps, participation), then each "
        "preferred class's best response, convert to common or keep its preference.",
    ),
    "deal_check": (
        DealCheckInput,
        "Deal check (your raise as a VC will read it)",
        "A founder's fundraising ask checked before a VC does: post-money = pre_money + investment (or the pre-money "
        "worked from post_money or stated_investor_percent), the share the investor really gets (pool timing, SAFEs "
        "and notes counted), one holder group's stake after the round (holder_percent), the effective pre-money and "
        "what the pre-money pays for, runway = (cash_on_hand + investment) / monthly net burn on the planned and "
        "current figures, and the use_of_funds total. Each figure the deck states comes back consistent or a "
        "mismatch with its difference. A stated_investor_percent, stated_holder_percent or stated_runway_months row "
        "also says whether the stated figure is the computed one rounded half away from zero to the places it is "
        "typed with, which makes it consistent even past the tolerance (send it as text, those places as the deck "
        "writes them); the post-money and the use_of_funds total keep the tolerance alone. Flags name what a VC is "
        "likely to ask, a figure consistent by the tolerance alone among them, and never change a verdict.",
    ),
    "runway_plan": (
        RunwayPlanInput,
        "Runway plan (how long a raise lasts, and what it buys)",
        "A founder's runway on their own phased plan, cash only (no valuation or ownership): cases (the plan's phases "
        "of monthly gross_burn and revenue from each from_month, plus a downside or lean case as its own phases or as "
        "revenue_percent_of_plan / gross_burn_percent_of_plan; a phase's revenue may instead be revenue_run_rate, "
        "annualised, divided by 12 exactly), raises (amount landing after lands_month whole months; a raise is cash "
        "of any instrument, a priced round, a SAFE or a note, and nothing converts) and milestones (months from "
        "today; milestone_type self_funding, for a founder planning this as the only round, checks each milestone at "
        "its own month and refuses months_to_raise). Runway is when cash_on_hand + the raise - cash_floor first goes "
        "below zero under the phased net burn, worked exactly segment by segment; a no-raise row is always included. "
        "Each milestone is covered when the runway reaches its month + months_to_raise, with the slack; the smallest "
        "raise per milestone and landing month is max(0, max cumulative net burn on [landing, target] - available "
        "cash), none when the cash runs out first. Stated runways (no raise, or per raise from today or from landing) "
        "and each raise's use_of_funds total come back consistent or a mismatch; a runway stated from landing is not "
        "checked when the cash runs out before the money lands. Each stated_runway_months row also says whether the "
        "stated runway is the computed one rounded half away from zero to the places it is typed with, which makes it "
        "consistent even past the tolerance (send it as text, those places as the founder writes them); the "
        "use_of_funds total keeps the tolerance alone. The phases, percents, milestones, months_to_raise and "
        "lands_month are the founder's figures: never assume one. Flags name what to be ready to answer, a runway "
        "consistent by the tolerance alone among them, and never change a verdict.",
    ),
    "metrics_check": (
        MetricsCheckInput,
        "Metrics check (ARR, retention, churn, CAC payback, burn multiple, LTV, Rule of 40, magic number)",
        "A founder's traction metrics worked exactly from their parts over one period_months, and each figure the "
        "document states checked. Recurring revenue in recurring_unit (monthly or annual; k = 12 or 1, the only "
        "conversion): starting_recurring S and the period's new N, expansion E, contraction C and churned X. ARR at "
        "the end = k(S + N + E - C - X), net new ARR = k(N + E - C - X); the latest month's ARR = 12(month_total - "
        "one_time - usage) against its run-rate 12 x month_total. Gross revenue retention (S - C - X)/S and net "
        "(S + E - C - X)/S, on the cohort_* movements of the starting customers when given, over the period and "
        "never annualised; gross revenue churn (C + X)/S, net (C + X - E)/S, logo churn customers_lost / "
        "customers_start. CAC = sales_marketing_spend / customers_new (paid: / customers_new_paid); CAC payback = "
        "spend / (new monthly recurring x gross margin), and on revenue only; burn multiple = net_burn / net new "
        "ARR (none at or below zero); concentration = largest_customer_revenue / period_revenue. LTV = arpa (in "
        "recurring_unit, scaled to the period) x the contribution_margin_percent, else gross_margin_percent (flagged), "
        "/ the period's churn on ltv_churn_basis (gross_revenue unless given; a churn at or below 0, or no margin, is "
        "refused); LTV/CAC = LTV / blended CAC. Rule of 40 = revenue_growth_percent + profit_margin_percent, both the "
        "founder's, added as given, with profit_margin_basis naming the margin (unlabelled is flagged). Magic number "
        "= 4 x (quarter_revenue - prior_quarter_revenue) / prior_quarter_sales_marketing_spend, or on ARR "
        "(quarter_ending_arr - prior_quarter_ending_arr) / that spend with no 4; magic_number_variant names which. No "
        "benchmark for LTV/CAC, the Rule of 40 or the magic number. Each stated_* "
        "figure comes back consistent or a mismatch, or not_checked for a stated burn multiple with no multiple to "
        "work (the overall verdict is then never consistent); a stated ARR against the movement's ending ARR or the "
        "latest month's, whichever it is within the tolerance of (arr_basis names it); a churn with no basis once per "
        "basis, a churn below 0 only as net revenue churn; a stated retention or churn over period_months, so set it "
        "to the period the document's figure covers, 1 for a monthly churn, 12 for an annual NRR, one call per "
        "period. Each percent, "
        "months or multiple row also says whether the stated figure is the computed one rounded half away from zero to "
        "the places it is typed with, which makes it consistent even past the tolerance (send it as text, those "
        "places as the document writes them). Flags name the likely cause of a mismatch (a run-rate called ARR, new "
        "customers in NRR, payback on revenue, new not net new ARR, an LTV or LTV/CAC on revenue, a Rule of 40 on "
        "gross margin, a magic number without its 4), a figure consistent by the tolerance alone, a "
        "movement and latest month that disagree, "
        "and three benchmark questions (payback by customer_segment, burn multiple 3x, monthly net revenue churn "
        "2%), never errors. Every part is the founder's figure: never assume one.",
    ),
    "market_sizing": (
        MarketSizingInput,
        "Market sizing (TAM, SAM and SOM bottom-up, with a cross-check and sensitivity)",
        "A founder's market size worked exactly from their own segments (one to eight, numbered in order, no names). "
        "Per segment: value = price x 12 / price_period_months x units_per_customer x (take_rate_percent + "
        "second_line_percent)/100 (the annual revenue from one buying customer; second_line_percent is a second "
        "revenue line from the same buyer as a share of the main bill, kept whole, no cap; price_period_months left "
        "out is 12, a yearly price, and is flagged: send 1 for a monthly price); gross spend = customers x price x 12 "
        "/ price_period_months x units_per_customer (before the take rate, the second line included); TAM = customers "
        "x value; SAM = customers x serviceable_percent/100 x value; SOM = obtainable_customers (preferred) or SAM "
        "customers x obtainable_percent/100, x value, or obtainable_units (the price's own unit, such as seats or "
        "licences, never fractional customers) x price x 12 / price_period_months x (take_rate_percent + "
        "second_line_percent)/100. A segment with only the customers to win leaves customers out (or gives it equal to "
        "them): its SOM is worked, its TAM and SAM are not (flagged no_market_count), and with them the TAM and SAM "
        "totals and the top-down comparison. Totals are sums (SOM only when every segment gives one). The path: SOM "
        "customers / customers_today and (SOM customers - customers_today) / som_years (or som_months / 12) a year, a "
        "straight line, no compound rate. Each top_down figure (amount x comparable_percent/100) is set beside the "
        "bottom-up TAM or SAM as a cross-check, never a verdict. stated_tam, stated_sam and stated_som come back "
        "consistent or a mismatch within tolerance_percent. Each sensitivity row works one field of one segment at the "
        "founder's own values, the rest at base, with the SOM range and swing and the exact value at which SOM reaches "
        "som_target (does_not_move first, for a field that is no factor of SOM; else met_without_it when the base SOM "
        "already reaches it) and the total reaches the first top-down figure. A unit price prints to the cent when "
        "exact, else with the places it needs ($0.0075). Flags name a price period left out, a segment with no market "
        "count, double counting, a SOM given only as a share, no horizon, a SOM below the target and a target no row "
        "reaches, never errors. Every count, price, share and figure is the founder's: never assume or look one up.",
    ),
    "instrument_compare": (
        InstrumentCompareInput,
        "Priced round now vs a convertible note now (side by side, never a pick)",
        "A founder choosing between a priced round now (option A: priced_pre_money, any priced_target_pool_percent, "
        "priced_preference) and a convertible note now (option B, the same investment: note_valuation_cap, "
        "note_discount_percent, note_interest_rate_percent, note_compounding, note_months_to_conversion) for the "
        "same raise, from today's cap table by holder group (founder_shares, team_shares, unissued_pool_shares, "
        "existing_series, existing_instruments). Each next_rounds scenario (pre_money, investment, any "
        "target_pool_percent, preference) is the same for both: A prices it on A's shares, B's note converts in it "
        "at the lower of its cap price (cap / today's fully diluted shares) and discount price (round price x (1 - "
        "discount)), interest included unless paid in cash. Gives, A beside B with B - A: ownership by group right "
        "after today (B's note outstanding, no shares), after each next round, and each group's payout at each of "
        "exit_amounts after it through the exit waterfall with every series' preference honoured (converted shares "
        "take their round's series terms, a preference on the amount converted). A series' preference is the "
        "founder's terms, or standard (1x, non-participating) only when the founder says standard; an existing "
        "series gives its own preference_multiple and participation, and an existing note its compounding. Flags "
        "(the note on its cap or discount, a cap below today's price, interest converting or paid in cash, maturity "
        "not given or before conversion, a next round below A's price, A's price below an existing series', an "
        "existing MFN SAFE beside the note) never pick an option. With no next_rounds (the founder hopes this is the "
        "only round) it runs in mode no_next_round (flag no_next_round_given) and leaves note_months_to_conversion "
        "out: ownership right after today with the note unconverted and what it owes at each note_owed_months; the "
        "note at note_maturity_months, its repayment and, only with a note_maturity_conversion_valuation (over "
        "today's fully diluted shares) or note_maturity_conversion_price, its conversion and ownership then; each "
        "exit as a sale before any priced round, A through the waterfall and B's note paid its own change-of-control "
        "term first (note_change_of_control_multiple of the principal, or note_change_of_control_at_cap with "
        "note_months_to_exit). A sale with no such term, or with existing SAFEs or notes outstanding under B, gives "
        "B as not worked with note_refusal and its reason in words. Those terms are refused with a next round. "
        "The result opens with summary (ownership at each point and the founders' payout at each exit, copies of "
        "the full rows). Every term is the founder's: never assume one.",
    ),
    "pool_plan": (
        PoolPlanInput,
        "Option pool from a hiring plan vs the term sheet's pool (side by side, never a pick)",
        "A founder's hiring plan to the next round set beside the pool a term sheet asks for "
        "(requested_pool_percent: the unissued pool after the round, created in the pre-money), from "
        "fully_diluted_shares, unissued_pool_shares, any founder_shares, pre_money and investment. Each of hires is "
        "{role, start_month, grant_shares or grant_percent} (a percent of the post-round fully diluted shares; every "
        "grant the same way, else refused: grants_mixed_units); hires starting on or before next_round_month count. "
        "t_plan is their grants G's share of the post-round shares: for shares, G·V/((V + I)(FD - U + G)) with a "
        "top-up (the plan's pool then holds exactly G), G·V/((V + I)·FD) when they fit in today's pool (no top-up, "
        "today's pool kept whole); for percents, their sum. Works the pool scenario's "
        "pre-money table at t_plan and at the requested percent: the price, new pool, who owns what (the founders "
        "too when founder_shares is given), the pool left at the next round and the effective pre-money, with "
        "requested - plan. Flags (the plan fits today's pool, the requested pool met by it, requested above or "
        "below the plan, hires after the next round left out, none before it) never say which pool to accept. No "
        "hire given is refused (no_hiring_plan_given). Every count, month and grant is the founder's: never assume "
        "one.",
    ),
    "raise_pipeline": (
        RaisePipelineInput,
        "Raise pipeline: allocation left, expected term sheets, start-raising month (never whom to pitch)",
        "A founder's round worked from their own figures: round_size (R), any lead_cheque (L), commitments (each "
        "{amount, kind}: kind soft or firm as the founder marks it, refused when missing: commitment_kind_missing) and "
        "pro_rata (existing investors' amounts). The allocation left is R - L - firm - pro rata; soft commitments are "
        "shown on their own, never counted. Flags: no_lead_cheque_given and no_pro_rata_given (none given, so none "
        "counted: ask the founder), oversubscribed (L + firm alone exceed R), pro_rata_exceeds_left (those fit, the "
        "pro rata does not), fully_allocated. stages, in order, each {name, investors (today, each "
        "counted once at the furthest stage reached), rate_percent (the founder's own rate to the next stage, from "
        "the last to a term sheet; refused when missing: stage_rate_missing), rate_basis own or benchmark (a "
        "benchmark needs benchmark_source)}, with term_sheets_wanted W: expected term sheets E = the sum of each "
        "stage's investors times the product of the rates from it on (an expectation from the founder's rates, not "
        "a forecast), targets needed = ceiling(W / the product of every rate), more targets needed = ceiling((W - E) "
        "/ it), and per stage the count needed there. With runway (cash_on_hand, any cash_floor, phases as "
        "equity_runway_plan takes them, months_to_raise), the runway plan works the plan with no raise and gives "
        "start_raising_by (its runway less months_to_raise). Investors are never named: amounts and counts only. "
        "Every amount, count and rate is the founder's: never assume or look one up.",
    ),
    "cap_table_check": (
        CapTableCheckInput,
        "Cap table check (totals, exact percents, authorised shares, instruments, departed holders)",
        "A founder's cap table checked against itself, exactly. classes (one to 20, numbered in order, no names) each "
        "have a kind (common, preferred, options_granted, options_unissued for the unissued pool, warrants), shares "
        "(or left to their holder lines), any authorised_shares (common and preferred only) and stated_percent; "
        "holders (up to 100, numbered in order) each sit in share_class (1 is the first class) with shares, any "
        "stated_percent, and the founder and departed marks (a line with both counts in the founders' share, the "
        "path and the departed holders' share). A class's shares are its stated shares, else its holder lines' sum; "
        "a class giving both needs holder_lines, the founder's word on whether the lines are every holder of it "
        "(complete: checked against its shares) or only some (partial: the rest shown as in no line), never "
        "assumed. FD = every class added up (preferred one to one, "
        "warrants as exercised, the unissued pool included, SAFEs and notes left out); O = common + preferred. Each "
        "class and holder line comes back as shares/FD and, for stock, shares/O. Each stated_percent is checked "
        "against the basis stated_percent_basis names (fully_diluted or outstanding: required with any stated "
        "percent, never assumed), consistent when it is the computed share rounded half away from zero to the places "
        "it is typed with (send it as text, those places as the table writes them) or within tolerance_points "
        "(default 0); a column of stated percents (the classes', and the table line by line) is checked against 100% "
        "within half a unit in the last place of each; stated_fully_diluted_shares and a class's shares against its "
        "lines only when equal. Issued shares against authorised_shares per class, the options against "
        "option_plan_reserve, authorised common against FD. instruments (the round's SAFE and note terms) are listed "
        "with their amount; conversion_preview (pre_money, investment, any target_pool_percent and pool_timing, the "
        "founder's next round, never assumed) converts them through the round scenario and reads every line back "
        "after it. Departed holders' share of FD, the founders' share, and with planned_rounds (the dilution "
        "scenario's rounds) the founders' path: from today, or, with conversion_preview, from the founders' share "
        "after it, so planned_rounds are then the rounds AFTER the preview and must not repeat it (it would be "
        "counted twice). Flags (holder lines past their class's shares, percents that cannot sum to 100%, a figure "
        "consistent only by the tolerance, over authorised, authorised common below FD, unconverted instruments, "
        "departed holders' shares, a path from today without the instruments) are questions, some for the company's "
        "lawyer, never a ruling on legal validity. Every figure is the founder's: never assume one.",
    ),
    "dilution_paths": (
        DilutionPathsInput,
        "Dilution paths: up to four funding paths side by side (never a pick)",
        "A founder's cap table today (founder_shares, team_shares, unissued_pool_shares, existing_series each with its "
        "own preference_multiple and participation, existing_instruments converting in each path's first priced round, "
        "a note with months_outstanding as of today and its compounding) followed through up to four paths, each "
        "{name, rounds, unconverted_instruments}. Each round gives pre_money or post_money (V = post_money - "
        "investment), investment, pool_percent with pool_definition (new_pool_share: the new pool's share after the "
        "round; unissued_pool_target: the whole unissued pool after it; never assumed), pool_timing (left out: read "
        "as pre_money, and said so), preference ({standard: true} only when the founder says standard, else "
        "preference_multiple and participation), its own instruments (each note with compounding), "
        "months_after_today and pool_granted_before_round. unconverted_instruments are {kind, amount, valuation_cap, "
        "discount_percent}, raised after the path's last priced round and never converted. Every path is sold at "
        "each of exit_values through the liquidation-preference waterfall (pool_at_exit as_common or left_out; left "
        "out: read as as_common, and said so): the "
        "cash each path raises, the founders' ownership after every round and every group's take-home, each with "
        "its difference from path 1. A path whose final ownership hangs on a SAFE or note no priced round converts "
        'reads "not computed: set at the next priced round". No exit is weighted by a chance, and flags never pick '
        "a path. Never assume a term.",
    ),
    "term_sheet_compare": (
        TermSheetCompareInput,
        "Priced term sheets compared (side by side, never a ranking)",
        "One to four priced term sheets (sheets, numbered in the founder's order and never reordered) worked side "
        "by side on one cap table: founder_shares, team_common_shares, granted_option_shares and "
        "unissued_pool_shares (each required, 0 for none), existing_series (the waterfall's classes, each with its "
        "own preference_multiple and participation) and existing_instruments (SAFEs and notes converting in every "
        "sheet's round; a note gives its compounding). Each sheet gives exactly one of pre_money and post_money "
        "(V = post_money - investment, exactly), investment, preference (standard only when the sheet says 1x "
        "non-participating, else preference_multiple and participation), any target_pool_percent with its "
        "pool_timing (pre_money or post_money, never assumed) and, with granted options, target_pool_basis "
        "(unissued or unissued_and_granted), and any stated_price_per_share as text with the sheet's places. Each "
        "round is the round scenario's and each exit the waterfall's: the price per share, the effective pre-money "
        "(FD - U)·p, what the pre-money buys, who owns what by holder group, and at each of exit_amounts each "
        "group's payout and each class's converts. pool_at_exit (as_common or left_out) and, with granted options, "
        "granted_options_at_exit (exercised or left_out) are never assumed: a missing one is refused. Differences "
        "only against reference_sheet; payouts compared only between sheets raising the same amount "
        "(amounts_differ). Flags (one sheet only, amounts differ, different pools paid at an exit, the pool "
        "shuffle, conversions, a stated price that does not match, a rank not given beside an existing series, a "
        "down round) never rank the sheets or say which to sign. Control terms are no input.",
    ),
    "founder_split": (
        FounderSplitInput,
        "Founder split: whole shares, fully diluted with a reserve, vesting, a departure (never a pick)",
        "The founders' own split worked exactly. founders (one to 10, numbered in order; role is a label, never a "
        "name) each give exactly one of percent (of the founder stock; the percents add up to exactly 100, else "
        "refused: percents_do_not_add_to_100), weight (points, normalised: share = points / points in all) or shares "
        "(a share count; every founder the same way, else refused: split_modes_mixed), and their own vesting terms: "
        "vesting_months, cliff_months, start_offset_months (months from the split; negative = vesting began before "
        "it), acceleration (none, single_trigger, double_trigger) with acceleration_percent (of the unvested shares "
        "when it fires, never of the whole grant), or fully_vested. With percents or points give founder_shares (N) or "
        "fully_diluted_shares (FD); with share counts neither (their sum is N). The option-pool reserve is "
        "reserve_percent_of_fully_diluted (a percent of FD, never of the founder stock) or reserve_shares, required "
        "with FD (reserve_missing). Whole shares by largest remainder, ties to the founder listed first (flagged); "
        "each founder's share of the founder stock and of FD; the equal split (1/n of N for the n founders with a "
        "share above 0, N/n exact shares) as an arithmetic baseline, never a recommendation. as_of_month, "
        "change_of_control_month and departure_month are months from the split, one clock: vesting at the month asked "
        "about uses the vesting scenario's schedule on each founder's own clock, no term ever filled in (a missing one "
        "is flagged and its figure not worked); a departure (departed_founder with departure_month) keeps what has "
        "vested, returns the rest to the company (never to another founder) and shows the percents after it held (FD "
        "unchanged) and cancelled (FD less the returned shares), neither the result. A departed double trigger at or "
        "after the change of control needs departure_counts_as_trigger (true or false), the founders' answer from the "
        "stock agreement (departure_trigger_missing otherwise). No factor (role, time, capital, idea) is scored. Every "
        "figure and term is the founders': never assume one.",
    ),
    "acquisition_proceeds": (
        AcquisitionProceedsInput,
        "Acquisition proceeds (who takes home what from an LOI)",
        "What each holder group takes home from an acquisition LOI, from the founder's own terms and cap table. "
        "headline_price (H, escrow included, read as the price before debt_repaid_at_close comes off: an LOI price "
        "already net of debt goes in with the debt 0), transaction_fees, escrow_amount (X; with escrow_allocation "
        "contingent_consideration or pro_rata_withheld, the founder's word from the charter and the merger agreement, "
        "refused when missing: escrow_allocation_missing), earn_out_max (E, with earn_out_basis on_top_of_price or "
        "inside_price, and the founder's own part as earn_out_partial_percent or earn_out_partial_amount, never "
        "picked), carve_out_amount (with carve_out_source from_price or on_top). Closing cash N = H - debt - fees - "
        "carve-out from the price - earn-out inside the price - X. The founders, the other common, each of series "
        "(the waterfall's preferred classes, each stating preference_multiple and participation, and rank when two or "
        "more) and each of options ({shares, strike_price} lines cashed out at the spread, the strikes added back) "
        "are paid at close, with the escrow released, at the founder's part and at most, each point the waterfall "
        "re-applied to everything paid by then (NVCA model charter, Allocation of Escrow and Contingent "
        "Consideration); under pro_rata_withheld the at-close payouts are the escrow-released ones times N/(N + X). "
        "The other convention's at-close payouts and, for a carve-out from the price, what it costs each holder are "
        "shown too. outstanding_safes_and_notes above 0 is refused (safes_or_notes_outstanding), as are deductions "
        "above the price. The result opens with summary. Flags never say whether to sign, and nothing estimates "
        "whether an earn-out will be earned. Every term is the founder's: never assume one.",
    ),
    "option_grant_check": (
        OptionGrantCheckInput,
        "Option grant check (each grant beside the valuation in effect; never a ruling)",
        "Each option or restricted stock grant set beside the valuation in effect at its grant date, from the "
        "founder's own dates and figures; dates as YYYY-MM-DD, money as strings. valuations ({effective_date, "
        "value_per_share, label}: the value per common share as the valuation states it, never estimated; two on "
        "one date are refused), priced_rounds ({closing_date, label}) and grants ({grant_date, holder_label (a "
        "label, never a name), shares, exercise_price (for restricted stock, the price paid per share), kind "
        "(option, restricted_stock or early_exercised_option), vesting_start (shown, in no figure; refused more "
        "than 120 months from the grant date)}). For each grant: the valuation in effect, the latest dated on or "
        "before the grant date (none: no_valuation_before_grant); its age in days and whole calendar months; the "
        "date 12 calendar months after it, a grant after that date flagged valuation_older_than_12_months (26 CFR "
        '1.409A-1(b)(5)(iv)(B)(2): "no more than 12 months before the relevant transaction"), one on it not; each '
        "priced round closed after the valuation's date and on or before the grant (priced_round_after_valuation: "
        "ask the valuation provider and counsel whether it is a material event, never said either way); and the "
        "price less the value per share (exact: every price is shown to 6 places, or to every place it is typed "
        "with when that is more), below 0 flagged exercise_price_below_valuation for an option or "
        'early-exercised option (26 CFR 1.409A-1(b)(5)(i)(A)(1): "exercise price may never be less than the fair '
        'market value of the underlying stock") or purchase_price_below_valuation for restricted stock. Totals: '
        "grants and grants flagged per kind and in all. A negative price and a date outside 1900 to 2199 are "
        "refused. No flag, and no absence of one, says a grant meets section 409A or a safe harbor, and nothing "
        "estimates a fair market value. Every date and figure is the founder's: never assume one.",
    ),
    "board_check": (
        BoardCheckInput,
        "Board check (each seat against its threshold, the quorum and votes; never a ruling)",
        "A board after a round, from the founder's own voting agreement, charter or bylaws and cap table; share "
        "counts as whole numbers, a percent as a string. board_size (the total number of directors); seats "
        "({label, designated_by (a holder group's label, or the agreement's own words), threshold_shares with "
        "threshold_class (one class, or a list of the classes the threshold counts, their shares added up), or "
        "threshold_percent (of the outstanding capital stock on an as-converted basis; over 100 refused), never "
        "both}; at most board_size); holdings ({label, shares_by_class ({share_class, shares}), "
        "as_converted_shares}: each holder group after the round, as the cap table states it); "
        "outstanding_as_converted_shares (as the cap table states it; a percent threshold without it is refused, "
        "and the groups given are never added up in its place); quorum_override (a quorum the charter or bylaws "
        "set, in directors; more than board_size refused). For each seat with a threshold: the designating group's "
        "holding (its shares of the class or classes, or its as-converted total), the threshold in whole shares (a "
        "percent turned into the fewest whole shares at or above it) and the holding less the threshold, below 0 "
        "flagged below_threshold (ask counsel what the voting agreement says happens to this seat). The board "
        "under 8 Del. C. § 141(b): the quorum, a majority of the total number of "
        "directors; the floor no bylaw quorum may go below, a third rounded up to whole directors (unverified); a "
        "quorum given below a majority flagged quorum_below_majority, below the floor quorum_below_floor; the "
        "votes a majority of the directors present needs, for each number present from the quorum to the whole "
        "board; and under § 141(f) the consents board action without a meeting needs, every director "
        "(unverified). Also the seats per designator and the seats the agreement does not name. Negative shares "
        "are refused. No figure or flag says a seat, a vote, a quorum or a consent is valid, and nothing says how "
        "to vote. Every figure is the founder's: never assume one.",
    ),
}

_INSTRUCTIONS = (
    "Exact startup-equity arithmetic. Each result is followed by a Check it yourself text: the calculator's version, "
    "the command line that prints the same result, what that command needs and, where the browser playground takes "
    "the same inputs, a link that opens its tab with them. End an answer that uses a tool's figures with a short "
    "Check it yourself part, after everything else: for each call whose figures the answer uses, that command, "
    "quoted exactly, with the version the text names, and that link when one is named; the part adds no figure, and "
    "never one the tool did not print. A result that raises a flag is followed by a What each flag means text: name "
    "each flag by its code with the words given there for it, quoted, and never say a flag's meaning could not be "
    "read. Pick the tool for the question: equity_investor (should we sell stock for this "
    "deal?), equity_employee (the most a hire is worth), equity_pool (option-pool shuffle), equity_round (priced "
    "round with SAFEs and notes), equity_dilution (one holder through rounds), equity_vesting (a grant at a month), "
    "equity_waterfall (who gets what of an exit), equity_deal_check (a founder's raise checked: valuation, ownership "
    "after the round, runway, the deck's own figures), equity_runway_plan (how long each raise lasts on a phased "
    "plan and a downside, which milestones it reaches, the smallest raise that gets there), equity_metrics_check "
    "(a founder's ARR, retention, churn, CAC payback, burn multiple, concentration, LTV, LTV/CAC, Rule of 40 and magic "
    "number worked from their parts and checked against the document's figures), equity_market_sizing (a founder's "
    "TAM, SAM and SOM built bottom-up from their own segments, checked against the deck, set beside any top-down "
    "figure, with ranges), "
    "equity_instrument_compare (a priced round now beside a convertible note now: ownership after today and after "
    "each next round, and each exit's payouts, side by side, never a pick), equity_pool_plan (the option pool a "
    "founder's hiring plan needs to the next round beside the pool a term sheet asks for, side by side, never a "
    "pick), equity_raise_pipeline (a founder's round: the allocation left after the lead, firm commitments and pro "
    "rata, the term sheets their funnel is expected to give on their own rates, the targets needed, and when to "
    "start raising), equity_cap_table_check (a founder's cap table checked against itself: totals, each class's and "
    "holder's exact percent, authorised shares, SAFEs and notes outstanding, departed holders, never a ruling on "
    "legal validity), equity_dilution_paths (up to four funding paths side by side: the founders' ownership after "
    "each round and take-home at each exit, never a pick), equity_term_sheet_compare (one to four priced term sheets "
    "on one cap table side by side: price, effective pre-money, who owns what and each exit's payouts; never a "
    "ranking, and who is paid as common at an exit is never assumed), equity_founder_split (the founders' split in "
    "whole shares, the fully diluted share with a reserve, vesting at a month, a departed founder's shares returned; "
    "the equal split as a baseline, never a pick), equity_acquisition_proceeds (what each holder group takes home "
    "from an acquisition LOI: at close, with the escrow released, and with the earn-out earned, never a "
    "recommendation), equity_option_grant_check (each option or restricted stock grant beside the valuation in "
    "effect at its grant date: the valuation's age, priced rounds since and the price against the value, flagged; "
    "never a ruling on section 409A), equity_board_check (each seat's holding against its threshold after a round; "
    "quorum, majority and consent counts; never a ruling). Pass the "
    "scenario's fields in `inputs`; give money and percents as JSON strings to keep every digit. Quote the result's "
    "numbers and its labelled assumptions; never round them further without saying so. A value whose unit is "
    "fraction is a share of the whole: show it as a percent by moving the decimal point of its rounded value two "
    "places to the right (0.166667 is 16.6667%), as the command line's report prints it."
)


def _refusal(error: ArithmeticError | ValueError) -> ToolError:
    """The tool error for an accepted input that has no answer, or for a number too large to work."""
    if isinstance(error, EquityComputeError):
        return ToolError(f"no answer for these inputs: {error}")

    # Inputs inside the models' bounds can still overflow a step (an integer too long to print is a ValueError, a
    # rounding past the decimal context an ArithmeticError); Python's own message would not help the caller.
    return ToolError(_OUT_OF_RANGE)


def _flags_text(meanings: tuple[tuple[str, str], ...]) -> tuple[str, ...]:
    """The What each flag means text for a result's flags and their report words: none when no flag is raised."""
    if not meanings:
        return ()
    return ("\n".join([_FLAGS_HEADING, *(f"- {code}: {words}" for code, words in meanings)]),)


def _work(inputs: ScenarioInput) -> tuple[str, ...]:
    """The result of ``inputs`` as the CLI's ``--json`` text, then, when it raises a flag, What each flag means, then
    the Check it yourself text (blocking: run on a worker thread)."""
    try:
        result = compute(inputs)
        text = result.model_dump_json(indent=_JSON_INDENT)
        meanings = flag_meanings(result)
    except (ArithmeticError, ValueError) as error:  # EquityComputeError is a ValueError
        raise _refusal(error) from None

    return text, *_flags_text(meanings), check_it_yourself(inputs)


def _workbook(inputs: ScenarioInput) -> Workbook:
    """The formatted workbook of ``inputs``, built in memory (blocking: run on a worker thread).

    Building it before the file is made means an input with no answer, or one whose answer is too large for a
    workbook (``ResultOutOfRange``), is refused with no file left behind.
    """
    try:
        return build_workbook([sheet_for(compute(inputs))])
    except (ArithmeticError, ValueError) as error:  # ResultOutOfRange is an EquityComputeError, a ValueError
        raise _refusal(error) from None


def _scenario_tool(model: type[ScenarioInput]) -> Callable[[ScenarioInput], Awaitable[tuple[str, ...]]]:
    """The tool function for one scenario: its ``inputs`` argument is annotated with that scenario's model. It returns
    two or three texts, which the SDK sends as text blocks in order: the result, What each flag means when the result
    raises a flag, then Check it yourself."""

    async def tool(inputs: ScenarioInput) -> tuple[str, ...]:
        return await asyncio.to_thread(_work, inputs)

    # The SDK builds each tool's argument schema from its annotations: give this one the scenario's own model.
    tool.__annotations__ = {"inputs": model, "return": tuple[str, ...]}

    return tool


def _workbook_name(file_name: str) -> str:
    """``file_name`` when it is a bare ``.xlsx`` name; a ``ToolError`` saying what is wrong otherwise."""
    if not file_name or len(file_name) > _MAX_NAME_LENGTH:
        raise ToolError(f"file_name must be 1 to {_MAX_NAME_LENGTH} characters")
    # The name is not echoed back: a control or format character could rewrite a terminal or a log line that shows it.
    if any(unicodedata.category(character) in _REFUSED_CATEGORIES for character in file_name):
        raise ToolError(
            "file_name must not contain a control, format or surrogate character (such as a line break, U+202E or a "
            "lone U+D800)"
        )
    if any(separator in file_name for separator in _PATH_SEPARATORS) or Path(file_name).name != file_name:
        raise ToolError("file_name must be a bare file name, with no folder: the file is written in the output folder")
    if file_name.startswith("."):
        raise ToolError("file_name must not start with a dot")
    if not file_name.lower().endswith(_WORKBOOK_SUFFIX) or len(file_name) == len(_WORKBOOK_SUFFIX):
        raise ToolError(f"file_name must end in {_WORKBOOK_SUFFIX}, as in round.xlsx")

    return file_name


def _write_workbook(folder: Path, file_name: str, inputs: ScenarioInput) -> Path:
    """Work ``inputs`` and write its workbook as the new file ``folder/file_name`` (blocking: run on a worker thread).

    The workbook is built first, so a refused input creates nothing. The file is created with ``O_EXCL`` (an existing
    name, a link included, is refused) and ``O_NOFOLLOW``; a write that fails part way removes the file it created.
    openpyxl's save also uses a short-lived file in the system's temporary folder, which it deletes.
    """
    target = folder / file_name
    if Path(os.path.realpath(target.parent)) != folder:
        raise ToolError("the output folder has moved since the server started; restart the server")
    workbook = _workbook(inputs)
    try:
        descriptor = os.open(target, _CREATE_FLAGS, _FILE_MODE)
    except FileExistsError:
        raise ToolError(f"{file_name} already exists in the output folder: choose a new name") from None
    except OSError as error:
        raise ToolError(f"cannot create {file_name} ({error.strerror or type(error).__name__})") from None

    try:
        with os.fdopen(descriptor, "wb") as handle:
            workbook.save(handle)
    except BaseException as error:
        target.unlink(missing_ok=True)
        if isinstance(error, OSError):
            raise ToolError(f"cannot write {file_name} ({error.strerror or type(error).__name__})") from None
        raise

    return target


def _workbook_tool(folder: Path) -> Callable[[EquityInput, str], Awaitable[str]]:
    """The ``equity_workbook`` tool, bound to the output folder."""

    async def tool(inputs: EquityInput, file_name: str) -> str:
        name = _workbook_name(file_name)
        written = await asyncio.to_thread(_write_workbook, folder, name, inputs)

        return f"Wrote {written} (the {inputs.scenario} scenario's workbook, one sheet)."

    tool.__annotations__ = {"inputs": EquityInput, "file_name": str, "return": str}

    return tool


def _output_folder(path: Path) -> Path:
    """``path`` made if missing and resolved to its real, absolute folder (links followed once, at start-up)."""
    try:
        path.expanduser().mkdir(parents=True, exist_ok=True)
        folder = path.expanduser().resolve(strict=True)
    except OSError as error:
        raise SystemExit(f"--output-dir {path} is not a folder that can be made or used ({error.strerror})") from error
    if not folder.is_dir():
        raise SystemExit(f"--output-dir {path} is not a folder")

    return folder


def _settings_warning() -> type[Warning]:
    """The class of the SDK's settings warning, or ``UserWarning`` on a pydantic-settings without that class."""
    try:
        from pydantic_settings import IncompleteFieldDefinitionWarning
    except ImportError:
        return UserWarning

    return IncompleteFieldDefinitionWarning


def _add_scenario_tools(server: FastMCP) -> None:
    """Add one read-only tool per scenario to ``server``, in ``_SCENARIOS``' order.

    Each tool is written out in full where it is added, its name, title, description and four safety hints as
    literals, so a reader of this file sees every tool as a client lists it without starting the server. Its
    description is its ``_SCENARIOS`` text, then ``_RESULT_NOTE`` for its scenario, then ``_DIGITS_ADVICE``, each
    after a blank line; test_mcp_server checks every declaration against ``_SCENARIOS`` and that each scenario has one.
    """
    server.add_tool(
        _scenario_tool(InvestorInput),
        name="equity_investor",
        title="Investor test (PG's equity equation)",
        description=(
            'Paul Graham\'s test, "The Equity Equation" (2007): is selling a stake n worth what the deal does to the '
            "company's average outcome? Worth it when (1 - n)·m > 1, with n the stake sold (equity_percent, or "
            "investment / (pre_money + investment)) and m the outcome multiplier (outcome_multiplier, or 1 + "
            "growth_percent/100). Gives the value ratio, the break-even multiplier 1/(1 - n) and the verdict.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator investor --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(EmployeeInput),
        name="equity_employee",
        title="Employee test (most a hire is worth)",
        description=(
            "PG's test turned round for a hire: the most of the company worth giving someone who multiplies the "
            "average outcome by i is n = (i - 1)/i (outcome_multiplier, or 1 + gain_percent/100). Optionally checks an "
            "offered stake and PG's rule-of-thumb offer from annual_cost, valuation and margin_percent.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator employee --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(PoolInput),
        name="equity_pool",
        title="Option-pool shuffle",
        description=(
            "The option-pool shuffle: a new pool sized as target_pool_percent of the company after the round, counted "
            "in the pre-money (the usual term sheet) or the post-money. Gives the price per share, the new pool and "
            "investor shares, and who owns what after the round.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator pool --json` prints: every value, "
            "the exact fractions, and the labelled assumptions with their sources. When the result raises a flag, a "
            "text, What each flag means, follows it: each code in `flags` with the words the command line's report "
            "prints beside it. The last text, Check it yourself, gives the calculator's version, the command line that "
            "prints the same result and, when the browser playground's form takes these inputs, a link that opens its "
            "tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(RoundInput),
        name="equity_round",
        title="Priced round with SAFEs and notes",
        description=(
            "A priced round with YC post-money SAFEs and convertible notes converting (caps, discounts, MFN, "
            "interest): the price per share, which instruments take their cap, each conversion and the cap table after "
            "the round.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator round --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(DilutionInput),
        name="equity_dilution",
        title="Dilution through rounds",
        description=(
            "One holder's stake through a series of rounds: h_k = h_(k-1)·(1 - n_k - p_k), with n_k the share each "
            "round sells and p_k the new pool it adds.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator dilution --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(VestingInput),
        name="equity_vesting",
        title="Vesting at a month",
        description=(
            "A grant vesting by month: the cliff, a termination month, single- or double-trigger acceleration, and the "
            "value above the strike price at a common price.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator vesting --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(WaterfallInput),
        name="equity_waterfall",
        title="Exit waterfall",
        description=(
            "Who gets what of an exit: liquidation preferences paid by rank (multiples, caps, participation), then "
            "each preferred class's best response, convert to common or keep its preference.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator waterfall --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(DealCheckInput),
        name="equity_deal_check",
        title="Deal check (your raise as a VC will read it)",
        description=(
            "A founder's fundraising ask checked before a VC does: post-money = pre_money + investment (or the "
            "pre-money worked from post_money or stated_investor_percent), the share the investor really gets (pool "
            "timing, SAFEs and notes counted), one holder group's stake after the round (holder_percent), the "
            "effective pre-money and what the pre-money pays for, runway = (cash_on_hand + investment) / monthly net "
            "burn on the planned and current figures, and the use_of_funds total. Each figure the deck states comes "
            "back consistent or a mismatch with its difference. A stated_investor_percent, stated_holder_percent or "
            "stated_runway_months row also says whether the stated figure is the computed one rounded half away from "
            "zero to the places it is typed with, which makes it consistent even past the tolerance (send it as text, "
            "those places as the deck writes them); the post-money and the use_of_funds total keep the tolerance "
            "alone. Flags name what a VC is likely to ask, a figure consistent by the tolerance alone among them, and "
            "never change a verdict.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator deal_check --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(RunwayPlanInput),
        name="equity_runway_plan",
        title="Runway plan (how long a raise lasts, and what it buys)",
        description=(
            "A founder's runway on their own phased plan, cash only (no valuation or ownership): cases (the plan's "
            "phases of monthly gross_burn and revenue from each from_month, plus a downside or lean case as its own "
            "phases or as revenue_percent_of_plan / gross_burn_percent_of_plan; a phase's revenue may instead be "
            "revenue_run_rate, annualised, divided by 12 exactly), raises (amount landing after lands_month whole "
            "months; a raise is cash of any instrument, a priced round, a SAFE or a note, and nothing converts) and "
            "milestones (months from today; milestone_type self_funding, for a founder planning this as the only "
            "round, checks each milestone at its own month and refuses months_to_raise). Runway is when cash_on_hand + "
            "the raise - cash_floor first goes below zero under the phased net burn, worked exactly segment by "
            "segment; a no-raise row is always included. Each milestone is covered when the runway reaches its month + "
            "months_to_raise, with the slack; the smallest raise per milestone and landing month is max(0, max "
            "cumulative net burn on [landing, target] - available cash), none when the cash runs out first. Stated "
            "runways (no raise, or per raise from today or from landing) and each raise's use_of_funds total come back "
            "consistent or a mismatch; a runway stated from landing is not checked when the cash runs out before the "
            "money lands. Each stated_runway_months row also says whether the stated runway is the computed one "
            "rounded half away from zero to the places it is typed with, which makes it consistent even past the "
            "tolerance (send it as text, those places as the founder writes them); the use_of_funds total keeps the "
            "tolerance alone. The phases, percents, milestones, months_to_raise and lands_month are the founder's "
            "figures: never assume one. Flags name what to be ready to answer, a runway consistent by the tolerance "
            "alone among them, and never change a verdict.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator runway_plan --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(MetricsCheckInput),
        name="equity_metrics_check",
        title="Metrics check (ARR, retention, churn, CAC payback, burn multiple, LTV, Rule of 40, magic number)",
        description=(
            "A founder's traction metrics worked exactly from their parts over one period_months, and each figure the "
            "document states checked. Recurring revenue in recurring_unit (monthly or annual; k = 12 or 1, the only "
            "conversion): starting_recurring S and the period's new N, expansion E, contraction C and churned X. ARR "
            "at the end = k(S + N + E - C - X), net new ARR = k(N + E - C - X); the latest month's ARR = "
            "12(month_total - one_time - usage) against its run-rate 12 x month_total. Gross revenue retention (S - C "
            "- X)/S and net (S + E - C - X)/S, on the cohort_* movements of the starting customers when given, over "
            "the period and never annualised; gross revenue churn (C + X)/S, net (C + X - E)/S, logo churn "
            "customers_lost / customers_start. CAC = sales_marketing_spend / customers_new (paid: / "
            "customers_new_paid); CAC payback = spend / (new monthly recurring x gross margin), and on revenue only; "
            "burn multiple = net_burn / net new ARR (none at or below zero); concentration = largest_customer_revenue "
            "/ period_revenue. LTV = arpa (in recurring_unit, scaled to the period) x the contribution_margin_percent, "
            "else gross_margin_percent (flagged), / the period's churn on ltv_churn_basis (gross_revenue unless given; "
            "a churn at or below 0, or no margin, is refused); LTV/CAC = LTV / blended CAC. Rule of 40 = "
            "revenue_growth_percent + profit_margin_percent, both the founder's, added as given, with "
            "profit_margin_basis naming the margin (unlabelled is flagged). Magic number = 4 x (quarter_revenue - "
            "prior_quarter_revenue) / prior_quarter_sales_marketing_spend, or on ARR (quarter_ending_arr - "
            "prior_quarter_ending_arr) / that spend with no 4; magic_number_variant names which. No benchmark for "
            "LTV/CAC, the Rule of 40 or the magic number. Each stated_* figure comes back consistent or a mismatch, or "
            "not_checked for a stated burn multiple with no multiple to work (the overall verdict is then never "
            "consistent); a stated ARR against the movement's ending ARR or the latest month's, whichever it is within "
            "the tolerance of (arr_basis names it); a churn with no basis once per basis, a churn below 0 only as net "
            "revenue churn; a stated retention or churn over period_months, so set it to the period the document's "
            "figure covers, 1 for a monthly churn, 12 for an annual NRR, one call per period. Each percent, months or "
            "multiple row also says whether the stated figure is the computed one rounded half away from zero to the "
            "places it is typed with, which makes it consistent even past the tolerance (send it as text, those places "
            "as the document writes them). Flags name the likely cause of a mismatch (a run-rate called ARR, new "
            "customers in NRR, payback on revenue, new not net new ARR, an LTV or LTV/CAC on revenue, a Rule of 40 on "
            "gross margin, a magic number without its 4), a figure consistent by the tolerance alone, a movement and "
            "latest month that disagree, and three benchmark questions (payback by customer_segment, burn multiple 3x, "
            "monthly net revenue churn 2%), never errors. Every part is the founder's figure: never assume one.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator metrics_check --json` prints: "
            "every value, the exact fractions, and the labelled assumptions with their sources. When the result raises "
            "a flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(MarketSizingInput),
        name="equity_market_sizing",
        title="Market sizing (TAM, SAM and SOM bottom-up, with a cross-check and sensitivity)",
        description=(
            "A founder's market size worked exactly from their own segments (one to eight, numbered in order, no "
            "names). Per segment: value = price x 12 / price_period_months x units_per_customer x (take_rate_percent + "
            "second_line_percent)/100 (the annual revenue from one buying customer; second_line_percent is a second "
            "revenue line from the same buyer as a share of the main bill, kept whole, no cap; price_period_months "
            "left out is 12, a yearly price, and is flagged: send 1 for a monthly price); gross spend = customers x "
            "price x 12 / price_period_months x units_per_customer (before the take rate, the second line included); "
            "TAM = customers x value; SAM = customers x serviceable_percent/100 x value; SOM = obtainable_customers "
            "(preferred) or SAM customers x obtainable_percent/100, x value, or obtainable_units (the price's own "
            "unit, such as seats or licences, never fractional customers) x price x 12 / price_period_months x "
            "(take_rate_percent + second_line_percent)/100. A segment with only the customers to win leaves customers "
            "out (or gives it equal to them): its SOM is worked, its TAM and SAM are not (flagged no_market_count), "
            "and with them the TAM and SAM totals and the top-down comparison. Totals are sums (SOM only when every "
            "segment gives one). The path: SOM customers / customers_today and (SOM customers - customers_today) / "
            "som_years (or som_months / 12) a year, a straight line, no compound rate. Each top_down figure (amount x "
            "comparable_percent/100) is set beside the bottom-up TAM or SAM as a cross-check, never a verdict. "
            "stated_tam, stated_sam and stated_som come back consistent or a mismatch within tolerance_percent. Each "
            "sensitivity row works one field of one segment at the founder's own values, the rest at base, with the "
            "SOM range and swing and the exact value at which SOM reaches som_target (does_not_move first, for a field "
            "that is no factor of SOM; else met_without_it when the base SOM already reaches it) and the total reaches "
            "the first top-down figure. A unit price prints to the cent when exact, else with the places it needs "
            "($0.0075). Flags name a price period left out, a segment with no market count, double counting, a SOM "
            "given only as a share, no horizon, a SOM below the target and a target no row reaches, never errors. "
            "Every count, price, share and figure is the founder's: never assume or look one up.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator market_sizing --json` prints: "
            "every value, the exact fractions, and the labelled assumptions with their sources. When the result raises "
            "a flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(InstrumentCompareInput),
        name="equity_instrument_compare",
        title="Priced round now vs a convertible note now (side by side, never a pick)",
        description=(
            "A founder choosing between a priced round now (option A: priced_pre_money, any "
            "priced_target_pool_percent, priced_preference) and a convertible note now (option B, the same investment: "
            "note_valuation_cap, note_discount_percent, note_interest_rate_percent, note_compounding, "
            "note_months_to_conversion) for the same raise, from today's cap table by holder group (founder_shares, "
            "team_shares, unissued_pool_shares, existing_series, existing_instruments). Each next_rounds scenario "
            "(pre_money, investment, any target_pool_percent, preference) is the same for both: A prices it on A's "
            "shares, B's note converts in it at the lower of its cap price (cap / today's fully diluted shares) and "
            "discount price (round price x (1 - discount)), interest included unless paid in cash. Gives, A beside B "
            "with B - A: ownership by group right after today (B's note outstanding, no shares), after each next "
            "round, and each group's payout at each of exit_amounts after it through the exit waterfall with every "
            "series' preference honoured (converted shares take their round's series terms, a preference on the amount "
            "converted). A series' preference is the founder's terms, or standard (1x, non-participating) only when "
            "the founder says standard; an existing series gives its own preference_multiple and participation, and an "
            "existing note its compounding. Flags (the note on its cap or discount, a cap below today's price, "
            "interest converting or paid in cash, maturity not given or before conversion, a next round below A's "
            "price, A's price below an existing series', an existing MFN SAFE beside the note) never pick an option. "
            "With no next_rounds (the founder hopes this is the only round) it runs in mode no_next_round (flag "
            "no_next_round_given) and leaves note_months_to_conversion out: ownership right after today with the note "
            "unconverted and what it owes at each note_owed_months; the note at note_maturity_months, its repayment "
            "and, only with a note_maturity_conversion_valuation (over today's fully diluted shares) or "
            "note_maturity_conversion_price, its conversion and ownership then; each exit as a sale before any priced "
            "round, A through the waterfall and B's note paid its own change-of-control term first "
            "(note_change_of_control_multiple of the principal, or note_change_of_control_at_cap with "
            "note_months_to_exit). A sale with no such term, or with existing SAFEs or notes outstanding under B, "
            "gives B as not worked with note_refusal and its reason in words. Those terms are refused with a next "
            "round. The result opens with summary (ownership at each point and the founders' payout at each exit, "
            "copies of the full rows). Every term is the founder's: never assume one.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator instrument_compare --json` "
            "prints: every value, the exact fractions, and the labelled assumptions with their sources. When the "
            "result raises a flag, a text, What each flag means, follows it: each code in `flags` with the words the "
            "command line's report prints beside it. The last text, Check it yourself, gives the calculator's version, "
            "the command line that prints the same result and, when the browser playground's form takes these inputs, "
            "a link that opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(PoolPlanInput),
        name="equity_pool_plan",
        title="Option pool from a hiring plan vs the term sheet's pool (side by side, never a pick)",
        description=(
            "A founder's hiring plan to the next round set beside the pool a term sheet asks for "
            "(requested_pool_percent: the unissued pool after the round, created in the pre-money), from "
            "fully_diluted_shares, unissued_pool_shares, any founder_shares, pre_money and investment. Each of hires "
            "is {role, start_month, grant_shares or grant_percent} (a percent of the post-round fully diluted shares; "
            "every grant the same way, else refused: grants_mixed_units); hires starting on or before next_round_month "
            "count. t_plan is their grants G's share of the post-round shares: for shares, G·V/((V + I)(FD - U + G)) "
            "with a top-up (the plan's pool then holds exactly G), G·V/((V + I)·FD) when they fit in today's pool (no "
            "top-up, today's pool kept whole); for percents, their sum. Works the pool scenario's pre-money table at "
            "t_plan and at the requested percent: the price, new pool, who owns what (the founders too when "
            "founder_shares is given), the pool left at the next round and the effective pre-money, with requested - "
            "plan. Flags (the plan fits today's pool, the requested pool met by it, requested above or below the plan, "
            "hires after the next round left out, none before it) never say which pool to accept. No hire given is "
            "refused (no_hiring_plan_given). Every count, month and grant is the founder's: never assume one.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator pool_plan --json` prints: every "
            "value, the exact fractions, and the labelled assumptions with their sources. When the result raises a "
            "flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(RaisePipelineInput),
        name="equity_raise_pipeline",
        title="Raise pipeline: allocation left, expected term sheets, start-raising month (never whom to pitch)",
        description=(
            "A founder's round worked from their own figures: round_size (R), any lead_cheque (L), commitments (each "
            "{amount, kind}: kind soft or firm as the founder marks it, refused when missing: commitment_kind_missing) "
            "and pro_rata (existing investors' amounts). The allocation left is R - L - firm - pro rata; soft "
            "commitments are shown on their own, never counted. Flags: no_lead_cheque_given and no_pro_rata_given "
            "(none given, so none counted: ask the founder), oversubscribed (L + firm alone exceed R), "
            "pro_rata_exceeds_left (those fit, the pro rata does not), fully_allocated. stages, in order, each {name, "
            "investors (today, each counted once at the furthest stage reached), rate_percent (the founder's own rate "
            "to the next stage, from the last to a term sheet; refused when missing: stage_rate_missing), rate_basis "
            "own or benchmark (a benchmark needs benchmark_source)}, with term_sheets_wanted W: expected term sheets E "
            "= the sum of each stage's investors times the product of the rates from it on (an expectation from the "
            "founder's rates, not a forecast), targets needed = ceiling(W / the product of every rate), more targets "
            "needed = ceiling((W - E) / it), and per stage the count needed there. With runway (cash_on_hand, any "
            "cash_floor, phases as equity_runway_plan takes them, months_to_raise), the runway plan works the plan "
            "with no raise and gives start_raising_by (its runway less months_to_raise). Investors are never named: "
            "amounts and counts only. Every amount, count and rate is the founder's: never assume or look one up.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator raise_pipeline --json` prints: "
            "every value, the exact fractions, and the labelled assumptions with their sources. When the result raises "
            "a flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(CapTableCheckInput),
        name="equity_cap_table_check",
        title="Cap table check (totals, exact percents, authorised shares, instruments, departed holders)",
        description=(
            "A founder's cap table checked against itself, exactly. classes (one to 20, numbered in order, no names) "
            "each have a kind (common, preferred, options_granted, options_unissued for the unissued pool, warrants), "
            "shares (or left to their holder lines), any authorised_shares (common and preferred only) and "
            "stated_percent; holders (up to 100, numbered in order) each sit in share_class (1 is the first class) "
            "with shares, any stated_percent, and the founder and departed marks (a line with both counts in the "
            "founders' share, the path and the departed holders' share). A class's shares are its stated shares, else "
            "its holder lines' sum; a class giving both needs holder_lines, the founder's word on whether the lines "
            "are every holder of it (complete: checked against its shares) or only some (partial: the rest shown as in "
            "no line), never assumed. FD = every class added up (preferred one to one, warrants as exercised, the "
            "unissued pool included, SAFEs and notes left out); O = common + preferred. Each class and holder line "
            "comes back as shares/FD and, for stock, shares/O. Each stated_percent is checked against the basis "
            "stated_percent_basis names (fully_diluted or outstanding: required with any stated percent, never "
            "assumed), consistent when it is the computed share rounded half away from zero to the places it is typed "
            "with (send it as text, those places as the table writes them) or within tolerance_points (default 0); a "
            "column of stated percents (the classes', and the table line by line) is checked against 100% within half "
            "a unit in the last place of each; stated_fully_diluted_shares and a class's shares against its lines only "
            "when equal. Issued shares against authorised_shares per class, the options against option_plan_reserve, "
            "authorised common against FD. instruments (the round's SAFE and note terms) are listed with their amount; "
            "conversion_preview (pre_money, investment, any target_pool_percent and pool_timing, the founder's next "
            "round, never assumed) converts them through the round scenario and reads every line back after it. "
            "Departed holders' share of FD, the founders' share, and with planned_rounds (the dilution scenario's "
            "rounds) the founders' path: from today, or, with conversion_preview, from the founders' share after it, "
            "so planned_rounds are then the rounds AFTER the preview and must not repeat it (it would be counted "
            "twice). Flags (holder lines past their class's shares, percents that cannot sum to 100%, a figure "
            "consistent only by the tolerance, over authorised, authorised common below FD, unconverted instruments, "
            "departed holders' shares, a path from today without the instruments) are questions, some for the "
            "company's lawyer, never a ruling on legal validity. Every figure is the founder's: never assume one.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator cap_table_check --json` prints: "
            "every value, the exact fractions, and the labelled assumptions with their sources. When the result raises "
            "a flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(DilutionPathsInput),
        name="equity_dilution_paths",
        title="Dilution paths: up to four funding paths side by side (never a pick)",
        description=(
            "A founder's cap table today (founder_shares, team_shares, unissued_pool_shares, existing_series each with "
            "its own preference_multiple and participation, existing_instruments converting in each path's first "
            "priced round, a note with months_outstanding as of today and its compounding) followed through up to four "
            "paths, each {name, rounds, unconverted_instruments}. Each round gives pre_money or post_money (V = "
            "post_money - investment), investment, pool_percent with pool_definition (new_pool_share: the new pool's "
            "share after the round; unissued_pool_target: the whole unissued pool after it; never assumed), "
            "pool_timing (left out: read as pre_money, and said so), preference ({standard: true} only when the "
            "founder says standard, else preference_multiple and participation), its own instruments (each note with "
            "compounding), months_after_today and pool_granted_before_round. unconverted_instruments are {kind, "
            "amount, valuation_cap, discount_percent}, raised after the path's last priced round and never converted. "
            "Every path is sold at each of exit_values through the liquidation-preference waterfall (pool_at_exit "
            "as_common or left_out; left out: read as as_common, and said so): the cash each path raises, the "
            "founders' ownership after every round and every group's take-home, each with its difference from path 1. "
            'A path whose final ownership hangs on a SAFE or note no priced round converts reads "not computed: set at '
            'the next priced round". No exit is weighted by a chance, and flags never pick a path. Never assume a '
            "term.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator dilution_paths --json` prints: "
            "every value, the exact fractions, and the labelled assumptions with their sources. When the result raises "
            "a flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(TermSheetCompareInput),
        name="equity_term_sheet_compare",
        title="Priced term sheets compared (side by side, never a ranking)",
        description=(
            "One to four priced term sheets (sheets, numbered in the founder's order and never reordered) worked side "
            "by side on one cap table: founder_shares, team_common_shares, granted_option_shares and "
            "unissued_pool_shares (each required, 0 for none), existing_series (the waterfall's classes, each with its "
            "own preference_multiple and participation) and existing_instruments (SAFEs and notes converting in every "
            "sheet's round; a note gives its compounding). Each sheet gives exactly one of pre_money and post_money (V "
            "= post_money - investment, exactly), investment, preference (standard only when the sheet says 1x "
            "non-participating, else preference_multiple and participation), any target_pool_percent with its "
            "pool_timing (pre_money or post_money, never assumed) and, with granted options, target_pool_basis "
            "(unissued or unissued_and_granted), and any stated_price_per_share as text with the sheet's places. Each "
            "round is the round scenario's and each exit the waterfall's: the price per share, the effective pre-money "
            "(FD - U)·p, what the pre-money buys, who owns what by holder group, and at each of exit_amounts each "
            "group's payout and each class's converts. pool_at_exit (as_common or left_out) and, with granted options, "
            "granted_options_at_exit (exercised or left_out) are never assumed: a missing one is refused. Differences "
            "only against reference_sheet; payouts compared only between sheets raising the same amount "
            "(amounts_differ). Flags (one sheet only, amounts differ, different pools paid at an exit, the pool "
            "shuffle, conversions, a stated price that does not match, a rank not given beside an existing series, a "
            "down round) never rank the sheets or say which to sign. Control terms are no input.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator term_sheet_compare --json` "
            "prints: every value, the exact fractions, and the labelled assumptions with their sources. When the "
            "result raises a flag, a text, What each flag means, follows it: each code in `flags` with the words the "
            "command line's report prints beside it. The last text, Check it yourself, gives the calculator's version, "
            "the command line that prints the same result and, when the browser playground's form takes these inputs, "
            "a link that opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(FounderSplitInput),
        name="equity_founder_split",
        title="Founder split: whole shares, fully diluted with a reserve, vesting, a departure (never a pick)",
        description=(
            "The founders' own split worked exactly. founders (one to 10, numbered in order; role is a label, never a "
            "name) each give exactly one of percent (of the founder stock; the percents add up to exactly 100, else "
            "refused: percents_do_not_add_to_100), weight (points, normalised: share = points / points in all) or "
            "shares (a share count; every founder the same way, else refused: split_modes_mixed), and their own "
            "vesting terms: vesting_months, cliff_months, start_offset_months (months from the split; negative = "
            "vesting began before it), acceleration (none, single_trigger, double_trigger) with acceleration_percent "
            "(of the unvested shares when it fires, never of the whole grant), or fully_vested. With percents or "
            "points give founder_shares (N) or fully_diluted_shares (FD); with share counts neither (their sum is N). "
            "The option-pool reserve is reserve_percent_of_fully_diluted (a percent of FD, never of the founder stock) "
            "or reserve_shares, required with FD (reserve_missing). Whole shares by largest remainder, ties to the "
            "founder listed first (flagged); each founder's share of the founder stock and of FD; the equal split (1/n "
            "of N for the n founders with a share above 0, N/n exact shares) as an arithmetic baseline, never a "
            "recommendation. as_of_month, change_of_control_month and departure_month are months from the split, one "
            "clock: vesting at the month asked about uses the vesting scenario's schedule on each founder's own clock, "
            "no term ever filled in (a missing one is flagged and its figure not worked); a departure "
            "(departed_founder with departure_month) keeps what has vested, returns the rest to the company (never to "
            "another founder) and shows the percents after it held (FD unchanged) and cancelled (FD less the returned "
            "shares), neither the result. A departed double trigger at or after the change of control needs "
            "departure_counts_as_trigger (true or false), the founders' answer from the stock agreement "
            "(departure_trigger_missing otherwise). No factor (role, time, capital, idea) is scored. Every figure and "
            "term is the founders': never assume one.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator founder_split --json` prints: "
            "every value, the exact fractions, and the labelled assumptions with their sources. When the result raises "
            "a flag, a text, What each flag means, follows it: each code in `flags` with the words the command line's "
            "report prints beside it. The last text, Check it yourself, gives the calculator's version, the command "
            "line that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(AcquisitionProceedsInput),
        name="equity_acquisition_proceeds",
        title="Acquisition proceeds (who takes home what from an LOI)",
        description=(
            "What each holder group takes home from an acquisition LOI, from the founder's own terms and cap table. "
            "headline_price (H, escrow included, read as the price before debt_repaid_at_close comes off: an LOI price "
            "already net of debt goes in with the debt 0), transaction_fees, escrow_amount (X; with escrow_allocation "
            "contingent_consideration or pro_rata_withheld, the founder's word from the charter and the merger "
            "agreement, refused when missing: escrow_allocation_missing), earn_out_max (E, with earn_out_basis "
            "on_top_of_price or inside_price, and the founder's own part as earn_out_partial_percent or "
            "earn_out_partial_amount, never picked), carve_out_amount (with carve_out_source from_price or on_top). "
            "Closing cash N = H - debt - fees - carve-out from the price - earn-out inside the price - X. The "
            "founders, the other common, each of series (the waterfall's preferred classes, each stating "
            "preference_multiple and participation, and rank when two or more) and each of options ({shares, "
            "strike_price} lines cashed out at the spread, the strikes added back) are paid at close, with the escrow "
            "released, at the founder's part and at most, each point the waterfall re-applied to everything paid by "
            "then (NVCA model charter, Allocation of Escrow and Contingent Consideration); under pro_rata_withheld the "
            "at-close payouts are the escrow-released ones times N/(N + X). The other convention's at-close payouts "
            "and, for a carve-out from the price, what it costs each holder are shown too. outstanding_safes_and_notes "
            "above 0 is refused (safes_or_notes_outstanding), as are deductions above the price. The result opens with "
            "summary. Flags never say whether to sign, and nothing estimates whether an earn-out will be earned. Every "
            "term is the founder's: never assume one.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator acquisition_proceeds --json` "
            "prints: every value, the exact fractions, and the labelled assumptions with their sources. When the "
            "result raises a flag, a text, What each flag means, follows it: each code in `flags` with the words the "
            "command line's report prints beside it. The last text, Check it yourself, gives the calculator's version, "
            "the command line that prints the same result and, when the browser playground's form takes these inputs, "
            "a link that opens its tab with them. An input with no answer comes back as a tool error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(OptionGrantCheckInput),
        name="equity_option_grant_check",
        title="Option grant check (each grant beside the valuation in effect; never a ruling)",
        description=(
            "Each option or restricted stock grant set beside the valuation in effect at its grant date, from the "
            "founder's own dates and figures; dates as YYYY-MM-DD, money as strings. valuations ({effective_date, "
            "value_per_share, label}: the value per common share as the valuation states it, never estimated; two "
            "on one date are refused), priced_rounds ({closing_date, label}) and grants ({grant_date, holder_label"
            " (a label, never a name), shares, exercise_price (for restricted stock, the price paid per share), "
            "kind (option, restricted_stock or early_exercised_option), vesting_start (shown, in no figure; "
            "refused more than 120 months from the grant date)}). For each grant: the valuation in effect, the "
            "latest dated on or before the grant date (none: no_valuation_before_grant); its age in days and whole"
            " calendar months; the date 12 calendar months after it, a grant after that date flagged "
            'valuation_older_than_12_months (26 CFR 1.409A-1(b)(5)(iv)(B)(2): "no more than 12 months before the '
            "relevant transaction\"), one on it not; each priced round closed after the valuation's date and on or "
            "before the grant (priced_round_after_valuation: ask the valuation provider and counsel whether it is "
            "a material event, never said either way); and the price less the value per share (exact: every "
            "price is shown to 6 places, or to every place it is typed with when that is more), below 0 flagged "
            "exercise_price_below_valuation for an option or early-exercised option (26 CFR "
            '1.409A-1(b)(5)(i)(A)(1): "exercise price may never be less than the fair market value of the '
            'underlying stock") or purchase_price_below_valuation for restricted stock. Totals: grants and grants '
            "flagged per kind and in all. A negative price and a date outside 1900 to 2199 are refused. No flag, "
            "and no absence of one, says a grant meets section 409A or a safe harbor, and nothing estimates a fair"
            " market value. Every date and figure is the founder's: never assume one.\n\nReturns the exact result as"
            " JSON text, the same text `equity_calculator option_grant_check --json` prints: every value, the "
            "exact fractions, and the labelled assumptions with their sources. When the result raises a flag, a "
            "text, What each flag means, follows it: each code in `flags` with the words the command line's report"
            " prints beside it. The last text, Check it yourself, gives the calculator's version, the command line"
            " that prints the same result and, when the browser playground's form takes these inputs, a link that "
            "opens its tab with them. An input with no answer comes back as a tool error that says why.\n\nSend a "
            'number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON number '
            "with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )
    server.add_tool(
        _scenario_tool(BoardCheckInput),
        name="equity_board_check",
        title="Board check (each seat against its threshold, the quorum and votes; never a ruling)",
        description=(
            "A board after a round, from the founder's own voting agreement, charter or bylaws and cap table; "
            "share counts as whole numbers, a percent as a string. board_size (the total number of directors); "
            "seats ({label, designated_by (a holder group's label, or the agreement's own words), "
            "threshold_shares with threshold_class (one class, or a list of the classes the threshold counts, their "
            "shares added up), or threshold_percent (of the outstanding capital stock on an as-converted basis; over "
            "100 refused), never both}; at most board_size); holdings ({label, shares_by_class ({share_class, "
            "shares}), as_converted_shares}: each holder group after the round, as the cap table states it); "
            "outstanding_as_converted_shares (as the cap table states it; a percent threshold without it is refused, "
            "and the groups given are never added up in its place); quorum_override (a quorum the charter or bylaws "
            "set, in directors; more than board_size refused). For each seat with a threshold: the designating "
            "group's holding (its shares of the class or classes, or its as-converted total), the threshold in "
            "whole shares (a percent turned into the fewest whole shares at or above it) and the holding less the "
            "threshold, below 0 flagged below_threshold (ask counsel what the voting agreement says happens to this "
            "seat). The board under 8 Del. C. § 141(b): "
            "the quorum, a majority of the total number of directors; the floor no bylaw quorum may go below, a "
            "third rounded up to whole directors (unverified); a quorum given below a majority flagged "
            "quorum_below_majority, below the floor quorum_below_floor; the votes a majority of the directors "
            "present needs, for each number present from the quorum to the whole board; and under § 141(f) the "
            "consents board action without a meeting needs, every director (unverified). Also the seats per "
            "designator and the seats the agreement does not name. Negative shares are refused. No figure or flag "
            "says a seat, a vote, a quorum or a consent is valid, and nothing says how to vote. Every figure is "
            "the founder's: never assume one.\n\n"
            "Returns the exact result as JSON text, the same text `equity_calculator board_check --json` prints: "
            "every value, the exact fractions, and the labelled assumptions with their sources. When the result "
            "raises a flag, a text, What each flag means, follows it: each code in `flags` with the words the "
            "command line's report prints beside it. The last text, Check it yourself, gives the calculator's "
            "version, the command line that prints the same result and, when the browser playground's form takes "
            "these inputs, a link that opens its tab with them. An input with no answer comes back as a tool "
            "error that says why.\n\n"
            'Send a number with more than 15 significant digits as a JSON string ("1234567.891234567"): a JSON '
            "number with a decimal point reaches the calculator as a binary float, which keeps about 15 digits."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
        structured_output=False,
    )


def build_server(output_dir: Path | None = None) -> FastMCP:
    """The server: one read-only tool per scenario, plus ``equity_workbook`` when ``output_dir`` is given."""
    # That warning is about the SDK, not this server, and would print on every start: silence it, and only it.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=_LIFESPAN_WARNING, category=_settings_warning())
        server = FastMCP(_SERVER_NAME, instructions=_INSTRUCTIONS, log_level="WARNING")
    _add_scenario_tools(server)

    if output_dir is not None:
        folder = _output_folder(output_dir)
        server.add_tool(
            _workbook_tool(folder),
            name="equity_workbook",
            title="Write a scenario's Excel workbook",
            description=(
                f"Works out any scenario and writes its formatted Excel workbook (real formulas, number formats) "
                f"as a NEW file in the server's output folder, {folder}. The workbook is written ONLY inside that "
                f"folder (while saving, the Excel library also writes and deletes a short-lived file in the system's "
                f"temporary folder): `file_name` must be a bare name ending in .xlsx (no folder, no '..', no leading "
                f"dot, no control, format or surrogate character), and a name that would land outside the folder, an "
                f"existing file, a link or an answer too large for a workbook is refused. `inputs` is any "
                f'scenario\'s input with its `scenario` tag set ("investor", "employee", "pool", "round", "dilution", '
                f'"vesting", "waterfall", "deal_check", "runway_plan", "metrics_check", "market_sizing", '
                f'"instrument_compare", "pool_plan", "raise_pipeline", "cap_table_check", "dilution_paths", '
                f'"term_sheet_compare", "founder_split", "acquisition_proceeds", "option_grant_check" or '
                f'"board_check"). Returns the path written. {_DIGITS_ADVICE}'
            ),
            annotations=ToolAnnotations(
                readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False
            ),
            structured_output=False,
        )

    return server


def serve(output_dir: Path | None = None) -> None:
    """Serve over stdio until the client closes it: what ``equity_calculator mcp`` and ``equity_calculator_mcp`` run.

    It starts its own event loop, so it is called outside one.
    """
    build_server(output_dir).run("stdio")


def main(argv: Sequence[str] | None = None) -> None:
    """Entry point for ``equity_calculator_mcp``."""
    parser = argparse.ArgumentParser(prog=_PROG, description="The equity calculator as an MCP server over stdio.")
    server_arguments(parser)
    args = parser.parse_args(argv)
    serve(args.output_dir)


if __name__ == "__main__":
    main()
