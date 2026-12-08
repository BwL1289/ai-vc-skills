# Equity calculator

<!-- mcp-name: io.github.BwL1289/equity-calculator -->

<p>
  <a href="https://github.com/BwL1289/founder-deal-skills/blob/main/equity_calculator/LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-3fb950"></a>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-3776ab">
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757">
  <img alt="MCP server" src="https://img.shields.io/badge/MCP-server-6e7681">
</p>

The first of the [Founder Deal Skills](https://github.com/BwL1289/founder-deal-skills#readme).

Should we trade stock for this, and what does a round do to the cap table? Twenty-one scenarios, worked with exact
arithmetic, printed as a report, as JSON, or as a formatted Excel workbook with live formulas. It comes three ways: a
command, `equity_calculator`; an MCP server, `equity_calculator mcp` (also its own command, `equity_calculator_mcp`),
that gives an AI assistant one tool per scenario; and a Python package, `equity_calculator`. An agent skill in
[`skills/equity-calculator/`](https://github.com/BwL1289/founder-deal-skills/blob/main/skills/equity-calculator/SKILL.md),
at the repository root, tells an assistant when and how to use it. The twenty-nine founder skills in the root README's
[skills table](https://github.com/BwL1289/founder-deal-skills#skills), twenty of them in preview, take every figure they work
out from these scenarios; thirteen were built around one:
`deal_check` for `vc-deal-math`, `runway_plan` for `vc-round-sizing`, `metrics_check` for `vc-metrics-readiness`,
`market_sizing` for `vc-market-sizing`, `pool_plan` for `vc-option-pool-plan`, `raise_pipeline` for `vc-raise-plan`,
`cap_table_check` for `vc-cap-table-check`, `dilution_paths` for `vc-dilution-scenarios`, `term_sheet_compare` for
`vc-term-sheet-compare`, `founder_split` for `vc-founder-split`, `acquisition_proceeds` for
`vc-acquisition-loi-review`, `option_grant_check` for `vc-option-grant-hygiene` and `board_check` for
`vc-board-after-round`.

Built from the original `equity_equation` script this repository started with (it is in the git history, at
[`src/equity_equation/` in commit 8748071](https://github.com/BwL1289/founder-deal-skills/tree/87480719db0871c6b467a16437919d1df84055ed/src/equity_equation))
and the essay it implements. That script's own TODO
list asked for Pydantic models and cell formatting (percent, numbers); both are here, along with the employee formula
and the option-pool shuffle.

| Scenario               | The question it answers                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `investor`             | An investor wants n of the company. Is the deal worth it, given what it does to the company's average outcome?                                                                                                                                                                                                                                                                                                                                                                                                                |
| `employee`             | How much of the company is a hire worth at most, and what would Paul Graham's rule of thumb offer?                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `pool`                 | A priced round asks for a bigger option pool. What is the real price per share, how many new shares are made, and who owns what afterwards?                                                                                                                                                                                                                                                                                                                                                                                   |
| `round`                | A priced round converts post-money SAFEs and convertible notes. At what price does each convert, what is the round price, and who owns what afterwards?                                                                                                                                                                                                                                                                                                                                                                       |
| `dilution`             | A holder owns h of the company. What is left after a series of rounds, each selling a stake and adding a pool?                                                                                                                                                                                                                                                                                                                                                                                                                |
| `vesting`              | How much of a grant has vested at a given month, with a cliff, a termination and acceleration, and what is it worth above the strike?                                                                                                                                                                                                                                                                                                                                                                                         |
| `waterfall`            | A company is sold. Who gets what, with preferences paid by rank and each preferred class choosing to convert or not?                                                                                                                                                                                                                                                                                                                                                                                                          |
| `deal_check`           | A founder's raise as a VC will read it: do the valuation, percent sold, ownership after the round and runway the deck states agree with the arithmetic?                                                                                                                                                                                                                                                                                                                                                                       |
| `runway_plan`          | How long does each raise last on a founder's phased plan and a downside, which milestones does it reach with time to raise the next round, and how much is needed to get there?                                                                                                                                                                                                                                                                                                                                               |
| `metrics_check`        | A founder's traction metrics as a VC will recompute them: do the ARR, retention, churn, CAC payback, burn multiple, LTV, Rule of 40 and magic number the deck states agree with their parts?                                                                                                                                                                                                                                                                                                                                  |
| `market_sizing`        | A founder's market built bottom-up: TAM, SAM and SOM from customers and price, the deck's figures checked, a top-down cross-check, and which assumption moves it most?                                                                                                                                                                                                                                                                                                                                                        |
| `instrument_compare`   | A founder choosing between a priced round now and a convertible note now: who owns what after today and after each next round (or, with none, the note at its maturity), and who gets what at each exit, A beside B with B - A, never a pick?                                                                                                                                                                                                                                                                                 |
| `pool_plan`            | A term sheet asks for an option pool. How big a pool does the founder's hiring plan to the next round need, and what does each pool do to the price, the effective pre-money and who owns what, side by side, never a pick?                                                                                                                                                                                                                                                                                                   |
| `raise_pipeline`       | A founder planning a raise: how much of the round is left after the lead, the firm commitments and pro rata, how many term sheets the funnel is expected to give on the founder's own rates, and when to start raising?                                                                                                                                                                                                                                                                                                       |
| `cap_table_check`      | A founder's cap table as an investor's counsel will tie it out: do the classes add up to the fully diluted shares, does each stated percent match its shares, is any class past its authorised shares, which SAFEs and notes are still outstanding, and how much do departed holders hold? It never rules on legal validity.                                                                                                                                                                                                  |
| `dilution_paths`       | Up to four funding paths side by side from a founder's own cap table: the cash each raises, the founders' ownership after every priced round and every holder's take-home at each exit through the preference waterfall. A SAFE no priced round converts is not computed; it never picks a path.                                                                                                                                                                                                                              |
| `term_sheet_compare`   | One to four priced term sheets on one cap table: what does each do to the price per share, the effective pre-money, who owns what after the round and who gets what at each exit, side by side, in the founder's order and never ranked?                                                                                                                                                                                                                                                                                      |
| `founder_split`        | Co-founders' own split of founder stock, from their percents, points or share counts: each founder's whole shares, their share of the founder stock and of the fully diluted shares with the option-pool reserve, vesting at a month on each founder's own terms, and what returns to the company if one leaves, shown two ways, beside the equal split as an arithmetic baseline. It never picks a split.                                                                                                                    |
| `acquisition_proceeds` | An acquisition LOI from the founder's own terms and cap table: what each holder group (the founders, the other common, each preferred series, each option line) takes home at close, with the escrow released, at the founder's own expected part of the earn-out and at most, under the escrow convention the charter states, with the other convention's at-close figures and what a carve-out from the price costs each holder. It never says whether to sign.                                                             |
| `option_grant_check`   | Each option or restricted stock grant from the founder's own records, set beside the valuation in effect at its grant date: that valuation's age in days and whole calendar months, the date 12 calendar months after it, the priced rounds closed since and the price less the value per share, with flags that are questions for counsel, never a ruling on section 409A.                                                                                                                                                   |
| `board_check`          | A board after a round from the founder's own voting agreement, charter and cap table: each seat's designating group's holding set against its ownership threshold (shares of a named class or classes, or a percent of the outstanding capital stock on an as-converted basis as the cap table states it), in whole shares, and the board's quorum, the floor for a bylaw quorum, the votes a majority of those present needs and the consents for action without a meeting under 8 Del. C. § 141(b) and (f); flags that are questions for counsel, never a ruling. |

## Install

As a Python package from [PyPI](https://pypi.org/project/equity_calculator/), Python 3.12 or later, the MCP server
included:

```
pip install equity_calculator
```

As a Claude Code plugin (every skill and the MCP server), in another client, or from a clone: the repository's
[install guide](https://github.com/BwL1289/founder-deal-skills/blob/main/docs/install.md) has the steps for each.

Every install includes the MCP server and the MCP SDK it runs on (`mcp`, a dependency), so `equity_calculator mcp`
works with no extra named; the `mcp` extra is kept, empty, so install lines that name it (`equity_calculator[mcp]`)
still work. The `dev` extra adds the test tools. A scenario never loads the MCP SDK: the command and the library need only
Pydantic and openpyxl.

## Quick start

```
equity_calculator investor --equity-percent 7 --outcome-multiplier 1.10
Investor test (Paul Graham, "The Equity Equation"): is the stake worth what the deal adds?
  Line                          Value  How it is computed
  Equity sold (n)             7.0000%  given
  Outcome multiplier (m)    1.100000x  given
  Value ratio R             1.023000x  (1 - n)·m: what the holders keep vs. before
  Break-even multiplier m*  1.075269x  1/(1 - n)
  Break-even growth g*        7.5269%  n/(1 - n) = m* - 1
  Verdict                      accept  accept: R > 1; break_even: R = 1; reject: R < 1
Assumptions:
  - outcome_multiplier = the deal's whole effect: m is the deal's whole effect on the company's average outcome, the investor's cash included; a round that adds only its cash at a fair price has m = (V + I)/V = 1/(1 - n) and breaks even. Source: Paul Graham, "The Equity Equation", paulgraham.com/equity.html (July 2007): "improves your average outcome enough that the (100 - n)% you have left is worth more than the whole company was before".
  - break_even_verdict = R = 1 is break even, not accept: Accept needs R > 1 strictly; R exactly 1 is its own verdict. Source: Paul Graham, "The Equity Equation", paulgraham.com/equity.html (July 2007): "if the company merely breaks even on the deal, there's no reason to do it" (said of hires; the same test).
```

Add `--json` for the whole result as JSON (every number as its exact fraction and its rounded value) or
`--xlsx investor.xlsx` to write the workbook as well. `equity_calculator --help` lists the scenarios and
`equity_calculator <scenario> --help` their flags; [Using it](#using-it) below has them all. In place of its flags, a
scenario also takes the object its MCP tool takes as `inputs`, as one JSON argument:
`equity_calculator investor --inputs '{"equity_percent":"7","outcome_multiplier":"1.10"}'` prints the report above.
That is the command each MCP tool's Check it yourself text gives, so a figure an assistant quotes from a tool can be
run again from the command line (`equity_calculator --version` prints the version that text names). From Python:

```python
from decimal import Decimal

from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import InvestorInput

result = compute(InvestorInput(equity_percent=Decimal("7"), outcome_multiplier=Decimal("1.10")))
print(result.verdict, result.value_ratio.exact)  # accept 1023/1000
```

## MCP server

`equity_calculator mcp` serves the calculator over MCP on stdio, so an AI assistant can work a scenario exactly
instead of doing the arithmetic itself. `equity_calculator_mcp` is the same server as a command of its own, with the
same flag.

| Tool                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `equity_investor`, `equity_employee`, `equity_pool`, `equity_round`, `equity_dilution`, `equity_vesting`, `equity_waterfall`, `equity_deal_check`, `equity_runway_plan`, `equity_metrics_check`, `equity_market_sizing`, `equity_instrument_compare`, `equity_pool_plan`, `equity_raise_pipeline`, `equity_cap_table_check`, `equity_dilution_paths`, `equity_term_sheet_compare`, `equity_founder_split`, `equity_acquisition_proceeds`, `equity_option_grant_check`, `equity_board_check` | One per scenario, read-only. It takes one argument, `inputs`, holding that scenario's fields (the names `--json` shows under `inputs`), and returns two texts, or three when the result raises a flag: exactly the text `equity_calculator <scenario> --json` prints, then, with a flag raised, What each flag means (each code in `flags` with the words the report prints beside it), then Check it yourself: the calculator's version, the command line that prints the same result (`equity_calculator <scenario> --inputs '<the inputs as JSON>'`), what that command needs and, where the browser playground's form takes those inputs, a link that opens its tab with exactly them. |
| `equity_workbook`                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Only when the server runs with `--output-dir DIR`. It works any scenario (`inputs` with its `scenario` tag) and writes the workbook as a new `.xlsx` file in DIR. `file_name` must be a bare name with no control, format or surrogate character; a name that would land outside DIR, an existing file and a link are refused, and so is an answer too large for a workbook cell (no file is made). While saving, the Excel library also writes and deletes a short-lived file in the system's temporary folder (`TMPDIR` if set), so that folder must be writable.                                                                                                                        |

An input the model refuses, or a valid one with no answer (a round with no positive price, say), comes back as a tool
error that says why. The SDK checks the arguments itself and passes the validation library's text through
unchanged, so a list with one bad item also carries an untrue line saying the list is too short (for a market's one
segment: "Tuple should have at least 1 item after validation, not 0"); the first line names the real reason, and the
command line leaves that extra line out. Money and percents are best sent as JSON strings (`"7"`, `"1.10"`, `"8000000"`): a JSON number
with a decimal point reaches the server as a binary float, which keeps about 15 digits. Without `--output-dir` the
server writes nothing at all, and its own code never reads the network or a database. From the environment that code
takes only `HOME`, to expand a leading `~` in `--output-dir`. The MCP SDK under it (`mcp` 1.28.1) also reads `FASTMCP_*`
variables, in any letter case, and a `.env` file in the folder the server starts in. No value there changes this
server's settings, but three things stop it at start-up: a `.env` the server has no permission to read, or that is not
valid text in the system's encoding (UTF-8 on most systems); any value of `FASTMCP_DEPENDENCIES` that is not valid
JSON, an empty one included; and a non-empty value that is not valid JSON (a bare word, say) in
`FASTMCP_TRANSPORT_SECURITY__ALLOWED_HOSTS` or `FASTMCP_TRANSPORT_SECURITY__ALLOWED_ORIGINS`.

In Claude Code, with the package installed:

```
claude mcp add equity_calculator -- equity_calculator_mcp
claude mcp add equity_calculator -- equity_calculator_mcp --output-dir ~/equity-workbooks
```

The second form adds the workbook tool. With [uv](https://docs.astral.sh/uv/) nothing needs installing first: put
`uvx --python 3.12 equity_calculator@latest mcp` after the `--`, and uv starts the newest server from PyPI. In a client
that reads an `mcpServers` file, such as Claude Desktop:

```json
{
  "mcpServers": {
    "equity_calculator": {
      "command": "equity_calculator_mcp",
      "args": ["--output-dir", "/path/to/equity-workbooks"]
    }
  }
}
```

Leave out `args` for a server that writes nothing. If the client cannot find `equity_calculator_mcp`, give the full
path to it: it is in the `bin` folder of the environment it was installed into (`which equity_calculator_mcp`).

## Agent skill

[`skills/equity-calculator/SKILL.md`](https://github.com/BwL1289/founder-deal-skills/blob/main/skills/equity-calculator/SKILL.md),
at the repository root, is an agent skill: it tells an assistant which scenario answers which question, how to run it
with the MCP tools (the command is the fallback), the formulas and their sources, and to quote the labelled assumptions
with every answer. In Claude Code, copy the folder to `~/.claude/skills/` (every project) or to a project's
`.claude/skills/`. The skill alone keeps a hyphen, `equity-calculator`, in its name and folder: the Agent Skills format
allows only lowercase letters, digits and hyphens in a skill's name, and the folder must carry the same name.

The other skills, for founders, are listed in the root README's
[skills table](https://github.com/BwL1289/founder-deal-skills#skills), each in preview until it has been checked on real decks
and meetings; the table marks the nine that have been Available.

## Sources

- **PG**: Paul Graham, ["The Equity Equation"](https://paulgraham.com/equity.html), July 2007. Source of the
  investor test, the employee formula, the salary rule of thumb, and the dilution step: each round leaves "the
  (100 - n)% you have left".
- **Altman**: Sam Altman, ["Employee Equity"](https://blog.samaltman.com/employee-equity), 18 April 2014. Grants are
  measured as "what percentage of the fully-diluted shares", which is the basis the pool scenario prices on, and
  "The standard at startups is 4 years with a 1-year cliff", the vesting scenario's default schedule.
- **YC**: Y Combinator's three current post-money SAFE forms (valuation cap; discount; MFN), from
  [ycombinator.com/documents](https://www.ycombinator.com/documents), downloaded as Word files and read on
  18 November 2026. The SAFE rules below (Company Capitalization, the Safe Price, the "greater of" conversion, the
  Discount Price, MFN) are quoted from them word for word in each result's assumptions. YC has no current form with
  both a cap and a discount, so the rule for a SAFE with both (the lower price wins) is marked unverified. YC's
  Post-Money Safe User Guide (version 1.2, February 2023) works a round's price per share in an example: the
  pre-money valuation over the fully diluted shares after the SAFEs convert plus the pool increase.
- **YC seed guide**: Y Combinator, ["A guide to seed fundraising"](https://www.ycombinator.com/library/4A-a-guide-to-seed-fundraising),
  read in full on 22 November 2026; the page shows no date, and its round sizes are old. The runway plan quotes two
  of its lines word for word in its assumptions: for a startup that will need a follow-on round, the guide says to
  raise enough to reach the next "fundable" milestone, "which will usually be 12 to 18 months later", and founders
  raise "for N months (usually 12-18)". The runway band's default of 18 months is the top of that range (a
  benchmark, not a rule); the time left to raise the next round is ours, unverified.
- **Metrics**: the metrics check quotes five public pages word for word in its assumptions, each read in full on
  23 November 2026, text only (charts, images and embedded slides not seen): a16z's
  ["16 Startup Metrics"](https://a16z.com/16-startup-metrics/) (21 August 2015) for churn and CAC, and
  ["16 More Startup Metrics"](https://a16z.com/16-more-startup-metrics/) (23 September 2015) for ARR and customer
  concentration; Bessemer Venture Partners'
  ["Scaling to $100 Million"](https://www.bvp.com/atlas/scaling-to-100-million) (21 September 2021) for gross and
  net retention, CAC payback on gross margin and its payback targets by customer segment (under 12, 18 and 24
  months; its data is Bessemer's own cloud portfolio, not a random sample); David Sacks's
  ["The Burn Multiple"](https://sacks.substack.com/p/the-burn-multiple-51a7e43cb200) (23 April 2020) for the
  multiple, its 3x line and the multiple approaching 0 as burn reaches 0; and David Skok's ["SaaS Metrics 2.0"](https://www.forentrepreneurs.com/saas-metrics-2/)
  (no date on the page) for net revenue churn above 2% a month. The three lines are benchmarks, not rules: each
  raises a question, never an error, and each is an input. The period rule, the cohort rule, leaving new customers
  out of retention, the exact payback formula and the tolerances are unverified. LTV rests on item 5 of a16z's
  "16 Startup Metrics", paraphrased, not quoted: LTV on contribution margin rather than on revenue or gross margin,
  worked as one month's contribution margin per customer times a lifetime of one over the monthly churn, and a
  contribution-margin LTV set against CAC. Ours, unverified: the churn it divides by (gross revenue churn by
  default), periods longer than a month, leaving out discounting and taking blended CAC. The Rule of 40 and the
  magic number are common definitions for which no source was read: none is credited or quoted, both are marked
  unverified, and no benchmark is set for either, nor for LTV or LTV/CAC.
- **Market size**: the market sizing quotes two Y Combinator pages word for word in its assumptions:
  ["How to Pitch Your Company"](https://www.ycombinator.com/library/4b-how-to-pitch-your-company)
  (the YC pitch guide; no date on the page; read in full on 23 November 2026), for building the market from customers
  and price, its method for "creating a new product or space (like Slack)" ("you can estimate the number of customers
  that would want your product and approximate how much you could charge them"), for a price that covers more than a
  year (its example device's "lifecycle ... is two years") and for preferring bottom-up to top-down. The page's own
  bottom-up is a different build ("With bottom up you figure out where comparable products are sold, how many of them
  are sold, and what % of those sales you could take."), so its preference is quoted beside that sentence, and calling
  customers times price bottom-up is common usage, unverified; and the seed guide's
  glossary (the YC seed guide above), for TAM as "the estimated total revenue available for the product(s) you are selling", which is why a
  take rate below 100% counts only the share of the spend the company keeps. Neither page defines SAM or SOM, so
  those rules, the population check, the sensitivity and break-even rule, the straight-line year (price × 12 / the
  months covered: the pitch guide gives the two-year lifecycle, not the division), the straight-line path to SOM and
  the tolerance are unverified. No figure comes from the calculator: every count, price and share is the founder's.
- **Acquisitions**: the acquisition proceeds scenario quotes four documents word for word in its assumptions. The
  National Venture Capital Association's model "Amended and Restated Certificate of Incorporation"
  ([nvca.org](https://nvca.org/document/certificate-of-incorporation-fall-2026/), Last Updated November 2026, read
  6 December 2026), Section 2.3.4, "Allocation of Escrow and Contingent Consideration", and its footnote, for the two
  escrow conventions and the waterfall re-applied to everything paid by then. One public merger agreement, RBS Global,
  Inc.'s "Agreement and Plan of Merger" dated as of May 24, 2006
  ([Exhibit 2.1 to a Form 8-K](https://www.sec.gov/Archives/edgar/data/1213336/000110465906049270/a06-16747_2ex2d1.htm)),
  Sections 2.1(c) and 2.1(d), for debt and fees taken off the price and options cashed out at the spread with the
  aggregate exercise price added back: one deal's definitions, quoted as an example, not a standard. Fenwick & West
  with Practical Law, ["Carving Up the Pie"](https://assets.fenwick.com/legacy/FenwickDocuments/Carving-Up-the-Pie.pdf)
  (2017), for a carve-out paid as a company debt, ahead of the stockholders; and Lowenstein Sandler,
  ["Acqui-Hires for Growth: Planning for Success"](https://www.lowenstein.com/media/4480/ey-venture_capital_review.pdf)
  (Venture Capital Review, Issue 28, 2012), for a carve-out the buyer pays on top. Unverified, and marked so in each
  result that uses them: the headline's basis, the escrow released in full, paying a carve-out in full at close, scaling
  an option line's part of a pro-rata escrow on its net payout, sharing the strikes added back with converted or
  participating series, leaving out option lines at the money or underwater, which option lines take part, and the
  charter's waterfall governing the sale. With a preferred series, the waterfall's own rows are marked as they are in
  that scenario. The remaining rows are definitions, methods or display conventions, as the assumptions table marks
  them.
- **Option grants**: the option grant check quotes 26 CFR 1.409A-1 (the Code of Federal Regulations, 2025 edition, on
  govinfo.gov, read 8 December 2026) word for word in its assumptions and flag words: paragraph (b)(5)(i)(A)(1),
  "exercise price may never be less than the fair market value of the underlying stock", for the exercise price set
  against the value per share, and paragraph (b)(5)(iv)(B)(2), "no more than 12 months before the relevant
  transaction", for the 12 months a valuation's age is set against. Unverified, and marked so: counting those 12
  months in calendar months, the valuation in effect being the latest dated on or before the grant, and a round
  counting when it closed after the valuation's date and by the grant. The value per share is always the founder's,
  from the valuation report: nothing here estimates a fair market value, and no flag says a grant meets section 409A.
- **Pre-money SAFEs are not supported.** YC's page has no current pre-money SAFE form; the user guide works one
  pre-money Safe Price only as an example, not as a form's definitions, so they are left out.
- **Unverified**: neither essay covers option pools, convertible notes, preferred stock or the finer vesting terms,
  and YC's forms do not fix a round's own terms. The pool rules, notes in the round's price, every note convention
  (cap basis, interest, day count, rounding), every waterfall term (ranks, 1:1 conversion, participation, caps), and
  the vesting conventions past Altman's schedule (monthly steps, termination, acceleration, intrinsic value) are
  standard arithmetic, and each result marks them `unverified` in its assumptions.

## The formulas

<details>
<summary>Every formula, with its sources and what no source settles</summary>

### Investor test (PG)

PG's test is that you should trade n of the company "if what you trade it for improves your average outcome enough that
the (100 - n)% you have left is worth more than the whole company was before".

| Symbol                    | Meaning                                                                                                |
| ------------------------- | ------------------------------------------------------------------------------------------------------ |
| n                         | the stake sold, a fraction (7% is 0.07)                                                                |
| m                         | what the deal multiplies the company's average outcome by, the investor's cash included (1.10 is +10%) |
| R = (1 - n)·m             | what the holders keep, measured against the whole company before                                       |
| m\* = 1/(1 - n)           | the break-even multiplier                                                                              |
| g\* = n/(1 - n) = m\* - 1 | the break-even growth                                                                                  |

The verdict is **accept** when R > 1, **break_even** when R = 1, and **reject** when R < 1. From amounts, the stake is
n = I/(V + I), where V is the pre-money valuation and I the investment. If you give a holder's stake h, the holder
owns h(1 - n) after the round. Their value goes from h·V to h(1 - n)·m·V, so R > 1 exactly when the holder ends up
richer; the tests check this on random inputs.

### Employee test (PG)

If i is the company's average outcome with the hire, the hire is worth n = (i - 1)/i (PG: "Which means n = (i -
1)/i"), and the inverse is i = 1/(1 - n). A hire with i < 1 lowers the outcome and gets the verdict **no_grant**, a
verdict rather than an error. When i = 1 the verdict is **break_even**, and when i > 1 it is **grant**.

PG's rule of thumb for an offer, labelled as a rule of thumb in every output, only runs when you give `--annual-cost`
and `--valuation`:

| Line                     | Formula                                                                |
| ------------------------ | ---------------------------------------------------------------------- |
| stock cost of the salary | annual cost × cost years (PG: "multiply the annual rate by about 1.5") |
| stake the salary costs   | stock cost / valuation                                                 |
| retail stake             | n/(1 + margin) (PG's 50% "profit" is "subtract a third")               |
| offer                    | retail stake - stake the salary costs, floored at 0                    |

### Option-pool shuffle (unverified arithmetic)

| Symbol        | Meaning                                                                                                                                  |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| FD            | every share before the round, the unissued pool included                                                                                 |
| U             | the unissued pool before the round                                                                                                       |
| V, I          | pre-money valuation, investment                                                                                                          |
| t             | the target: the unissued pool's share of the fully diluted shares after the round                                                        |
| r = I/(V + I) | the investment's share of V + I: the investor's stake after the round with the pool in the pre-money (less with the pool added after it) |

**Pool in the pre-money** (the usual term sheet, and the default):

- P = (t·FD - (1 - r)·U)/(1 - r - t) new pool shares.
- p = (V - t(V + I))/(FD - U), which equals V/(FD + P).
- If P ≤ 0, the unissued pool already meets the target, so P = 0 and p = V/FD.

**Pool in the post-money**: p = V/FD and P = max(0, (t(FD + N) - U)/(1 - t)).

In both cases the investor gets N = I/p shares and the total is T = FD + P + N. Post-money is T·p. The effective
pre-money, (FD - U)·p, is what the existing holders' shares are worth at the round price. With the pool in the
pre-money, that comes to V - t(V + I): the new pool is paid for out of the holders' valuation. A target with
t ≥ 1 - r, and any denominator that is not positive, is refused with a message naming the flags.

Both pool timings are always computed side by side. `--pool-timing` only picks which one is "this deal".

### SAFEs and notes in a priced round (YC for the SAFE rules; the rest unverified)

The round takes the pool scenario's FD, U, V, I and t, plus up to 50 SAFEs and notes. Each one converts an amount a:
a SAFE's purchase amount, or a note's principal plus its accrued interest (the principal alone with
`interest-paid-in-cash`). K is its valuation cap and d its discount (0 when it has none).

Each instrument converts at the lower of two prices, which is the greater number of shares (YC: "convert into the
greater of"):

- its **cap price**: K/C for a SAFE, where C is the Company Capitalization (YC: the Safe Price "equal to the
  Post-Money Valuation Cap divided by the Company Capitalization"); K/FD for a note, whose cap is taken as a pre-money
  cap on the pre-round shares (unverified: notes have no standard form);
- its **other price**: the round price times 1 - d (YC: the Discount Price), or the round price itself with no
  discount.

A SAFE needs a cap or a discount, unless it is MFN. An MFN SAFE converts on the terms it is given (the ones it took
from a later instrument); with neither it converts at the round price. Which later instrument's terms it may take is
not worked out here.

C counts every pre-round share (FD, the unissued pool included) and every converting share, but not the pool
increase made for the round (YC: "any increase to the Unissued Option Pool in connection with the Equity Financing
will only be included to the extent that the number of Promised Options exceeds the Unissued Option Pool"; no
options are taken as promised beyond the old pool). With each capped instrument placed on its cap or its other
price, three sums describe the conversions:

| Symbol                         | Meaning                                                                |
| ------------------------------ | ---------------------------------------------------------------------- |
| sigma = Σ a/K                  | over the SAFEs on their cap: their share of C (each gets a·C/K shares) |
| F = Σ a·FD/K                   | over the notes on their cap: their shares                              |
| D = Σ a/(1 - d)                | over every instrument at its other price: their shares are D/p         |
| C = (FD + F + D/p)/(1 - sigma) | the Company Capitalization                                             |

The pre-money valuation buys every pre-round share, every converted share and, with the pool in the pre-money, the
new pool (for SAFEs, the worked example in YC's Post-Money Safe User Guide; notes converting the same way are
unverified). That gives the round price p:

- **Pool in the pre-money** (the default): p = (V - t(V + I) - D/(1 - sigma)) / ((FD + F)/(1 - sigma) - U) and
  P = t(V + I)/p - U. If P ≤ 0, the unissued pool already meets the target, so P = 0 and
  p = (V(1 - sigma) - D)/(FD + F).
- **Pool in the post-money**: p = (V(1 - sigma) - D)/(FD + F) and P = max(0, (t(C + N) - U)/(1 - t)).

The investor gets N = I/p shares, the total is T = C + P + N, and post-money is T·p. Which price each instrument
takes depends on p, and p on which price each takes. So the search starts with every capped instrument on its cap,
prices the round, and keeps an instrument on its cap exactly when its cap price is at most its other price (a tie
takes the cap; the shares are the same either way), until a pass changes nothing. It takes at most one pass more
than there are capped instruments. A round that has not settled by then is refused rather than guessed.

The round is also refused, with a message naming the flag or instrument, when: a SAFE has neither cap nor discount
(and is not MFN); a SAFE's purchase amount is not below its cap; U is not below FD; t is not below V/(V + I) (the
new pool would take the whole pre-money valuation); the capped SAFEs' Σ a/K reaches 1; the instruments converting off their cap take the whole
pre-money valuation (no positive price); or a note gives both or neither of `months-outstanding` and the two dates.

### Note interest (unverified)

With P the principal, r the yearly rate and y the years outstanding (months/12, or the actual days between the issue
and conversion dates over 365, or 360 with `day-count=actual_360`):

| Terms                                                                                                            | Amount owed                                                                                                                           |
| ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `compounding=annual` (n = 1, the default) or `monthly` (n = 12), with `stub-rule=fractional_power` (the default) | P(1 + r/n)^(w + s): the growth raised to the fractional number of periods, w whole periods and the stub s (the part of a period left) |
| the same with `stub-rule=simple`                                                                                 | P(1 + r/n)^w·(1 + (r/n)·s): the w whole periods compound, the stub earns simple interest                                              |
| `compounding=simple`                                                                                             | P(1 + r·y)                                                                                                                            |

The amount owed is rounded to the cent, half-even, before it converts. A fractional power has no exact rational
value, so it is computed in a private 50-digit decimal context and marked approximate: a note that names neither term
and has a stub left over (18 months, say) is approximate by default. A note that ran a whole number of periods (24
months, yearly or monthly) has no stub, s = 0: both rules then give the exact P(1 + r/n)^w, and nothing is marked
approximate.

### Dilution through rounds (PG; the pool term unverified)

A holder who owns `h_0` keeps, after each round k, `h_k = h_(k-1)·(1 - n_k - p_k)`. `n_k` is the stake the round sells
(given, or n = I/(V + I) from its pre-money and investment) and `p_k` the new pool's share after the round. The holder
buys nothing in any round. Each round must leave something, n + p < 100%. The result shows each round's stake kept, the
stake after, the stake lost, the stake lost in all, the final stake, and the share of the first stake kept.

### Vesting (Altman's schedule; the rest unverified)

A grant of G shares vests over T months (48 by default) with a cliff (12 months by default). At month m, with e the
termination month (if any) and s = min(m, e) the months served:

- on schedule: 0 when s is below the cliff, else G·min(s, T)/T;
- acceleration vests a percent of what is still unvested (or of the whole grant, with `--acceleration-base grant`)
  at the month it fires. `single_trigger` fires at the change of control, when the holder was not terminated before
  it; `double_trigger` fires at the termination, when that is at or after the change of control. The accelerated
  shares come off the end of the schedule, so vested = min(G, on schedule + accelerated);
- a termination stops vesting, and the unvested shares are forfeited;
- with `--strike-price`, the exercise cost is vested × strike; with `--common-price` too, the spread is
  max(0, common - strike) and the intrinsic value is vested × spread. The common price against the strike is shown
  as **in_the_money**, **at_the_money** or **underwater**.

`--share-rounding whole_shares` rounds the vested count down to a whole share.

### Exit waterfall (unverified)

E is what the shareholders share at the exit (nothing is taken out ahead of them). Each preferred class has shares,
an amount invested, a preference multiple (1 by default), a rank (1 is paid first; 1 by default) and a participation
(`none` by default, `full` or `capped`).

1. Each class that stays owed its preference, multiple × invested. Ranks are paid most senior first, and a rank
   short of money is paid pro rata to what each class in it is owed.
2. The rest R is shared per share among the common shares, the classes that converted (one common share for each
   preferred share) and the participating classes. A `capped` class stops at cap-multiple × invested, its preference
   included; what it would have taken past its cap is shared among the others.
3. Each class converts exactly when that pays it strictly more than staying, the other classes' choices held fixed;
   a tie stays and keeps its preference. The search starts with no class converting and visits the classes in the
   order given; it stops after a pass that changes nothing, at most one pass more than there are classes. A
   waterfall that has not settled by then is refused rather than guessed. When terms allow more than one settled
   set of choices, this is the one the search reaches first; the tests compare it with every one of the 2^k sets.

The money is rounded to the cent by largest remainder, so the payouts add up to E exactly.

### Deal check (YC for post = pre + raise; the rest unverified)

A founder's ask is the raise I and at least one valuation figure: a pre-money, a post-money, or the percent sold. The
new money is worked as a priced equity round; a raise on a SAFE or note is not modelled here (a SAFE's share is set at
the next priced round, so `round` with that round's terms works it).

1. **Which valuation sets V.** The first given of pre-money, post-money (V = post - I) and stated percent
   (V = I/percent - I, true only with the pool in the pre-money) sets the pre-money; any other figure given is checked
   against it. Post-money = V + I, from YC's Post-Money Safe User Guide: "$2 million at a $10 million pre-money
   valuation ... the same as saying ... $2 million at a $12 million post-money valuation".
2. **The round.** With SAFEs or notes, the `round` scenario works the cap table; with only a pool top-up, the `pool`
   scenario at the deal's pool timing; with neither, the investor holds I/(V + I). The result carries the nested
   round or pool result whole.
3. **Ownership.** Every pre-round share keeps FD/T of its stake (T the shares after the round), or V/(V + I) with no
   share counts; a holder group's stake after is h × that, with h given as a percent of FD or as a share count
   (h = shares/FD, so no one divides by hand). The unissued pool U is given as shares or as a percent of FD that
   comes to whole shares. The effective pre-money is (FD - U) × price, the pre-round holders' shares at the round
   price, the same definition as the pool scenario; with SAFEs or notes it also leaves out the converted shares, so
   it sits below the pre-money less the new pool. The pre-money is split into what it pays for: those holders'
   shares, the unissued pool already there, the new pool (pool in the pre-money) and the SAFE and note shares; the
   four add up to V, rounded to the cent by largest remainder, so the existing holders' part can differ by a cent from
   the effective pre-money rounded on its own.
4. **Runway.** For the planned and today's burn, each given: net burn = gross burn - revenue, gross runway =
   (cash + I)/gross burn and net runway = (cash + I)/net burn, none when the net burn is not positive. A runway
   claim is checked against the planned net runway, else today's (no plan given, or revenue covering the planned
   burn); when revenue covers every burn given, it is not checked. No fees, the whole raise lands at once. That is
   one flat burn, a quick check: when spend or revenue changes by month, the plan's runway is `runway_plan`'s, with the
   round as cash in at its month, and the `runway_rule` row says so.
5. **Use of funds.** Amount lines are added up and checked against I; percent lines are turned into dollars of I,
   split to the cent, and their total checked against 100%.
6. **Checks.** A stated percent within 0.5 percentage points of the computed one is consistent, and a stated money or
   months figure within 2% of it (both inputs; the edge counts as consistent). A stated investors' percent, holder
   group's percent or runway is also consistent, whatever the tolerance, when it is the computed figure rounded half
   away from zero to the places it is written with, since people write figures rounded to the places they show: a
   stated `12` months holds a computed 11.5 up to, but not including, 12.5 (12.40 holds, though 0.4 months is past 2%
   of it), `12.0` holds 11.95 up to 12.05, and `17` holds 16.6667% sold (16.5 up to 17.5) while `20` does not. Its row
   shows the figure as typed, since those places decide it, and says whether it is that rounding
   (`rounds to the deck's "12"`, yes or no); send each as text, with the places the deck writes (`metrics_check`'s
   rule, from one shared helper). The post-money keeps the tolerance alone, since a round money figure typed in full
   carries no places, and so does the use-of-funds total, a sum of the lines, not a figure typed as one. The verdict
   is `mismatch` if any check is, `consistent` if all are, and `not_checked` when no stated figure could be checked:
   none was stated, or the only one was a runway claim with revenue covering every burn.
7. **Flags** are questions a VC is likely to ask, never errors, and never change the verdict:
   `valuation_back_solved`, `pool_in_pre_money_lowers_price`, `pool_in_post_money_dilutes_investor`,
   `pool_already_large_enough`, `conversions_bought_by_pre_money`, `discount_beat_cap`, `note_interest_converts`,
   `consistent_beyond_rounding` (a stated percent or runway consistent by the tolerance alone, not the computed figure
   rounded to its places, such as `16.5` against 16.6667%, so a VC recomputing gets another figure),
   `net_burn_not_positive`, `current_burn_runway_longer`, and two benchmark flags, `runway_below_band` (planned
   runway under 18 months) and `dilution_above_band` (more than 25% sold in one round). The two benchmarks are
   inputs, and each is a common benchmark, not a rule: no source was read that fixes either.

A refusal names the fields: no valuation, a post-money not above the raise, SAFEs, notes or a pool target without the
fully diluted shares, a stated holder percent without the holder's stake before, the holder's stake or the unissued
pool given both ways, a holder share count or pool percent without the fully diluted shares, a pool percent that is
not a whole number of shares, a holder group larger than the shares held outside the unissued pool, a runway claim or
a revenue without its burn, use-of-funds lines that mix amounts and percents, a percent with no valuation and the pool
in the post-money, and a pre-money worked from the post-money or the percent that no decimal holds exactly (1/7 of a
dollar, say) or that falls outside the calculator's bounds, when SAFEs, notes or a pool top-up need it as an input to
the nested round.

### Runway plan (YC seed guide for the milestone rule and the band; the rest unverified)

Cash only: a founder's plan, its cases and the raises to compare, with no valuation, instrument or ownership (those
are `deal_check`, `round` and `dilution`). A raise of any instrument, a priced round, a SAFE or a note, is its amount
of cash in at its month, with nothing converted, so a priced round on a phased plan gets its runway here: this is the
plan's runway, and `deal_check`'s at one flat burn is a quick check. Time t is in elapsed months from today.

1. **Phases.** A phase starting in month a covers t from a - 1 until the next phase starts; the last runs on. Net burn
   n = gross burn - revenue, flat within a phase. The cumulative net burn S(t) is continuous and piecewise linear.
   A downside or lean case is its own phases, or the plan's with revenue × R/100 and gross burn × G/100 (each 100
   when left out); the percents are the founder's, with no default. A phase's revenue given as an annualised
   run-rate Y is Y/12 a month, exactly (`run_rate_rule`, shown only when a phase gives one).
2. **Cash.** A = cash on hand - the floor (cash kept in the bank). A raise of I landing after L whole months adds I
   at t = L (with L = 0, from the start): cash(t) = A - S(t) before L and A + I - S(t) from L on. No fees, interest or
   collection lag; the whole raise lands at once.
3. **Runway** R = the first t at which cash(t) goes below zero, worked segment by segment (breakpoints at the phase
   starts and at L), with no month-by-month loop. Cash that touches zero and then holds or rises has not run out, and
   cash exactly at zero as the money lands survives. When the last phase's net burn is not positive and the cash has
   not run out by then, there is no R. A row with no raise is always worked (option 0), on every case. With a later
   raise the result also gives whether the cash ran out before it landed (R is then the no-raise runway), the cash
   above the floor just before it lands, and R - L.
4. **Milestones.** With T = month + `months_to_raise` (the month alone when that is not given), a milestone is covered
   when R ≥ T or there is no R; the slack is R - month, and start raising by is R - `months_to_raise`. The rule
   follows the YC seed guide's "next “fundable” milestone" (for a startup that will need a follow-on round); the
   months to raise are the founder's, and leaving them is ours, unverified. With `milestone_type` `self_funding`
   (the founder plans this as the only round) no follow-on is assumed: T is the month itself, months to raise are
   refused, `no_time_to_raise_given` never fires, and the rule row cites no source (unverified).
5. **Required raise.** For each case, milestone and landing month (0 and every option's): I\* = max(0, the peak of
   S(t) - A over t from L to T), the peak of a piecewise-linear function falling at a breakpoint or an end. There is
   none when S(t) > A somewhere from 0 to the earlier of L and T: the cash runs out before the money lands. An
   option landing at L covers the milestone exactly when its amount is at least I\*; the tests check that on random
   plans. The amount shown is I\* rounded up to the next cent, never down, so raising the printed figure always
   covers; the exact I\* is in the JSON.
6. **Checks.** A stated runway with no raise is checked against the plan's no-raise runway; each option's stated
   runway against its plan runway from today, or less L when it counts from landing; within 2% of the computed one
   (an input, the edge included) is consistent. A stated runway is also consistent, whatever the tolerance, when it is
   that computed figure rounded half away from zero to the places it is written with (`deal_check`'s rule, from the
   same shared helper): a stated `12` holds a computed 12.40 though 0.4 months is past 2% of it, and `12.0` does not.
   Its row shows the figure as typed and says whether it is that rounding (`rounds to the deck's "12"`, yes or no);
   send each as text, with the places the founder writes. Each option's use-of-funds lines are checked against its
   amount as `deal_check` checks them (one shared helper, the same tolerances), with the tolerance alone: the total is
   a sum of the lines, not a figure typed as one. With no R, a runway claim is not checked, and neither is a runway
   counted from landing when the cash runs out before the money lands (there is no R - L; the stated line says so and
   `cash_out_before_raise_lands` fires). The verdict is `deal_check`'s rule.
7. **Flags**, never errors: `cash_never_runs_out`, `cash_out_before_raise_lands`, `milestone_short_on_plan` (a raise
   short on the plan; the no-raise row does not count), `downside_short_where_plan_covers` (a milestone covered on
   the plan and short on the downside for the same row, the no-raise row included: with a raise or with none),
   `covered_without_raise`, `start_raising_date_passed` (the
   no-raise plan runway less the months to raise is at or before today), `no_time_to_raise_given`, and
   `runway_below_band` (a raise lasting under 18 months on the plan, from today; an input, and a benchmark, not a
   rule: 18 is the top of the YC seed guide's "raising for N months (usually 12-18)", so a raise inside 12 to 18 is
   within the guide's range and the flag is a question, not a shortfall), and `consistent_beyond_rounding` (a stated
   runway consistent by the tolerance alone, not the computed runway rounded to its places, such as `12.5` against
   12.62 months, so a reader recomputing gets another figure).

A refusal names the field: a first case that is not the plan, a plan given as percents, a case named twice, a case
with both phases and a percent or neither, phases that do not start at month 1 or do not move later, a floor above the
cash, a milestone given twice, a phase with both revenue and a run-rate, a self-funding milestone type with months to
raise or with no milestone, use-of-funds lines that mix amounts and percents, and every list over its cap.

### Metrics check (a16z, Bessemer, Sacks and Skok for the definitions and benchmarks; the rest unverified)

A founder's own figures for one period of P months (1 to 36): every flow (the recurring revenue movement, customers,
spend, burn, revenue) covers that one period. Recurring revenue is monthly (k = 12) or annual (k = 1), as the founder
gives it; the calculator never converts a quarter to a year or compounds a rate.

1. **ARR.** With S at the start, N new, E expansion, C contraction and X churned: ARR at the start k·S, at the end
   k·(S + N + E - C - X), net new ARR k·(N + E - C - X), new ARR k·N. From the latest month's revenue T, of which O
   is one-time and U usage: ARR 12·(T - O - U), and the run-rate 12·T, which is not ARR (a16z: ARR "should exclude
   one-time fees, professional service fees, and any variable usage fees"). A stated ARR is checked against the
   movement's ending ARR, or the latest month's ARR when no movement is given. With both given, it is consistent
   within `tolerance_percent` of either, and the report says which it was checked against: the month's when it is
   within the tolerance of the month's alone, else the movement's. When the two differ by more than
   `tolerance_percent`, `arr_movement_and_month_disagree` says the founder's two sets of parts disagree, whatever the
   verdict.
2. **Retention and churn.** Gross revenue retention (S - C' - X')/S and net (S + E' - C' - X')/S, where E', C' and
   X' are the starting customers' own movements when given and the period's totals otherwise (Bessemer for the
   definitions; leaving new customers out is ours, unverified). Gross revenue churn = 1 - GRR, net revenue churn =
   1 - NRR (below zero when expansion outruns losses), logo churn = customers lost / customers at the start (a16z,
   stated per month; over a longer period it is ours). None is annualised. Once a starting-customers figure is given,
   the report prints the primed formula, and the `cohort_rule` row names which movements were the starting
   customers' own and which fell back to the period's total.
3. **Acquisition.** Blended CAC = spend / new customers; paid CAC = spend / customers from paid channels (a16z). CAC
   payback = spend / (new monthly recurring revenue × gross margin) in months, and the revenue-only payback leaves
   the margin out (Bessemer measures payback on gross margin; the formula is unverified). With no gross margin, the
   revenue-only payback is a floor under the margin one (a margin is at most 100%), so the payback benchmark is set
   against it: at or above the band it is flagged; below it the benchmark is not applied, and its row says so.
4. **Efficiency.** Burn multiple = net burn / net new ARR (Sacks), none when either is zero or less. Sacks gives no
   ratio before revenue and says the multiple "should also approach 0 over time" as burn reaches 0; working none at
   zero burn, and none for a negative burn or net new ARR, is ours (unverified). On new ARR alone it is worked
   whenever a multiple is stated, to test whether the stated figure used new ARR. Concentration = the largest
   customer's revenue / the period's revenue (a16z), with no benchmark.
5. **Lifetime value.** With a, the founder's average revenue per account (ARPA) in the recurring unit, the period's
   units P/u (u = 1 month for a monthly unit, 12 for an annual one), m the contribution margin when given (a16z works
   LTV on contribution margin, not on revenue or gross margin; paraphrased) and the gross margin otherwise, and c the
   period's churn on `ltv_churn_basis` (gross revenue churn by default, or net revenue or logo churn, the founder's
   choice): LTV = a·(P/u)·m / c, with no discounting. Over one month this is a16z's own shape, a month's margin per
   account over the monthly churn (paraphrased); the churn basis, longer periods and leaving out discounting are ours,
   unverified. LTV/CAC = LTV / blended CAC (a16z sets a contribution-margin LTV against CAC; blended CAC is ours).
   On revenue alone, LTV = a·(P/u) / c and its LTV/CAC are worked whenever an LTV or LTV/CAC is stated, to test
   whether the stated figure left the margin out; with a contribution margin and a gross margin g both given, LTV on
   the gross margin, a·(P/u)·g / c, is worked whenever an LTV is stated, to test whether it used the gross margin.
   ARPA with no margin is refused (LTV is never worked on revenue alone), and so is a churn at or below zero: with no
   churn the lifetime has no end.
6. **Growth and efficiency.** Three parts stand outside the period, each the founder's own: the revenue growth
   percent g, the profit margin percent q and its basis (EBITDA, operating, free cash flow or net; not named, it is
   flagged). The Rule of 40 = g + q, as given (a common SaaS rule of thumb, unverified). The magic number = 4·(Q - Q')
   / M', with Q this quarter's revenue, Q' the prior quarter's and M' the prior quarter's sales and marketing spend;
   given as the ending ARR of the two quarters A and A' instead, it is (A - A') / M', already a year's worth, with
   no 4 (a common definition, unverified). Without the 4, (Q - Q') / M' is worked whenever a magic number on revenue
   is stated. Each may fall below zero. No benchmark is set for LTV, LTV/CAC, the Rule of 40 or the magic number.
7. **Checks.** Each stated figure is checked with `deal_check`'s tolerances (0.5 points for a percent, 2% of the
   computed value for the rest, each an input, the edge included); a mismatch whose difference shows as equal to the
   tolerance says it is just over it. A stated percent, months or multiple is also consistent, whatever the
   tolerance, when it is the computed figure rounded half away from zero to the places it is written with, since
   people write figures rounded to the places they show: a stated `12` months holds a computed 11.5 up to, but not
   including, 12.5 (12.40 holds, though 0.4 months is past 2% of it; 12.5 rounds to 13), `12.0` holds 11.95 up to
   12.05, and a monthly churn stated as `2` (2%) holds 2.4% but not 2.6%. Its row shows the figure as typed, since
   those places decide it, and says whether it is that rounding (`rounds to the deck's "12"`, yes or no). Money keeps
   the tolerance alone and has no such row, since a figure like $1.2M
   carries no places once typed as 1200000. A stated churn with a basis is checked on that basis; with none, on
   every basis the inputs allow, and it holds when any does; a churn below zero is checked only as net revenue churn,
   and rounds away from zero as a positive figure does (-1.55% is -2 to no places and -1.6 to one). A stated gross retention
   above 100% is checked like any other figure: a mismatch unless it is within the tolerance of the computed figure
   or its rounding (100.4% against 99.95% is consistent). A stated zero keeps the places it is written with for the
   rounding, so `0.0` holds -0.05 to 0.05 and `0` holds -0.5 to 0.5, both ends left out; send each stated percent,
   months or multiple as text, with the places the document writes. A stated payback is checked on gross margin when
   one is given. A stated burn multiple with no multiple to work (step 4) comes back
   `not_checked`, with no computed figure. The verdict: mismatch if any figure is, else not_checked if none was
   checked or one was left unchecked, else consistent.
8. **Flags**, never errors. Beside a mismatch, the likely cause: `stated_arr_matches_run_rate`,
   `stated_nrr_includes_new` (ending over starting recurring revenue), `stated_payback_not_margin_adjusted` and
   `stated_burn_multiple_uses_new_not_net_arr` (also beside a multiple left unchecked), each only when the stated
   figure lands within tolerance of that other definition (the tolerance alone: the rounding rule of step 7 decides a
   verdict, never a cause; the run-rate one also only when the latest month has one-time or usage revenue);
   `stated_ltv_uses_revenue_not_margin` (a stated LTV or LTV/CAC within tolerance of the figure on revenue alone),
   `stated_ltv_uses_gross_margin` (a stated LTV within tolerance of the figure on the gross margin, when a contribution
   margin is given), `stated_rule_of_40_uses_gross_margin` (within tolerance of growth + the gross margin) and
   `stated_magic_number_not_annualised` (within tolerance of the change without the 4).
   `consistent_beyond_rounding`: a figure consistent by the tolerance alone, not the computed figure
   rounded to its places, such as a monthly churn of 1.7% against 2.1%, so a VC recomputing gets another figure. With
   or without a mismatch:
   `arr_movement_and_month_disagree` (step 1), `run_rate_includes_non_recurring` (the latest month has one-time
   or usage revenue), `expansion_hides_churn` (revenue was lost, but net revenue churn is at or below zero),
   `churn_basis_unlabelled` (a stated churn with no basis; below zero it says it was checked as net revenue churn
   alone), `blended_cac_only` (no paid-channel count),
   `payback_not_margin_adjusted` (no gross margin), `burn_multiple_not_defined` (net new ARR at or below zero) and
   `no_net_burn` (a net burn at or below zero); each of these two says the overall verdict cannot be consistent only
   when a multiple is stated; `ltv_on_gross_margin` (no contribution margin, so LTV is on the gross margin),
   `contribution_margin_above_gross_margin` (a contribution margin above the gross margin, which takes out fewer
   costs, so most often a swapped or mislabelled margin: a question, never a refusal) and
   `rule_of_40_margin_basis_unlabelled` (the margin's basis not named). The benchmarks, each an input: `payback_above_band` (at or above
   Bessemer's target for the customer segment, under 12 months for SMB, 18 for mid-market and 24 for enterprise, or
   the founder's own band), `burn_multiple_above_band` (3x or more, Sacks) and `net_revenue_churn_above_band` (above
   2% in a one-month period, Skok; not asked over a longer period, since nothing is compounded).

A refusal names the field: a churn below zero on a basis that cannot go there (logo or gross revenue churn, or no
recurring revenue to work net revenue churn on), customers lost above customers at the start (only those there at
the start count; customers won and lost inside the period are left out), a movement or cohort figure without
`starting_recurring`, contraction and churn above
everything the period had (the start, new and expansion, so ARR at the end is never below 0), a cohort figure above
its total, the starting customers' contraction and churn above the start (each the period's total when its `cohort_*`
figure is not given, so retention is never below 0), the latest month's parts without its total or above it, customers lost or
paid-channel customers without or above their total, the largest customer without or above the period's revenue, a
stated figure without what it needs to be checked, and a churn basis without a stated churn or its inputs; for the
later metrics, ARPA without a margin or a churn above zero on its basis, a contribution margin or `ltv_churn_basis`
without ARPA, growth without a margin or a margin without growth, a margin basis without a margin, one quarter
without the other, the magic number's quarters as both revenue and ARR, and its quarters without the prior quarter's
spend or that spend without them.

### Market sizing (YC's pitch guide for customers × price and the seed guide for TAM as revenue; the rest unverified)

A founder's own segments, up to 8: for each, the buying customers, the price of one unit and the months it covers
(not given, or null, is read as 12, a yearly price, which the report marks as not given and flags, and the result's
echoed `inputs` keep as null, so feeding them back keeps the flag; 1 for a monthly price, 24 for a two-year device),
the units one customer buys, the take rate (100% by
default; a marketplace's or a payments company's fee), the serviceable percent (100% by default) and the SOM, as the
customers to win (preferred) or a share of the serviceable customers to win, never both.

1. **Per segment.** Annual revenue from one customer = price × 12 / the months covered × units × take rate. A
   second revenue line from the same buyer (`second-line-percent`: support, services, a second product), given as a
   share of the main bill, is kept whole and added to the take rate, and the gross spend includes it
   (`second_line_rule`); a break-even on the take rate or the second line holds the other one fixed. TAM =
   customers × that; the gross spend (before the take rate) is shown apart. SAM customers = customers × serviceable
   percent, SAM = SAM customers × annual revenue from one. SOM customers = the customers to win, or SAM customers ×
   the share to win; SOM = SOM customers × annual revenue from one. A SOM in the price's own unit
   (`obtainable-units`: seats, locations, licences) is units × price × 12 / the months covered × (take
   rate + second line), with no SOM customers and no customers today, so a unit never shows as a fraction of a customer
   (`units_rule`). A segment with only the customers to win and no
   count of its market (`customers` left out, or given equal to the customers to win) has no TAM or SAM, which would
   be the SOM again: its SOM is worked, and the TAM and SAM totals, the shares on them and the top-down comparison
   and its break-even are not (`no_market_count`; a stated TAM or SAM, a population, a share to win, a serviceable
   share and a sensitivity row on its customers or serviceable share are refused).
2. **Totals.** Each is the sum of the segments; SAM as a share of TAM, SOM as a share of SAM and, with today's
   annual revenue, SOM over it. With today's customers and a horizon in years, the new customers a year to reach SOM
   are a straight line, (SOM customers - today's) / years, the years `--som-years` or `--som-months` / 12 (a
   30-month horizon is 5/2 years); no growth rate is compounded.
3. **Top-down cross-check.** Each top-down figure's comparable part (the figure × the share that matches the
   founder's definition) is set beside the bottom-up TAM or SAM: the bottom-up as a share of it and the difference.
   It never sets the market size or the verdict (YC's pitch guide prefers its bottom-up, comparable products' sales,
   to top-down; that the preference carries over to customers × price is unverified).
4. **Checks.** A stated TAM, SAM or SOM is checked with `deal_check`'s 2% relative tolerance (an input, the edge
   included). The verdict is mismatch if any is, not_checked with none.
5. **Sensitivity.** Each row works one field of one segment (`customers`, `price`, `units_per_customer`, the three
   percents or `obtainable_customers`) at each of the founder's values, the rest at base, and gives the SOM low,
   high and swing over those values and the base, with the field's value at each end and whether it is the base
   (`som_low_at`, `som_high_at`; a tie goes to the founder's value): with every value below the base, the high is the
   base's, not the founder's best case, and the report says so on its own line. Every total is linear in one field, so the value at which SOM reaches the plan's target, and TAM
   or SAM the first top-down figure's comparable part (only the first: a second or third figure gets the cross-check
   of step 3, no break-even), is exact: x\* = x0·(T - the other segments' total) / this segment's total. It is
   `does_not_move` when the field is not a factor of that total (tested first, so it is reported even when the
   target is already met); `met_without_it` when the target is reached with the field at its base (the other segments
   alone reach it, or, for the plan's target, the base SOM is already at or above it), with no value; and `out_of_range` when the segment would be refused at that value (a percent above 100,
   more customers to win than it can serve, fewer customers than today's, or a number outside the size every input
   has: at least 1e-15 and under 1e16), the value still given. The top-down break-even is a cross-check, not a
   target.
6. **Flags**, never errors: `price_period_defaulted` (a segment left out the months its price covers, so the price
   was read as a yearly one; a monthly price left out makes that segment 12 times too small), `no_market_count` (a
   segment gives the customers to win and no count of its whole market, so no TAM or SAM),
   `segments_exceed_population` (the segments' customers add up to more than the population they come from: a buyer
   counted twice), `bottom_up_above_top_down` (above a top-down figure's comparable part), `sam_equals_tam` (no
   serviceable percent below 100), `som_not_given` (a segment with no SOM, so no SOM total), `som_as_percent_only`,
   `som_from_zero_customers`, `som_below_customers_today`, `no_horizon_given`, `som_below_target` (the SOM total is
   below the plan's target) and `som_target_out_of_reach` (the SOM is below the target, and no sensitivity row
   reaches it at a value its segment can take: at least one row would need a value out of range and none reaches it
   exactly).

A refusal names the field: a SOM given both ways, today's customers above the buying customers, customers to win
above the serviceable customers, a stated SOM or a target with a segment that has no SOM, and a sensitivity row past
the last segment, on a SOM field the segment does not give, repeated, or with a value the segment would refuse.

### Priced round now vs a note now (the round's and the waterfall's rules; the comparison's own unverified)

The same raise I two ways, from today's cap table by holder group: the founders, the team (granted options and the
team's common), the unissued pool U, the existing preferred series, and any SAFEs and notes outstanding. Today's fully
diluted shares FD = founders + team + U + the existing series' shares. Every price comes from the round code above
and every exit from the waterfall code; nothing is worked a second way.

1. **Option A, today.** A priced round of I at the founder's pre-money V on FD, with any pool top-up and the
   existing SAFEs and notes converting in it, exactly as `round` works it: p = V/(FD + converted + new pool), new
   money's shares N = I/p.
2. **Option B, today.** No shares: the note is outstanding, its principal I now and, when it converts, what the note
   interest rules above say it owes (principal plus interest, to the cent, or the principal alone when the interest is
   paid in cash). Its cap price is the cap over FD.
3. **Each next round, the same for both.** The founder gives its pre-money, raise, any pool top-up and its series'
   terms. Each next round is an alternative for the one round after today, worked from today's cap table, never after
   the one before. A prices it on A's shares after today (exact, often fractional) with nothing left to convert. B prices it
   on FD with the existing SAFEs and notes (each existing note that many months older) and its note converting at the
   lower of its cap price and its discount price (the round price × (1 - discount)); with neither it takes the round
   price.
4. **Each exit, after each next round.** The waterfall splits each option's cap table: the existing series as given;
   option A's new money and every converted SAFE or note on the series terms of the round they convert in, owed their
   multiple of the amount converted; the next round's investors on its terms. The founders, the team and (by default)
   the pool are common. A series' terms are the founder's: `standard` (1x, non-participating) only when the founder
   says the terms are standard, else the multiple and participation given; rank 1 unless given.
5. **Side by side.** Ownership is each group's shares over the total. Each option's payouts are split to the cent by
   largest remainder, so they add up to the exit; every B - A is the exact difference, rounded once, so it can differ
   by a cent from the difference of the two rounded payouts.
6. **Flags**, never a pick: `cap_below_round_price_now` (the note's cap price is below A's price today),
   `note_converts_at_cap`, `note_converts_at_discount`, `note_converts_at_round_price` (the price the note took in
   at least one next round), `note_interest_converts`, `note_interest_paid_in_cash` (B pays the interest in cash at
   conversion: it is in no payout line, and A pays none), `maturity_not_given`, `converts_after_maturity` (the
   maturity comes before the months to conversion: only compared, never modelled),
   `next_round_below_priced_round_price` (a down round for A's investors; no anti-dilution is applied),
   `priced_round_below_existing_series_price` (A's price today is below what an existing series paid per share, its
   amount invested over its shares: a down round for that series; no anti-dilution is applied) and
   `existing_mfn_safe_beside_note` (with a next round, an existing MFN SAFE converts on the terms given for it under
   both options; whether it may take B's note's cap or discount is in the SAFE's own terms, not modelled).

A comparison with no exit is refused. With a next round, every exit follows it; a sale before it, while the note is
outstanding, is worked only with no next round given.

**The summary** comes first, in the report and in the JSON (`summary`): the founders' and the new money's ownership
(today's raise: A's priced shares, B's note once it converts) right after today and after each next round, or at B's
maturity conversion with no next round, then the founders' payout at each exit or sale, each A, B and B - A. Every
value is a copy of a full row below it, never worked again; where B is not worked at a sale it says so.

**With no next round** (the founder hopes today's raise is the only one), the comparison says so (mode
`no_next_round`, flag `no_next_round_given`) and the note never converts at a priced round. Leave
`--next-round` and `--note-months-to-conversion` out (the months are refused with no round to convert at); the terms
below are the note's own, each asked for, never assumed, and each refused with a next round:

1. **Today**, as above: A's ownership after its round, B's with the note unconverted, and what the note owes
   (principal plus interest, to the cent) at each month in `--note-owed-month`.
2. **At maturity** (`--note-maturity-months`), the repayment: what the note owes then. With a conversion valuation
   (`--note-maturity-conversion-valuation`, taken over FD as the cap is) or a price a share
   (`--note-maturity-conversion-price`) from the founder, it also converts what it owes (the principal alone when the
   interest is paid in cash) at that price, beside A right after today; with neither, only what it owes is shown, as
   whether it converts is in its own terms (`maturity_conversion_not_given`).
3. **Each exit is a sale before any priced round.** A's sale is the waterfall over A's cap table after today. B's
   note is paid its change-of-control term: a multiple of its principal (`--note-change-of-control-multiple`, the
   principal alone), paid before any share and never more than the sale, with the rest to the shares; or, converting
   at its cap (`--note-change-of-control-at-cap`, with `--note-months-to-exit`), what it owes then at the cap price
   into common shares, through the round code's conversion row (interest paid in cash at that conversion is not
   taken off the sale and is in no payout line). B is not worked at a sale, its term is not shown, and the row says
   why, when no term is given (`no_change_of_control_term`, or `uncapped_no_change_of_control_term` when the note has
   no cap to convert at) or when existing SAFEs or notes are still outstanding under B
   (`existing_instruments_outstanding`). A multiple with interest added, or the greater of two terms, is not
   modelled.
4. **Flags** of this mode: `no_next_round_given`, `discount_unused_without_round` (the discount comes off a priced
   round's price, so it changes no figure), `cap_unused_without_round` (the cap sets a price only at a sale worked on
   the converts-at-its-cap term, so without one it changes no figure), `maturity_conversion_not_given`,
   `change_of_control_not_given`, `existing_instruments_outstanding` (they hold no shares under B, and B is not
   worked at a sale), `exit_after_maturity` (B is worked at sales that come after the note matures; its sale lines
   take it as still outstanding) and `note_paid_below_owed_at_sale` (converted at its cap, the note is paid less than
   it owes at one sale or more, any interest paid in cash counted; a right to be repaid instead is not modelled),
   beside `cap_below_round_price_now`, `note_interest_converts`, `note_interest_paid_in_cash` and
   `maturity_not_given`. `existing_mfn_safe_beside_note` is not raised: under B the SAFE never converts.

### Pool plan (the option-pool shuffle above; the plan's own conventions unverified)

The pool a term sheet asks for, t_req, beside the pool the founder's hiring plan needs until the next round, t_plan,
both created in the pre-money and both worked by the option-pool shuffle's own code (the pool in the pre-money,
above), so no formula of the shuffle is worked a second way.

| Symbol | Meaning                                                                                                  |
| ------ | -------------------------------------------------------------------------------------------------------- |
| FD, U  | every share before the round, the unissued pool U included                                               |
| V, I   | pre-money valuation, investment                                                                          |
| G      | the grants of the hires starting on or before the next round's month, in shares                          |
| t_plan | the plan's target: the share of every post-round share that G takes on the plan column's own cap table   |
| t_req  | the term sheet's requested pool: the unissued pool after the round, as a share of every post-round share |

With the pool in the pre-money, the shuffle's new pool P gives a price p = V/(FD + P) and a total of
T = (FD + P)·(V + I)/V shares, so the pool after the round is t = (U + P)·V/((FD + P)(V + I)). t_plan is the grants'
share of the plan column's own total, G/T. When the grants do not fit in today's pool (G > U), the plan's pool holds
exactly them, U + P = G, so P = G - U and FD + P = FD - U + G; when they fit (G ≤ U), P = 0 and FD + P = FD:

- **grants in shares**: t_plan = G·V/((V + I)(FD - U + G)) with a top-up, and G·V/((V + I)·FD) when the grants fit
  in today's pool. Put back into the shuffle's P = (t·FD - (1 - r)·U)/(1 - r - t) with r = I/(V + I), the first gives
  P = G - U again, and the second a needed P that is not positive (t·FD = G·(1 - r) ≤ U·(1 - r)), so P = 0. The tests
  check that on exact fractions and on seeded random inputs, and that the same plan given in shares and as percents
  of the same total gives the same t_plan.
- **grants as percents of the post-round fully diluted shares**: t_plan is their sum, and each column's grants take
  that sum of its own total T. A plan that gives some grants in shares and some as percents is refused
  (`grants_mixed_units`): a percent of shares not yet priced cannot be added to a count of shares.

When the grants fit in today's pool (G ≤ U), the shuffle's needed new pool is not positive, so P = 0, p = V/FD and
today's pool is kept whole (`plan_fits_current_pool`); the plan's pool is then not cut below U, and the pool after the
round (the option pool's ownership line) is today's pool's share, not t_plan. Each column then gives the shuffle's
table: P, p, the investor's shares N = I/p, T, who owns what (the founders too, F/T, when `--founder-shares` is
given), the pool left ungranted at the next round (U + P less the grants' shares, negative when the pool runs short
before it) and the effective pre-money (FD - U)·p, which is V - t(V + I) when the column tops the pool up (P > 0) and
(FD - U)·V/FD when it does not. Every difference is requested - plan of the exact values, rounded once.

Flags, never a pick: `no_hires_before_next_round`, `hires_after_next_round_ignored` (a hire starting after the next
round's month is left out: the next round's own pool would cover it), `plan_fits_current_pool`,
`requested_met_by_current_pool` (today's pool already meets t_req), `requested_above_plan` and
`requested_below_plan`. No hire is refused (`no_hiring_plan_given`), and so are percents of the counted hires adding
up to V/(V + I) or more, which leave no positive price.

### Raise pipeline (unverified arithmetic; the start-raising month is the runway plan's)

A founder's round, the commitments and pro rata against it, and the founder's own funnel of investors. Every amount,
count and rate is the founder's; nothing is assumed or looked up, and no investor is named.

| Symbol | Meaning                                                                                 |
| ------ | --------------------------------------------------------------------------------------- |
| R      | the round size                                                                          |
| L      | the lead's cheque (0 when none is given)                                                |
| F, S   | the firm and the soft commitments, each as the founder marks it                         |
| P      | every pro rata amount, counted in full (0 when none is given)                           |
| n_k    | the investors at stage k today, each counted once, at the furthest stage it has reached |
| r_k    | the founder's rate from stage k to the next (from the last stage, to a term sheet)      |
| W      | the term sheets the founder wants                                                       |

**Allocation.** The room after the lead and the firm commitments is R - L - F and the allocation left is
R - L - F - P. S is summed and shown on its own line, never counted. Below zero, one cause is named:
`oversubscribed` when L + F > R (the lead and the firm commitments alone are over the round), else
`pro_rata_exceeds_left` when L + F ≤ R < L + F + P; `fully_allocated` when the allocation left is exactly zero.

**Funnel.** With `q_k = r_k·r_(k+1)···r_last`, the rate to a term sheet from stage k, the conversion is `q_1` and the
expected term sheets are `E = Σ n_k·q_k`: walked stage by stage, `e_1 = n_1`, `e_k = n_k + e_(k-1)·r_(k-1)`, and
`E = e_last·r_last`. With every investor at the first stage, E = n_1·q_1, the targets times the product of the rates.
E is an expectation from the founder's own rates (each investor moving on independently), not a forecast. The targets
needed from an empty funnel are T = ceiling(W/q_1), the more needed beyond today's M = ceiling((W - E)/q_1), floored
at 0, and the investors needed at stage k ceiling(W/q_k). A stage with no rate is refused (`stage_rate_missing`); a
benchmark rate goes in only with the founder's source (`rate_basis: benchmark`, `benchmark_source`), and is flagged.

**Timing.** With cash, the phases and the months to raise, the start-raising month is the `runway_plan` scenario's own
row for the plan with no raise: its runway less the months to raise, in months from today. The runway plan's flags
`cash_never_runs_out` and `start_raising_date_passed` come through. The report shows the cash, the floor and each
phase's gross burn and revenue a month beside it; a floor or a phase's revenue that was not given is worked as none,
and its line says `not given: read as none`. Cash and phases with no months to raise are refused
(`no_months_to_raise_given`).

Flags, never a pick: `no_lead_cheque_given`, `no_pro_rata_given` (none given, so none counted: existing investors'
pro rata rights would make the allocation left smaller), `soft_commitments_not_counted`, `oversubscribed`,
`pro_rata_exceeds_left`, `fully_allocated`, `no_funnel_given`, `benchmark_rates_given`, `funnel_short_of_wanted`
(E < W), `no_runway_given`, `cash_never_runs_out` and `start_raising_date_passed`. A commitment not marked soft or firm
is refused (`commitment_kind_missing`), and so are term sheets wanted with no funnel (`no_funnel_given`) and a funnel
with no term sheets wanted (`no_term_sheet_count_given`).

### Cap table check (Altman for the fully diluted measure; the rest unverified, or a question for the lawyer)

A founder's cap table as they give it: classes numbered in order (common, each preferred series, options granted, the
unissued pool, warrants), holder lines numbered in order, each in one class, and the SAFEs and notes outstanding. It
checks the arithmetic of those figures against each other; whether any share was validly issued is for the company's
lawyer, and the report says what to ask.

1. **Totals.** A class's shares are its stated shares, else its holder lines' sum. With both, the founder says
   whether the lines are every holder of the class (`holder-lines=complete|partial`, required then, never assumed):
   complete lines are checked against the stated shares (equal or a mismatch), partial ones leave the rest printed
   as shares in no line (never an "everyone else" line of its own) and are checked only when they add up to more;
   the stated shares are used either way. The fully diluted shares FD are
   every class added up: each preferred share counts as one common share, each warrant share as exercised, and the
   unissued pool is included (Altman measures grants as "what percentage of the fully-diluted shares"). The
   outstanding stock O is common plus preferred. SAFEs and notes hold no shares until they convert, so they are in
   neither.
2. **Shares.** Each class and holder line holds shares/FD, and each common or preferred one shares/O, exactly. The
   founders' share is the founder lines over FD; the departed holders' share (vested shares held by people who have
   left, sometimes called dead equity) is the departed lines over FD. A line may carry both marks and then counts in
   each. When a class's holder lines add up to more than its stated shares, the founders' and departed holders'
   shares, the preview's lines for them and the founders' path rest on a total that does not hold those lines, so
   they are left out and flagged.
3. **Stated figures.** `--stated-percent-basis` says what the table's percents are a share of (FD or O); it is
   required with any stated percent and never assumed. A stated percent is consistent when it is the computed share
   rounded half away from zero to the places it is written with (the deal check's rounding test), or within
   `--tolerance-points` (0 by default). A column of stated percents, the classes' own when every class states one and
   the table read line by line (each class's holder lines when every line states one and they are not a partial
   list, else the class's own), is set
   against 100%: consistent when the gap is at most half a unit in the last place of each percent added (what their
   rounding can explain: three thirds written 33.33 add up to 99.99, inside 0.015 points), plus the tolerance for
   each. The stated fully diluted total is consistent only when it is FD.
4. **Authorised shares.** Each common or preferred class's shares are set against its authorised shares (what is
   left, below 0 when over), the options granted and unissued against the plan's reserve, and authorised common (every
   common class's) against FD, every share of which would be common once converted or exercised.
5. **Instruments.** Each SAFE and note is listed with its amount, cap and discount, and their amounts are totalled.
   `--preview` converts them at the next round the founder gives (its pre-money and raise, any pool top-up), through
   the round scenario above on FD and the unissued pool, and reads every line back as a share of the shares after it,
   with the round's own lines for the pool target, its timing and the new pool shares, and for what each instrument
   converts (a note's accrued interest included). No price is ever assumed: with no `--preview` nothing converts.
6. **Founders' path.** Each `--planned-round` (the dilution scenario's terms) keeps 1 - n - p of the founders'
   share. With a `--preview` the path starts from the founders' share after it (its SAFEs and notes converted), so the
   planned rounds are the rounds after the preview and must not repeat it (it would be counted twice); without one it
   starts from their share of FD today and converts no SAFE or note, and says so.
7. **Flags**, never a ruling: `holder_lines_exceed_class` (a class's lines add up to more than its stated shares),
   `percents_do_not_sum` (a column cannot be roundings of shares that add up to 100%),
   `consistent_beyond_rounding` (a percent holds by the tolerance alone), `over_authorised` (a class past its
   authorised shares, or the plan past its reserve), `common_authorised_below_fully_diluted`,
   `unconverted_instruments_present`, `departed_holders_share` and `path_leaves_out_instruments` (a path from today
   with SAFEs or notes outstanding and no preview). Each one's words
   name the question, and the ones only a lawyer can settle say to ask the company's lawyer.

### Dilution paths (the round's and the waterfall's rules; the paths' own unverified)

Up to four funding paths, each followed from today's cap table (the founders, the team, the unissued pool and each
existing series; today's SAFEs and notes hold no shares) through its own priced rounds, then sold at each of the same
exit values. It never says which path to take.

1. **Which round converts what.** Today's SAFEs and notes convert in each path's first priced round (a note
   `months_after_today` older), before that round's own; a round's own SAFEs and notes convert in it. A SAFE or note
   raised after a path's last priced round (`unconverted`) never converts here, so that path's final ownership and
   every exit read "not computed: set at the next priced round": a number there would leave that SAFE out. A path with
   no round and nothing outstanding is today's cap table at each exit.
2. **Each round.** A round given by its post-money has pre-money V = post-money - I, exactly (the YC user guide); with
   its pool in the post-money, the stated post-money is read as the value before the pool top-up, and flagged. The
   round itself is the round scenario above (price, conversions, pool top-up), worked on every share after the round
   before (exact, often fractional). The pool percent is either the new pool's share after the round
   (`new_pool_share`: P/T = q) or the whole unissued pool's (`unissued_pool_target`: (U + P)/T = q), never assumed;
   any `pool_granted_before_round` moves from the pool to the team before the round is priced.
3. **The cap table after it.** The founders keep their shares; each converted SAFE or note becomes its own class on
   the round's series terms, owed its multiple of the amount converted, and the round's investors a class owed their
   multiple of I. Ownership is each group's shares over every share (Altman's fully diluted measure), SAFEs and notes
   not yet converted left out. In round k the founders keep T(k-1)/T(k) of their share (PG's "the (100 - n)% you have
   left"), which is the dilution scenario's 1 - n - p when nothing converts and the pool is a new pool in the
   pre-money.
4. **Each exit.** The waterfall scenario above on the path's classes after its last round; common is the founders,
   the team and, with `pool_at_exit` `as_common`, the unissued pool. The founders' take-home is their payout, before
   tax, fees, escrow or earn-outs. Each path's payouts are split to the cent by largest remainder, so they add up to
   the exit.
5. **Cash and differences.** A path's cash raised is every round's investment plus the SAFEs and notes the path
   itself raises (today's are left out, and so is note interest). Every difference from path 1 (cash raised, final
   ownership, take-home) is worked on the exact values and rounded once, and only between paths that are both
   computed. Each exit value is applied to every path as given: a path that raises more is not assumed to sell for
   more, so a difference usually favours the path that raised less. No exit is weighted by a chance.
6. **Flags**, never a pick: `safe_only_path`, `existing_instruments_not_converted`, `instruments_after_last_round`,
   `no_raise_path`, `pool_already_large_enough`, `pool_grants_not_given`, `pool_in_post_money_dilutes_investor`,
   `post_money_read_before_pool`, `conversions_bought_by_pre_money`, `discount_beat_cap`, `note_interest_converts`,
   `note_interest_approximate`, `mfn_safe_on_given_terms`, `down_round`, `below_existing_series_price`,
   `participating_series` and `founders_paid_nothing`. The report prints each one's meaning beside it, and the MCP
   tool returns the same words with its result; the vc-dilution-scenarios skill's flag table adds what to do.

### Priced term sheets compared (the round's and the waterfall's rules; the comparison's own unverified)

One to four priced term sheets, numbered in the founder's order and never reordered, each worked on its own on one cap
table: the founders, the team's issued common and granted options (G), the unissued pool (U), any existing series, and
the SAFEs and notes outstanding, which convert in every sheet's round, the same amount under every sheet (one closing).
Nothing is ranked.

1. **Each sheet's round.** V is the sheet's pre-money, or its post-money less the investment, exactly (the YC user
   guide); the headline post-money is V + I. The price, the SAFE and note conversions and the pool top-up are the round
   scenario above, with the target counting the unissued pool alone or, when the founder says the sheet counts them,
   the unissued pool and the granted options (U + G + P over T). The new money's shares are N = I/p and every share
   after is T = C + P + N.
2. **What the pre-money buys.** The effective pre-money is (FD - U)·p, the pre-round holders' shares at the sheet's
   price (the deal check's definition); with no top-up it is (FD - U)·V/FD, not V. The pre-money is split into what it
   buys: the pre-round holders, the unissued pool, a new pool made in the pre-money, and the converted SAFE and note
   shares, to the cent by largest remainder, adding up to V.
3. **Ownership.** Each holder group's shares over T: founders, team, option pool, SAFE and note holders, existing
   investors and the new money.
4. **Each exit.** The waterfall scenario on the sheet's classes: each existing series as given, each converted SAFE or
   note on the sheet's series terms owed its multiple of the amount converted (not of its shares at the sheet's
   price), and the new money owed its multiple of I. Who is paid as common is the founder's answer, never a default:
   the unissued pool only with `pool_at_exit` `as_common`, the granted options only with `granted_options_at_exit`
   `exercised`. Each class's convert-or-stay choice is shown, and each sheet's payouts are split to the cent.
5. **A stated price.** It is consistent when it is the computed price rounded half away from zero to the places it is
   typed with, at least two; a price that is the computed one cut down instead is flagged. The pre-money shares the
   stated price implies (V over it) are set beside the computed ones.
6. **Differences.** Only against a reference sheet the founder names, sheet k less the reference, on the exact values
   and rounded once; payouts are compared only between sheets that raise the same amount.
7. **Flags**, never a ranking: `one_sheet_only`, `amounts_differ`, `different_pools_paid_at_exit`,
   `pool_in_pre_money_lowers_price`, `pool_in_post_money_dilutes_investor`, `post_money_excludes_pool_top_up`,
   `pool_already_large_enough`, `conversions_bought_by_pre_money`, `discount_beat_cap`, `note_interest_converts`,
   `converted_below_sheet_price`, `price_below_existing_series_price`, `seniority_assumed_pari_passu`,
   `stated_price_mismatch` and `stated_price_rounded_down`. Control terms (board seats, protective provisions, vetoes)
   are no input; the vc-term-sheet-compare skill quotes them from each sheet.

### Founder split (definitions; the vesting scenario's schedule; the rest unverified)

The founders' own split of the founder stock, worked exactly into whole shares, with the option-pool reserve, vesting
at a month and one departure. No factor (role, time, capital, idea) is scored and no split is called fair: the
percents, points or share counts are the founders' own.

1. **Each founder's share.** Every founder gives the split the same way: a percent of the founder stock (s = p/100,
   the percents adding up to exactly 100), points (s = w over the points in all, normalised, so 3, 3, 2, 1 is a split
   in ninths) or a share count (s = h over the counts' sum, which is then the founder stock N). Definitions, no source
   needed.
2. **The share base.** A reserve given in shares is used as given: FD = N + R, or N = FD - R with a fully diluted
   target. A reserve given as a percent r of the fully diluted shares (never of the founder stock) is
   floor(N·r/(1 - r)) beside the founder stock (the reserve that is exactly r of N + R, the option-pool shuffle's
   post-money top-up with no investor and no existing pool) or floor(FD·r) inside a fully diluted target, rounded down
   to a whole share as the pool scenario's `whole_shares` mode does; the exact reserve is shown beside it. With no
   reserve, FD = N. The total the founders give (N, the share counts or FD) is kept exactly. Unverified arithmetic and
   this calculator's rounding convention.
3. **Whole shares by largest remainder** (percents and points). Each founder gets floor(s·N); the shares left over go
   one each to the largest remainders, ties to the founder listed first (the rule the money split uses for cents), so
   the whole shares add up to N and each differs from the exact split by less than one share. Share counts are used as
   given. Unverified (this calculator's convention).
4. **Ownership.** Each founder's whole shares over N and over FD; the reserve is R/FD. FD holds the founder stock and
   the reserve only (Altman measures grants as "what percentage of the fully-diluted shares"): no SAFE, note or other
   holder exists at a split.
5. **The equal split,** an arithmetic baseline and never a recommendation: 1/n of N for each of the n founders with a
   share above 0, N/n exact shares (not rounded to whole shares) and N/(n·FD) of the fully diluted shares. The
   founders' split less the equal split is not shown. A definition, no source needed.
6. **Vesting at the month asked about.** The vesting scenario above, unchanged, on each founder's own clock: the
   vesting month is the month asked about less the founder's start offset (negative when vesting began before the
   split), clamped to 0..600 for the arithmetic only. A figure is worked only when every term it reads is given (the
   schedule, the cliff and the start month always, the acceleration term when a change of control falls at or before
   the month asked about or the departure); a missing term is named, never filled in. Whether acceleration fires is
   decided on the company's months first: a single trigger at the change of control, for a founder still in service
   then; a double trigger at the departed founder's departure, at or after the change of control, only when the
   founders say that departure counts. An acceleration percent is of the shares still unvested when it fires. Vested
   shares are rounded down to a whole share. Altman's schedule is cited for the shape only; the offset, the clamp and
   the company-clock decision are unverified.
7. **A departed founder.** One founder leaves at a month on the company's clock: they keep what has vested by then
   (rounded down) and the rest returns to the company, never to another founder. The percents after it are shown two
   ways, each labelled and neither called the result, since the stock agreement and the board decide which applies:
   held (the returned shares stay outstanding and every percent is on the unchanged FD, the reserve also shown with
   the returned shares added to it) and cancelled (every percent on FD less the returned shares). A founder whose needed
   terms are not all given has a departure that is not worked. Unverified: the stock agreements, any repurchase price
   and which departures count for a double trigger are questions for the company's lawyer.
8. **Flags**, never a pick: `weights_normalised`, `founder_gets_no_stock`, `split_rounded_to_whole_shares`,
   `rounding_tie_broken_by_order`, `founder_rounded_to_zero_shares`, `no_reserve_given`, `reserve_rounded`,
   `vesting_not_given`, `vesting_field_missing`, `acceleration_not_given`, `vesting_terms_differ`,
   `founder_fully_vested_at_issue`, `no_as_of_month_given`, `acceleration_fired`, `departure_before_cliff`,
   `departure_after_as_of_month` and `departure_not_worked`. The report prints each one's meaning beside it, and the
   MCP tool returns the same words with its result; the vc-founder-split skill's flag table adds what to do.

### Acquisition proceeds (NVCA model charter for the escrow conventions; one merger agreement for the option cash-out; the rest unverified)

What each holder group takes home from an acquisition LOI: the founders, the other common, each preferred series and
each option line, at close, with the escrow released, at the founder's own expected part of the earn-out and at most.
Every term is the founder's own: the escrow convention, whether the earn-out is on top of the price or inside it, a
carve-out's source, each series' terms and rank. Nothing estimates whether an earn-out will be earned, and nothing says
whether to sign.

| Symbol | Meaning                                                                                      |
| ------ | -------------------------------------------------------------------------------------------- |
| H      | the headline price, escrow included, read as the price before the debt given comes off       |
| D, F   | the debt repaid at close and the transaction fees                                            |
| X      | the escrow or holdback (0 for none)                                                          |
| E      | the earn-out at most (0 for none): E_in when it is inside the price, E_top when on top of it |
| q      | the founder's own part of the earn-out: the partial percent / 100, or the partial amount / E |
| C      | the carve-out (0 for none): C_p when it comes from the price                                 |
| W(S)   | each holder group's payout when the charter's waterfall splits the amount S (step 6)         |

1. **Closing cash** the holders share: N = H - D - F - C_p - E_in - X. A definition. One public merger agreement takes
   debt and fees off its price the same way (RBS Global, Section 2.1(c), quoted in the assumptions): one deal's
   definition, not a standard; the LOI's own definition of its price governs.
2. **Points.** S_close = N; S_none = N + X (the escrow released, none of the earn-out earned); S_part = N + X + qE (only
   with the founder's part); S_most = N + X + E. A definition.
3. **The escrow convention.** Contingent consideration: P_close = W(S_close) and P_none = W(S_none), so the closing
   cash is split as if it were all there is and the released escrow on top of it. Withheld pro rata: P_none = W(S_none)
   and P_close = P_none × S_close / S_none, so the escrow is split with the closing proceeds and withheld from each
   holder in proportion. NVCA model charter, Section 2.3.4, with its Additional Consideration and Initial Consideration
   brackets. An option line is scaled like every holder, on its payout net of the strike: unverified, since the
   footnote speaks only of stockholders. P_none, P_part and P_most are the same under both conventions; only P_close
   differs.
4. **The earn-out.** P_part = W(S_part) and P_most = W(S_most): the waterfall re-applied to everything paid by then
   (the NVCA footnote: "re-applied to ensure that the aggregate consideration is allocated as it would have been as if
   the closing and post-closing payments were made at a single time"), so a series can take its preference at close
   and convert at a later point.
5. **What is at stake**, per holder: escrow at risk = P_none - P_close (adding up to X), earn-out at stake = P_most -
   P_none (adding up to E), and earned at the founder's part = P_part - P_none. A definition.
6. **Option lines, cheapest first.** With p the common's per-share part of a waterfall run, line i takes n_i·(p - k_i)
   when its strike k_i is below p, else nothing, and the strikes of the lines in the money are added back to the
   amount (RBS Global, Section 2.1(d): "minus (ii) the aggregate cash exercise price"). W(S) runs the waterfall with no
   option in, then, while the next line by strike has k below p, adds n·k to the amount and n to the common and runs
   it again. A line brought in lowers p but leaves it above its own strike, so every line in stays in the money and the
   scan takes at most one run more than there are lines. A line at the money or underwater takes nothing. Net exercise
   pays the same dollars: the holder keeps n·(1 - k/p) shares, worth n·(p - k), and p solves the same equation,
   p = (R + K) / (C' + Σ n), with R what is left after the preferences, C' the other takers' shares and K the strikes
   added back (a definition).
7. **Convert or stay.** Each series converts exactly when that pays it strictly more, the others' choices held fixed:
   the waterfall's own search, from none converting, with the option scan inside each choice. A search that does not
   settle is refused (`NoConversionEquilibrium`), and so is a payout that would fall from one point to the next
   (`ProceedsFellBetweenPoints`): the terms may have more than one stable choice.
8. **A carve-out.** On top of the price, it is its own line, outside every total (Lowenstein Sandler). From the price,
   it comes out of the closing cash, paid in full at close ahead of every holder (Fenwick & West: "treated as a company
   debt"; paying all of it at close is unverified), and what it costs each holder is shown at close and at most: the
   holder's payout with C_p added back to the amount, less its payout as given. At each point the costs add up to C_p.
9. **The founders' share of the price:** at close, the founders' P_close / H; at most, their P_most / (H + E_top). An
   on-top carve-out is in neither. A definition.
10. **The other convention:** with an escrow, every holder's at-close payout under the convention not given is shown
    too, so the founder sees what the charter's word is worth.
11. **Flags**, never a recommendation: `nothing_paid_at_close`, `common_paid_nothing_at_close`,
    `common_paid_nothing_at_most`, `escrow_borne_below_paid_preferences`, `escrow_convention_changes_payouts`,
    `conversion_changes_between_points`, `options_not_in_the_money_at_close`, `options_not_in_the_money_at_most`,
    `partial_earn_out_not_given`, `headline_counts_earn_out`, `carve_out_comes_from_price`, `carve_out_paid_by_buyer`,
    `stock_consideration`, `no_series_given` and `no_option_lines_given`. The report prints each one's meaning beside
    it, and the MCP tool returns the same words with its result; the vc-acquisition-loi-review skill's flag table adds
    what to do.

### Option grant check (26 CFR 1.409A-1 for the 12 months and the exercise price; the rest unverified)

Each option or restricted stock grant set beside the valuation in effect at its grant date. Every date and value is the
founder's own, from the company's records and its valuation reports; nothing estimates a fair market value, and no flag,
nor the absence of one, says a grant meets section 409A or a safe harbor.

| Symbol  | Meaning                                                                                                 |
| ------- | ------------------------------------------------------------------------------------------------------- |
| g       | a grant's date                                                                                          |
| v       | the valuation in effect: the latest effective date on or before g (none: `no_valuation_before_grant`)   |
| V       | that valuation's value per common share, as the valuation states it                                     |
| P       | the grant's exercise price per share (for restricted stock, the price paid per share)                   |
| A(d, m) | the date m calendar months after d: the same day of the month, or the month's last day when it has none |

1. **Age at the grant**: g - v in days, and the whole calendar months from v to g, the most m with A(v, m) on or before
   g. A definition.
2. **The 12 months**: flagged `valuation_older_than_12_months` when g is after A(v, 12). A grant on A(v, 12) is not
   flagged and one the day after is, though both are 12 whole months on; a valuation of 29 February reaches 28
   February. The 12 are the regulation's ("no more than 12 months before the relevant transaction"); counting them in
   calendar months is unverified. That sentence is about options, so when restricted stock carries the flag its words
   say so and ask the accountant and counsel what the valuation's age means for the holder, as for the price below.
3. **Rounds since**: each priced round whose closing date c has v < c ≤ g, flagged `priced_round_after_valuation`; a
   round on v's own date is not counted. Whether a round is a material event is never said: the flag asks the valuation
   provider and counsel.
4. **Price against value**: P - V, exact. Below 0 it is flagged `exercise_price_below_valuation` for an option or an
   early-exercised option (the regulation: "exercise price may never be less than the fair market value of the
   underlying stock") and `purchase_price_below_valuation` for restricted stock, since that sentence is about options.
   A price equal to V is not flagged. P, V and P - V are shown to 6 places, or to every place P or V is typed with when
   that is more, so the figure beside a flag is the exact one: a price of 0.4999999 against 0.5 prints $0.4999999 and
   $-0.0000001, never $0.500000 and $0.000000.
5. **Totals**: grants and grants flagged per kind (option, restricted stock, early-exercised option) and in all.
6. **Refused**: two valuations on one date (which is in effect would be a guess), a negative price, a value per share of
   0, a date outside 1900 to 2199, and a vesting start more than 120 months either side of its grant date (shown as
   given, in no figure).

### Board check (8 Del. C. § 141(b) and (f) for the quorum, the vote and the consents; the rest unverified)

Each seat a founder's voting agreement names set against its ownership threshold after a round, and the board's own
arithmetic. Every seat, threshold and holding is the founder's own, from the voting agreement and the cap table;
nothing reads the agreement, and no figure or flag says a seat, a vote, a quorum or a consent is valid or what happens
to a seat.

| Symbol | Meaning                                                                                                    |
| ------ | ---------------------------------------------------------------------------------------------------------- |
| N      | the board's size: the total number of directors                                                            |
| H      | the designating group's holding: its shares of the named class (of several named, added up), or its as-converted total |
| S      | a share threshold, as given                                                                                |
| p      | a percent threshold, as a share of the whole (10% is 1/10)                                                 |
| O      | the outstanding capital stock on an as-converted basis, as the cap table states it; never the groups given added up |
| Q      | the quorum used: the one the charter or bylaws set, or the majority                                        |

1. **A share threshold**: H - S, flagged `below_threshold` below 0. A holding equal to S is not flagged.
2. **A percent threshold**: the fewest whole shares at or above p·O, ⌈p·O⌉; then H - ⌈p·O⌉, flagged below 0. A
   whole-share holding is at or above p·O exactly when it is at or above ⌈p·O⌉, so the difference is exact: a holding
   one share under reads -1 even when H/O and p print as the same percent to four places.
3. **The quorum**: a majority of N, the fewest whole directors more than half, ⌊N/2⌋ + 1 (§ 141(b): "A majority of the
   total number of directors shall constitute a quorum for the transaction of business unless the certificate of
   incorporation or the bylaws require a greater number.").
4. **The floor**: a third of N, rounded up to whole directors, ⌈N/3⌉ (§ 141(b): "in no case shall be less than ⅓ of
   the total number of directors"); rounding up is unverified. A quorum given below the majority is flagged
   `quorum_below_majority`, below the floor `quorum_below_floor`; each flag asks counsel.
5. **The votes**: with n directors present, n from Q to N, a majority of them is ⌊n/2⌋ + 1 (§ 141(b): "The vote of
   the majority of the directors present at a meeting at which a quorum is present shall be the act of the board of
   directors unless the certificate of incorporation or the bylaws shall require a vote of a greater number.").
6. **Action without a meeting**: N consents, every director (the opening of § 141(f): "Unless otherwise restricted by
   the certificate of incorporation or bylaws, (1) any action required or permitted to be taken at any meeting of the
   board of directors or of any committee thereof"); counting every director is unverified.
7. **Refused**: more seats than N, a quorum above N, a board of 0 or more than 50, a percent over 100 or at 0, a share
   threshold without its class or with a class listed twice, both forms on one seat, a threshold whose group or class
   is not among the holdings, a percent threshold with no O given (the groups given are never added up in its place: a
   group left out would make the ones given read as the whole), a negative share count, an outstanding total below the
   groups' as-converted totals, and a label used twice.

</details>

## Worked examples

**PG's YC example.** Selling 7% for a 10% better outcome:

```
equity_calculator investor --equity-percent 7 --outcome-multiplier 1.10
  Value ratio R             1.023000x  (1 - n)·m: what the holders keep vs. before
  Break-even multiplier m*  1.075269x  1/(1 - n)
  Break-even growth g*        7.5269%  n/(1 - n) = m* - 1
  Verdict                      accept  accept: R > 1; break_even: R = 1; reject: R < 1
```

At m = 1.05 it is a reject. Selling 50% for m = 2 breaks even. PG's Sequoia example (30%, "1/.7 = 1.43") accepts at
m = 1.43 and rejects at m = 1.428.

**PG's hire.** A hire who adds 20%, costs $60k a year and joins at a $2M valuation, with a 50% margin:

```
equity_calculator employee --gain-percent 20 --annual-cost 60000 --valuation 2000000 --margin-percent 50
  Break-even stake n                             16.6667%  (i - 1)/i, floored at 0
  Stake the salary costs                          4.5000%  stock cost / valuation
  Retail stake                                   11.1111%  n/(1 + margin)
  Rule-of-thumb offer                             6.6111%  retail - salary's stake, floored at 0
```

PG's own numbers are 16.7%, 4.5%, 11.1% and "an offer of 6.6%".

**The pool shuffle.** 10M fully diluted shares, 0.5M of them unissued pool, an $8M pre-money, $2M invested and a 10%
target:

|                           | Pool in the pre-money | Pool in the post-money |
| ------------------------- | --------------------- | ---------------------- |
| New pool shares P         | 857,142.857           | 833,333.333            |
| Price per share p         | $0.736842             | $0.800000              |
| Investor's shares N       | 2,714,285.714         | 2,500,000              |
| Holders / pool / investor | 70% / 10% / 20%       | 71.25% / 10% / 18.75%  |
| Effective pre-money       | $7,000,000            | $7,600,000             |

With 2M of the 10M already unissued, the pool meets the target without new shares. Then P = 0, p = $0.80, N = 2.5M and
T = 12.5M, so the holders own 64%, the pool 16% and the investor 20%.

**Two SAFEs in a priced round.** 10M fully diluted shares (0.5M unissued pool), a $16M pre-money, $4M invested, a 10%
pool target in the pre-money, and two SAFEs: $500k on a $5M cap and $1M on a $10M cap:

```
equity_calculator round --fully-diluted-shares 10000000 --unissued-pool-shares 500000 --pre-money 16000000 \
    --investment 4000000 --target-pool-percent 10 \
    --safe "500000 valuation-cap=5000000" --safe "1000000 valuation-cap=10000000"
```

sigma = 0.5/5 + 1/10 = 20%, so C = 10M/0.8 = 12.5M. The SAFEs convert at $0.40 and $0.80, 1,250,000 shares each.
p = (16M - 0.1·20M)/(12.5M - 0.5M) = $1.166667, P = 1,214,285.714 and N = 3,428,571.429, so T = 17,142,857.143 and
post-money is $20,000,000.00. One pass settles it.

| Holder            | Shares        | Ownership | Value at p     |
| ----------------- | ------------- | --------- | -------------- |
| Existing holders  | 9,500,000     | 55.4167%  | $11,083,333.34 |
| SAFE 1 ($5M cap)  | 1,250,000     | 7.2917%   | $1,458,333.33  |
| SAFE 2 ($10M cap) | 1,250,000     | 7.2917%   | $1,458,333.33  |
| Option pool       | 1,714,285.714 | 10.0000%  | $2,000,000.00  |
| Investor          | 3,428,571.429 | 20.0000%  | $4,000,000.00  |

Give SAFE 2 a $40M cap and a 20% discount instead (`--safe "1000000 valuation-cap=40000000 discount-percent=20"`):
its cap price, $3.257399, is above its discount price, $0.950785, so it converts at the discount. That takes 2 passes
and gives p = $1.188482, SAFE 1 7.2971% and SAFE 2 6.2500%.

**A note.** 10M fully diluted shares (no pool), a $10M pre-money, $2M invested, no pool target, and a $500k note at
8% for 18 months with a $6M cap (`--note "500000 interest-rate-percent=8 months-outstanding=18
valuation-cap=6000000"`). It names neither term, so it compounds yearly with a fractional-power stub: it owes
500,000·1.08^1.5 = $561,184.46 (marked approximate), $61,184.46 of interest, which converts at the cap price
$6M/10M = $0.60: 935,307.433 shares. C = 10,935,307.433 and p = $0.914469. The existing holders own 76.2058%, the
note 7.1276% and the investor 16.6667%. The same note with `stub-rule=simple` owes $561,600.00 (a year compounded,
the half-year stub simple), with `compounding=simple` $560,000.00 ($60,000 of simple interest), and with
`compounding=monthly` $563,523.97 (18 whole months, so exact).

**Dilution.** A holder with 50% through three rounds, each `investor-percent` / `pool-percent`: 20/10, 20/5, 15/0:

| Round | Stake kept (1 - n - p) | Stake after | Stake lost |
| ----- | ---------------------- | ----------- | ---------- |
| 1     | 70%                    | 35.0000%    | 15.0000%   |
| 2     | 75%                    | 26.2500%    | 8.7500%    |
| 3     | 85%                    | 22.3125%    | 3.9375%    |

The stake lost in all is 27.6875%, and 44.6250% of the first stake is kept.

**Vesting.** A 48,000-share grant on the default 4 years with a 1-year cliff has nothing vested at month 11, 12,000
at month 12 and 30,000 at month 30. At month 30 with a $0.50 strike and $2 common, exercising costs $15,000.00, the
spread is $1.50 and the intrinsic value is $45,000.00: **in_the_money**. A single trigger of 50% at a change of
control in month 24 adds 12,000 (half of the 24,000 unvested then), so 36,000 (75%) are vested at month 24. A double
trigger of 100% with a termination in month 24, after a change of control in month 20, vests all 48,000.

**The waterfall.** 7M common shares; class A has 2M shares and $5M invested, class B 1M shares and $10M invested,
both 1x non-participating:

| Exit, terms                    | A                                           | B                                | Common         | Passes |
| ------------------------------ | ------------------------------------------- | -------------------------------- | -------------- | ------ |
| $50M, one rank                 | converts: $8,888,888.89 ($4.444444 a share) | stays: $10,000,000.00            | $31,111,111.11 | 2      |
| $12M, B at rank 1, A at rank 2 | stays: $2,000,000.00                        | stays: $10,000,000.00            | $0.00          | 1      |
| $40M, A capped at 3x           | stays: $10,555,555.56                       | stays: $10,000,000.00            | $19,444,444.44 | 1      |
| $70M, A capped at 3x           | stays at its cap: $15,000,000.00            | stays: $10,000,000.00            | $45,000,000.00 | 1      |
| $100M, A capped at 3x          | converts: $20,000,000.00                    | ties at $10,000,000.00 and stays | $70,000,000.00 | 2      |

**Checking a raise (Company B, made up).** An $8M Series A at $32M pre ($40M post) for 20%, two post-money SAFEs ($1M
at a $10M cap, $1.5M at a $15M cap), a pool topped up to 10% in the pre-money, and founders at 90% of 10M fully
diluted shares, 400,000 of them the unissued pool. The deck says the founders keep 72%:

```
equity_calculator deal_check --investment 8000000 --pre-money 32000000 --post-money 40000000 \
    --stated-investor-percent 20 --fully-diluted-shares 10000000 --unissued-pool-shares 400000 \
    --target-pool-percent 10 --safe "1000000 valuation-cap=10000000" --safe "1500000 valuation-cap=15000000" \
    --holder-percent 90 --stated-holder-percent 72
  Price per share (p)                                                            $2.314050  the round's price
  Effective pre-money                                                       $22,214,876.03  (FD - U)·p: the pre-round holders' shares at the round price
  After: holder group                                                             52.0661%  h·kept
  After: SAFE 1                                                                    7.2314%  shares/T
  After: SAFE 2                                                                    7.2314%  shares/T
  After: option pool                                                              10.0000%  (U + P)/T
  After: investors                                                                20.0000%  N/T
  Share of their stake every pre-round share keeps                                57.8512%  FD/T, or V/(V + I) with no share counts
  Pre-money pays for: SAFE and note shares                                   $5,785,123.97  converted shares·p
  Post-money: verdict                                                           consistent  within the tolerance is consistent
  Investors' percent: verdict                                                   consistent  within the tolerance, or rounding to the deck's, is consistent
  Holder group's percent after: the deck says                                     72.0000%  given
  Holder group's percent after: the calculator gives                              52.0661%  h·(share every pre-round share keeps)
  Holder group's percent after: difference                                       -19.9339%  computed - stated
  Holder group's percent after: verdict                                           mismatch  within the tolerance, or rounding to the deck's, is consistent
  Overall verdict                                                                 mismatch  mismatch if any check is; consistent if all are; not_checked with none
```

The post-money and the 20% hold; the 72% does not. It counts only the new investors' 20% against the founders, and
leaves out the SAFEs and the pool top-up, both paid for out of the pre-money: every pre-round share keeps 57.8512% of
its stake. The report also flags
`pool_in_pre_money_lowers_price` and `conversions_bought_by_pre_money` as what a VC is likely to ask about.

**How long a raise lasts (Company W, made up).** $500k in the bank; months 1 to 3 spend $120k a month with $10k of
revenue, months 4 to 12 spend $220k with $25k, and from month 13 $300k with $60k. The downside has half the revenue.
$3M or $4M raised now; the milestone is month 15, with 6 months to raise the next round:

```
equity_calculator runway_plan --cash-on-hand 500000 --phase "from-month=1 gross-burn=120000 revenue=10000" \
    --phase "from-month=4 gross-burn=220000 revenue=25000" --phase "from-month=13 gross-burn=300000 revenue=60000" \
    --downside-revenue-percent 50 --raise "amount=3000000" --raise "amount=4000000" --milestone 15 --months-to-raise 6
  Runway, plan, no raise                                                       3.87 months  months until cash less the floor goes below zero
  Start raising by, plan, no raise                                            -2.13 months  runway - months to raise
  Runway, plan, raise 1                                                       17.90 months  months until cash less the floor goes below zero
  Runway, plan, raise 2                                                       22.06 months  months until cash less the floor goes below zero
  Runway, downside, no raise                                                   3.75 months  months until cash less the floor goes below zero
  Runway, downside, raise 1                                                   16.77 months  months until cash less the floor goes below zero
  Runway, downside, raise 2                                                   20.47 months  months until cash less the floor goes below zero
  Milestone 1 (month 15), plan, raise 1: verdict                                     short  covered when the runway reaches month 21
  Milestone 1 (month 15), plan, raise 2: verdict                                   covered  covered when the runway reaches month 21
  Milestone 1 (month 15), downside, raise 1: verdict                                 short  covered when the runway reaches month 21
  Milestone 1 (month 15), downside, raise 2: verdict                                 short  covered when the runway reaches month 21
  Required raise, milestone 1, plan, landing month 0                         $3,745,000.00  smallest raise keeping cash at or above the floor to month 21 (rounded up to the cent)
  Required raise, milestone 1, downside, landing month 0                     $4,142,500.00  smallest raise keeping cash at or above the floor to month 21 (rounded up to the cent)
```

With no raise the cash lasts 3.87 months, so the next raise is already late. $3M lasts 17.90 months, short of month
21; $4M lasts 22.06 months on the plan but 20.47 on the downside, short there too. The smallest raise that reaches
month 21 now is $3,745,000.00 on the plan and $4,142,500.00 on the downside. The report also flags
`milestone_short_on_plan`, `downside_short_where_plan_covers`, `start_raising_date_passed` and `runway_below_band`.

**Traction a VC will recompute (Company AM, made up).** Over 12 months, monthly recurring revenue went from $80k
to $100k: $24k new, $6k expansion, $2k downgrades and $8k cancelled. Last month's revenue was $125k, $25k of it
implementation fees, and the net burn was $1.8M. The deck says $1.5M ARR, 125% net revenue retention and a 6.25x
burn multiple:

```
equity_calculator metrics_check --period-months 12 --starting-recurring 80000 --new-recurring 24000 \
    --expansion-recurring 6000 --contraction-recurring 2000 --churned-recurring 8000 \
    --month-total-revenue 125000 --month-one-time-revenue 25000 --net-burn 1800000 \
    --stated-arr 1500000 --stated-nrr-percent 125 --stated-burn-multiple 6.25
  ARR at the end of the period                                                   $1,200,000.00  k·(S + N + E - C - X)
  Run-rate (12 x the month's revenue)                                            $1,500,000.00  12·T
  Gross revenue retention (12 months)                                                 87.5000%  (S - C - X)/S
  Net revenue retention (12 months)                                                   95.0000%  (S + E - C - X)/S
  Burn multiple                                                                      7.500000x  net burn / net new ARR
  Burn multiple on new ARR only                                                      6.250000x  net burn / new ARR
  ARR: verdict                                                                        mismatch  within the tolerance is consistent
  Net revenue retention: verdict                                                      mismatch  within the tolerance, or rounding to the deck's, is consistent
  Burn multiple: verdict                                                              mismatch  within the tolerance, or rounding to the deck's, is consistent
  Overall verdict                                                                     mismatch  mismatch if any figure is (an unlabelled churn holds when any basis does); else not_checked with none checked or one left unchecked; else consistent
```

ARR is 12 × $100k = $1,200,000; the $1.5M is the run-rate, with the fees in it. Net revenue retention is 95%, not
125%: the 125% is ending over starting recurring revenue, which counts the new customers. The burn multiple is
7.5x on net new ARR; the deck's 6.25x divides by new ARR alone, before churn and downgrades. The report also flags
`stated_arr_matches_run_rate`, `run_rate_includes_non_recurring`, `stated_nrr_includes_new`,
`stated_burn_multiple_uses_new_not_net_arr` and `burn_multiple_above_band` as what a VC is likely to ask about.

**LTV, the Rule of 40 and the magic number (Company DL, made up).** In one month, monthly recurring revenue went from
$200k with $20k new, $2k expansion, $1k downgrades and $3k cancelled; 25 new customers, 10 of them from paid channels,
for $150k of sales and marketing. Gross margin is 80%, contribution margin 60%, and the average account pays $2k a
month. The founder's own figures: revenue grew 70% over the year, the EBITDA margin is -35%, and quarterly revenue went
from $510k to $600k on $450k of sales and marketing in the earlier quarter. The deck says LTV $100k, LTV/CAC 10x, Rule
of 40 35% and a magic number of 0.2:

```
equity_calculator metrics_check --period-months 1 --starting-recurring 200000 --new-recurring 20000 \
    --expansion-recurring 2000 --contraction-recurring 1000 --churned-recurring 3000 --customers-new 25 \
    --customers-new-paid 10 --sales-marketing-spend 150000 --gross-margin-percent 80 --arpa 2000 \
    --contribution-margin-percent 60 --revenue-growth-percent 70 --profit-margin-percent=-35 \
    --profit-margin-basis ebitda --quarter-revenue 600000 --prior-quarter-revenue 510000 \
    --prior-quarter-sales-marketing-spend 450000 --stated-ltv 100000 --stated-ltv-to-cac 10 \
    --stated-rule-of-40-percent 35 --stated-magic-number 0.2
  LTV (contribution margin)                                              $60,000.00  ARPA × the period's units × margin / gross revenue churn
  LTV on revenue alone                                                  $100,000.00  ARPA × the period's units / gross revenue churn
  LTV on gross margin                                                    $80,000.00  ARPA × the period's units × gross margin / gross revenue churn
  LTV/CAC                                                                10.000000x  LTV / blended CAC
  Rule of 40 (growth + EBITDA margin)                                      35.0000%  revenue growth + margin, as given
  Magic number (on revenue)                                               0.800000x  4·(quarter revenue - prior quarter's) / prior quarter's spend
  Magic number without the 4                                              0.200000x  (quarter revenue - prior quarter's) / prior quarter's spend
  LTV: verdict                                                             mismatch  within the tolerance is consistent
  LTV/CAC: verdict                                                       consistent  within the tolerance, or rounding to the deck's, is consistent
  Rule of 40: verdict                                                    consistent  within the tolerance, or rounding to the deck's, is consistent
  Magic number: verdict                                                    mismatch  within the tolerance, or rounding to the deck's, is consistent
  Overall verdict                                                          mismatch  mismatch if any figure is (an unlabelled churn holds when any basis does); else not_checked with none checked or one left unchecked; else consistent
```

Gross revenue churn is ($1k + $3k) / $200k = 2% for the month, so LTV is $2k × 60% / 2% = $60,000; the deck's $100k is
the same sum with no margin taken out, which `stated_ltv_uses_revenue_not_margin` names. LTV/CAC is $60,000 / $6,000 =
10x, consistent: the deck's 10x is on margin, though its LTV is not. The Rule of 40 is 70% - 35% = 35%, consistent,
and no line is set for it. The magic number is 4 × $90k / $450k = 0.8; the deck's 0.2 leaves out the 4 that turns the
quarter's change into a year's, which `stated_magic_number_not_annualised` names. No benchmark is set for any of the
four.

**A market built bottom-up (Company AW, made up).** Software for vet clinics: 18,000 independent clinics at $400 a
month, 60% of them reachable today, 900 to win and 45 customers now; and 400 multi-site groups, 15 locations each at
$300 a location a month, 50% reachable, 10% of those to win and 2 customers now. An analyst's figure of $2.1B a
year matches the founder's definition for 40% of it. The plan needs $8M a year from this market in 5 years, today's
revenue is $324k a year (its 47 customers at its own prices), and the deck says the TAM is $120M. The founder's own ranges: price $300 to $500, clinics to
win 600 to 1,200, the groups' share 5% to 15%:

```
equity_calculator market_sizing \
    --segment "customers=18,000 price=400 price-period-months=1 serviceable-percent=60 obtainable-customers=900 customers-today=45" \
    --segment "customers=400 price=300 price-period-months=1 units-per-customer=15 serviceable-percent=50 obtainable-percent=10 customers-today=2" \
    --top-down "amount=2,100,000,000 comparable-percent=40" --som-years 5 --annual-revenue-today 324000 \
    --som-target 8000000 --stated-tam 120000000 \
    --sensitivity "field=price segment=1 values=300/500" --sensitivity "field=obtainable-customers segment=1 values=600/1,200" \
    --sensitivity "field=obtainable-percent segment=2 values=5/15"
  Segment 1: annual revenue per customer                                         $4,800.00  price × 12 / months covered × units × take rate
  Segment 2: annual revenue per customer                                        $54,000.00  price × 12 / months covered × units × take rate
  Total TAM                                                                $108,000,000.00  sum of the segments
  Total SAM                                                                 $62,640,000.00  sum of the segments
  Total SOM customers                                                                  920  sum of the segments
  Total SOM                                                                  $5,400,000.00  sum of the segments
  SOM share of SAM                                                                 8.6207%  total SOM / total SAM
  SOM / annual revenue today                                                    16.666667x  total SOM / annual revenue today
  Segment 1: new customers a year to SOM                                               171  (SOM customers - customers today) / years, a straight line
  Top-down 1: comparable part                                              $840,000,000.00  figure × share matching
  Top-down 1: bottom-up as a share of it                                          12.8571%  bottom-up TAM / comparable part (a cross-check)
  TAM: verdict                                                                    mismatch  within the tolerance is consistent
  Sensitivity 1: SOM swing                                                   $2,160,000.00  SOM high - SOM low
  Sensitivity 2: SOM swing                                                   $2,880,000.00  SOM high - SOM low
  Sensitivity 3: SOM swing                                                   $1,080,000.00  SOM high - SOM low
  Sensitivity 1: segment 1 price at SOM = $8,000,000.00                        $640.740741  base × (target - other segments' SOM) / this segment's SOM
  Sensitivity 2: segment 1 customers to win at SOM = $8,000,000.00                1,441.67  base × (target - other segments' SOM) / this segment's SOM
  Sensitivity 3: segment 2 share to win at SOM = $8,000,000.00                    34.0741%  base × (target - other segments' SOM) / this segment's SOM
  Overall verdict                                                                 mismatch  mismatch if any stated figure is; not_checked with none; a top-down figure never counts
```

The TAM is $108,000,000.00, not the deck's $120M (a mismatch past the 2% tolerance), and the SOM is $5,400,000.00
from 920 customers, 8.6207% of SAM and 16.666667x today's revenue: short of the $8M the plan needs, so the report
flags `som_below_target`, and
`som_as_percent_only` for the groups' 10%. The top-down figure is a cross-check only: the bottom-up TAM is 12.8571% of
its comparable part. Of the three ranges, the clinics to win move SOM the most ($2,880,000.00 from low to high);
reaching $8M on one assumption alone would take a $640.740741 monthly price, about 1,442 clinics (1,441.67 rounded;
4325/3 exactly), or winning 34.0741% of the serviceable groups (about 68 of the 200, 17.04% of all 400).

**A priced round now or a note now (Company BU, made up).** 8,000,000 founder shares, 1,000,000 for the team and a
1,000,000-share unissued pool, raising $2,000,000. Option A prices it at an $8,000,000 pre-money on standard terms
(the founder said so). Option B is a note with a $6,000,000 cap, a 20% discount and 5% simple interest, converting in
12 months. The founder expects the next round to raise $6,000,000 at a $27,000,000 pre-money, then a sale for $5M,
$20M or $100M:

```
equity_calculator instrument_compare --founder-shares 8,000,000 --team-shares 1,000,000 \
    --unissued-pool-shares 1,000,000 --investment 2,000,000 --priced-pre-money 8,000,000 --priced-preference standard \
    --note-valuation-cap 6,000,000 --note-discount-percent 20 --note-interest-rate-percent 5 --note-compounding simple \
    --note-months-to-conversion 12 --next-round "pre-money=27000000 investment=6000000 standard" \
    --exit 5,000,000 --exit 20,000,000 --exit 100,000,000
  Summary, today: founders                                                        64.0000%          80.0000%        16.0000%  as the Today lines below
  Summary, today: new money                                                       20.0000%           0.0000%       -20.0000%  as the Today lines below; B's note holds no shares until it converts
  Summary, after next round 1: founders                                           52.3636%          48.4848%        -3.8788%  as that round's lines below
  Summary, after next round 1: new money                                          16.3636%          21.2121%         4.8485%  as that round's lines below
  Summary, next round 1, exit $5,000,000.00: founders' payout                        $0.00             $0.00           $0.00  as the exit's founders line below
  Summary, next round 1, exit $20,000,000.00: founders' payout               $8,960,000.00     $8,296,296.29    $-663,703.70  as the exit's founders line below
  Summary, next round 1, exit $100,000,000.00: founders' payout             $52,363,636.36    $48,484,848.49  $-3,878,787.88  as the exit's founders line below
  Today: price per share                                                         $0.800000                                    p = V/(FD + converted + new pool)
  Note owed when it converts                                                                   $2,100,000.00                  principal + interest, to the cent
  Note's cap price                                                                                 $0.600000                  cap / FD
  Today: founders                                                                 64.0000%          80.0000%        16.0000%  group's shares / total shares
  Next round 1: price per share                                                  $2.160000         $2.000000                  p = V/(each option's shares + converted + new pool)
  Next round 1: B's note: converts at                                                              $0.600000                  its cap price, the lower
  Next round 1: B's note: shares                                                                   3,500,000                  amount converting / price
  Next round 1: founders                                                          52.3636%          48.4848%        -3.8788%  group's shares / total shares
  Next round 1: exit $5,000,000.00: founders                                         $0.00             $0.00           $0.00  the waterfall, every preference honoured
  Next round 1: exit $5,000,000.00: new money                                $1,250,000.00     $1,296,296.30      $46,296.30  the waterfall, every preference honoured
  Next round 1: exit $5,000,000.00: preferences paid                         $5,000,000.00     $5,000,000.00                  classes that stay
  Next round 1: exit $20,000,000.00: founders                                $8,960,000.00     $8,296,296.29    $-663,703.70  the waterfall, every preference honoured
  Next round 1: exit $20,000,000.00: new money                               $2,800,000.00     $3,629,629.63     $829,629.63  the waterfall, every preference honoured
  Next round 1: exit $20,000,000.00: next round's investors                  $6,000,000.00     $6,000,000.00           $0.00  the waterfall, every preference honoured
  Next round 1: exit $100,000,000.00: founders                              $52,363,636.36    $48,484,848.49  $-3,878,787.88  the waterfall, every preference honoured
  Flag                                                           cap_below_round_price_now                                    The note's cap price is below option A's price per share today: at its cap the note buys shares for less than option A's investors pay today
  Flag                                                                note_converts_at_cap                                    In at least one next round the note converts at its cap price
  Flag                                                              note_interest_converts                                    The note's interest converts too, so it gets shares for more than the raise
  Flag                                                                  maturity_not_given                                    No maturity was given for the note: what happens if the next round comes late is in the note's own terms, not modelled here
```

Right after today the founders hold 64% in A and 80% in B, as the note has no shares yet. At the next round the note
converts its $2.1M at its $0.60 cap price (below A's $0.80 today) into 3,500,000 shares, so the founders end at
48.4848% in B against 52.3636% in A, 3.8788 points fewer (-32/825 exactly). At a $5M sale both options pay the
founders nothing: the preferences ($8M in A, $8.1M in B) take it all. At $20M the founders get $8,960,000.00 in A and
$8,296,296.29 in B ($8,296,296.30 on its own; the cent goes elsewhere by largest remainder), $663,703.70 less; at
$100M everyone converts and the payouts follow ownership. The report never says which to take.

**A priced round now or a note now, with no next round (Company DX, made up).** 9,000,000 founder shares, 500,000 for
the team and a 500,000-share unissued pool, raising $1,500,000; the founder hopes it is the only round. Option A prices
it at a $6,000,000 pre-money on standard terms (the founder said so). Option B is a note with no cap, a 20% discount and
6% simple interest, maturing in 24 months: then it is repaid or converts at a $5,000,000 valuation, and at a sale
before that it is paid 2x its principal. The founder asks what it owes at 12 and 24 months, and about a sale for $3M,
$10M or $40M:

```
equity_calculator instrument_compare --founder-shares 9,000,000 --team-shares 500,000 \
    --unissued-pool-shares 500,000 --investment 1,500,000 --priced-pre-money 6,000,000 --priced-preference standard \
    --note-discount-percent 20 --note-interest-rate-percent 6 --note-compounding simple \
    --note-owed-month 12 --note-owed-month 24 --note-maturity-months 24 \
    --note-maturity-conversion-valuation 5,000,000 --note-change-of-control-multiple 2 \
    --exit 3,000,000 --exit 10,000,000 --exit 40,000,000
  Summary, today: founders                                                               72.0000%          90.0000%        18.0000%  as the Today lines below
  Summary, today: new money                                                              20.0000%           0.0000%       -20.0000%  as the Today lines below; B's note holds no shares until it converts
  Summary, at B's maturity conversion: founders                                          72.0000%          67.3653%        -4.6347%  A as today; B as the maturity lines below
  Summary, at B's maturity conversion: new money                                         20.0000%          25.1497%         5.1497%  A as today; B as the maturity lines below
  Summary, sale before any round, $3,000,000.00: founders' payout                   $1,350,000.00             $0.00  $-1,350,000.00  as the sale's lines below
  Summary, sale before any round, $10,000,000.00: founders' payout                  $7,200,000.00     $6,300,000.00    $-900,000.00  as the sale's lines below
  Summary, sale before any round, $40,000,000.00: founders' payout                 $28,800,000.00    $33,300,000.00   $4,500,000.00  as the sale's lines below
  Mode                                                                              no next round     no next round                  no next round given: the note is never converted at a priced round here; ownership today, the note at its maturity on its own terms, and each exit as a sale before any priced round
  Today: price per share                                                                $0.600000                                    p = V/(FD + converted + new pool)
  Note owed at month 12                                                                               $1,590,000.00                  principal + interest, to the cent
  Note owed at month 24                                                                               $1,680,000.00                  principal + interest, to the cent
  Today: founders                                                                        72.0000%          90.0000%        18.0000%  group's shares / total shares
  At maturity (month 24): note owed                                                                   $1,680,000.00                  principal + interest, to the cent; repaid if its terms say so
  At maturity (month 24): converts at                                                                     $0.500000                  the maturity valuation / FD
  At maturity (month 24): note's shares                                                                   3,360,000                  amount converting / price
  At maturity (month 24): founders                                                       72.0000%          67.3653%        -4.6347%  group's shares / total shares (A: right after today)
  At a sale: note's claim                                                                             $3,000,000.00                  the multiple x the principal, paid before any share, up to the sale
  Sale before any round, $3,000,000.00: founders                                    $1,350,000.00             $0.00  $-1,350,000.00  the waterfall, every preference honoured; B's note on its own term
  Sale before any round, $3,000,000.00: new money                                   $1,500,000.00     $3,000,000.00   $1,500,000.00  the waterfall, every preference honoured; B's note on its own term
  Sale before any round, $10,000,000.00: founders                                   $7,200,000.00     $6,300,000.00    $-900,000.00  the waterfall, every preference honoured; B's note on its own term
  Sale before any round, $10,000,000.00: new money                                  $2,000,000.00     $3,000,000.00   $1,000,000.00  the waterfall, every preference honoured; B's note on its own term
  Sale before any round, $40,000,000.00: founders                                  $28,800,000.00    $33,300,000.00   $4,500,000.00  the waterfall, every preference honoured; B's note on its own term
  Flag                                                                        no_next_round_given                                    No next round was given, so the note never converts at a priced round here: the comparison shows ownership today, the note at its maturity on its own terms, and each exit as a sale before any priced round
  Flag                                                                     note_interest_converts                                    The note's interest converts too, so it gets shares for more than the raise
  Flag                                                              discount_unused_without_round                                    The note's discount comes off a priced round's price, and no next round is given: it changes no figure here
```

With no next round the note never converts at a priced round, and the report's Mode line says so. Right after
today the founders hold 72% in A and 90% in B. The note owes $1,680,000.00 at its maturity: the repayment, or, at the
$5M valuation over today's 10,000,000 shares ($0.50 a share), 3,360,000 shares, leaving the founders 67.3653% against
72% in A (-387/8350 exactly). At a sale before any priced round the note is owed 2x its $1.5M principal, $3M, before
any share: at $3M it takes the whole sale and the founders get nothing in B against $1,350,000.00 in A (A's $1.5M
preference stays, as converting would pay its 20% only $600,000); at $10M they get $6,300,000.00 against
$7,200,000.00; at $40M $33,300,000.00 against $28,800,000.00, as the claim is fixed while A's investors convert to 20%.
The discount, which comes off a priced round's price, changes nothing here. The report never says which to take.

**A pool sized from the hiring plan (Company CP, made up).** 10,000,000 fully diluted shares, 1,000,000 of them an
unissued pool and 7,000,000 the founders'; raising $4,000,000 at a $16,000,000 pre-money, and the term sheet asks for
a 15% pool. The founder plans five hires before the next round in month 18 (400,000, 250,000, 250,000, 350,000 and
150,000 shares: G = 1,400,000) and a sixth in month 24:

```
equity_calculator pool_plan --fully-diluted-shares 10,000,000 --unissued-pool-shares 1,000,000 \
    --founder-shares 7,000,000 --pre-money 16,000,000 --investment 4,000,000 --requested-pool-percent 15 \
    --next-round-month 18 --hire "Founding engineer: start-month=1 grant-shares=400000" \
    --hire "Senior engineer: start-month=4 grant-shares=250000" --hire "Senior engineer: start-month=6 grant-shares=250000" \
    --hire "Head of sales: start-month=9 grant-shares=350000" --hire "Designer: start-month=12 grant-shares=150000" \
    --hire "VP engineering: start-month=24 grant-shares=500000"
  Hire 6: VP engineering, from month 24                           500,000                                                left out: starts after month 18, the next round
  Shares the counted grants take                                1,400,000                   1,400,000                    G: the counted grants added up
  Target pool after the round (t)                                10.7692%                    15.0000%           4.2308%  plan: G·V/((V + I)(FD - U + G)), the pool holding exactly G; requested: given
  New pool shares (P)                                             400,000               1,076,923.077       676,923.077  (t·FD - (1 - r)U)/(1 - r - t), 0 when not positive: the pool scenario's
  Price per share (p)                                           $1.538462                   $1.444444        $-0.094017  V/(FD + P)
  Ownership: founders                                            53.8462%                    50.5556%          -3.2906%  F / T (founders are among the existing holders)
  Pool left ungranted at the next round                                 0                 676,923.077       676,923.077  U + P - the counted grants' shares; below 0, the pool runs short before the next round
  Effective pre-money                                      $13,846,153.85              $13,000,000.00      $-846,153.85  (FD - U)·p: the holders' shares at the round price
  Flag                                     hires_after_next_round_ignored                                                1 hire starts after month 18 and is left out of the plan: the next round's own pool would cover it
  Flag                                               requested_above_plan                                                The requested pool is larger than the plan's: the difference column shows what the larger pool does to the price, the effective pre-money and who owns what
```

The plan's pool is t_plan = 1,400,000 × 16,000,000/(20,000,000 × 10,400,000) = 7/65, about 10.7692%: a top-up of
P = G - U = 400,000 shares at $20/13 a share. The requested 15% creates 1,076,923.077 new shares (14,000,000/13
exactly) at $13/9 a share, so the effective pre-money falls from $13,846,153.85 to $13,000,000.00, $846,153.85 lower
(11,000,000/13 exactly), and the founders hold 50.5556% instead of 53.8462% (91/180 against 7/13). At the next round
676,923.077 of the requested pool is still ungranted. The report never says which pool to accept.

**A raise pipeline (Company RA, made up).** A $4,000,000 round with a $2,500,000 lead cheque, $500,000 of firm and
$500,000 of soft commitments and one $400,000 pro rata. The founder's funnel: 40 investors with an intro asked (half
reach a first meeting, on the founder's own rate), 10 at a first meeting (30% go on to a partner meeting) and 2 at a
partner meeting (25% give a term sheet); the founder wants 3 term sheets. $1,200,000 in the bank burning $150,000 a
month on $30,000 of revenue, and 6 months allowed to raise:

```
equity_calculator raise_pipeline --round-size 4,000,000 --lead-cheque 2,500,000 --commitment "500000 kind=firm" \
    --commitment "250000 kind=soft" --commitment "250000 kind=soft" --pro-rata 400000 \
    --stage "Intro asked: investors=40 rate-percent=50" --stage "First meeting: investors=10 rate-percent=30" \
    --stage "Partner meeting: investors=2 rate-percent=25" --term-sheets-wanted 3 --cash-on-hand 1,200,000 \
    --phase "from-month=1 gross-burn=150000 revenue=30000" --months-to-raise 6
  Soft commitments, never counted (S)                                        $500,000.00  the soft commitments, shown on their own
  Room after the lead and the firm commitments                             $1,000,000.00  R - L - F; the value when run, not a live formula
  Allocation left                                                            $600,000.00  R - L - F - P; below 0, more is counted than the round holds; the value when run, not a live formula
  Stage 3, Partner meeting: needed here for 3 term sheets                             12  ceiling(W / the rate to a term sheet from here)
  Conversion, first stage to a term sheet                                        3.7500%  the product of every rate
  Expected term sheets from today's funnel (E)                                      2.75  the sum of each stage's investors × its rate to a term sheet; an expectation from the founder's rates, not a forecast
  First-stage targets needed, from an empty funnel                                    80  ceiling(W / the conversion)
  More first-stage targets needed beyond today's funnel                                7  ceiling((W - E) / the conversion); 0 when E >= W
  Phase 1, from month 1: gross burn a month                                  $150,000.00  given
  Phase 1, from month 1: revenue a month                                      $30,000.00  given
  Runway with no raise (the runway plan's)                                  10.00 months  months until cash less the floor goes below zero, on the plan
  Start raising by (the runway plan's)                                       4.00 months  runway with no raise - months to raise, in months from today
  Flag                                                      soft_commitments_not_counted  At least one commitment is soft: soft commitments are shown on their own line and never counted against the round
  Flag                                                            funnel_short_of_wanted  On the founder's rates, today's funnel is expected to give fewer than the 3 term sheets wanted: see the more targets needed line
```

The lead and the firm commitment leave $1,000,000 of room, and the pro rata takes $400,000 of it: $600,000 is left to
allocate. The soft $500,000 is shown and never counted. The conversion is 1/2 × 3/10 × 1/4 = 3/80, and today's funnel
is expected to give E = 40 × 3/80 + 10 × 3/40 + 2 × 1/4 = 11/4 = 2.75 term sheets on those rates, short of 3: from an
empty funnel 3 term sheets need 80 first-stage targets, and today's funnel needs 7 more. The cash lasts 10 months
($1,200,000 / $120,000) with no raise, so with 6 months to raise the founder starts by month 4. The report never says
whom to pitch.

**A cap table tied out (Company CQ, made up).** Two founders hold 4,500,000 and 3,500,000 common and a departed early
hire 250,000, under 8,000,000 authorised common; the seed preferred holds all of its 1,000,000 authorised shares;
500,000 options are granted and 250,000 unissued under a 750,000 reserve; 100,000 warrants; one $1,000,000 SAFE at a
$12,000,000 cap. The table says 10,000,000 fully diluted shares, with every percent to two places:

```
equity_calculator cap_table_check --share-class "kind=common authorised-shares=8,000,000" \
    --share-class "kind=preferred shares=1,000,000 authorised-shares=1,000,000 stated-percent=10.00" \
    --share-class "kind=options_granted shares=500,000 stated-percent=5.00" \
    --share-class "kind=options_unissued shares=250,000 stated-percent=2.50" \
    --share-class "kind=warrants shares=100,000 stated-percent=1.00" \
    --holder "share-class=1 shares=4,500,000 stated-percent=45.00 founder" \
    --holder "share-class=1 shares=3,500,000 stated-percent=35.00 founder" \
    --holder "share-class=1 shares=250,000 stated-percent=2.50 departed" \
    --stated-fully-diluted-shares 10,000,000 --stated-percent-basis fully_diluted --option-plan-reserve 750,000 \
    --safe "1,000,000 valuation-cap=12,000,000"
  Class 1 (common): shares                                                                            8,250,000  its holder lines added up
  Class 1 (common): authorised left                                                                    -250,000  authorised - shares (below 0: over)
  Fully diluted shares (FD)                                                                          10,100,000  every class
  Holder line 1 (class 1, common): of fully diluted                                                    44.5545%  shares/FD
  Founders' lines: of fully diluted                                                                    79.2079%  founder lines' shares/FD
  Departed holders: of fully diluted                                                                    2.4752%  departed lines' shares/FD
  Authorised common left over FD                                                                     -2,100,000  authorised common - FD
  Fully diluted shares: the table says                                                               10,000,000  given
  Fully diluted shares: difference                                                                      100,000  computed - stated
  Fully diluted shares: verdict                                                                        mismatch  consistent only when equal
  Holder line 1 (class 1, common) percent: the table says                                              45.0000%  given
  Holder line 1 (class 1, common) percent: the calculator gives                                        44.5545%  shares/FD
  Holder line 1 (class 1, common) percent: rounds to the table's "45.00"                                     no  the computed figure, rounded half away from zero to the places the table writes, is the table's
  Holder line 1 (class 1, common) percent: verdict                                                     mismatch  within the tolerance, or rounding to the table's, is consistent
  Percent column, line by line: the table says                                                        101.0000%  given
  Percent column, line by line: what rounding explains                                                  0.0350%  half the last place of each
  Percent column, line by line: verdict                                                                mismatch  a gap within what rounding explains, plus the tolerance for each, is consistent
  Flag                                                                                      percents_do_not_sum  The stated percents cannot all be roundings of shares that add up to 100%: a line is missing, counted twice, or on another basis; find it before the table goes to an investor
  Flag                                                                                          over_authorised  A class has issued more shares than the authorised figure given, or the option plan has granted and reserved more than its reserve; ask the company's lawyer whether the charter or the plan was amended to cover them
  Flag                                                                    common_authorised_below_fully_diluted  Authorised common is below the fully diluted shares, all of which would be common once converted or exercised; ask the company's lawyer whether the charter reserves enough common
  Flag                                                                          unconverted_instruments_present  SAFEs or notes are outstanding and hold no shares yet, so every percent here falls when they convert; list them for investors, and ask the company's lawyer to confirm their terms
  Flag                                                                                   departed_holders_share  People who have left hold shares (the lines marked departed); investors often ask about it, and the company's lawyer can say whether any repurchase right or unvested shares were handled
  Overall verdict                                                                                      mismatch  mismatch if any check is; consistent if all are; not_checked with none
```

The classes add up to 10,100,000 shares, not the table's 10,000,000. Each stated percent is its shares over the
table's 10,000,000, so every one misses at two places against the classes' total (the first founder holds 44.5545%,
not 45.00%), and the column, read line by line, adds up to 101.00%, past the 0.035 points that rounding seven percents
to two places can explain; the report does not say which line is the extra one. Common is
250,000 shares past its authorised 8,000,000, and authorised common is 2,100,000 short of the fully diluted shares;
both are questions for the company's lawyer, and the report never says whether a share was validly issued. The
departed hire holds 2.4752%, and the SAFE is listed outstanding: no percent here counts it until a `--preview` round
converts it.

**Funding paths side by side (Company DP, made up).** 8,000,000 founder shares, 1,000,000 for the team and a
1,000,000-share unissued pool. Path 1 raises a $2,000,000 seed at an $8,000,000 pre-money with a new 10% pool in the pre-money, then a
$10,000,000 Series A at $30,000,000 pre; path 2 raises one $5,000,000 round at a $20,000,000 post-money that tops the
whole unissued pool up to 10% in the pre-money. Every series is standard and rank 1, so the series are paid side by side, none before
another; at a sale, whatever is left unissued in the pool counts as granted and exercised (`--pool-at-exit as_common`).
The company sells for $20,000,000 or $100,000,000:

```
equity_calculator dilution_paths --founder-shares 8,000,000 --team-shares 1,000,000 --unissued-pool-shares 1,000,000 \
    --pool-at-exit as_common --path "Seed then A" --path "One bigger round" \
    --path-round "path=1 pre-money=8000000 investment=2000000 pool-percent=10 pool-definition=new_pool_share pool-timing=pre_money standard rank=1" \
    --path-round "path=1 pre-money=30000000 investment=10000000 standard rank=1" \
    --path-round "path=2 post-money=20000000 investment=5000000 pool-percent=10 pool-definition=unissued_pool_target pool-timing=pre_money standard rank=1" \
    --exit 20,000,000 --exit 100,000,000
  Summary: cash raised                                                        $12,000,000.00               $5,000,000.00  every round's investment + the path's own SAFEs and notes (today's left out)
  Summary: cash raised, path - path 1                                                                     $-7,000,000.00  path - path 1 of the exact values, rounded once
  Summary, today: founders                                                          80.0000%                    80.0000%  as the Today lines below
  Summary, after round 1: founders                                                  56.0000%                    57.7778%  as that round's lines below
  Summary, after round 2: founders                                                  42.0000%  no such round in this path  as that round's lines below
  Summary, final: founders                                                          42.0000%                    57.7778%  after each path's last round (today's table with no round)
  Summary, final: founders, path - path 1                                                                       15.7778%  path - path 1 of the exact values, rounded once
  Summary, exit $20,000,000.00: founders' take-home                            $5,600,000.00              $11,555,555.56  as the exit's founders line below
  Summary, exit $20,000,000.00: founders' take-home, path - path 1                                         $5,955,555.56  path - path 1 of the exact values, rounded once
  Summary, exit $100,000,000.00: founders' take-home                          $42,000,000.00              $57,777,777.78  as the exit's founders line below
  Summary, exit $100,000,000.00: founders' take-home, path - path 1                                       $15,777,777.78  path - path 1 of the exact values, rounded once
  Round 1: valuation given as                                                      pre-money                  post-money  the figure the pre-money comes from
  Round 1: pre-money (V)                                                       $8,000,000.00              $15,000,000.00  given, or the stated post-money - the investment
  Round 1: price per share                                                         $0.700000                   $1.444444  the round code's: V buys every share before, each converted share and (pre-money) the new pool
  Round 2: price per share                                                         $2.100000                              the round code's: V buys every share before, each converted share and (pre-money) the new pool
  Exit $20,000,000.00: founders                                                $5,600,000.00              $11,555,555.56  the waterfall, every preference honoured; cents by largest remainder within the path
  Exit $20,000,000.00: round 2 investors                                      $10,000,000.00                              the waterfall, every preference honoured; cents by largest remainder within the path
  Exit $20,000,000.00: preferences paid                                       $12,000,000.00               $5,000,000.00  classes that stay
  Flag                                                                                             pool_grants_not_given  A round's unissued-pool target counts the whole pool carried into it (today's, for round 1) as still unissued, as no grants before it were given: the top-up shown is the smallest it could be, and the founders' ownership after it the largest.
```

Path 1 raises $12,000,000 and leaves the founders 56.0000% after the seed and 42.0000% after the A; path 2 raises
$5,000,000, read as a $15,000,000 pre-money ($20,000,000 - $5,000,000), and leaves them 57.7778%. At a $20,000,000 sale
path 1 pays the seed's $2,000,000 and the A's $10,000,000 preferences side by side before common ($12,000,000.00 of
preferences paid), and the founders take $5,600,000.00 against $11,555,555.56 in path 2, with the pool, counted as
common, taking its share of what is left; at $100,000,000 every series converts and they take $42,000,000.00 against $57,777,777.78. Both paths are sold
for the same amounts: the report does not assume that the path raising more sells for more, and never says which path
to take. The pool flag says the top-up assumed no grants from today's pool before the round.

**A SAFE that converts beside one that does not (Company DQ, made up).** 9,000,000 founder shares and a 1,000,000-share
pool, which takes nothing at a sale. Path 1 raises a $1,000,000 SAFE at a $10,000,000 cap that converts in a
$4,000,000 Series A at $16,000,000 pre a year from now, its pool topped up to 10% of every share in the pre-money; path 2 raises the SAFE
alone:

```
equity_calculator dilution_paths --founder-shares 9,000,000 --team-shares 0 --unissued-pool-shares 1,000,000 \
    --pool-at-exit left_out --path "SAFE now, A next year" --path "SAFE alone" \
    --path-round "path=1 months-after-today=12 pre-money=16000000 investment=4000000 pool-percent=10 pool-definition=unissued_pool_target pool-timing=pre_money standard" \
    --path-safe "1000000 path=1 round=1 valuation-cap=10000000" \
    --path-safe "1000000 path=2 unconverted valuation-cap=10000000" --exit 10,000,000 --exit 50,000,000
  Summary: cash raised                                                   $5,000,000.00                               $1,000,000.00  every round's investment + the path's own SAFEs and notes (today's left out)
  Summary: cash raised, path - path 1                                                                               $-4,000,000.00  path - path 1 of the exact values, rounded once
  Summary, today: founders                                                    90.0000%                                    90.0000%  as the Today lines below
  Summary, after round 1: founders                                            62.3077%                  no such round in this path  as that round's lines below
  Summary, final: founders                                                    62.3077%  not computed: set at the next priced round  after each path's last round (today's table with no round)
  Summary, exit $10,000,000.00: founders' take-home                      $5,000,000.00  not computed: set at the next priced round  as the exit's founders line below
  Summary, exit $50,000,000.00: founders' take-home                     $34,615,384.62  not computed: set at the next priced round  as the exit's founders line below
  Status                                                                        worked  not computed: set at the next priced round  worked: every round and exit; raises nothing: today's cap table at each exit; otherwise a SAFE or note no priced round converts leaves the final ownership and the exits not computed
  Round 1: SAFE or note 1: converts at                                       $0.900000                                              the lowest of its cap price, its discount price and the round price
  Round 1: SAFE or note 1: price taken                                   its cap price                                              a tie takes the cap
  After the last round: SAFE or note 1: converts into                                   not computed: set at the next priced round  no priced round in the path converts it
  Exit $10,000,000.00: founders                                          $5,000,000.00  not computed: set at the next priced round  the waterfall, every preference honoured; cents by largest remainder within the path
  Flag                                                                                                              safe_only_path  A path raises SAFEs or notes and no priced round: what they convert into is set at the next priced round, so that path's ownership after them and its exits are not computed.
  Flag                                                           pool_grants_not_given                                              A round's unissued-pool target counts the whole pool carried into it (today's, for round 1) as still unissued, as no grants before it were given: the top-up shown is the smallest it could be, and the founders' ownership after it the largest.
  Flag                                                 conversions_bought_by_pre_money                                              SAFEs or notes convert in a round: the pre-money valuation pays for their shares, so they dilute the holders before the round, not that round's new money.
```

In path 1 the SAFE converts at its cap price, $0.900000 against the A's $1.384615, and the founders hold 62.3077%
after the A. Path 2's SAFE has no priced round to convert in, so what it buys, the founders' final share and both
exits are "not computed: set at the next priced round", and no difference from path 1 is worked.

**Two term sheets for the same raise (Company TA, made up).** 7,000,000 founder shares, 1,000,000 of the team's
common and a 1,000,000-share unissued pool, which takes nothing at a sale. Sheet 1: $2,000,000 at a $10,500,000
pre-money with a 20% pool made in the pre-money, standard terms, a stated $1.00 a share. Sheet 2: $2,000,000 at a
$13,250,000 post-money, no pool, 1x participating, a stated $1.20. Sheet 1 is the reference:

```
equity_calculator term_sheet_compare --founder-shares 7,000,000 --team-common-shares 1,000,000 \
    --granted-option-shares 0 --unissued-pool-shares 1,000,000 \
    --sheet "pre-money=10,500,000 investment=2,000,000 target-pool-percent=20 pool-timing=pre_money standard stated-price-per-share=1.00" \
    --sheet "post-money=13,250,000 investment=2,000,000 preference-multiple=1 participation=full stated-price-per-share=1.20" \
    --exit 10,000,000 --exit 50,000,000 --pool-at-exit left_out --reference-sheet 1
  Summary: price per share                                              $1.000000                                   $1.250000          $0.250000  as each sheet's price line below
  Summary: effective pre-money                                      $8,000,000.00                              $10,000,000.00      $2,000,000.00  as each sheet's effective pre-money line below
  Summary: founders' ownership                                           56.0000%                                    66.0377%           10.0377%  as each sheet's founders line below
  Summary, exit $10,000,000.00: founders' payout                    $7,000,000.00                               $5,833,333.34     $-1,166,666.67  as that exit's founders line below
  Summary, exit $50,000,000.00: founders' payout                   $35,000,000.00                              $35,000,000.00              $0.00  as that exit's founders line below
  Pre-money valuation (V)                                          $10,500,000.00                              $11,250,000.00        $750,000.00  pre-money: V as given; post-money: V = post-money - investment, exactly
  Price per share (p)                                                   $1.000000                                   $1.250000          $0.250000  the round code: p = V/(C + P) with the pool made in the pre-money, V/C after the money
  New pool shares (P)                                                   1,500,000                                           0                     to the target
  Effective pre-money                                               $8,000,000.00                              $10,000,000.00      $2,000,000.00  (FD - U)·p: the pre-round holders' shares at the sheet's price
  Stated price: verdict                                                consistent                                    mismatch                     consistent when the computed price rounded half away from zero to those places is the stated one
  Exit $10,000,000.00: founders                                     $7,000,000.00                               $5,833,333.34     $-1,166,666.67  the waterfall, every preference honoured; cents by largest remainder
  Exit $10,000,000.00: new money                                    $2,000,000.00                               $3,333,333.33      $1,333,333.33  the waterfall, every preference honoured; cents by largest remainder
  Exit $10,000,000.00: new money converts                                      no                                          no                     only when converting pays strictly more; a tie stays
  Flag                                             pool_in_pre_money_lowers_price                                                                 Sheet 1: the new pool is made inside the pre-money, so the existing holders pay for it: the effective pre-money and the price are below the headline
  Flag                                                      stated_price_mismatch                                                                 Sheet 2: the price the sheet states is not the computed one rounded to the places it is typed with (at least two). The sheet may count a different fully diluted total (SAFEs, the pool or granted options counted another way, or a pool percent on another basis); the implied pre-money shares line shows how many shares its price implies
```

Sheet 1's headline pre-money is lower and its pool is made inside it, so its price is $1.00 against sheet 2's $1.25,
and the founders own 56.0000% against 66.0377%. Sheet 2's participation takes its $2,000,000 back and a share of the
rest: at a $10,000,000 sale the founders get $5,833,333.34 under it against $7,000,000.00 under sheet 1, and at
$50,000,000 the same $35,000,000.00 under both. Sheet 2's stated $1.20 is not the computed $1.25 at two places. The
report sets the sheets side by side and never says which to sign.

**Different raises, with a SAFE and an existing series (Company TB, made up).** 8,000,000 founder shares, 1,000,000 of
the team's common, a 1,000,000-share pool paid as common at a sale, a seed series of 2,000,000 shares ($2,000,000 in,
1x non-participating) and a $2,000,000 SAFE capped at $10,000,000. Sheet 1 raises $6,000,000 at $18,000,000 pre;
sheet 2 raises $12,000,000 at a $37,500,000 post-money with a 12% pool in the pre-money and a stated $1.50. No
reference sheet:

```
equity_calculator term_sheet_compare --founder-shares 8000000 --team-common-shares 1000000 \
    --granted-option-shares 0 --unissued-pool-shares 1000000 \
    --existing-series "shares=2000000 invested=2000000 preference-multiple=1 participation=none rank=1" \
    --existing-safe "2000000 valuation-cap=10000000" --sheet "pre-money=18000000 investment=6000000 standard" \
    --sheet "post-money=37500000 investment=12000000 target-pool-percent=12 pool-timing=pre_money standard stated-price-per-share=1.50" \
    --exit 20000000 --exit 100000000 --pool-at-exit as_common
  Summary: price per share                                                $1.200000                      $1.500000  as each sheet's price line below
  Summary: effective pre-money                                       $13,200,000.00                 $16,500,000.00  as each sheet's effective pre-money line below
  Summary: founders' ownership                                             40.0000%                       32.0000%  as each sheet's founders line below
  Summary, exit $20,000,000.00: founders' payout                      $7,384,615.39                  $2,666,666.67  as that exit's founders line below
  Summary, exit $100,000,000.00: founders' payout                    $40,000,000.00                 $32,000,000.00  as that exit's founders line below
  SAFE 1: converts at                                                     $0.666667                      $0.666667  sheet 1: its cap price, sheet 2: its cap price
  Exit $20,000,000.00: SAFE 1 converts                                          yes                             no  only when converting pays strictly more; a tie stays
  Flag                                                               amounts_differ                                 The sheets raise different amounts, so a payout at one exit value is not like for like between them: the company that raised more holds more cash, and no exit value here counts it. Payout differences are shown only between sheets that raise the same amount
  Flag                                                 different_pools_paid_at_exit                                 The sheets leave different unissued pools, and as_common pays every unissued share at an exit as if granted and exercised, so part of each payout difference is the larger pool being paid; with left_out the unissued pool takes nothing
  Flag                                               pool_in_pre_money_lowers_price                                 Sheet 2: the new pool is made inside the pre-money, so the existing holders pay for it: the effective pre-money and the price are below the headline
  Flag                                              conversions_bought_by_pre_money                                 Sheets 1 and 2: the SAFE and note shares come out of the pre-money, so the pre-round holders' stake falls by more than the share sold
  Flag                                                  converted_below_sheet_price                                 Sheets 1 and 2: a SAFE or note converts below the sheet's price. Its preference here is its multiple of the amount converted, which is less than its shares' value at the sheet's price; a sheet whose series gives the converted shares a preference on that value owes them more at a low exit, and the other holders less. Which one the sheet means is a question for the lawyer
  Flag                                                 seniority_assumed_pari_passu                                 Sheets 1 and 2: a rank was not given for the new series, and a series given no rank is taken as rank 1: paid first, side by side (pari passu) with every other rank-1 class and ahead of any class given a later rank. Another rank changes who is paid first at a low exit, and every payout there
```

The SAFE converts at its cap price under both sheets, out of the pre-money. The sheets raise different amounts, so no
difference column is shown and the payouts are flagged as not like for like; neither sheet gave the new series a rank,
and the report says each was taken as rank 1, beside the seed.

**A split inside a fully diluted target, with a departure (Company FA, made up).** Three founders agree 50, 30 and 20
percent of the founder stock inside 10,000,000 fully diluted shares with a 10% option-pool reserve, each on 48 months
with a 12-month cliff from the split and no acceleration. Vesting is asked about at month 18, and founder 3 leaves at
month 15:

```
equity_calculator founder_split --fully-diluted-shares 10,000,000 --reserve-percent-of-fully-diluted 10 \
    --founder "CEO: percent=50 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none" \
    --founder "CTO: percent=30 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none" \
    --founder "percent=20 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none" \
    --as-of-month 18 --departed-founder 3 --departure-month 15
  Founder 1 (CEO): whole shares                                                                                          4,500,000  largest remainder; ties to the founder listed first
  Founder 1 (CEO): of fully diluted                                                                                       45.0000%  whole shares / FD
  Founder 2 (CTO): whole shares                                                                                          2,700,000  largest remainder; ties to the founder listed first
  Founder 3: whole shares                                                                                                1,800,000  largest remainder; ties to the founder listed first
  Founder 3: of fully diluted                                                                                             18.0000%  whole shares / FD
  Founder stock (N)                                                                                                      9,000,000  every founder's whole shares
  Reserve (R)                                                                                                            1,000,000  floor(r·FD)
  Fully diluted shares (FD)                                                                                             10,000,000  N + R
  Equal split (arithmetic baseline, not a recommendation): shares each                                                   3,000,000  N / n, exact, not whole shares
  Founder 1 (CEO): vested at month 18                                                                                    1,687,500  0 before the cliff, else shares·min(s, T)/T, rounded down
  Founder 3 leaves at month 15: shares held                                                                              1,800,000  company clock; 15 months served on their vesting clock (t - start offset)
  Founder 3: vested, kept                                                                                                  562,500  vested when they leave, rounded down
  Founder 3: unvested, returned to the company                                                                           1,237,500  back to the company, never to another founder
  Returned shares held (FD unchanged): Founder 1 (CEO), of fully diluted                                                  45.0000%  one of two views; the stock agreement and the board decide which applies
  Returned shares held: reserve with the returned shares added (if the board adds them to the pool)                       22.3750%  (R + returned) / FD
  Returned shares cancelled (FD - returned = 8,762,500): Founder 1 (CEO), of the shares left                              51.3552%  one of two views; the stock agreement and the board decide which applies
```

The reserve is 1,000,000 shares, so the founder stock is 9,000,000 and founder 1's 4,500,000 shares are 45.0000% of the
fully diluted shares. The equal split's 3,000,000 shares each is printed beside the split as arithmetic, not as a
recommendation. Founder 3 keeps the 562,500 shares vested by month 15 and returns 1,237,500 to the company; with the
returned shares held, founder 1 still holds 45.0000%, and with them cancelled, 51.3552% of the 8,762,500 shares left.
The report never says which view applies.

**Points with a tie, time credited and a missing term (Company FB, made up).** Points of 3, 3, 2 and 1 over 10,000,000
founder shares, with a 10% reserve beside them. The first three founders' vesting began 6 months before the split, each
with a double trigger at 100%; founder 4 gave no start month. Vesting is asked about at month 6, and founder 2 leaves
at month 24:

```
equity_calculator founder_split --founder-shares 10,000,000 --reserve-percent-of-fully-diluted 10 \
    --founder "CEO: weight=3 vesting-months=48 cliff-months=12 start-offset-months=-6 acceleration=double_trigger acceleration-percent=100" \
    --founder "CTO: weight=3 vesting-months=48 cliff-months=12 start-offset-months=-6 acceleration=double_trigger acceleration-percent=100" \
    --founder "Head of product: weight=2 vesting-months=48 cliff-months=12 start-offset-months=-6 acceleration=double_trigger acceleration-percent=100" \
    --founder "weight=1 vesting-months=48 cliff-months=12 acceleration=none" --as-of-month 6 --departed-founder 2 \
    --departure-month 24
  Founder 1 (CEO): exact shares                                                                                           3,333,333.333  share of founder stock · N
  Founder 1 (CEO): whole shares                                                                                               3,333,334  largest remainder; ties to the founder listed first
  Founder 2 (CTO): whole shares                                                                                               3,333,333  largest remainder; ties to the founder listed first
  Founder 3 (Head of product): whole shares                                                                                   2,222,222  largest remainder; ties to the founder listed first
  Founder 4: whole shares                                                                                                     1,111,111  largest remainder; ties to the founder listed first
  Reserve: exact, before rounding down                                                                                    1,111,111.111  N·r/(1 - r): the reserve that is exactly r of N + R
  Reserve (R)                                                                                                                 1,111,111  floor(N·r/(1 - r))
  Reserve: of fully diluted                                                                                                    10.0000%  R / FD
  Fully diluted shares (FD)                                                                                                  11,111,111  N + R
  Founder 1 (CEO): vested at month 6                                                                                            833,333  0 before the cliff, else shares·min(s, T)/T, rounded down
  Founder 4: vesting terms                                                                                                   not worked  missing start_offset_months: the schedule, cliff and start month are always asked for, and nothing is filled in
  Founder 2 (CTO) leaves at month 24: shares held                                                                             3,333,333  company clock; 30 months served on their vesting clock (t - start offset)
  Founder 2 (CTO): vested, kept                                                                                               2,083,333  vested when they leave, rounded down
  Flag                                                                                                     rounding_tie_broken_by_order  In the agreed split, founders tied for the shares left over after rounding down, and the order the founders are listed in decided which of the tied founders got them: those listed first
```

Founders 1 and 2 tie for the share left over after rounding down, and founder 1, listed first, gets it: 3,333,334
against 3,333,333, and the flag says the order decided. The reserve that is exactly 10% of the fully diluted shares is
1,111,111.111 shares, rounded down to 1,111,111. At month 6 founder 1 has served 12 months on their own clock and has
833,333 shares vested; founder 4's vesting is not worked, since their start month is missing and nothing is filled
in. With no change of control given, no double trigger fires.

**Share counts, a sale and a resignation after it (Company FC, made up).** 4,000,000, 3,000,000 and 1,000,000 founder
shares and a 1,000,000-share reserve. Founders 1 and 2 have a double trigger at 100%, founder 3 a single trigger at
50%. The company is sold at month 30, founder 2 resigns at month 33, and the founders say that resignation does not
count as the termination the double trigger needs:

```
equity_calculator founder_split --reserve-shares 1,000,000 \
    --founder "CEO: shares=4,000,000 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=double_trigger acceleration-percent=100" \
    --founder "CTO: shares=3,000,000 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=double_trigger acceleration-percent=100" \
    --founder "shares=1,000,000 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=single_trigger acceleration-percent=50" \
    --as-of-month 36 --change-of-control-month 30 --departed-founder 2 --departure-month 33 \
    --departure-counts-as-trigger no
  Founder 1 (CEO): whole shares                                                                                 4,000,000  as given
  Founder 1 (CEO): of fully diluted                                                                              44.4444%  whole shares / FD
  Fully diluted shares (FD)                                                                                     9,000,000  N + R
  Founder 1 (CEO): acceleration fired                                                                                  no  not by month 36: a double trigger also needs a departure the founders say counts
  Founder 2 (CTO): acceleration fired                                                                                  no  never fires: the founders say this departure does not count
  Founder 3: vested on schedule                                                                                   750,000  0 before the cliff, else shares·min(s, T)/T, rounded down
  Founder 3: vested by acceleration                                                                               187,500  part of the unvested when it fired
  Founder 3: vested at month 36                                                                                   937,500  on schedule + accelerated
  Founder 3: acceleration fired                                                                                       yes  at month 30 (company clock)
  Founder 2 (CTO): vested, kept                                                                                 2,062,500  vested when they leave, rounded down
  Founder 2 (CTO): unvested, returned to the company                                                              937,500  back to the company, never to another founder
  Returned shares cancelled (FD - returned = 8,062,500): Founder 1 (CEO), of the shares left                     49.6124%  one of two views; the stock agreement and the board decide which applies
```

The sale fires founder 3's single trigger: 750,000 shares on schedule at month 36 and 187,500 more by acceleration,
937,500 in all. Founder 1 has not left, and a sale alone never fires a double trigger; founder 2's departure is one the
founders say does not count, so they keep the 2,062,500 shares vested by month 33 and 937,500 return to the company.

**The NVCA footnote's own example (Company XA, made up).** 100 preferred shares owed $1.00 each (1x,
non-participating) and 100 common shares, a $150 price with $15 of it in escrow for 12 months, and the charter stating
the escrow as contingent consideration:

```
equity_calculator acquisition_proceeds --headline-price 150 --debt-repaid-at-close 0 --transaction-fees 0 \
    --escrow-amount 15 --escrow-months 12 --escrow-allocation contingent_consideration --consideration-form cash \
    --founder-shares 100 --other-common-shares 0 \
    --series "shares=100 invested=100 preference-multiple=1 participation=none" --outstanding-safes-and-notes 0
  Founders take home                                                                                         $35.00                        $50.00    $50.00  the founders' row below
  Closing cash the holders share (N)                                                                        $135.00                                          headline - debt - fees - carve-out from the price - earn-out inside the price - escrow
  Amount the holders share                                                                                  $135.00                       $150.00   $150.00  closing cash; + escrow; + the founder's part of the earn-out; + all of it
  Founders: payout                                                                                           $35.00                        $50.00    $50.00  the waterfall at each point's amount
  Founders: escrow at risk                                                                                   $15.00                                          none earned - at close
  Founders: at close under pro_rata_withheld                                                                 $45.00                                          the same LOI under the convention not given
  Series 1: payout                                                                                          $100.00                       $100.00   $100.00  the waterfall at each point's amount
  Series 1: at close under pro_rata_withheld                                                                 $90.00                                          the same LOI under the convention not given
  Flag                                                                          escrow_borne_below_paid_preferences                                          Under the contingent-consideration convention the closing cash pays series 1's preference in full, so if the escrow is lost, all of the loss falls on founders, as the NVCA model charter's footnote shows
```

The closing cash is $135. Under contingent consideration the series' $100 preference comes out of it first, so the
founders take $35 at close and $50 once the escrow is released: the whole $15 escrow is theirs to lose. Under pro rata,
the same LOI pays them $45 at close and the series $90. Which applies is the charter's word, never assumed.

**Debt, fees, a carve-out, an escrow, an earn-out and an option line (Company XB, made up).** A $40M headline, $2M of
debt and $1M of fees repaid out of it, a $1M carve-out from the price, $4M in escrow (contingent consideration), and an
earn-out of up to $15M on top of the price, of which the founder expects 50%; 6,000,000 founder shares, 1,000,000 other
common, a 1x non-participating series of 2,000,000 shares that invested $10M, and 1,000,000 options at a $1.00 strike:

```
equity_calculator acquisition_proceeds --headline-price 40000000 --debt-repaid-at-close 2000000 \
    --transaction-fees 1000000 --escrow-amount 4000000 --escrow-months 12 \
    --escrow-allocation contingent_consideration --earn-out-max 15000000 --earn-out-basis on_top_of_price \
    --earn-out-partial-percent 50 --carve-out-amount 1000000 --carve-out-source from_price \
    --consideration-form cash --founder-shares 6000000 --other-common-shares 1000000 \
    --series "shares=2000000 invested=10000000 preference-multiple=1 participation=none" \
    --option "shares=1000000 strike-price=1.00" --option-treatment cash_out --outstanding-safes-and-notes 0
  Founders take home                                                                                 $17,250,000.00                $20,250,000.00  $25,875,000.00  $31,200,000.00  the founders' row below
  Founders' share of the headline                                                                          43.1250%                                                                founders at close / headline
  Founders' share of the most the price can reach (headline + earn-out on top)                                                                                           56.7273%  founders at most / (headline + earn-out on top)
  Closing cash the holders share (N)                                                                 $32,000,000.00                                                                headline - debt - fees - carve-out from the price - earn-out inside the price - escrow
  What the holders share at most                                                                     $51,000,000.00                                                                closing cash + escrow + earn-out
  Amount the holders share                                                                           $32,000,000.00                $36,000,000.00  $43,500,000.00  $51,000,000.00  closing cash; + escrow; + the founder's part of the earn-out; + all of it
  Founders: escrow at risk                                                                            $3,000,000.00                                                                none earned - at close
  Founders: earn-out at stake                                                                        $10,950,000.00                                                                at most - none earned
  Founders: earned at the founder's part                                                              $5,625,000.00                                                                the founder's part earned - none earned
  Founders: carve-out cost                                                                              $750,000.00                                                   $600,000.00  the payout with the carve-out added back to the price, less the payout as given
  Series 1: payout                                                                                   $10,000,000.00                $10,000,000.00  $10,000,000.00  $10,400,000.00  the waterfall at each point's amount
  Series 1: at close under pro_rata_withheld                                                          $8,888,888.89                                                                the same LOI under the convention not given
  Option line 1: payout                                                                               $1,875,000.00                 $2,375,000.00   $3,312,500.00   $4,200,000.00  shares × (the common's per-share part - strike), when the strike is below it
  Series 1: choice                                                                                            stays                         stays           stays        converts  converts only when that pays strictly more, at each point's amount
  Option line 1: against the strike                                                                    in_the_money                  in_the_money    in_the_money    in_the_money  the strike against the common's per-share part (waterfall)
  Total paid to the holders                                                                          $32,000,000.00                $36,000,000.00  $43,500,000.00  $51,000,000.00  every payout, cents by largest remainder (= the amount shared)
```

The founders take $17,250,000.00 at close, $20,250,000.00 with the escrow released, $25,875,000.00 at their own 50% of
the earn-out and $31,200,000.00 at most: 43.1250% of the headline at close. The series takes its $10,000,000.00
preference at close, with the escrow released and at the founder's 50%, and converts at most. The carve-out costs the founders $750,000.00 at
close. The report never says whether to sign or whether the earn-out will be earned.

**Three grants on one valuation, a seed after it and a new valuation (Company GR, made up).** A $0.50 valuation dated 1
April 2025, a seed closed 1 December 2025, a $0.90 valuation dated 15 April 2026, and three options at $0.50: on 1
April 2026, 2 April 2026 and 4 May 2026:

```
equity_calculator option_grant_check \
    --valuation "409A by provider: effective-date=2025-04-01 value-per-share=0.50" \
    --valuation "409A after the seed: effective-date=2026-04-15 value-per-share=0.90" \
    --priced-round "Seed: closing-date=2025-12-01" \
    --grant "Engineer 5: grant-date=2026-04-01 shares=10000 exercise-price=0.50 kind=option" \
    --grant "Engineer 6: grant-date=2026-04-02 shares=10000 exercise-price=0.50 kind=option" \
    --grant "Designer 2: grant-date=2026-05-04 shares=8000 exercise-price=0.50 kind=option"
  Grant 1 (Engineer 5, option): valuation's age at the grant, days                                                                               365  grant - valuation
  Grant 1 (Engineer 5, option): valuation's age at the grant, whole months                                                                        12  whole calendar months from the valuation's date
  Grant 1 (Engineer 5, option): 12 calendar months after the valuation                                                                    2026-04-01  a grant after this date is flagged; one on it is not
  Grant 1 (Engineer 5, option): flags                                                                                   priced_round_after_valuation  this grant's codes; each Flag line below says why
  Grant 2 (Engineer 6, option): valuation's age at the grant, days                                                                               366  grant - valuation
  Grant 2 (Engineer 6, option): valuation's age at the grant, whole months                                                                        12  whole calendar months from the valuation's date
  Grant 2 (Engineer 6, option): flags                                                   valuation_older_than_12_months, priced_round_after_valuation  this grant's codes; each Flag line below says why
  Grant 3 (Designer 2, option): valuation in effect                                                    Valuation 2 (409A after the seed), 2026-04-15  the latest dated on or before the grant
  Grant 3 (Designer 2, option): price - value per share                                                                                   $-0.400000  below 0 is flagged
  Grant 3 (Designer 2, option): flags                                                                                 exercise_price_below_valuation  this grant's codes; each Flag line below says why
  All grants flagged                                                                                                                               3  sum of the kinds
```

The first two grants are both 12 whole months after the first valuation, but only the second, a day past 2026-04-01,
is flagged as older; both came after the seed. The third is set beside the new valuation, and its $0.50 exercise price
is $-0.400000 against it. Each flag is a question for counsel and the valuation provider, never a ruling.

**A board of seven after a Series B (Company KR, made up).** Five seats named in the voting agreement: the Series A
investors' while they hold at least 2,000,000 shares of Series A Preferred, the Series B investors' while they hold at
least 12% of the outstanding capital stock on an as-converted basis, two the founders designate and the CEO's; the
bylaws set a quorum of 3, and the cap table states 11,000,000 shares outstanding as converted:

```
equity_calculator board_check \
    --board-size 7 \
    --quorum-override 3 \
    --outstanding-as-converted-shares 11000000 \
    --seat 'Series A Director: designated-by="Series A investors" threshold-shares=2000000 threshold-class="Series A Preferred"' \
    --seat 'Series B Director: designated-by="Series B investors" threshold-percent=12' \
    --seat 'Common Director 1: designated-by=Founders' \
    --seat 'Common Director 2: designated-by=Founders' \
    --seat 'CEO Director: designated-by="the CEO"' \
    --holder-group 'Founders: as-converted-shares=6500000 holding="Common=6500000"' \
    --holder-group 'Employees: as-converted-shares=800000 holding="Common=800000"' \
    --holder-group 'Series A investors: as-converted-shares=2200000 holding="Series A Preferred=2200000"' \
    --holder-group 'Series B investors: as-converted-shares=1500000 holding="Series B Preferred=1500000"'
  Seat 1 (Series A Director): holding - threshold, shares                                                                       200,000  below 0 is flagged
  Seat 2 (Series B Director): designating group's as-converted total                                                          1,500,000  the group's as-converted total, as given
  Seat 2 (Series B Director): designating group's share of the outstanding                                                     13.6364%  holding / outstanding, as converted; rounded, the share lines are exact
  Seat 2 (Series B Director): threshold, percent                                                                               12.0000%  given
  Seat 2 (Series B Director): threshold, in whole shares                                                                      1,320,000  the fewest whole shares at or above the percent of the outstanding
  Seat 2 (Series B Director): holding - threshold, shares                                                                       180,000  below 0 is flagged
  Seats designated by Founders                                                                                                        2  counted from the seats given
  Seats it does not name                                                                                                              2  total number of directors - seats named
  Outstanding capital stock a percent threshold reads, as converted                                                          11,000,000  given
  Quorum: a majority of the total number of directors                                                                                 4  § 141(b): the fewest whole directors more than half
  Floor for a bylaw quorum: a third of the total, rounded up                                                                          3  § 141(b); rounded up to whole directors, unverified
  Quorum used below                                                                                                                   3  the quorum given
  Votes a majority needs with 3 present                                                                                               2  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 7 present                                                                                               4  § 141(b): the fewest whole directors more than half of those present
  Consents for board action without a meeting                                                                                         7  § 141(f): every director, unverified
  Flag                                                                                                            quorum_below_majority  The quorum given is below a majority of the total number of directors; 8 Del. C. § 141(b) lets the bylaws set one unless the certificate of incorporation provides otherwise: ask counsel which document sets this quorum
```

The Series B investors' 1,500,000 shares are 180,000 over the 1,320,000 whole shares that 12% of the 11,000,000
outstanding needs, and the Series A investors' 2,200,000 are 200,000 over theirs. The bylaws' quorum of 3 is below the
majority of 4 and at the floor of 3, so it is flagged for counsel; the vote counts use it only because it was given.
Nothing here says a seat, a vote or the bylaw is valid.

## Using it

```
equity_calculator investor (--equity-percent N | --pre-money V --investment I)
    (--outcome-multiplier M | --growth-percent G) [--holder-percent H]
equity_calculator employee (--outcome-multiplier I | --gain-percent G) [--offered-percent O]
    [--annual-cost C --valuation V] [--margin-percent M] [--cost-years Y]
equity_calculator pool --fully-diluted-shares FD [--unissued-pool-shares U] --pre-money V --investment I
    --target-pool-percent T [--pool-timing pre_money|post_money] [--share-rounding exact|whole_shares]
equity_calculator round --fully-diluted-shares FD [--unissued-pool-shares U] --pre-money V --investment I
    [--target-pool-percent T] [--pool-timing pre_money|post_money] [--safe "TERMS"]... [--note "TERMS"]...
equity_calculator dilution --holder-percent H --round "TERMS"...
equity_calculator vesting --grant-shares G [--total-months T] [--cliff-months C] --month M
    [--strike-price S] [--common-price P] [--termination-month E]
    [--acceleration none|single_trigger|double_trigger] [--acceleration-percent A]
    [--acceleration-base unvested|grant] [--change-of-control-month M] [--share-rounding exact|whole_shares]
equity_calculator waterfall --exit-amount E --common-shares S --class "TERMS"...
equity_calculator deal_check --investment I [--pre-money V] [--post-money P] [--stated-investor-percent X]
    [--fully-diluted-shares FD [--unissued-pool-shares U | --unissued-pool-percent UP] [--target-pool-percent T]
    [--pool-timing pre_money|post_money] [--safe "TERMS" | --note "TERMS"]...]
    [(--holder-percent H | --holder-shares HS) [--stated-holder-percent S]] [--cash-on-hand C]
    [--planned-monthly-gross-burn B [--planned-monthly-revenue R]]
    [--current-monthly-gross-burn B [--current-monthly-revenue R]] [--stated-runway-months M]
    [--use-of-funds AMOUNT|PCT%]... [--tolerance-points P] [--tolerance-percent Q]
    [--dilution-band-percent D] [--runway-band-months M]
equity_calculator runway_plan --cash-on-hand C [--cash-floor F] --phase "TERMS"...
    [--downside-phase "TERMS"... | [--downside-revenue-percent R] [--downside-gross-burn-percent G]]
    [--lean-phase "TERMS"... | [--lean-revenue-percent R] [--lean-gross-burn-percent G]]
    [--raise "TERMS"]... [--raise-use-of-funds "N AMOUNT|PCT%"]... [--milestone M]...
    [--milestone-type next_round|self_funding] [--months-to-raise T]
    [--stated-runway-months S] [--tolerance-points P] [--tolerance-percent Q] [--runway-band-months B]
equity_calculator metrics_check --period-months P [--recurring-unit monthly|annual]
    [--starting-recurring S [--new-recurring N] [--expansion-recurring E] [--contraction-recurring C]
    [--churned-recurring X] [--cohort-expansion-recurring E] [--cohort-contraction-recurring C]
    [--cohort-churned-recurring X]] [--month-total-revenue T [--month-one-time-revenue O]
    [--month-usage-revenue U]] [--customers-start S [--customers-lost L]] [--customers-new N
    [--customers-new-paid P]] [--sales-marketing-spend M [--gross-margin-percent G]] [--net-burn B]
    [--largest-customer-revenue L --period-revenue R] [--arpa A [--contribution-margin-percent M]
    [--ltv-churn-basis BASIS]] [--revenue-growth-percent G --profit-margin-percent M
    [--profit-margin-basis BASIS]] [(--quarter-revenue Q --prior-quarter-revenue Q' |
    --quarter-ending-arr A --prior-quarter-ending-arr A') --prior-quarter-sales-marketing-spend S]
    [--stated-arr A] [--stated-nrr-percent N]
    [--stated-grr-percent G] [--stated-churn-percent C [--stated-churn-basis BASIS]] [--stated-cac C]
    [--stated-cac-payback-months M] [--stated-burn-multiple X] [--stated-concentration-percent C]
    [--stated-ltv L] [--stated-ltv-to-cac X] [--stated-rule-of-40-percent R] [--stated-magic-number M]
    [--tolerance-points P] [--tolerance-percent Q] [--customer-segment smb|mid_market|enterprise]
    [--payback-band-months B] [--burn-multiple-band X] [--net-revenue-churn-band-percent C]
equity_calculator market_sizing --segment "TERMS"... [--top-down "TERMS"]... [--sensitivity "TERMS"]...
    [--population N] [--annual-revenue-today R] [--som-years Y | --som-months M] [--som-target T] [--stated-tam A]
    [--stated-sam A] [--stated-som A] [--tolerance-percent Q]
equity_calculator instrument_compare --founder-shares F --team-shares T --unissued-pool-shares U
    [--existing-series "TERMS"]... [--existing-safe "TERMS" | --existing-note "TERMS"]... --investment I
    --priced-pre-money V [--priced-target-pool-percent T] [--priced-pool-timing pre_money|post_money]
    --priced-preference "TERMS" [--note-valuation-cap K] [--note-discount-percent D]
    --note-interest-rate-percent R --note-compounding simple|annual|monthly [--note-stub-rule RULE]
    [--note-maturity-months M] [--note-interest-paid-in-cash] [--note-owed-month M]...
    [--note-months-to-conversion M --next-round "TERMS"... | [--note-maturity-conversion-valuation V |
    --note-maturity-conversion-price P] [--note-change-of-control-multiple X | --note-change-of-control-at-cap]
    [--note-months-to-exit M]] --exit E... [--pool-at-exit as_common|left_out]
equity_calculator pool_plan --fully-diluted-shares FD --unissued-pool-shares U [--founder-shares F]
    --pre-money V --investment I --requested-pool-percent T --next-round-month M --hire "ROLE: TERMS"...
equity_calculator raise_pipeline --round-size R [--lead-cheque L] [--commitment "AMOUNT kind=soft|firm"]...
    [--pro-rata A]... [--stage "NAME: TERMS"]... [--term-sheets-wanted W] [--cash-on-hand C [--cash-floor F]
    --phase "TERMS"... --months-to-raise M]
equity_calculator cap_table_check --share-class "TERMS"... [--holder "TERMS"]... [--stated-fully-diluted-shares S]
    [--stated-percent-basis fully_diluted|outstanding] [--option-plan-reserve R]
    [--safe "TERMS" | --note "TERMS"]... [--preview "TERMS"] [--planned-round "TERMS"]... [--tolerance-points P]
equity_calculator dilution_paths --founder-shares F --team-shares T --unissued-pool-shares U
    [--existing-series "TERMS"]... [--existing-safe "TERMS" | --existing-note "TERMS"]...
    (--path "NAME")... [--path-round "path=P TERMS"]...
    [--path-safe "AMOUNT path=P (round=R TERMS | unconverted [LISTED TERMS])"]...
    [--path-note "PRINCIPAL path=P (round=R TERMS | unconverted [LISTED TERMS])"]...
    (--exit E)... [--pool-at-exit as_common|left_out]
equity_calculator term_sheet_compare --founder-shares F --team-common-shares C --granted-option-shares G
    --unissued-pool-shares U [--existing-series "TERMS"]... [--existing-safe "TERMS" | --existing-note "TERMS"]...
    (--sheet "TERMS")... (--exit E)... --pool-at-exit as_common|left_out
    [--granted-options-at-exit exercised|left_out] [--reference-sheet N]
equity_calculator founder_split (--founder "[ROLE:] TERMS")... [--founder-shares N | --fully-diluted-shares FD]
    [--reserve-percent-of-fully-diluted R | --reserve-shares S] [--as-of-month M] [--change-of-control-month C]
    [--departed-founder K --departure-month T [--departure-counts-as-trigger yes|no]]
equity_calculator acquisition_proceeds --headline-price H --debt-repaid-at-close D --transaction-fees F
    --escrow-amount X [--escrow-months M] [--escrow-allocation contingent_consideration|pro_rata_withheld]
    [--earn-out-max E --earn-out-basis on_top_of_price|inside_price
        [--earn-out-partial-percent Q | --earn-out-partial-amount A]]
    [--carve-out-amount C --carve-out-source from_price|on_top] [--consideration-form cash|stock|mixed]
    --founder-shares S --other-common-shares O [--series "TERMS"]... [--option "TERMS"]...
    [--option-treatment cash_out|net_exercise] --outstanding-safes-and-notes N
equity_calculator option_grant_check [--valuation "[LABEL:] TERMS"]... [--priced-round "LABEL: TERMS"]...
    (--grant "HOLDER: TERMS")...
equity_calculator board_check --board-size N (--seat 'LABEL: TERMS')... [--holder-group 'LABEL: TERMS']...
    [--outstanding-as-converted-shares S] [--quorum-override Q]
```

`deal_check` needs `--investment` and at least one of `--pre-money`, `--post-money` and `--stated-investor-percent`.
Its `--safe` and `--note` take the same terms as `round`'s. `--holder-shares` gives the holder group as a share count
of FD instead of `--holder-percent`, and `--unissued-pool-percent` gives the unissued pool as a percent of FD instead of
`--unissued-pool-shares`. Each `--use-of-funds` is one line of the deck's use of
funds, an amount (`1250000`) or a percent of the raise (`50%`), all lines the same kind. Give each stated percent and
the stated runway with the places the deck writes (`--stated-runway-months 18` for "18 months", not `18.0`), since a
figure that is the computed one rounded to those places is consistent.

`runway_plan` needs `--cash-on-hand` and at least one `--phase`, the plan's, the first starting at month 1. A downside
or a lean case is its own `--downside-phase` / `--lean-phase` items or the percents of the plan's revenue and gross
burn, not both. Each `--raise` is one option to compare, and each `--raise-use-of-funds` is one line of the raise it
names by number (`1` is the first `--raise`), an amount or a percent of that raise. `--milestone` is a month from
today; `--milestone-type self_funding` marks the milestones of an only round, with no follow-on assumed;
`--stated-runway-months` is the runway stated with no raise. A phase's `revenue-run-rate=Y` is its revenue as an
annualised run-rate, divided by 12 for you, in place of `revenue=R`. A phase with neither is worked with no revenue,
and its revenue line says `not given: read as none`, as `raise_pipeline`'s does; `revenue=0` reads as given.

`metrics_check` needs `--period-months`, the one period every flow figure covers. Each part is the founder's own
figure: recurring revenue in the unit `--recurring-unit` names (monthly by default), customers as whole numbers,
and `--net-burn` positive when cash goes out (`--net-burn=-50000` for a cash-generative period, with `=` because
argparse reads a lone negative number as a flag). Give only what the document shows, each stated percent, months or
multiple with the places the document writes (`--stated-cac-payback-months 12` for "12 months", not `12.0`), since a
figure that is the computed one rounded to those places is consistent; each stated figure is checked when its parts
are there, and `--stated-churn-basis` (`logo`, `gross_revenue`, `net_revenue` or
`unlabelled`) says which churn the document means. A net revenue churn below zero goes in the same way:
`--stated-churn-percent -3` reads as a number, but `-3%` needs the `=` form, `--stated-churn-percent=-3%`. A stated retention or churn figure is checked over
`--period-months` and never annualised, so give the period the document's figure covers (1 for a monthly churn, 12
for an annual NRR) and run once per period when the document mixes them. A stated CAC is checked as blended CAC.
`--arpa` is the average revenue per account in `--recurring-unit`, and LTV needs a margin with it
(`--contribution-margin-percent`, else `--gross-margin-percent`) and a churn above zero on `--ltv-churn-basis`.
`--revenue-growth-percent` and `--profit-margin-percent` are the founder's own figures for the Rule of 40, with
`--profit-margin-basis` (`ebitda`, `operating`, `free_cash_flow`, `net` or `unlabelled`) naming the margin; a
negative margin written with a percent sign needs the `=` form (`--profit-margin-percent=-35%`), while `-35` reads as
a number. The magic number takes two consecutive
quarters' revenue, or their ending ARR, and the earlier quarter's sales and marketing spend.

`market_sizing` needs at least one `--segment`, one group of buying customers with no overlap between groups. Each
count, price and share is the founder's own figure: a price is given with the months it covers
(`price-period-months=1` for a monthly price, 24 for a two-year device) and never turned into a year by hand, and
`take-rate-percent` is the share of the customers' spend the company keeps (a marketplace's fee). The SOM is
`obtainable-customers` (preferred) or `obtainable-percent` of the serviceable customers, not both. `--top-down` is a
cross-check only, compared with the bottom-up TAM unless `compare-to=sam`. Each `--sensitivity` names one field of
one segment by number (`1` is the first `--segment`) and its values, split on `/` (a comma there separates
thousands). `--population` is the population the segments are drawn from, to catch a buyer counted twice;
`--som-target` is the annual revenue the plan needs from this market; `--stated-som` and `--som-target` need a SOM in
every segment.

`instrument_compare` needs today's founder shares, the team's shares and the unissued pool (`0` for none: today's
fully diluted shares are built from them), the raise, option A's pre-money and series terms, option B's
interest rate and compounding, and at least one `--exit`. With one or more `--next-round` it also needs
`--note-months-to-conversion`, the months until the note converts there. Each `--next-round` is
an alternative for the one round after today, worked from today, never after the one before. With none, the
comparison runs with no next round and says so (`no_next_round_given`): `--note-months-to-conversion` is refused, and
the note's own maturity and sale terms come in instead (`--note-maturity-conversion-valuation` or
`--note-maturity-conversion-price`, `--note-change-of-control-multiple` or `--note-change-of-control-at-cap` with
`--note-months-to-exit`), each refused with a next round. `--note-owed-month` (up to 6) shows what the note owes at
that month in either mode. Every term is the
founder's own figure: `--priced-preference standard` (and `standard` in a `--next-round`) only when the founder says
the terms are standard, 1x non-participating; otherwise give the multiple and participation. `--existing-series` takes
`--class`'s terms with `preference-multiple=` and `participation=` always given (that series' own terms; rank is 1
unless given), and `--existing-safe` and `--existing-note` take `--safe`'s and `--note`'s, an existing note with
`months-outstanding=` as of today (dates are refused) and `compounding=` always given. With a next round,
`--note-maturity-months` is only compared with the months to conversion and nothing at maturity is modelled; with none,
it is when the note is repaid or converts on the terms given. `--pool-at-exit left_out` gives the pool nothing at an
exit.

`pool_plan` needs the fully diluted shares before the round, the unissued pool (`0` for none), the pre-money, the
raise, the term sheet's requested pool and the month the next round is expected (1 to 120 months from today), and at
least one `--hire` (with none it is refused, `no_hiring_plan_given`). Each `--hire` is the role in the founder's words
(letters, digits, spaces and `. , & / ( ) ' - + #`, starting with a letter or a digit, at most 40 characters), a
colon, then its terms. Every grant is given the same way, all in shares or all as percents of the post-round fully
diluted shares; a hire starting after `--next-round-month` is shown and left out. `--founder-shares`, when given, adds
the founders' ownership line. Every figure is the founder's own.

`raise_pipeline` needs the round size. Each `--commitment` is an amount and `kind=soft` or `kind=firm`, as the founder
marks it (with no kind it is refused, `commitment_kind_missing`); each `--pro-rata` is one existing investor's amount.
Each `--stage` is the stage's name in the founder's words (the same characters as a hire's role; on the command line
the name ends at its first colon, so it holds no colon there, while a benchmark's source may), a colon, then
`investors=N` (whole investors at that stage today) and `rate-percent=P` (the founder's rate to the next stage;
from the last stage, to a term sheet), in the funnel's order; `rate-basis=benchmark benchmark-source=TEXT` marks a
rate the founder took from a benchmark, the source running to the end of the stage. `--term-sheets-wanted` goes with
the stages. `--cash-on-hand`, `--cash-floor`, each `--phase` (the same terms as `runway_plan`'s) and
`--months-to-raise` give the start-raising month. Every figure is the founder's own.

`cap_table_check` needs at least one `--share-class`, in the table's order (the first is class 1), each with its
`kind` and, unless its `--holder` lines give them, its `shares`; a class with both takes `holder-lines=complete` or
`holder-lines=partial` as the founder says. Each `--holder` names its class by number and is marked `founder` or
`departed` (vested shares held by someone who has left) as the founder says, or both (it then counts in the founders'
share, the path and the departed holders' share); the unissued pool has no holder lines. A stated percent needs `--stated-percent-basis`, never assumed, and on `outstanding` only common
and preferred lines carry one. Give each stated percent with the places the table writes (`stated-percent=45.00` for
"45.00%"). `--safe` and `--note` take `round`'s terms and are listed, never counted; `--preview` converts them at the
next round the founder gives, and needs at least one; `--planned-round` takes `dilution`'s `--round` terms and needs a
`founder` line, and with a `--preview` gives only the rounds after it. `authorised-shares` is for common and preferred only; the plan's reserve is `--option-plan-reserve`.

`dilution_paths` takes today's cap table as `instrument_compare` does (`--founder-shares`, `--team-shares` and
`--unissued-pool-shares`, `0` for none; `--existing-series`; `--existing-safe` and `--existing-note`, a note with its
`months-outstanding` as of today and its `compounding`), which converts in each path's first priced round. Each
`--path "NAME"` is one path, in order (the first is path 1, at most 4); each `--path-round` names its path with
`path=P`, and a path's rounds are numbered in the order given (at most 6). Each `--path-safe` or `--path-note` names its
path and either `round=R`, the round it converts in, or `unconverted`, a SAFE or note raised after the path's last
priced round, listed with its cap and discount and never converted. A round with a pool needs its `pool-definition`,
never assumed; a `pool-timing` left out is read as `pre_money`, and the report says so. At least one `--exit` is
needed, at most 6; a `--pool-at-exit` left out is read as `as_common`, and the report says so. Every term is the
founder's own.

`term_sheet_compare` takes today's cap table with the team split into its issued common (`--team-common-shares`) and
its granted options (`--granted-option-shares`), each `0` for none, then `--existing-series`, `--existing-safe` and
`--existing-note` (a note with its `compounding`), which convert in every sheet's round. Each `--sheet` is one priced
term sheet, numbered in the order given (at most 4). `--pool-at-exit` is required, and with granted options so is
`--granted-options-at-exit`: who is paid as common at a sale is never assumed. `--reference-sheet N` adds a difference
column against sheet N; without it no difference is shown. Give a stated price with the places the sheet writes
(`stated-price-per-share=1.20`).

`founder_split` takes one `--founder` per founder, in order (the first is founder 1, at most 10), every founder's split
given the same way: `percent=` of the founder stock (adding up to exactly 100), `weight=` (points) or `shares=` (a share
count). With percents or points give `--founder-shares` or `--fully-diluted-shares`; with share counts give neither,
since the counts are the founder stock. A reserve is `--reserve-percent-of-fully-diluted` (a percent of the fully
diluted shares, never of the founder stock) or `--reserve-shares`, and one is required with `--fully-diluted-shares`.
No vesting term is assumed: a founder who gives some terms and not others has the missing ones named, never filled in.
`--as-of-month`, `--change-of-control-month` and `--departure-month` are months from the split, on one clock.
`--departure-counts-as-trigger yes|no` is the founders' answer from the departed founder's stock agreement; it is
required when their double trigger falls at or after the change of control, and never assumed. This version takes no
more than one departure, no holder other than the founders and the reserve, stock partly vested at issue only as a
start offset in whole months, one acceleration term per founder (a single or a double trigger, not both), no reserve
as a percent of the founder stock, and no fully diluted total beside share counts.

`acquisition_proceeds` needs the LOI's `--headline-price`, `--debt-repaid-at-close`, `--transaction-fees` and
`--escrow-amount` (each `0` for none), `--founder-shares`, `--other-common-shares` and `--outstanding-safes-and-notes`.
The headline is read as the price before the debt given comes off: an LOI price already net of debt goes in with
`--debt-repaid-at-close 0`. An escrow needs `--escrow-allocation`, an earn-out `--earn-out-basis` and a carve-out
`--carve-out-source`, each the founder's word from the charter and the LOI, never assumed; the founder's own expected
part of the earn-out is `--earn-out-partial-percent` or `--earn-out-partial-amount`, never picked. Each `--series` takes
`--class`'s terms and must state its `preference-multiple=` and `participation=` (and `rank=` when two or more are
given); each `--option` is one line of options vested or accelerated at close, `shares=S strike-price=K`.
`--escrow-months`, `--consideration-form` and `--option-treatment` are labels. Outstanding SAFEs or notes are refused:
what each is paid at a sale is in its own terms, a question for the company's lawyer. Every term is in dollars. This
version takes no cash the company holds at close, one escrow released in full at one time, one part of the earn-out per
run (an earn-out in milestones is one run per milestone but the last, with `--earn-out-max` the whole earn-out and the
part the total paid by then), no options or preferred held by the founders, and leaves the founders' own part of a
carve-out out of their row.

`option_grant_check` takes each grant as `--grant "HOLDER: grant-date=YYYY-MM-DD shares=S exercise-price=P
kind=option|restricted_stock|early_exercised_option [vesting-start=YYYY-MM-DD]"` (the holder a label, never a name; for
restricted stock the price paid per share), each valuation as `--valuation "[LABEL:] effective-date=YYYY-MM-DD
value-per-share=V"` and each priced round as `--priced-round "LABEL: closing-date=YYYY-MM-DD"`. At least one grant is
needed; with no valuation at all, every grant is flagged. The value per share is the valuation's, as its report states
it, never estimated, and the vesting start is shown and used in no figure.

`board_check` takes each seat as `--seat 'LABEL: designated-by="WORDS" [threshold-shares=S threshold-class="CLASS"... |
threshold-percent=P]'` and each holder group as `--holder-group 'LABEL: as-converted-shares=S holding="CLASS=S"...'`,
one `holding` per class: a term whose words hold spaces is quoted inside the argument, as a shell quotes, so the whole
argument goes in single quotes. The designator is a holder group's label or the voting agreement's own words; a
threshold's group must be one of the holder groups, spelled the same. A share threshold that counts several classes
repeats `threshold-class`, once per class, and the group's shares of each are added up. `--board-size` is the total
number of directors, `--quorum-override` a quorum the charter or bylaws set and `--outstanding-as-converted-shares` the
outstanding capital stock on an as-converted basis, as the cap table states it, which a percent threshold needs.

`round` needs at least one `--safe` or `--note`, `dilution` at least one `--round` and `waterfall` at least one
`--class`. Each repeated flag is one instrument, round, class, phase, raise, segment, top-down figure, sensitivity
row, hire, commitment, stage or founder, given as one quoted string of `key=value` terms and bare flags in any order,
after the amount for a SAFE, the principal for a note, the role and a colon for a hire, the amount for a commitment, the
name and a colon for a stage or a founder's optional role and a colon, which comes first:

| Flag                  | Terms                                                                                                                                                                                                                                                                                                                                     |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--safe`              | `AMOUNT [valuation-cap=X] [discount-percent=D] [mfn]`                                                                                                                                                                                                                                                                                     |
| `--note`              | `PRINCIPAL interest-rate-percent=R (months-outstanding=M \| issue-date=YYYY-MM-DD conversion-date=YYYY-MM-DD) [compounding=simple\|annual\|monthly] [stub-rule=simple\|fractional_power] [day-count=actual_365\|actual_360] [valuation-cap=X] [discount-percent=D] [interest-paid-in-cash]`                                               |
| `--round`             | `(investor-percent=N \| pre-money=V investment=I) [pool-percent=P]`                                                                                                                                                                                                                                                                       |
| `--class`             | `shares=S invested=I [preference-multiple=M] [rank=K] [participation=none\|full\|capped] [cap-multiple=C]` (a cap only with `capped`)                                                                                                                                                                                                     |
| `--phase`             | `from-month=M gross-burn=G [revenue=R \| revenue-run-rate=Y]` (also `--downside-phase` and `--lean-phase`)                                                                                                                                                                                                                                |
| `--raise`             | `amount=I [lands-month=L] [stated-runway-months=M [stated-runway-from=today\|landing]]` (a basis with no stated runway is refused)                                                                                                                                                                                                        |
| `--segment`           | `[customers=N] price=P [price-period-months=M] [units-per-customer=U] [take-rate-percent=R] [second-line-percent=L] [serviceable-percent=S] [obtainable-percent=O \| obtainable-customers=C \| obtainable-units=V] [customers-today=T]` (no `customers=` with only the customers or units to win)                                         |
| `--top-down`          | `amount=A [comparable-percent=C] [compare-to=tam\|sam]`                                                                                                                                                                                                                                                                                   |
| `--sensitivity`       | `field=F segment=K values=V1/V2/...` (F one of `customers`, `price`, `units-per-customer`, `take-rate-percent`, `second-line-percent`, `serviceable-percent`, `obtainable-percent`, `obtainable-customers`, `obtainable-units`; 1 to 4 values)                                                                                            |
| `--priced-preference` | `standard [rank=K]` or `preference-multiple=M participation=none\|full\|capped [cap-multiple=C] [rank=K]`                                                                                                                                                                                                                                 |
| `--next-round`        | `pre-money=V investment=I [target-pool-percent=T] [pool-timing=pre_money\|post_money]` and the series' terms as `--priced-preference` takes them                                                                                                                                                                                          |
| `--hire`              | `ROLE: start-month=M (grant-shares=S \| grant-percent=P)`: the role and a colon first, the grant in shares or as a percent of the post-round fully diluted shares                                                                                                                                                                         |
| `--commitment`        | `AMOUNT kind=soft\|firm`: the amount first                                                                                                                                                                                                                                                                                                |
| `--stage`             | `NAME: investors=N rate-percent=P [rate-basis=own\|benchmark] [benchmark-source=TEXT]`: the name and a colon first, the source last, running to the end                                                                                                                                                                                   |
| `--share-class`       | `kind=common\|preferred\|options_granted\|options_unissued\|warrants [shares=S] [authorised-shares=A] [stated-percent=P] [holder-lines=complete\|partial]`                                                                                                                                                                                |
| `--holder`            | `share-class=K shares=S [stated-percent=P] [founder] [departed]` (K is 1 for the first `--share-class`)                                                                                                                                                                                                                                   |
| `--preview`           | `pre-money=V investment=I [target-pool-percent=T] [pool-timing=pre_money\|post_money]`                                                                                                                                                                                                                                                    |
| `--path-round`        | `path=P (pre-money=V \| post-money=X) investment=I [pool-percent=T pool-definition=new_pool_share\|unissued_pool_target] [pool-timing=pre_money\|post_money] [months-after-today=M] [pool-granted-before-round=G]` and the series' terms as `--priced-preference` takes them                                                              |
| `--path-safe`         | `AMOUNT path=P` then `round=R` and `--safe`'s terms, or `unconverted [valuation-cap=X] [discount-percent=D]`                                                                                                                                                                                                                              |
| `--path-note`         | `PRINCIPAL path=P` then `round=R` and `--note`'s terms with `compounding` always given, or `unconverted [valuation-cap=X] [discount-percent=D]`                                                                                                                                                                                           |
| `--sheet`             | `(pre-money=V \| post-money=P) investment=I [target-pool-percent=T pool-timing=pre_money\|post_money [target-pool-basis=unissued\|unissued_and_granted]] [stated-price-per-share=S]` and the series' terms as `--priced-preference` takes them                                                                                            |
| `--founder`           | `[ROLE:] (percent=P \| weight=W \| shares=S) [vesting-months=T] [cliff-months=C] [start-offset-months=O] [acceleration=none\|single_trigger\|double_trigger] [acceleration-percent=A] [fully-vested]`: an optional role (a label, never a name) and a colon first; the acceleration percent is of the shares still unvested when it fires |
| `--planned-round`     | `--round`'s terms (with `--preview`, the rounds after it)                                                                                                                                                                                                                                                                                 |

A note that names no `compounding` compounds `annual`, and one that names no `stub-rule` uses `fractional_power`.
An unknown term, a term given twice, or a value that is not a number is refused, naming the flag.

Every scenario also takes `--json`, which prints the whole result model instead of the report, and `--xlsx PATH`,
which also writes the workbook. Numbers may carry `$`, `_` and commas that separate thousands (`$8,000,000`): one to
three digits, not starting with 0, then groups of exactly three. A comma in that place is always read as thousands, so
`1,250` is 1250 and `1,050` is 1050, even where a decimal comma was meant: nothing can tell the two apart. Any other
comma, such as `7,5`, `0,500` or `8,00,000`, is refused rather than read as a bigger number. A percent may carry `%`.
A negative percent with `%` needs `=`, as in `--growth-percent=-10%`, because argparse reads a lone `-10%` as a flag;
`--growth-percent -10` works as it is.

Spaces around a number are trimmed, and `$` and `_` are dropped wherever they appear, so `7_000_000` is 7000000.
Full-width digits (`５０`) and Arabic-Indic digits (`٥٠`) are read as the digits they are, the same way Python reads
them. The comma rule holds in every script: a first group that starts with a full-width or Arabic-Indic zero, such as
`０,５００`, is refused like `0,500`.

The exit code is 0 on success. It is 1 when the inputs are refused, with each reason on its own line naming the flag:
a value out of range, or a missing either-or choice such as `investor --equity-percent 7` with no multiplier, or
`--annual-cost` without `--valuation`. A number outside the limits below is refused the same way
(`--pre-money: a nonzero number here is at least 1e-15 and under 1e16 in size (got 1E+999999999)`). It is also 1 when
valid inputs have no answer, with a plain message: a round with no positive price (`the SAFEs and notes converting off
their cap take the whole pre-money valuation: no positive price`), a round whose conversions do not settle, or a
waterfall whose choices do not settle. It is 1 too when the `--xlsx` file cannot be written, or when the answer
holds a value of 1e300 or more in size, too large for a workbook cell (`--xlsx: the answer holds a value of 1E+300 or
more in size, ...`); no file or folder is written then. The printed report and `--json` do not check that size
(see Limits). It is 2 when argparse
rejects an argument: not a number, a comma that does not separate thousands, number text over 100 characters, a term
string it cannot read, or a flag argparse itself requires, such as `pool` without `--pre-money`.

The command's own code reads no network, database or environment variable (Python's standard library reads a
few, such as `COLUMNS` to wrap the help, none of which changes a number). Its one output file is `--xlsx`, and it
creates any folders on its path that do not exist yet; while saving, the Excel library also writes and deletes a
short-lived file in the system's temporary folder (`TMPDIR` if set), so that folder must be writable.
From Python, `equity_calculator.scenarios.compute(inputs)` takes any
`equity_calculator.schemas.equity` input model and returns its result. On valid inputs with no answer it raises an
`equity_calculator.errors.EquityComputeError` (a `ValueError`): `RoundHasNoPrice`, `ConversionDidNotSettle`,
`NoConversionEquilibrium` or, for a dilution path whose round grants more from the pool than it carries in,
`PoolGrantsExceedPool`. `equity_calculator.result_range.check_result_range(result)` raises `ResultOutOfRange`, another
`EquityComputeError`, when any value in a result is 1e300 or more in size.

In JSON, every quantity is `{"unit", "exact", "rounded"}`. `exact` is the exact fraction as `"a/b"` (a whole number
as `"a"`) and `rounded` is the display value as a decimal string.

## Limits

Every decimal input has at most 28 significant digits, trailing zeros included, and a nonzero value at least 1e-15
and under 1e16 in size. A share count is a whole number below 1e16. Number text is at most 100 characters. A round takes at
most 50 SAFEs and notes, a dilution at most 20 rounds, a waterfall at most 12 preferred classes, ranked 1 to 12, and a
deal check at most 50 SAFEs and notes and 20 use-of-funds lines, and a cap table check at most 20 classes, 100 holder lines, 50
SAFEs and notes and 20 planned rounds. A runway plan takes at most 3 cases (the plan, a
downside and a lean case) of at most 12 phases, 6 raises of at most 20 use-of-funds lines each, and 10 milestones;
its months are at most 600 and its months to raise at most 60. A metrics check covers one period of 1 to 36
months, and its customer counts are whole numbers below 1e16. A market size takes at most 8 segments, 3 top-down
figures and 6 sensitivity rows of 1 to 4 values each; a price covers at most 120 months and the SOM horizon is 1 to
20 years. A comparison takes at most 6 existing series, 4 existing SAFEs and notes, 4 next rounds and 6 exits; its
note converts within 600 months, an existing note's months plus those included. A pool plan takes at most 40 hires,
each starting within 120 months, and its next round comes within the same. A raise pipeline takes at most 40
commitments, 20 pro rata amounts and 8 stages of at most 10,000 investors each, and at most 100 term sheets wanted;
its runway takes the runway plan's limits. Dilution paths take at most 6 existing series, 4 existing SAFEs and notes,
4 paths of at most 6 rounds each (4 SAFEs and notes in a round, 4 raised after the last), 6 exit values and 12
preferred classes at a path's exits; a path's name is at most 40 characters. A term sheet comparison takes at most 4
sheets, 6 existing series, 4 existing SAFEs and notes and 6 exits. A founder split takes at most 10 founders, a start
offset within 120 months either side and one departure; it holds no holder but the founders and the reserve. An
acquisition takes at most 12 series and 10 option lines, and an escrow released within 120 months. An option grant
check takes at most 50 valuations, 50 priced rounds and 200 grants, every date from 1900 to 2199.
A note runs at most 600 months, or at most 18,262 days (about 50 years) between its dates; a vesting schedule, its
cliff and every month asked about are at most 600 months. These limits keep every exact step small: the largest
inputs compute in well under a second, and a value like `1e999999999` is refused at once instead of tying up the
process.

Bounded inputs can still give an enormous answer. SAFEs whose discounted amounts use up all but a sliver of the
pre-money leave a price per share near zero: with nine such SAFEs the largest values reach about 1.8e321 to 3.9e322
(by how they are set), past Excel's largest number (9.99999999999999E+307), where openpyxl would write a blank cell
that an `=SUM` reads as zero. So no value of 1e300 or more in size
(`equity_calculator.result_range.RESULT_LIMIT`) reaches a workbook: the workbook writer refuses such an answer, so
`--xlsx` and the MCP server's `equity_workbook` tool make no file. The printed report, `--json` and the MCP scenario
tools do not check it.

## The Excel workbook

There is one sheet per scenario (`Investor`, `Employee`, `Pool`, `Convertibles` for the round, `Dilution`, `Vesting`,
`Waterfall`, `Deal check`, `Runway plan`, `Metrics check`, `Market sizing`, `Priced vs note`, `Pool plan`,
`Raise pipeline`, `Cap table check`, `Dilution paths`, `Term sheets`, `Founder split`, `Acquisition proceeds` or
`Option grant check`):

- Row 1 is a bold header, frozen in place: `Line`, one value column (two for the pool, one per timing) and
  `How it is computed`.
- Every value cell holds the model's display rounding as a number, under its unit's format (a live investor
  sheet's inputs excepted, below). Fractions use `0.00%`,
  money `"$"#,##0`, a price per share `"$"#,##0.000000` (a price rounded to more places shows every one), shares `#,##0`, customer counts `#,##0.00`, multipliers `0.0000"x"` and months
  `0.00" months"`.
- The investor sheet is live: its inputs (the stake, or the pre-money and the investment; the outcome multiplier; a
  holder's stake) are numbers held at full precision, with the display format doing the rounding, and every line
  worked from them is a formula over those cells: the stake from the amounts `I/(V + I)`, R `(1 - n)·m`, m\*
  `1/(1 - n)`, g\* `n/(1 - n)`, the holder's stake after and dollar values, and the verdict,
  `=IF(ROUND(R-1,12)>0,"accept",IF(ROUND(R-1,12)=0,"break_even","reject"))`. Change the multiplier from 1.10 to 1.05
  on a 7% stake and the verdict turns from a green accept to a red reject.
- A spreadsheet works those formulas in binary floating point. Rounding R - 1 to 12 places keeps an exact break even
  reading break even. Before writing the sheet, the calculator works the same formulas the same way and keeps them only
  when every number lands within the display rounding of the exact answer and the verdict is the model's. When it
  does not (an R within 10^-11 of 1 without being 1, or a stake so close to 100% that 1 - n loses its digits), the
  sheet holds the model's values instead, as the other sheets do. The tests check both kinds of sheet, on break-even
  cases and on seeded random inputs.
- Formula cells are worked out by the spreadsheet when it opens the file (Excel and LibreOffice do); a viewer that
  does not calculate, such as a file preview or openpyxl's `data_only` read, shows them empty.
- Totals are live `=SUM` formulas, so editing a part re-totals: the investor's post-money, total shares, total
  ownership and post-money (pool and round), the stake lost in all (dilution), vested in all and the grant (vesting), the total paid out
  (waterfall), the pre-money split and use-of-funds totals (deal check), each raise's use-of-funds total (runway plan), a market size's totals across its segments (customers, gross spend, TAM, SAM and SOM), the firm, soft and pro rata totals (raise pipeline), and a cap table's fully diluted shares and its SAFE and note amounts, and a founder split's founder stock (each founder's whole shares) and fully diluted shares (the founder stock and the reserve), an acquisition's total paid to the holders at each point, and a grant check's grants and grants flagged in all. A line worked from a total is still a value: a raise pipeline's room after the lead and the firm commitments and its allocation left keep the figures of the run when a commitment is edited, and their how-column says so. A live total adds the rounded cells, so it can differ from the model's exact total in the last place
  kept: a cent on the investor's post-money, a thousandth of a share on the pool's total shares, 0.000001 on its total
  ownership. The number formats hide that difference.
- The pool's and the round's value rows, the waterfall's payouts, a deal check's pre-money split and percent
  use-of-funds lines, and a market size's segment figures (to the cent, or a hundredth of a customer) are rounded by
  largest remainder, so they add up to their rounded total exactly. A segment's buying customers line shows that
  rounding too: when it is not the typed count (0.335 shows 0.34 in one segment and 0.33 in the next), its
  how-column says "given, shown rounded so the segments add up to the total".
- Verdict cells are coloured by conditional formatting: green for accept, grant and in the money, amber for break
  even and at the money, red for reject, no grant and underwater. A deal check's, a runway plan's, a metrics check's, a market size's and a cap table check's verdicts are
  green for consistent, red for mismatch and amber for not checked; a runway plan's milestones are green when covered and red
  when short. A waterfall choice is blue when the class converts
  and grey when it stays: neither is good or bad; an acquisition's series choices are coloured the same way, and its
  option lines are green in the money, amber at the money and red underwater. The investor verdict recolours itself when an input changes;
  elsewhere, typing a different verdict recolours the cell.
- The assumptions follow two rows below, under their own bold header: `Assumption`, `Setting`, `Statement` and
  `Source`.
- Column widths are set so labels and formulas are readable without resizing.

## Exactness

Inside, every number is a `Fraction`. Inputs arrive as `Decimal` (the models refuse NaN and infinity, and hold every
number to the limits above) and share counts as plain integers (a bool, a float or a numeric string is refused, never
read as a count). The output carries both the exact fraction and a `Decimal` rounded half away from zero at a fixed
number of places (12.125 months prints 12.13, the figure the rounding test of a document's stated figure gives too):
6 places for ratios and prices, 2 for money and months, 3 for shares. Three exceptions: a market's unit price
the founder typed (a segment's price, a sensitivity base or value) is shown exactly, to the cent at least, with no
trailing zeros past it ($400.00, $0.0075, $0.00000125, $0.3333333); a break-even price, which is worked, shows
the fewest places from 2 that give the same figure as 6 (a price under $0.00001 keeps two significant digits, up to 15
places); and a runway plan's required raise is rounded up to the cent, so the amount shown always covers. Rounding is
integer arithmetic. No step reads or sets the global decimal context, so a caller's `decimal.localcontext()` cannot
change a result, and the note stub's private context sets every field, so a changed `decimal.DefaultContext` cannot
either.

One step is not exact: a note with `stub-rule=fractional_power` (the default) and a stub left over raises its growth
to a fractional power, which has no exact rational value. It is computed in a private 50-digit decimal context, then
rounded to the cent like every note's amount, and its assumption says it is approximate. A note with
`stub-rule=simple` or `compounding=simple` stays exact, and one that ran a whole number of periods has no stub, so it
compounds exactly under either stub rule.

Verdicts, checks and flags use the exact values, never the rounded ones shown. So a line can look as if it contradicts
the verdict beside it: a runway of 17.996 months prints as 18.00 months beside a flag for a raise lasting under 18,
and a difference of 0.50004 points prints as 0.5000% beside a 0.5-point tolerance and the verdict mismatch. A deck that
copies a figure printed from an exact half (a runway of 12.125 months, printed 12.13) is consistent, and its difference
line prints -0.01 months beside two equal figures: the exact difference, -0.005 months, is half a hundredth, rounded
away from zero like every figure. The exact fraction of each is in the JSON.

Each number shown is its own exact value rounded once. So rounded parts can miss a rounded total by one in the last
place shown: in the report, a thousandth of a share or 0.0001% beside a total line. The pool's and the round's value
rows, the waterfall's payouts and a deal check's pre-money split and percent use-of-funds lines are the exception,
split to the cent by largest remainder, and so are a founder split's whole shares, split by largest remainder so they
add up to the founder stock exactly.

An acquisition's payouts at each point, and the other convention's at-close payouts, are split to the cent by largest
remainder, so each column adds up to its amount. Every other money figure (escrow at risk, earn-out at stake, earned at
the founder's part, a carve-out's cost) is its exact value rounded once, so it can be up to 2 cents off the difference
of the two rounded payouts beside it, and the rounded carve-out costs may miss the carve-out by a cent or so. Largest
remainder is not monotone: a rounded payout can show a cent below the same holder's payout at an earlier point when
the two exact values are equal or within a cent. The exact values in the JSON decide.

## Assumptions

<details>
<summary>Every assumption a result can list, with its sources</summary>

Every result lists the assumptions it rests on, with the setting it used and its source. They appear in the report,
in the JSON and in the workbook.

| Key                  | Default                                                        | How to change it                                      | Source                                     |
| -------------------- | -------------------------------------------------------------- | ----------------------------------------------------- | ------------------------------------------ |
| `outcome_multiplier` | m is the deal's whole effect, cash included                    | fixed (the definition of m)                           | PG                                         |
| `break_even_verdict` | R = 1 is break even, not accept                                | fixed                                                 | PG ("no reason to do it")                  |
| `stake_from_amounts` | n = I/(V + I)                                                  | give `--equity-percent` instead                       | unverified                                 |
| `holder_value`       | value before = h·V (shown with `--holder-percent` and amounts) | fixed                                                 | unverified                                 |
| `grant_rule`         | i ≤ 1 grants nothing; the stake is floored at 0                | fixed                                                 | PG                                         |
| `cost_years`         | 1.5                                                            | `--cost-years`                                        | PG                                         |
| `valuation`          | the valuation given                                            | `--valuation` (PG suggests the last post-money)       | PG, note 2                                 |
| `margin`             | 0%                                                             | `--margin-percent` (PG's example uses 50)             | PG                                         |
| `offer_floor`        | an offer below 0 is shown as 0, flagged                        | fixed                                                 | unverified                                 |
| `pool_timing`        | `pre_money`                                                    | `--pool-timing post_money` (both are always computed) | unverified                                 |
| `target_pool`        | unissued pool after the round                                  | fixed                                                 | unverified                                 |
| `price_basis`        | fully diluted                                                  | fixed                                                 | unverified; Altman's fully-diluted measure |
| `share_rounding`     | `exact` (fractional shares)                                    | `--share-rounding whole_shares`                       | unverified                                 |
| `money_split`        | largest remainder                                              | fixed                                                 | display convention                         |

With `whole_shares`, the new pool and the investor's shares are rounded down at the exact price, and the cash that
did not convert is reported. This convention is unverified: some term sheets round differently.

The `round` scenario adds these (SAFE rows only with a SAFE, the MFN row only with an MFN SAFE, note rows only with a
note); it also carries `pool_timing` (default `pre_money`, `--pool-timing post_money`) and `money_split`:

| Key                             | Default                                                                        | How to change it                | Source                                  |
| ------------------------------- | ------------------------------------------------------------------------------ | ------------------------------- | --------------------------------------- |
| `company_capitalization`        | FD + every converting share, no pool increase                                  | fixed                           | YC                                      |
| `promised_options`              | none beyond the old pool                                                       | fixed                           | unverified                              |
| `safe_price_rule`               | the lower of cap price and discount price                                      | fixed                           | YC (one term each); unverified for both |
| `mfn`                           | the terms given, else the round price                                          | give the SAFE the terms it took | YC (MFN form)                           |
| `note_cap_basis`                | a pre-money cap over FD                                                        | fixed                           | unverified                              |
| `note_interest`                 | yearly compounding with a fractional-power stub, unless the note names its own | `compounding=`, `stub-rule=`    | unverified                              |
| `day_count`                     | actual days over 365                                                           | `day-count=actual_360`          | unverified                              |
| `interest_rounding`             | to the cent, half-even                                                         | fixed                           | unverified                              |
| `interest_conversion`           | accrued interest converts                                                      | `interest-paid-in-cash`         | unverified                              |
| `converted_shares_in_pre_money` | V buys every pre-round and converted share                                     | fixed                           | YC guide's example; notes unverified    |
| `tie_rule`                      | a tie takes the cap                                                            | fixed                           | display convention                      |
| `fractional_shares`             | exact                                                                          | fixed                           | unverified                              |
| `search`                        | from every cap, at most one pass more than the capped instruments              | fixed                           | method                                  |

The `dilution` and `vesting` scenarios add these:

| Key                     | Default                                           | How to change it                   | Source                           |
| ----------------------- | ------------------------------------------------- | ---------------------------------- | -------------------------------- |
| `dilution_rule`         | `h_k = h_(k-1)·(1 - n - p)`                       | fixed                              | PG; the pool term unverified     |
| `pool_basis`            | the new pool's share after the round              | fixed                              | unverified                       |
| `no_participation`      | the holder buys nothing                           | fixed                              | unverified                       |
| `stake_from_amounts`    | n = I/(V + I) (only for a round given by amounts) | give `investor-percent=` instead   | unverified                       |
| `schedule`              | 48 months, 12-month cliff, monthly after it       | `--total-months`, `--cliff-months` | Altman; monthly steps unverified |
| `termination`           | vesting stops; the unvested shares are forfeited  | fixed                              | unverified                       |
| `share_rounding`        | `exact`                                           | `--share-rounding whole_shares`    | unverified                       |
| `acceleration_base`     | the unvested shares                               | `--acceleration-base grant`        | unverified                       |
| `acceleration_order`    | off the end of the schedule                       | fixed                              | unverified                       |
| `double_trigger_window` | any termination at or after the change of control | fixed                              | unverified                       |
| `intrinsic_value`       | vested × max(0, common - strike)                  | fixed                              | unverified                       |

The acceleration rows appear only with acceleration, and `intrinsic_value` only with a strike price: the row also says
how the exercise cost is worked, which a strike alone gives; the value itself needs a common price too. The `waterfall`
scenario adds these (participation and cap rows only when a class uses them), every one unverified, since no source
was read for preferred-stock terms:

| Key                            | Default                                                      | How to change it                  |
| ------------------------------ | ------------------------------------------------------------ | --------------------------------- |
| `exit_is_shared_amount`        | nothing ahead of the shareholders                            | give E net of anything paid first |
| `preference_order`             | rank 1 first; pro rata within a rank                         | `rank=` per class                 |
| `conversion_one_to_one`        | 1 common share per preferred share                           | fixed                             |
| `convert_when_strictly_better` | a tie stays                                                  | fixed                             |
| `best_response_search`         | from none converting, at most one pass more than the classes | fixed                             |
| `participation`                | the preference, then a per-share part of the rest            | `participation=full` or `capped`  |
| `cap_includes_preference`      | cap-multiple × invested, the preference included             | `cap-multiple=`                   |

The `deal_check` scenario adds these, each only when the input uses it, then the nested round's or pool's own rows
(above) that it does not already list:

| Key                   | Default                                                                                                                              | How to change it                            | Source                                                |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------- | ----------------------------------------------------- |
| `post_money_rule`     | post-money = V + I                                                                                                                   | fixed                                       | YC (the Post-Money Safe User Guide)                   |
| `valuation_order`     | pre-money, then post-money, then the stated percent                                                                                  | give one valuation figure                   | unverified                                            |
| `back_solve`          | post-money = I / percent                                                                                                             | give a pre- or post-money                   | unverified (standard arithmetic)                      |
| `holder_scaling`      | h × the share of the stake every pre-round share keeps                                                                               | fixed                                       | unverified                                            |
| `effective_pre_money` | (FD - U) × price                                                                                                                     | fixed                                       | unverified                                            |
| `runway_rule`         | (cash + I) / monthly burn, net and gross                                                                                             | fixed                                       | unverified (standard arithmetic)                      |
| `runway_band`         | 18 months                                                                                                                            | `--runway-band-months`                      | unverified (a common benchmark, not a rule)           |
| `tolerance`           | 0.5 points; 2% relative; a stated percent or runway that is the computed figure rounded to its places also holds; one flag beside it | `--tolerance-points`, `--tolerance-percent` | unverified (the rounding test is standard arithmetic) |
| `dilution_band`       | 25%                                                                                                                                  | `--dilution-band-percent`                   | unverified (a common benchmark, not a rule)           |
| `use_of_funds_rule`   | the lines add up to the raise                                                                                                        | fixed                                       | unverified                                            |

The `runway_plan` scenario adds these, each only when the input uses it:

| Key                   | Default                                                                                                                | How to change it                            | Source                                                                                         |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `runway_rule`         | cash on hand less the floor, plus the raise, run down by the phased net burn                                           | `--cash-floor`                              | unverified (standard arithmetic)                                                               |
| `phase_rule`          | a phase runs until the next starts; the last runs on                                                                   | fixed                                       | unverified (a modelling choice)                                                                |
| `run_rate_rule`       | a phase's revenue a month is its annualised run-rate / 12                                                              | give `revenue=` instead                     | unverified (standard arithmetic)                                                               |
| `landing_rule`        | the whole raise lands at once, after its whole months                                                                  | `lands-month=`                              | unverified (a modelling choice)                                                                |
| `derived_case_rule`   | the plan's phases scaled by the case's percents                                                                        | give the case its own phases                | unverified (a modelling choice)                                                                |
| `milestone_rule`      | covered when the cash lasts to the month plus the months to raise; the month alone for an only round                   | `--months-to-raise`, `--milestone-type`     | YC seed guide ("next “fundable” milestone"); the months to raise and `self_funding` unverified |
| `required_raise_rule` | the smallest raise keeping cash at or above the floor to the target                                                    | fixed                                       | unverified (standard arithmetic)                                                               |
| `tolerance`           | 0.5 points; 2% relative; a stated runway that is the computed one rounded to its places also holds; one flag beside it | `--tolerance-points`, `--tolerance-percent` | unverified (the rounding test is standard arithmetic)                                          |
| `runway_band`         | 18 months                                                                                                              | `--runway-band-months`                      | YC seed guide ("usually 12-18"; 18 is its top; a benchmark, not a rule)                        |
| `use_of_funds_rule`   | the lines add up to the raise                                                                                          | fixed                                       | unverified                                                                                     |

The `metrics_check` scenario adds these, each only when the input uses it:

| Key                      | Default                                                                                                                                                             | How to change it                                     | Source                                                                                                                               |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `period_rule`            | every flow is for the one period; nothing annualised or compounded                                                                                                  | `--period-months`                                    | unverified (a modelling choice)                                                                                                      |
| `arr_rule`               | ARR = k × recurring revenue (the movement's); ARR from the latest month = 12 × its recurring revenue; run-rate = 12 × its whole revenue: only the figures worked    | `--recurring-unit`                                   | a16z ("16 More Startup Metrics", item 2)                                                                                             |
| `retention_rule`         | GRR = (S - C - X)/S; NRR = (S + E - C - X)/S; new customers left out (primed, C' and so on, once a starting-customers figure is given)                              | fixed                                                | Bessemer for the definitions; leaving new customers out unverified                                                                   |
| `cohort_rule`            | the period's totals; with `--cohort-*` figures, which movements are the starting customers' own and which are totals                                                | the `--cohort-*` figures                             | unverified (a modelling choice)                                                                                                      |
| `churn_rule`             | logo, gross and net revenue churn over the period                                                                                                                   | fixed                                                | a16z ("16 Startup Metrics", item 11; per month)                                                                                      |
| `cac_rule`               | blended = spend / new customers; paid = spend / paid-channel customers                                                                                              | fixed                                                | a16z ("16 Startup Metrics", item 8)                                                                                                  |
| `payback_rule`           | spend / (new monthly recurring revenue × gross margin)                                                                                                              | `--gross-margin-percent`                             | Bessemer (on gross margin); the formula unverified                                                                                   |
| `burn_multiple_rule`     | net burn / net new ARR; none at or below zero, a stated one not checked                                                                                             | fixed                                                | Sacks (the formula, no ratio before revenue, and approaching 0 as burn reaches 0); working none at zero or below unverified          |
| `concentration_rule`     | largest customer / the period's revenue; no benchmark                                                                                                               | fixed                                                | a16z ("16 More Startup Metrics", item 14)                                                                                            |
| `ltv_rule`               | ARPA × the period's units × the contribution margin (else the gross margin) / the period's churn on its basis; no discounting; LTV/CAC on blended CAC; no benchmark | `--contribution-margin-percent`, `--ltv-churn-basis` | a16z ("16 Startup Metrics", item 5, paraphrased: margin / monthly churn); the churn basis, longer periods, no discounting unverified |
| `rule_of_40_rule`        | the founder's revenue growth + profit margin, as given, the margin's basis named; no line set                                                                       | `--profit-margin-basis`                              | unverified (a common rule of thumb; its sources not read)                                                                            |
| `magic_number_rule`      | 4 × the quarter's revenue change / the prior quarter's sales and marketing spend; on ARR, the change with no 4; no benchmark                                        | `--quarter-ending-arr`, `--prior-quarter-ending-arr` | unverified (a common definition; its sources not read)                                                                               |
| `tolerance`              | 0.5 points; 2% relative; a percent, months or multiple that is the computed figure rounded to its places also holds; one flag beside it                             | `--tolerance-points`, `--tolerance-percent`          | unverified (the rounding test is standard arithmetic)                                                                                |
| `payback_band`           | the segment's target: 12, 18 or 24 months; with no margin, set against the revenue-only payback as a floor                                                          | `--customer-segment`, `--payback-band-months`        | Bessemer (a benchmark, not a rule)                                                                                                   |
| `burn_multiple_band`     | 3x                                                                                                                                                                  | `--burn-multiple-band`                               | Sacks (a benchmark, not a rule)                                                                                                      |
| `net_revenue_churn_band` | 2% a month, one-month periods only                                                                                                                                  | `--net-revenue-churn-band-percent`                   | Skok (a benchmark, not a rule)                                                                                                       |

The `market_sizing` scenario adds these: `bottom_up_rule`, `annual_rule` and `sam_rule` always, the rest only when
the input uses them:

| Key                    | Default                                                                                      | How to change it                                       | Source                                                                     |
| ---------------------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------ | -------------------------------------------------------------------------- |
| `bottom_up_rule`       | TAM = customers × annual revenue from one customer, per segment, summed                      | fixed                                                  | YC pitch guide (question 2)                                                |
| `annual_rule`          | annual price = price × 12 / the months it covers; no growth or churn                         | `price-period-months=`                                 | YC pitch guide (the two-year lifecycle); the straight-line year unverified |
| `revenue_rule`         | TAM = the customers' spend × the take rate (only below 100%)                                 | `take-rate-percent=`                                   | YC seed guide (glossary: TAM)                                              |
| `no_market_count_rule` | no TAM or SAM for a segment with only the customers to win                                   | give `customers=` (a count of the whole market)        | unverified (a modelling choice)                                            |
| `sam_rule`             | SAM = TAM × the serviceable percent; 100% when none is given                                 | `serviceable-percent=`                                 | unverified (common usage)                                                  |
| `som_rule`             | SOM = the customers to win × annual revenue from one; a straight-line path                   | `obtainable-customers=`, `--som-years`, `--som-months` | unverified (common usage)                                                  |
| `second_line_rule`     | annual revenue from one customer = the main bill × (take rate + second line)                 | `second-line-percent=`                                 | unverified (a modelling choice)                                            |
| `units_rule`           | SOM = the units to win × the price a year × the take rate (plus the second line, when given) | `obtainable-units=`                                    | unverified (standard arithmetic)                                           |
| `top_down_rule`        | a top-down figure is a cross-check only                                                      | fixed                                                  | YC pitch guide (question 2)                                                |
| `population_rule`      | the segments' customers at most the population                                               | `--population`                                         | unverified (standard arithmetic)                                           |
| `sensitivity_rule`     | one field of one segment at a time, the rest at base                                         | fixed                                                  | unverified (standard arithmetic)                                           |
| `tolerance`            | 2% relative                                                                                  | `--tolerance-percent`                                  | unverified                                                                 |

The `instrument_compare` scenario carries the round's rows (the SAFE rows when an existing SAFE converts, the note
rows, `converted_shares_in_pre_money`, `tie_rule`, `fractional_shares`, `search`) and the waterfall's rows, and adds
these (`standard_preference` only when a series is given as standard):

| Key                         | Default                                                                                     | How to change it                                  | Source                                      |
| --------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------- | ------------------------------------------- |
| `pool_timing`               | each round's own: option A's today and each next round's                                    | `--priced-pool-timing`, `pool-timing=`            | unverified                                  |
| `comparison_rule`           | the same raise, next rounds and exits both ways; never a pick                               | fixed                                             | method                                      |
| `note_outstanding_today`    | option B issues no shares until the next round                                              | fixed                                             | unverified (notes have no standard form)    |
| `note_price_rule`           | the lower of cap price (cap / FD) and discount price; the round price with neither          | `--note-valuation-cap`, `--note-discount-percent` | unverified (notes have no standard form)    |
| `note_interest_terms`       | the founder's rate, compounding and months, rounded to the cent                             | the `--note-*` interest flags                     | the founder's terms                         |
| `maturity_rule`             | the maturity is only compared with the months to conversion                                 | `--note-maturity-months`                          | unverified (the note's own terms decide)    |
| `exit_after_next_round`     | every exit follows the next round                                                           | fixed                                             | method                                      |
| `existing_instruments_rule` | existing SAFEs and notes convert at the first priced round: today's in A, the next one in B | fixed                                             | unverified (each instrument's terms decide) |
| `series_terms`              | converted shares take their round's series terms, a preference on the amount converted      | fixed                                             | unverified (shadow series vary by deal)     |
| `series_rank`               | rank 1 when not given                                                                       | `rank=`                                           | method                                      |
| `standard_preference`       | 1x, non-participating, used only where the founder said standard                            | `--priced-preference`, a `--next-round`'s terms   | unverified                                  |
| `pool_at_exit`              | the pool takes part as common                                                               | `--pool-at-exit left_out`                         | method                                      |
| `money_split`               | largest remainder within each option                                                        | fixed                                             | display convention                          |
| `difference_rounding`       | B - A of the exact values, rounded once                                                     | fixed                                             | display convention                          |

With no next round, `note_price_rule` and `exit_after_next_round` are left out, and so are the round rows of a
conversion that never happens: `note_cap_basis` when neither B's note nor an existing note has a cap,
`interest_conversion` when no note converts (B's only at its maturity on a conversion term or at a worked sale at its
cap, an existing note in A's round today), and `tie_rule` and `search` when no existing SAFE or note converts in A's
round today. `comparison_rule`, `note_outstanding_today`, `note_interest_terms`, `maturity_rule`,
`existing_instruments_rule` and `series_terms` say what that mode does instead, the waterfall's
`exit_is_shared_amount` is worded for both options, and these are added (`note_cap_rule` only when a cap is given,
`note_discount_rule` only when a discount is given):

| Key                     | Default                                                                                                              | How to change it                                                                                     | Source                                   |
| ----------------------- | -------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| `maturity_rule`         | at maturity the repayment, and a conversion only at the founder's valuation (over FD) or price                       | `--note-maturity-months`, `--note-maturity-conversion-valuation`, `--note-maturity-conversion-price` | unverified (the note's own terms decide) |
| `exit_before_any_round` | every exit is a sale before any priced round; B's note paid its multiple of principal first, or converted at its cap | `--note-change-of-control-multiple`, `--note-change-of-control-at-cap`                               | unverified (the note's own terms decide) |
| `exit_is_shared_amount` | A: nothing ahead of the shareholders; B: only the note's own claim, a multiple of its principal paid first           | give each exit net of anything else paid first                                                       | unverified (usual preferred-stock terms) |
| `note_cap_rule`         | the cap sets a price only at a priced round or a sale worked on the converts-at-its-cap term                         | fixed                                                                                                | unverified (notes have no standard form) |
| `note_discount_rule`    | the discount comes off a priced round's price, so it changes no figure here                                          | fixed                                                                                                | unverified (notes have no standard form) |

The `pool_plan` scenario carries the pool's `target_pool`, `price_basis` and `money_split` rows word for word, and
these:

| Key                 | Default                                                                                             | How to change it                                        | Source                                    |
| ------------------- | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------- | ----------------------------------------- |
| `pool_timing`       | both columns create the pool in the pre-money                                                       | fixed (the `pool` scenario works the post-money timing) | unverified (common term-sheet practice)   |
| `plan_pool`         | the plan's pool holds exactly the grants to the next round, U + P = G; no top-up when they fit in U | fixed                                                   | unverified (this calculator's convention) |
| `next_round_cutoff` | a hire starting on or before the next round's month counts                                          | `--next-round-month`                                    | unverified                                |
| `grant_unit`        | every grant in shares, or every grant as a percent of the post-round fully diluted shares           | each `--hire`'s grant                                   | unverified                                |
| `share_rounding`    | exact fractions of shares                                                                           | fixed                                                   | unverified                                |
| `difference`        | requested - plan of the exact values, rounded once; neither column is a recommendation              | fixed                                                   | display convention                        |

The `raise_pipeline` scenario has these rows, each only when its input is given, and with cash and burn the runway
plan's own rows (`runway_rule`, `phase_rule`, ...) word for word after them:

| Key                    | Default                                                                     | How to change it                       | Source                                    |
| ---------------------- | --------------------------------------------------------------------------- | -------------------------------------- | ----------------------------------------- |
| `allocation_rule`      | left = R - L - firm - pro rata; a soft commitment shown, never counted      | each `--commitment`'s `kind=`          | unverified (standard arithmetic)          |
| `pro_rata_rule`        | each pro rata amount counted in full                                        | `--pro-rata`                           | unverified (a planning convention)        |
| `stage_counting`       | each investor counted once, at the furthest stage it has reached            | fixed                                  | unverified (a modelling choice)           |
| `expected_term_sheets` | E = Σ investors × the rate to a term sheet from their stage; not a forecast | fixed                                  | unverified (expected values)              |
| `rate_basis`           | every rate the founder's own                                                | `rate-basis=benchmark` with its source | the founder                               |
| `targets_needed`       | each count needed rounded up to whole investors                             | fixed                                  | unverified (standard arithmetic)          |
| `start_raising_rule`   | the runway plan's runway with no raise less the months to raise             | `--months-to-raise`                    | unverified (the runway plan's arithmetic) |

The `cap_table_check` scenario adds these (`preferred_as_converted` only with a preferred class, `warrants_as_exercised`
only with warrants, the rest only when the input uses them, `legal_validity` always), then the nested round's and
dilution's own rows that it does not already list:

| Key                      | Default                                                         | How to change it                              | Source                                                      |
| ------------------------ | --------------------------------------------------------------- | --------------------------------------------- | ----------------------------------------------------------- |
| `fully_diluted_basis`    | every class, the unissued pool included                         | fixed                                         | unverified; Altman's fully-diluted measure                  |
| `class_shares`           | a class's stated shares, else its holder lines' sum             | `shares=`, `holder-lines=`                    | method                                                      |
| `preferred_as_converted` | one common share per preferred share                            | fixed                                         | unverified (the charter decides; a question for the lawyer) |
| `warrants_as_exercised`  | one share per warrant share                                     | fixed                                         | unverified (the warrant decides; a question for the lawyer) |
| `outstanding_basis`      | common and preferred only                                       | `--stated-percent-basis`                      | unverified (the founder named the basis)                    |
| `tolerance`              | 0 points beyond rounding                                        | `--tolerance-points`                          | unverified (the rounding test is standard arithmetic)       |
| `authorised_shares`      | the founder's authorised figures, class by class                | `authorised-shares=`, `--option-plan-reserve` | unverified (the charter decides; a question for the lawyer) |
| `instruments_outside`    | SAFEs and notes are not in FD until they convert                | `--preview`                                   | unverified                                                  |
| `founder_path`           | the founders' share, from the preview or today, times each kept | `--planned-round`, `--preview`                | unverified                                                  |
| `legal_validity`         | not checked                                                     | fixed                                         | method                                                      |

The `dilution_paths` scenario lists the round's rows when any path has a priced round (with SAFEs or notes, the
round's SAFE rows too) and the waterfall's rows word for word, then these, each only when its input is used:

| Key                                  | Default                                                                                         | How to change it                                  | Source                                                           |
| ------------------------------------ | ----------------------------------------------------------------------------------------------- | ------------------------------------------------- | ---------------------------------------------------------------- |
| `paths_side_by_side`                 | each path from today's cap table, the same exits                                                | fixed                                             | method                                                           |
| `same_exit_whatever_raised`          | each exit value applied to every computed path as given                                         | fixed                                             | PG                                                               |
| `cash_raised`                        | rounds' investments + the path's own SAFEs and notes                                            | fixed                                             | definition, no source needed                                     |
| `rounds_in_order`                    | each round on the shares after the one before                                                   | fixed                                             | unverified (standard priced-round arithmetic)                    |
| `pool_timing`                        | each round's timing; pre_money (marked not given) when left out; no pool when pool_percent is 0 | each `--path-round`'s `pool-timing=`              | unverified                                                       |
| `pool_new_pool_share`                | pool_percent = the new pool's share after the round                                             | `pool-definition=`                                | unverified                                                       |
| `pool_unissued_target`               | pool_percent = the whole unissued pool after the round                                          | `pool-definition=`                                | unverified (the option-pool shuffle)                             |
| `pool_grants`                        | pool_granted_before_round, else none                                                            | `pool-granted-before-round=`                      | unverified                                                       |
| `valuation_from_post_money`          | V = post_money - investment                                                                     | give `pre-money=` instead                         | YC user guide                                                    |
| `existing_instruments_convert_first` | in each path's first priced round                                                               | fixed                                             | unverified                                                       |
| `instruments_convert_in_their_round` | each round's SAFEs and notes convert in it                                                      | each `--path-safe`'s and `--path-note`'s `round=` | method                                                           |
| `note_interest`                      | each note's own compounding; stub rule as given, else fractional_power                          | each note's `compounding=` and `stub-rule=`       | unverified                                                       |
| `not_computed`                       | not computed: set at the next priced round                                                      | give the round that converts it                   | scope of this scenario                                           |
| `series_terms`                       | converted shares take their round's series terms                                                | each round's series terms                         | unverified                                                       |
| `series_rank`                        | rank 1 when not given                                                                           | `rank=`                                           | method                                                           |
| `standard_preference`                | 1x, non-participating                                                                           | `preference-multiple=` and `participation=`       | unverified (the usual preferred-stock terms)                     |
| `pool_at_exit`                       | the pool takes part as common                                                                   | `--pool-at-exit left_out`                         | method when given; unverified when not given (read as as_common) |
| `ownership_basis`                    | a group's shares / every share                                                                  | fixed                                             | unverified; Altman's fully-diluted measure                       |
| `dilution_rule`                      | founders keep T(k-1)/T(k) per round                                                             | fixed                                             | PG                                                               |
| `no_probability`                     | every exit as if it happens                                                                     | fixed                                             | scope of this scenario                                           |
| `take_home_before_tax`               | the founders' payout from the waterfall                                                         | fixed                                             | scope of this scenario                                           |
| `money_split`                        | largest remainder within each path                                                              | fixed                                             | display convention                                               |
| `difference_rounding`                | path - path 1 of the exact values, rounded once                                                 | fixed                                             | display convention                                               |

The `term_sheet_compare` scenario lists the round's rows for the sheets' rounds and the waterfall's rows word for word,
the deal check's `post_money_rule` and `effective_pre_money` rows, then these, each only when its input is used:

| Key                       | Default                                                 | How to change it                            | Source                                        |
| ------------------------- | ------------------------------------------------------- | ------------------------------------------- | --------------------------------------------- |
| `pool_timing`             | each sheet's timing as given; no top-up with no target  | each `--sheet`'s `pool-timing=`             | unverified                                    |
| `target_pool_basis`       | the unissued pool alone                                 | `target-pool-basis=unissued_and_granted`    | unverified (how sheets word the pool percent) |
| `comparison_rule`         | each sheet on its own, in the founder's order           | fixed                                       | method                                        |
| `same_closing`            | one closing for every sheet                             | fixed                                       | unverified                                    |
| `series_terms`            | converted shares take the sheet's series terms          | each sheet's series terms                   | unverified                                    |
| `series_rank`             | rank 1 when not given                                   | `rank=`                                     | method                                        |
| `standard_preference`     | 1x, non-participating                                   | `preference-multiple=` and `participation=` | unverified (the usual preferred-stock terms)  |
| `pool_at_exit`            | the founder's answer: `as_common` or `left_out`         | `--pool-at-exit`                            | the founder's answer                          |
| `granted_options_at_exit` | the founder's answer: `exercised` or `left_out`         | `--granted-options-at-exit`                 | the founder's answer                          |
| `control_terms`           | not inputs                                              | fixed                                       | method                                        |
| `terms_not_modelled`      | not modelled                                            | fixed                                       | method                                        |
| `stated_price_rule`       | rounded half away from zero to its places, at least two | the stated price's places                   | unverified (the shared rounding test)         |
| `difference_rule`         | each sheet less the reference, exact, rounded once      | `--reference-sheet`                         | display convention                            |
| `money_split`             | largest remainder within each sheet                     | fixed                                       | display convention                            |

The `founder_split` scenario lists these, each only when its input is used (the vesting rows when a vesting figure is
worked, the trigger rows when a sale is worked with a trigger, the departure rows with a departure);
`acceleration_base` and `acceleration_order` are the vesting scenario's rows word for word:

| Key                     | Default                                                                                | How to change it                                         | Source                                                                                                                      |
| ----------------------- | -------------------------------------------------------------------------------------- | -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `split_mode`            | the founders' percents, points (normalised) or share counts                            | each `--founder`'s `percent=`, `weight=` or `shares=`    | the founders; normalisation a definition                                                                                    |
| `no_scoring`            | no factor (role, time, capital, idea) scored                                           | fixed                                                    | scope of this scenario                                                                                                      |
| `share_total`           | N given, FD - R, or the share counts added up                                          | `--founder-shares`, `--fully-diluted-shares`             | the founders                                                                                                                |
| `reserve_rule`          | in shares as given; as a percent of FD rounded down, floor(N·r/(1 - r)) or floor(r·FD) | `--reserve-shares`, `--reserve-percent-of-fully-diluted` | the founders in shares; unverified as a percent (the pool scenario's top-up; rounding down is this calculator's convention) |
| `fully_diluted_basis`   | founder stock + reserve                                                                | fixed                                                    | unverified; Altman's fully-diluted measure                                                                                  |
| `whole_shares`          | largest remainder, ties to the founder listed first                                    | the order of the `--founder` flags                       | unverified (this calculator's convention)                                                                                   |
| `equal_baseline`        | 1/n each, n the founders with a share above 0; N/n exact shares                        | fixed                                                    | definition, no source needed                                                                                                |
| `vesting_rule`          | the founder's own terms, none defaulted                                                | each `--founder`'s vesting terms                         | the vesting scenario's schedule (Altman, for the shape only)                                                                |
| `no_vesting_default`    | a missing vesting term is flagged, never filled                                        | give the term                                            | method                                                                                                                      |
| `vesting_clock`         | vesting month = month asked about - start offset                                       | `start-offset-months=`                                   | unverified (the stock agreement's vesting start date decides)                                                               |
| `vested_rounding`       | rounded down to a whole share                                                          | fixed                                                    | unverified                                                                                                                  |
| `acceleration_base`     | the unvested shares                                                                    | fixed                                                    | unverified                                                                                                                  |
| `acceleration_order`    | off the end of the schedule                                                            | fixed                                                    | unverified                                                                                                                  |
| `double_trigger_window` | a departure at or after the change of control that the founders say counts             | `--departure-counts-as-trigger`                          | unverified                                                                                                                  |
| `change_of_control`     | one month for every founder                                                            | `--change-of-control-month`                              | unverified                                                                                                                  |
| `departure_trigger`     | the founders' answer, or not given                                                     | `--departure-counts-as-trigger`                          | the founders (the stock agreement's; a question for the company's lawyer)                                                   |
| `departure_rule`        | the departure month is on the company's clock                                          | `--departure-month`                                      | unverified (the stock agreements decide; a question for the company's lawyer)                                               |
| `returned_shares`       | two views, neither the result                                                          | fixed                                                    | unverified (the stock agreement and the board decide)                                                                       |
| `legal_and_tax`         | not checked                                                                            | fixed                                                    | method                                                                                                                      |

The `acquisition_proceeds` scenario lists these, each only when its input is used (`price_uses` and `headline_basis`
in every run, the escrow rows with an escrow, the earn-out rows with an earn-out, the carve-out rows with a carve-out,
the option rows with an option line), and with a series the waterfall's `preference_order`,
`conversion_one_to_one`, `convert_when_strictly_better` and `best_response_search` rows word for word; `price_uses`
takes the place of the waterfall's `exit_is_shared_amount`:

| Key                          | Default                                                                                               | How to change it                                            | Source                                                                       |
| ---------------------------- | ----------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `price_uses`                 | headline - debt - fees - carve-out from the price - earn-out inside the price - escrow = closing cash | each deduction's flag                                       | definition; RBS Global, Section 2.1(c), one deal's example                   |
| `headline_basis`             | the price before the debt given comes off                                                             | `--debt-repaid-at-close 0` for a price already net of debt  | unverified (the LOI's own definition of its price governs)                   |
| `escrow_allocation`          | the founder's word: `contingent_consideration` or `pro_rata_withheld`                                 | `--escrow-allocation`                                       | NVCA model charter, Section 2.3.4 and its footnote                           |
| `escrow_released_in_full`    | released in full after close                                                                          | fixed                                                       | unverified (a modelling choice)                                              |
| `earn_out_reapplied`         | the waterfall re-applied to all paid by then                                                          | fixed                                                       | NVCA model charter, the footnote to Section 2.3.4                            |
| `earn_out_points`            | 0%, the founder's part and 100%                                                                       | `--earn-out-partial-percent` or `--earn-out-partial-amount` | method                                                                       |
| `earn_out_basis`             | the founder's word: `on_top_of_price` or `inside_price`                                               | `--earn-out-basis`                                          | method                                                                       |
| `earn_out_after_lost_escrow` | not modelled                                                                                          | fixed                                                       | NVCA model charter, the footnote to Section 2.3.4, which raises the question |
| `carve_out`                  | the founder's word: `from_price` or `on_top`                                                          | `--carve-out-source`                                        | Fenwick & West (from the price); Lowenstein Sandler (on top)                 |
| `carve_out_timing`           | paid in full at close                                                                                 | fixed                                                       | unverified; Fenwick & West                                                   |
| `consideration_form`         | a label: `cash`, `stock`, `mixed` or not given                                                        | `--consideration-form`                                      | NVCA model charter, Section 2.3.3                                            |
| `options_deemed_exercised`   | aggregate strike added back; lines at the money or underwater take nothing                            | each `--option`                                             | RBS Global, Section 2.1(d), one deal's definition                            |
| `options_escrow_withheld`    | each line scaled on its payout net of the strike                                                      | fixed                                                       | unverified (the NVCA footnote speaks only of stockholders)                   |
| `option_treatment`           | a label: `cash_out` or `net_exercise`, the same dollars                                               | `--option-treatment`                                        | definition; the pro-rata close on that reading unverified                    |
| `options_taking_part`        | the lines given                                                                                       | each `--option`                                             | unverified (the plan and the merger agreement decide)                        |
| `deemed_liquidation_event`   | the charter's waterfall governs the sale                                                              | fixed                                                       | unverified                                                                   |
| `before_tax`                 | before tax and withholding                                                                            | fixed                                                       | definition                                                                   |
| `money_split`                | largest remainder per point; differences rounded once                                                 | fixed                                                       | display convention                                                           |
| `no_safes_or_notes`          | 0 outstanding, as the founder says; any other count is refused                                        | `--outstanding-safes-and-notes`                             | method                                                                       |

The `option_grant_check` scenario lists these, `valuation_in_effect`, `value_as_given`, `twelve_month_window` and
`no_ruling` in every run, the others only when the input uses them:

| Key                            | Default                                                                           | How to change it      | Source                                                                       |
| ------------------------------ | --------------------------------------------------------------------------------- | --------------------- | ---------------------------------------------------------------------------- |
| `valuation_in_effect`          | the latest valuation dated on or before the grant date                            | each `--valuation`    | unverified (the company's valuation provider and counsel decide)             |
| `value_as_given`               | the value per common share as the valuation states it                             | `value-per-share=`    | the valuation as the founder gives it                                        |
| `twelve_month_window`          | flagged when the grant date is after the valuation's date plus 12 calendar months | fixed                 | 26 CFR 1.409A-1(b)(5)(iv)(B)(2); counted in calendar months here, unverified |
| `round_after_valuation`        | closed after the valuation's date and on or before the grant date                 | each `--priced-round` | unverified (the company's valuation provider and counsel decide)             |
| `exercise_price_against_value` | exercise price - value per share, flagged below 0                                 | fixed                 | 26 CFR 1.409A-1(b)(5)(i)(A)(1)                                               |
| `purchase_price_against_value` | price paid - value per share, flagged below 0                                     | fixed                 | unverified                                                                   |
| `vesting_start`                | shown as given                                                                    | `vesting-start=`      | the grant as the founder gives it                                            |
| `no_ruling`                    | flags only, no verdict                                                            | fixed                 | method                                                                       |

The `board_check` scenario lists these, `total_number_of_directors`, `default_quorum`, `quorum_floor`,
`majority_of_those_present`, `action_without_a_meeting` and `no_ruling` in every run, the others only when the input
uses them:

| Key                         | Default                                                                                 | How to change it                   | Source                                                                      |
| --------------------------- | --------------------------------------------------------------------------------------- | ---------------------------------- | --------------------------------------------------------------------------- |
| `thresholds_as_given`       | each threshold, designator and holding as the founder gives them                        | each `--seat` and `--holder-group` | the voting agreement and the cap table as the founder gives them            |
| `at_the_threshold`          | a holding equal to the threshold is not flagged; one share under is                     | fixed                              | NVCA model Voting Agreement, § 1.2(a); read as at or above, unverified      |
| `share_threshold`           | the group's shares of the named class against the number given                          | `threshold-shares=`, `threshold-class=` | NVCA model Voting Agreement, § 1.2(a); unverified                           |
| `percent_threshold`         | the group's as-converted total against that percent of the outstanding, in whole shares | `threshold-percent=`, `--outstanding-as-converted-shares` | NVCA model Voting Agreement, § 1.2(a); what it counts, unverified           |
| `total_number_of_directors` | the board's size as given                                                               | `--board-size`                     | the charter or bylaws as the founder gives them; unverified                 |
| `default_quorum`            | a majority of the total number of directors: more than half, in whole directors         | `--quorum-override`                | 8 Del. C. § 141(b)                                                          |
| `quorum_floor`              | a third of the total number of directors, rounded up to whole directors                 | fixed                              | 8 Del. C. § 141(b); rounded up to whole directors here, unverified          |
| `quorum_given`              | the quorum the charter or bylaws set, as given                                          | `--quorum-override`                | the charter or bylaws as the founder gives them; unverified                 |
| `majority_of_those_present` | more than half of the directors present, in whole directors                             | fixed                              | 8 Del. C. § 141(b)                                                          |
| `action_without_a_meeting`  | every director                                                                          | fixed                              | 8 Del. C. § 141(f), its opening; counted as every director here, unverified |
| `no_ruling`                 | figures and flags only, no verdict                                                      | fixed                              | method                                                                      |

</details>

## Tests

```
pip install -e '.[dev]'
pytest
```

The tests need no network. They work PG's examples and the worked examples in this file (each command above that
shows its output is run, and every line shown must appear in what it prints), check the formulas' properties on seeded
random inputs, compare the waterfall with every possible set of conversion choices, read the workbooks back with
openpyxl, run the command as a child process, and drive the MCP server both in process and over stdio. Apart from
pytest's cache and Python bytecode, they write only under pytest's temporary folder.

## License

MIT, see [LICENSE](https://github.com/BwL1289/founder-deal-skills/blob/main/equity_calculator/LICENSE).
