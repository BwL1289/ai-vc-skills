"""The equity calculator: should we trade stock, and what does a round do to the cap table?

Built from the ``equity_equation`` script this repository first held (``src/equity_equation/``, now in its git history)
and the essay it implements, Paul Graham's "The Equity Equation" (July 2007). Every number is exact (``Fraction``
inside, ``Decimal`` in and out); the input and result models live in ``equity_calculator.schemas.equity`` and the
``equity_calculator.schemas.equity_*`` modules it re-exports (``equity_common``, ``equity_pool``, ``equity_round``,
``equity_dilution``, ``equity_vesting``, ``equity_waterfall``, ``equity_deal_check``, ``equity_runway_plan``,
``equity_metrics_check``, ``equity_market_sizing``, ``equity_instrument_compare``, ``equity_pool_plan``,
``equity_raise_pipeline``, ``equity_cap_table_check``, ``equity_dilution_paths``, ``equity_term_sheet_compare``,
``equity_founder_split``, ``equity_acquisition_proceeds``, ``equity_option_grant_check``,
``equity_board_check``).

  - ``exact``       — exact arithmetic, display rounding, the money split that adds up to the cent;
  - ``equation``    — PG's test, R = (1 - n)·m, and its inverse for a hire, n = (i - 1)/i;
  - ``assumptions`` — the labelled assumptions every result carries, each with its source;
  - ``investor``    — the investor test (sell n of the company for a deal that multiplies the outcome by m?);
  - ``employee``    — the employee test (the most a hire is worth) and PG's rule-of-thumb offer;
  - ``pool``        — the option-pool shuffle, the pool counted pre-money and post-money;
  - ``errors``      — the named errors ``compute`` raises on an accepted input with no answer;
  - ``interest``    — a convertible note's interest (simple, annual or monthly, months or dates, day count);
  - ``convertibles`` — a priced round's price and which SAFEs and notes take their cap (``settle``);
  - ``round``       — a priced round with post-money SAFEs and notes: each conversion and the cap table after;
  - ``assumptions_round`` — the round's labelled assumptions, the YC SAFE rules quoted word for word;
  - ``dilution``    — one holder's stake through a series of rounds, h_k = h_{k-1}·(1 - n_k - p_k);
  - ``vesting``     — a grant vesting by month (cliff, termination, single- or double-trigger acceleration);
  - ``assumptions_holder`` — the labelled assumptions of dilution and vesting;
  - ``waterfall``   — an exit waterfall: preferences by rank, then each class's convert-or-stay best response;
  - ``assumptions_waterfall`` — the waterfall's labelled assumptions (all marked unverified);
  - ``deal_check``  — a fundraising ask checked against itself: valuation, ownership after the round, runway, checks;
  - ``assumptions_deal_check`` — the deal check's labelled assumptions (post = pre + raise from YC, the rest
    unverified);
  - ``funds``       — a raise's use-of-funds lines worked and checked, shared by the deal check and the runway plan;
  - ``runway_plan`` — how long each raise lasts on a phased plan and its cases, milestones, the smallest raise;
  - ``assumptions_runway_plan`` — the runway plan's labelled assumptions (the YC seed guide's milestone and band,
    the rest unverified);
  - ``metrics_check`` — traction metrics worked from their parts: ARR, retention, churn, CAC, payback, burn multiple;
  - ``assumptions_metrics_check`` — the metrics check's labelled assumptions (a16z, Bessemer, Sacks and Skok quoted,
    the rest unverified);
  - ``market_sizing`` — a market built bottom-up: TAM, SAM and SOM per segment, a top-down cross-check, the checks,
    each sensitivity row and its exact break-even value;
  - ``assumptions_market_sizing`` — the market size's labelled assumptions (two YC pages quoted, the rest unverified);
  - ``holder_groups`` — a cap table by holder group with exact, often fractional, shares: a round priced and settled
    on it, preferred classes on a new series' terms, and each group's exact payout at an exit, through the round and
    waterfall code;
  - ``instrument_compare`` — a priced round now beside a convertible note now: ownership after today and after each
    next round, and each exit's payouts, with B - A, worked through the round and waterfall code;
  - ``assumptions_instrument_compare`` — the comparison's labelled assumptions (the round's and the waterfall's rows
    reused, its own unverified);
  - ``pool_plan``   — the pool a hiring plan needs to the next round beside a term sheet's requested pool, both
    worked through the pool code, with requested - plan;
  - ``assumptions_pool_plan`` — the pool plan's labelled assumptions (the pool's rows reused, its own unverified);
  - ``raise_pipeline`` — a founder's round: the allocation left, the term sheets their funnel is expected to give,
    the targets needed, and the start-raising month from the runway plan;
  - ``assumptions_raise_pipeline`` — the pipeline's labelled assumptions (its own unverified, the runway plan's
    reused);
  - ``cap_table_check`` — a founder's cap table checked against itself: totals, each line's exact share, the stated
    percents, authorised shares, the instruments outstanding, departed holders, and a conversion preview and the
    founders' path through the round and dilution code;
  - ``assumptions_cap_table_check`` — the cap table check's labelled assumptions (Altman's fully diluted measure,
    the rest unverified or a question for the company's lawyer);
  - ``dilution_paths`` — up to four funding paths side by side: the cash each raises, the founders' ownership after
    each round and every group's take-home at each exit, through the round and waterfall code;
  - ``assumptions_dilution_paths`` — the paths' labelled assumptions (the round's and the waterfall's rows reused,
    the paths' own unverified);
  - ``term_sheet_compare`` — one to four priced term sheets on one cap table side by side: price, effective pre-money,
    who owns what and who gets what at each exit, through the round and waterfall code, never ranked;
  - ``term_sheet_groups`` — a term sheet comparison's cap table by its own holder groups: its preferred classes and
    one exit's exact split;
  - ``assumptions_term_sheet_compare`` — the comparison's labelled assumptions (deal_check's post-money rows quoted,
    the round's and the waterfall's reused, its own unverified);
  - ``founder_split`` — the founders' own split of founder stock: whole shares by largest remainder, the fully diluted
    share with a reserve, vesting at a month, a departure, the equal split as a baseline;
  - ``assumptions_founder_split`` — the split's labelled assumptions (Altman's fully diluted measure, the vesting
    scenario's acceleration rows reused, the rest unverified);
  - ``acquisition_proceeds`` — what each holder group takes home from an acquisition LOI at close, with the escrow
    released, at the founder's part of the earn-out and at most, under the charter's escrow convention, option lines
    cashed out at the spread;
  - ``assumptions_acquisition_proceeds`` — the acquisition's labelled assumptions (the NVCA model charter's escrow
    conventions and one merger agreement's option cash-out quoted, the waterfall's rows reused, the rest unverified);
  - ``option_grant_check`` — each option or restricted stock grant set beside the valuation in effect at its grant
    date: the valuation's age in days and whole months, the priced rounds since, the price less the value, flags;
  - ``assumptions_option_grant_check`` — the grant check's labelled assumptions (26 CFR 1.409A-1 quoted for the 12
    months and the exercise price, the rest unverified or a question for counsel);
  - ``board_check`` — a board after a round: each seat's designating group against its threshold, the seats per
    designator, the quorum and its floor, the votes a majority of those present needs, the consents without a meeting;
  - ``assumptions_board_check`` — the board check's labelled assumptions (8 Del. C. § 141(b) and the opening of
    § 141(f) quoted, the NVCA model voting agreement's threshold forms in short phrases, the rest unverified);
  - ``scenarios``   — ``compute``: any scenario's input to its result;
  - ``result_range`` — the size limit on an answer: no value a spreadsheet cell cannot hold reaches a workbook;
  - ``sheet_parts`` — ``Line`` and ``Sheet``, the parts every report is built from;
  - ``layout``      — ``sheet_for``: any result's report (lines, units, how each is computed) for text and workbook;
  - ``layout_pg``   — the report lines of the investor and employee tests;
  - ``layout_pool`` — the report lines of the option-pool shuffle;
  - ``layout_round`` — the report lines of the round (the Convertibles sheet);
  - ``layout_dilution`` — the report lines of dilution through rounds (the Dilution sheet);
  - ``layout_vesting`` — the report lines of a grant's vesting (the Vesting sheet);
  - ``layout_waterfall`` — the report lines of an exit waterfall (the Waterfall sheet);
  - ``layout_deal_check`` — the report lines of a deal check (the Deal check sheet);
  - ``layout_runway_plan`` — the report lines of a runway plan (the Runway plan sheet);
  - ``layout_metrics_check`` — the report lines of a metrics check (the Metrics check sheet);
  - ``layout_market_sizing`` — the report lines of a market size (the Market sizing sheet);
  - ``layout_instrument_compare`` — the report lines of the comparison (the Priced vs note sheet);
  - ``layout_pool_plan`` — the report lines of a pool plan (the Pool plan sheet);
  - ``layout_raise_pipeline`` — the report lines of a raise pipeline (the Raise pipeline sheet);
  - ``layout_cap_table_check`` — the report lines of a cap table check (the Cap table check sheet);
  - ``layout_dilution_paths`` — the report lines of funding paths side by side (the Dilution paths sheet);
  - ``layout_term_sheet_compare`` — the report lines of term sheets side by side (the Term sheets sheet);
  - ``layout_founder_split`` — the report lines of a founder split (the Founder split sheet);
  - ``layout_acquisition_proceeds`` — the report lines of an acquisition LOI's proceeds (the Acquisition proceeds
    sheet);
  - ``layout_option_grant_check`` — the report lines of an option grant check (the Option grant check sheet);
  - ``layout_board_check`` — the report lines of a board check (the Board check sheet);
  - ``text``        — the CLI's printed report;
  - ``workbook``    — the formatted Excel workbook (real formulas, number formats, verdict colours);
  - ``cli_numbers`` — the CLI's number readers (amounts, percents, whole counts, customers, investors, the workbook
    path);
  - ``cli_arguments`` — each scenario's CLI flags;
  - ``cli_instruments`` — the repeated-flag readers: ``--safe``, ``--note``, ``--round``, ``--class``, ``--phase``,
    ``--raise``, the use-of-funds lines, ``--segment``, ``--top-down``, ``--sensitivity``, ``--priced-preference``,
    ``--next-round``, ``--hire``, ``--commitment``, ``--stage``, ``--share-class``, ``--holder`` and ``--preview``;
  - ``cli_runway_plan`` — a runway plan's flags gathered into its cases and raises, and where each came from;
  - ``cli_raise_pipeline`` — a raise pipeline's cash and burn flags gathered into its runway;
  - ``cli_dilution_paths`` — a dilution path's flags (``--path``, ``--path-round``, ``--path-safe``, ``--path-note``)
    gathered into its nested paths, and where each came from;
  - ``cli_term_sheet_compare`` — a term sheet comparison's flags and ``--sheet``'s terms;
  - ``cli_founder_split`` — a founder split's flags and ``--founder``'s terms;
  - ``cli_acquisition_proceeds`` — an acquisition LOI's flags and ``--option``'s terms (``--series`` is ``--class``'s);
  - ``cli_option_grant_check`` — an option grant check's ``--valuation``, ``--priced-round`` and ``--grant``;
  - ``cli_board_check`` — a board check's ``--board-size``, ``--seat``, ``--holder-group`` and optional totals;
  - ``__main__``    — the CLI, ``equity_calculator investor|employee|pool|round|dilution|vesting|waterfall|deal_check|
    runway_plan|metrics_check|market_sizing|instrument_compare|pool_plan|raise_pipeline|cap_table_check|
    dilution_paths|term_sheet_compare|founder_split|acquisition_proceeds|option_grant_check|board_check
    [--json] [--xlsx PATH]``, and
    ``equity_calculator mcp``, which starts the MCP server;
  - ``mcp_server``  — the MCP server, ``equity_calculator mcp [--output-dir DIR]`` or
    ``equity_calculator_mcp [--output-dir DIR]``: one tool per scenario over stdio.

Nothing here reads the network or a database; it is pure arithmetic plus the workbook writes: the CLI's ``--xlsx``
file and the MCP server's ``equity_workbook`` tool, which makes files only inside its ``--output-dir`` folder.
While saving, the Excel library also writes and deletes a short-lived file in the system's temporary folder
(``TMPDIR`` if set), so that folder must be writable. ``mcp_server`` says what the MCP SDK under the server reads
from the environment.
"""

# The package's version, the same as pyproject.toml's (a test checks it): ``equity_calculator --version`` prints it, and
# each MCP tool's Check it yourself text names it, so a founder can run the command with the version that worked it.
__version__ = "0.7.0"
