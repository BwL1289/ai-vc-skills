# Founder Deal Skills

Founder Deal Skills is a Claude Code plugin and MCP server that pairs thirty skills for founders with a local equity
calculator worked in exact fractions, so each cap-table, dilution and deal-term figure a skill takes from the
calculator comes with a command you can run yourself to print it again.

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg"><img alt="Founder Deal Skills: from first split to final sale, worked from your side. A $12M pre-money with the pool and two SAFEs inside it is an effective pre-money of $10,058,823.53" src="assets/banner-light.svg" width="100%"></picture></p>

<p align="center">
  <a href="https://github.com/BwL1289/founder-deal-skills/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/BwL1289/founder-deal-skills/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-3fb950"></a>
  <a href="#skills"><img alt="Skills: 30" src="https://img.shields.io/badge/skills-30-C9470D"></a>
  <a href="#install"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757"></a>
  <a href="docs/install.md"><img alt="MCP server" src="https://img.shields.io/badge/MCP-server-6e7681"></a>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-3776ab">
  <a href="https://glama.ai/mcp/servers/BwL1289/founder-deal-skills"><img alt="BwL1289/founder-deal-skills MCP server" src="https://glama.ai/mcp/servers/BwL1289/founder-deal-skills/badges/score.svg"></a>
  <a href="https://www.claudepluginhub.com/plugins/bwl1289-ai-vc-skills?ref=badge"><img alt="Listed on ClaudePluginHub" src="https://www.claudepluginhub.com/badge/bwl1289-ai-vc-skills" height="20"></a>
  <a href="https://serverdex.io/server/io-github-bwl1289-equity-calculator?utm_source=badge"><img alt="Equity Calculator — listed on Serverdex" src="https://serverdex.io/brand/badge.svg" height="20"></a>
  <a href="https://m8ven.ai/mcp/bwl1289/founder-deal-skills?s=readme"><img alt="M8ven Live: continuously verified" src="https://m8ven.ai/badge/mcp/bwl1289/founder-deal-skills?variant=verified"></a>
  <a href="https://aiagentslisting.com/mcp/founder-deal-skills"><img alt="Founder Deal Skills on AI Agents Listing" src="https://aiagentslisting.com/founder-deal-skills/badge.svg?claim=e74f809c3b8489484e14bb1e1501daaa" height="20"></a>
</p>

<h3 align="center">Own. Prepare. Raise. Negotiate. Govern. Sell.</h3>

<p align="center">
  Thirty skills for Claude and any MCP client that take you through your equity, your raise and your sale, from your side of the table.
</p>

<p align="center">
  <a href="https://bwl1289.github.io/founder-deal-skills/">Website</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-covers">What it covers</a> ·
  <a href="#install">Install</a> ·
  <a href="#see-it-catch-a-trap">Demos</a> ·
  <a href="#examples">Examples</a> ·
  <a href="#skills">Skills</a> ·
  <a href="#what-you-can-ask">What you can ask</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#getting-help">Getting help</a> ·
  <a href="https://github.com/BwL1289/founder-deal-skills/discussions">Ask a question</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

<p align="center">
  <img src="assets/demo-claude.gif" alt="Claude Code calls the equity calculator's MCP tool and answers a SAFE conversion question in the five short lines the prompt asks for: the SAFE converts at $0.70 a share, and existing holders own 60.85% after the round" width="820">
</p>

<p align="center">
  <sub>A real run. The prompt asks for five short lines, so the answer shortens the calculator's figures.</sub>
</p>

**The trap it catches.** A made-up seed round at a $12M pre-money, with the option pool and two SAFEs inside it, is an
effective pre-money of $10,058,823.53, and the founders keep 60.0000%, not the 68% the deck says.
[See it below](#see-it-catch-a-trap), or [run it in your browser](https://bwl1289.github.io/founder-deal-skills/playground/#trap).

- **Exact.** The skills take every figure about your company from the equity calculator, worked in exact fractions,
  or from your own material.
- **Checkable.** The calculator's report says how each line was computed, each result lists its assumptions and their
  sources, and each calculator call comes with the command line that prints the same result. The skills ask every
  calculator answer to end with it, in a short **Check it yourself** part, with the calculator version that worked the
  figures. An MCP tool's result names both; on the command line, the command is the one you ran, and
  `equity_calculator --version` prints the version.
- **Local.** The calculator runs on your machine and makes no network calls.
- **On your side.** You are always the founder. An investor's view is only a lens the reviews apply: the skills never
  screen deals and never speak as a named investor or firm.

Taking the figures from the calculator is about work you can check, not a claim that a model gets the math wrong: in
the pack's own [dated eval](evals/model-vs-calculator/README.md), with every convention stated, a model with no tools
got all 28 figures right, as the same model did with the pack, and a
[second round](evals/model-vs-calculator/round-2/README.md), with the conventions left unsaid, tied again: in both
arms each of its 22 figures fit a reading the answer named. [How it works](#how-it-works) says what each round does and
does not show.

It never picks a term sheet, a funding path or a split for you. Not investment, legal or tax advice. It works with
Claude Code (as a plugin), Claude Desktop, Cursor and any client that speaks [MCP](https://modelcontextprotocol.io) or
reads [Agent Skills](https://agentskills.io).

## Who it is for

**For** founders working through a split of founder stock, a raise, a term sheet, a board after a round or the sale of
the company, and early employees checking a grant: what has vested, what it is worth above the strike and the valuation
it was priced against. You bring your own cap table, deck, term sheet or offer; a skill asks for what is missing.

**Not for:**

- **A system of record for your cap table.** It has no accounts and no database and keeps no cap table between runs:
  you give it the figures each time.
- **Legal, tax or investment advice.** It never picks a term sheet, a funding path or a split for you, and it hands the
  judgment calls to your lawyer or accountant as questions.

## Quick start

With Python 3.12 or later, install the calculator and run the trap from the top of this page. Where pip refuses with
`externally-managed-environment`, as the Python that comes with some Linux distributions does, make a virtual
environment first (`python3 -m venv .venv`, then activate it) and run the lines there:

```sh
pip install equity_calculator
equity_calculator deal_check --pre-money 12000000 --investment 3000000 \
    --fully-diluted-shares 10000000 --unissued-pool-shares 500000 --target-pool-percent 10 \
    --safe "200000 valuation-cap=8000000" --safe "150000 valuation-cap=10000000" \
    --holder-percent 85 --stated-investor-percent 20 --stated-holder-percent 68
```

It prints the whole report, each line with how it was computed, then the assumptions it rests on and their sources.
Among its lines are these, where the deck's 68.0000% for the holder group meets the calculator's 60.0000%, a mismatch,
at an effective pre-money of $10,058,823.53:

```text
  Effective pre-money                                                       $10,058,823.53  (FD - U)·p: the pre-round holders' shares at the round price
  Holder group's percent after: the deck says                                     68.0000%  given
  Holder group's percent after: the calculator gives                              60.0000%  h·(share every pre-round share keeps)
  Holder group's percent after: verdict                                           mismatch  within the tolerance, or rounding to the deck's, is consistent
  Overall verdict                                                                 mismatch  mismatch if any check is; consistent if all are; not_checked with none
```

No install: [the same round in your browser](https://bwl1289.github.io/founder-deal-skills/playground/#trap). In
Claude Code, the plugin's two lines under [Install](#install) add every skill and the calculator; then ask in plain
words, as under [What you can ask](#what-you-can-ask).

## What it covers

Six stages, in the order a founder lives them. Each stage links to its skills; most are in preview, and the
[Skills](#skills) tables mark which.

- **[1. Own](#1-own).** Split founder stock, tie out the cap table, put your SAFEs in order, check every grant and see
  what each funding path leaves you.
- **[2. Prepare](#2-prepare).** Size the round, then get the story and the numbers right before an investor reads them.
- **[3. Raise](#3-raise).** Plan from your own list, draft the intros, rehearse, and learn from each pass. It drafts;
  you send.
- **[4. Negotiate](#4-negotiate).** Read a term sheet in plain words, map its protective provisions, set offers side by
  side, size the pool and work the counter you choose.
- **[5. Govern](#5-govern).** Keep your investors informed, each update tied out to the last. Read your board after a
  round seat by seat and set your director protections side by side, never ruling on either.
- **[6. Sell](#6-sell).** Read an acquisition offer term by term, with what each holder takes home.
- **[Every stage](#the-calculator-every-stage-calls).** The exact math every stage calls. It runs on your machine, makes
  no network calls, and each result comes with the command that prints it again.

## Install

The skills are plain instructions; they tell the model to take every number from the `equity_calculator` MCP server,
which runs on your own machine and makes no network calls.

### Requirements

- **Python 3.12 or later** for the command line, the Python package and a server installed with pip. Where pip
  refuses with `externally-managed-environment`, install in a virtual environment (`python3 -m venv .venv`, then
  activate it).
- **[uv](https://docs.astral.sh/uv/)** for the Claude Code plugin, which starts the calculator's server with `uvx` on
  Python 3.12; uv downloads Python 3.12 when none is installed.
- **Any MCP client** for the server, and Claude Code or any agent that reads Agent Skills for the skills. The `npx`
  skills installer below needs Node.js 22.20 or later.
- **An operating system:** the pack names none. The package is marked OS independent on PyPI, and CI tests it on Linux
  only.

### Claude Code (recommended)

```
/plugin marketplace add BwL1289/founder-deal-skills
/plugin install founder-deal-skills@founder-deal-skills
```

This adds every skill and the calculator's MCP server, which starts with [`uv`](https://docs.astral.sh/uv/)'s `uvx`
from [PyPI](https://pypi.org/project/equity_calculator/), at the plugin's own version, so install uv first. Then ask
your first question in a new session. From a terminal, the same two steps are:

```
claude plugin marketplace add BwL1289/founder-deal-skills
claude plugin install founder-deal-skills@founder-deal-skills
```

### Other agents and MCP clients

The skills, for Codex, Cursor, Claude Code and other agents, with the [skills](https://www.npmjs.com/package/skills)
installer. It asks which skills to install and for which agents, and installs the skill folders side by side, but not
the calculator:

```
npx -y skills add BwL1289/founder-deal-skills
```

The calculator's MCP server:

```
pip install equity_calculator
```

Then add the server to the client's MCP settings:

```json
{
  "mcpServers": {
    "equity_calculator": { "command": "equity_calculator_mcp" }
  }
}
```

In Claude Code without the plugin, add the server with this line instead; it starts the server with `uvx`, so install
uv first:

```
claude mcp add equity_calculator -- uvx --python 3.12 equity_calculator@latest mcp
```

Take every skill the installer offers, or load every folder under `skills/` by hand wherever your client reads skills,
side by side, because two skills read a file in another skill's folder:

- `vc-diligence-questions` reads `vc-partner-meeting`'s question bank, so load both folders.
- `vc-prospective-investor-update` reads `vc-current-investor-update`'s metric rules file, so load both folders.

The install includes the MCP SDK; a line that names the `mcp` extra (`equity_calculator[mcp]`) still works. Step by
step for each client: [the install guide](docs/install.md).

<details>
<summary><b>Command line and Python</b></summary>

```
pip install equity_calculator
equity_calculator investor --equity-percent 7 --outcome-multiplier 1.10
```

```python
from decimal import Decimal

from equity_calculator.scenarios import compute
from equity_calculator.schemas.equity import InvestorInput

result = compute(InvestorInput(equity_percent=Decimal("7"), outcome_multiplier=Decimal("1.10")))
print(result.verdict, result.value_ratio.exact)  # accept 1023/1000
```

</details>

## See it catch a trap

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/demo-trap-dark.gif">
    <img src="assets/demo-trap-light.gif" alt="A terminal. Before: a made-up seed round's terms, $3M at a $12M pre-money with the option pool topped up to 10% in the pre-money and two post-money SAFEs converting, and the deck's claims that the round sells 20% and the founders keep 68%. After: the equity calculator's deal_check finds the investors' 20% consistent but gives the founders 60.0000%, a difference of -8.0000%, the verdict mismatch, and two questions a VC is likely to ask: pool_in_pre_money_lowers_price and conversions_bought_by_pre_money" width="820">
  </picture>
</p>

<p align="center">
  <sub>A made-up seed round: $3M at a $12M pre-money, the option pool topped up to 10% after the round but counted in
  the pre-money, and two post-money SAFEs ($200k at an $8M cap, $150k at a $10M cap) converting. The deck says the
  round sells 20%, which checks out, and the founders keep 68%; the calculator gives 60.0000%.</sub>
</p>

Run it yourself, no install: [the same round in your browser](https://bwl1289.github.io/founder-deal-skills/playground/#trap).

The headline holds: the new investors get 20.0000%, so the deck's 20% is `consistent`. The founders' figure is not. The
$12M pre-money buys more than the pre-round holders' shares: it also pays for the unissued pool already there, the new
pool and the SAFEs' shares. So the effective pre-money, what the pre-round holders' shares are worth at the round price,
is $10,058,823.53, below the $12M headline. The founders' 85% was already a share of a count that held the old pool, so
what costs them is the new pool and the SAFEs' shares: they keep 60.0000% of the company, not 68%, a
difference of -8.0000%, eight percentage points the headline does not show.

<details>
<summary>Run it yourself</summary>

The inputs are in [`examples/option-pool-shuffle.sh`](examples/option-pool-shuffle.sh), which runs this command:

```sh
equity_calculator deal_check --pre-money 12000000 --investment 3000000 \
    --fully-diluted-shares 10000000 --unissued-pool-shares 500000 --target-pool-percent 10 \
    --safe "200000 valuation-cap=8000000" --safe "150000 valuation-cap=10000000" \
    --holder-percent 85 --stated-investor-percent 20 --stated-holder-percent 68
```

It needs the `equity_calculator` command on your PATH. Either `pip install` line under [Install](#install) puts it
there; a server started with `uvx`, as the plugin's and the `claude mcp add` line's are, does not. Then, in a clone of
this repository, `sh examples/option-pool-shuffle.sh` prints the whole report, with each result's assumptions and their
sources; add `--json` for the result as JSON or `--xlsx deal.xlsx` for the workbook. Through the MCP server,
`equity_deal_check` takes the same inputs and returns what `--json` prints.

The report also says where the $12M goes, in its "Pre-money pays for" rows: $10,058,823.53 for the existing holders'
shares, $529,411.76 for the unissued pool already there, $970,588.24 for the new pool and $441,176.47 for the SAFE and
note shares, $12,000,000.00 in all. The recording keeps the rows below (`grep`) and cuts each one after its figure
(`cut -c1-90`); in full, they read:

```text
  Effective pre-money                                                       $10,058,823.53  (FD - U)·p: the pre-round holders' shares at the round price
  After: existing holders                                                         67.0588%  (FD - U)/T
  After: holder group                                                             60.0000%  h·kept
  After: SAFE 1                                                                    1.8382%  shares/T
  After: SAFE 2                                                                    1.1029%  shares/T
  After: option pool                                                              10.0000%  (U + P)/T
  After: investors                                                                20.0000%  N/T
  Investors' percent: verdict                                                   consistent  within the tolerance, or rounding to the deck's, is consistent
  Holder group's percent after: the deck says                                     68.0000%  given
  Holder group's percent after: the calculator gives                              60.0000%  h·(share every pre-round share keeps)
  Holder group's percent after: difference                                        -8.0000%  computed - stated
  Holder group's percent after: rounds to the deck's "68"                               no  the computed figure, rounded half away from zero to the places the deck writes, is the deck's
  Holder group's percent after: verdict                                           mismatch  within the tolerance, or rounding to the deck's, is consistent
  A VC is likely to ask                                     pool_in_pre_money_lowers_price  The new pool is paid for out of the pre-money, so the effective pre-money and the price per share are below the headline; a VC prices it this way
  A VC is likely to ask                                    conversions_bought_by_pre_money  SAFE and note shares come out of the pre-round holders, not the new investor, so their stake falls by more than the percent sold; a VC reads the cap table this way
  Overall verdict                                                                 mismatch  mismatch if any check is; consistent if all are; not_checked with none
```

</details>

## See it review a deck

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/demo-deck-dark.gif">
    <img src="assets/demo-deck-light.gif" alt="A terminal. The equity calculator checks a made-up seed deck, Company DV's. The ask on slides 11 to 13: the investors' 20% is consistent, but the founders keep 59.4954% where slide 12 says 72%, a difference of -12.5046% and the verdict mismatch, with an effective pre-money of $7,850,081.92 and the flags pool_in_pre_money_lowers_price and conversions_bought_by_pre_money; the runway and the use of funds are consistent. Slide 8's monthly recurring revenue gives an ARR of $540,000.00 against slide 12's $650,000.00, verdict mismatch. The cap table on slide 11 is consistent, with one flag, unconverted_instruments_present" width="820">
  </picture>
</p>

<p align="center">
  <sub>A made-up seed deck for a made-up company: its people and every number are fictional. Three problems are
  planted in it. The calculator finds the two it can check, and every other figure it checks comes back
  consistent.</sub>
</p>

[`examples/deck-demo/company-dv-seed-deck.md`](examples/deck-demo/company-dv-seed-deck.md) is a 14-slide seed deck
for Company DV, which does not exist. Its ask says the investors get 20% and "Founders keep 72% after the round". The
20% holds. The 72% does not: the $10M pre-money also pays for the pool topped up to 12% and for the shares two SAFEs
convert into, so the effective pre-money is $7,850,081.92 and the founders keep 59.4954%, a difference of -12.5046%.
Slide 8's "$45,000 in monthly recurring revenue in October" and slide 12's "We have $650k ARR" disagree: the
calculator gives an ARR of $540,000.00. The third problem, a market sized only from an $86B analyst figure and "just
1%" (slide 5), is one no calculator call can check. It is the review skills' to find: their steps flag a market with
no bottom-up build and ask the founder who buys, how many there are and what each pays, and never look a count up.

One real run of the `vc-deck-review` skill on this made-up deck (Claude Code 2.1.337, plugin 0.3.14, 2026-12-06;
trimmed, [...] marks each cut) ranked its fixes like this:

> | #   | Tier              | Slide  | The deck's line                                | Why a partner reads it that way                                                                                         | Fix                                                                                                      |
> | --- | ----------------- | ------ | ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
> | 1   | Computed mismatch | 12     | "Founders keep 72% after the round."           | Calculator: 59.4954%, a difference of -12.5046 points. The SAFEs and the pool top-up come out of the pre-round holders. | State the computed figure, or correct my inputs. [...]                                                   |
> | 2   | Computed mismatch | 12, 8  | "We have $650k ARR."                           | ARR from the October month is 540000.00. The headline number sits on the ask slide with no definition or date.          | Use one figure in one form with its date, or state `[what the $650k counts and as of when]`.             |
> | 3   | Weakens           | 5      | "If we capture just 1%, that is $860M a year." | Top-down, covers all veterinary software, and no count of buyers.                                                       | Rebuild bottom-up: `[number of independent clinics]`, `[how many you can serve today]`, at $375 a month. |
> | 4   | Weakens           | 14, 12 | "Raising $2.5M at a $10M pre-money."           | The close gives the amount and the price, never what the money reaches.                                                 | Add `[the milestone the raise reaches, and by when]` to slides 12 and 14.                                |
>
> [...]

Its first three fixes are the three planted problems, and for the market it asked the founder for the count of
clinics rather than look one up. The 13 fixes cut after these four are tiered Weakens or Minor. The cut part of fix 1
was wrong: it suggested a post-round table that left out the 400,000 granted options on slide 11, so its rows do not
add up to 100%.

<details>
<summary>Run it yourself</summary>

The inputs are in [`examples/deck-demo/`](examples/deck-demo/), one script per check, each quoting the slides its
inputs come from. The ask's check, `sh examples/deck-demo/the-ask.sh`, runs this command:

```sh
equity_calculator deal_check --pre-money 10000000 --investment 2500000 \
    --fully-diluted-shares 8000000 --unissued-pool-shares 400000 --target-pool-percent 12 \
    --safe "250000 valuation-cap=6000000" --safe "250000 valuation-cap=8000000" \
    --holder-percent 90 --stated-investor-percent 20 --stated-holder-percent 72 \
    --cash-on-hand 300000 --planned-monthly-gross-burn 145000 --planned-monthly-revenue 45000 \
    --stated-runway-months 28 --use-of-funds 45% --use-of-funds 30% --use-of-funds 15% --use-of-funds 10%
```

It needs the `equity_calculator` command on your PATH, as the trap above does. `sh examples/deck-demo/arr.sh` and
`sh examples/deck-demo/cap-table.sh` run the other two checks, and
[`examples/deck-demo/README.md`](examples/deck-demo/README.md) shows what each prints and what each planted problem is.
The recording keeps the ask's rows below and cuts each after its figure; in full, they read:

```text
  Effective pre-money                                                        $7,850,081.92  (FD - U)·p: the pre-round holders' shares at the round price
  After: holder group                                                             59.4954%  h·kept
  After: investors                                                                20.0000%  N/T
  Investors' percent: verdict                                                   consistent  within the tolerance, or rounding to the deck's, is consistent
  Holder group's percent after: the deck says                                     72.0000%  given
  Holder group's percent after: the calculator gives                              59.4954%  h·(share every pre-round share keeps)
  Holder group's percent after: difference                                       -12.5046%  computed - stated
  Holder group's percent after: verdict                                           mismatch  within the tolerance, or rounding to the deck's, is consistent
  Runway: verdict                                                               consistent  within the tolerance, or rounding to the deck's, is consistent
  Use of funds total: verdict                                                   consistent  within the tolerance is consistent
  A VC is likely to ask                                     pool_in_pre_money_lowers_price  The new pool is paid for out of the pre-money, so the effective pre-money and the price per share are below the headline; a VC prices it this way
  A VC is likely to ask                                    conversions_bought_by_pre_money  SAFE and note shares come out of the pre-round holders, not the new investor, so their stake falls by more than the percent sold; a VC reads the cap table this way
  Overall verdict                                                                 mismatch  mismatch if any check is; consistent if all are; not_checked with none
```

</details>

## See it read a real deck

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/demo-airbnb-2008-dark.gif">
    <img src="assets/demo-airbnb-2008-light.gif" alt="A terminal. The equity calculator checks slide 7 of AirBed&Breakfast's early deck. 10.6M trips at the slide's $20 fee give a SOM of $212,000,000.00 against the slide's $200,000,000.00, a difference of $12,000,000.00 and the verdict mismatch at a tolerance of 2.0000%, with the flag no_horizon_given. The fee worked from its caption, $70 a night for 3 nights at a 10% commission, is $21.00 a trip" width="820">
  </picture>
</p>

<p align="center">
  <sub>A real early deck, AirBed&Breakfast's, read as a partner would have read it then: short excerpts only, and
  nothing from what happened to the company afterwards.</sub>
</p>

[`examples/airbnb-2008/`](examples/airbnb-2008/README.md) reads the early pitch deck of AirBed&Breakfast, as Airbnb
was first called, slide by slide, using only what the slides state. Nathan Blecharczyk, one of its co-founders, showed
the deck in a public talk at MIT Startup Bootcamp on 24 September 2011, and Business Insider published photos of its
slides on 27 September 2011
([the article](https://www.businessinsider.com/airbnb-a-13-billion-dollar-startups-first-ever-pitch-deck-2011-9);
[archived copy of the 2011 page](https://web.archive.org/web/20120101192428/http://www.businessinsider.com/airbnb-a-13-billion-dollar-startups-first-ever-pitch-deck-2011-9?op=1)).
Every slide word quoted here was read in those photos.

Slide 7 states a chain: "10.6M" trips, a "$20" average fee and "$200M" of revenue, labelled "2008–2011". From the first
two the calculator gives $212,000,000.00, a difference of $12,000,000.00 from the third and the verdict `mismatch`. The
fee worked from its own caption, "$70/night @ 3 nights" at a "10% commission", comes to $21.00 a trip. Either gap could
be rounding. The questions a partner would have asked are which fee the revenue uses, and whether it is one year's
revenue or the total for those years. Slides 1 to 10 state no ask, no valuation, no cash and no revenue to date, so the
calculator's other checks of a deck have nothing to work on, and none is filled in.

<details>
<summary>Run it yourself</summary>

The inputs are in [`examples/airbnb-2008/`](examples/airbnb-2008/), two scripts, each quoting the slide words its
inputs come from. The revenue check, `sh examples/airbnb-2008/slide-7-revenue.sh`, runs this command:

```sh
equity_calculator market_sizing --segment "obtainable-customers=10600000 price=20 price-period-months=12" \
    --stated-som 200000000
```

It needs the `equity_calculator` command on your PATH, as the trap above does. `sh examples/airbnb-2008/slide-7-fee.sh`
works the fee from its caption, and [`examples/airbnb-2008/README.md`](examples/airbnb-2008/README.md) has the rest:
where the deck comes from, every slide word it quotes, what each script prints and the questions each slide raises.
The recording keeps the revenue check's rows below and cuts each after its figure; in full, they read:

```text
  Segment 1: price per unit                         $20.00  given
  Segment 1: customers to win                   10,600,000  given
  Tolerance                                        2.0000%  given
  SOM: the deck says                       $200,000,000.00  given
  SOM: the calculator gives                $212,000,000.00  total SOM
  SOM: difference                           $12,000,000.00  computed - stated
  SOM: verdict                                    mismatch  within the tolerance is consistent
  A VC is likely to ask                   no_horizon_given  A SOM is given with no year to reach it; a VC is likely to ask by when
```

</details>

## Examples

Four common tasks, each with something to try now and a worked example to read:

| Task                                               | Try it                                                                                                                                       | A worked example                                                                                                                                          |
| -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Check your deck's ask and figures before a VC does | [See it review a deck](#see-it-review-a-deck), or [the trap in your browser](https://bwl1289.github.io/founder-deal-skills/playground/#trap) | [`examples/deck-demo/`](examples/deck-demo/README.md), a made-up seed deck with one script per check, and the [`vc-deal-math` evals](evals/vc-deal-math/) |
| Set term sheets side by side on your cap table     | [Term sheets side by side](https://bwl1289.github.io/founder-deal-skills/playground/#sheets)                                                 | [Company TC](evals/vc-term-sheet-compare/company-tc-two-sheets-for-the-same-raise.md): two sheets for the same raise                                      |
| Split founder stock between co-founders            | [Splitting founder stock](https://bwl1289.github.io/founder-deal-skills/playground/#founders)                                                | [Company FD](evals/vc-founder-split/company-fd-we-agreed-45-35-20.md): "we agreed 45/35/20"                                                               |
| See what each holder takes home from a sale        | [What do I take home at this exit?](https://bwl1289.github.io/founder-deal-skills/playground/#exit)                                          | [Company XD](evals/vc-acquisition-loi-review/company-xd-what-do-we-actually-take-home.md): an LOI with escrow and an earn-out                             |

Each eval is a prompt with the calculator call it expects and the expected answer, its figures pasted from what the
calculator printed; Company TC, FD and XD also hold an excerpt of a recorded live run with its verdict. [`evals/`](evals/)
has more for every `vc-` skill, and the playground's other two tabs set [SAFEs in a priced
round](https://bwl1289.github.io/founder-deal-skills/playground/#safes) and [funding paths side by
side](https://bwl1289.github.io/founder-deal-skills/playground/#paths).

## Why exact

- **Exact fractions.** Every figure is worked as a fraction and rounded for display at the end, except where the
  result prints a rule for rounding sooner: share counts given in whole shares (a founder split's shares and reserve,
  vested shares, a pool in whole shares), parts that must add up to their total (payouts split to the cent) and the
  amount a note owes, rounded to the cent before it converts. The one approximation, a note's interest over a part
  period, is worked to 50 digits and marked. Add `--json` to a command to see each value's exact
  fraction beside its rounding.
- **The same answer each time.** The same inputs give the same exact answer. Each scenario result the MCP server
  returns names the command line that prints it again and the calculator version that worked it, and the skills ask
  every calculator answer to end with them, in a **Check it yourself** part (when a skill falls back to the command
  line, the command it ran and the version `equity_calculator --version` prints).
- **Assumptions printed.** Each result lists the conventions it rests on, such as how a SAFE converts and whether the
  new pool is made inside the pre-money, as labelled assumptions, each with its source or marked `unverified`.
- **Figures re-run by the tests.** The trap's, the made-up deck's and the real deck's figures on this page are run
  through the calculator again by the repository's tests, which CI runs on every pull request.
- **Local.** The calculator runs on your machine and makes no network calls ([SECURITY.md](SECURITY.md)).

Asking a model directly can give the same figures: in both rounds of the pack's own
[dated eval](evals/model-vs-calculator/README.md) a model with no tools tied the model with the pack, and neither round
shows more accurate figures with the pack. What differs is what you can check. Unlike an answer from a model alone,
each figure a skill takes from the calculator is worked deterministically, in exact fractions, and comes with the
command that prints it again.
Unlike a spreadsheet, the conventions a round turns on (a SAFE's cap, when the pool is made, how SAFEs and notes
convert) are built into the calculator's scenarios and printed as labelled assumptions, not left to formulas you write
and check yourself. Unlike a cap-table platform, it is not a system of record: no accounts, no database and no cap table
kept between runs; you give it the figures each time.

## Skills

Grouped by stage, as under [What it covers](#what-it-covers). Each links to its `SKILL.md`.

### 1. Own

| Skill                                                                | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | Status     |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| [`vc-founder-split`](skills/vc-founder-split/SKILL.md)               | For founders: splits your founder stock from your own percents, points or share counts: each founder's whole shares, their share of the founder stock and of the fully diluted shares with the option pool counted, vesting at a month on each founder's own terms and what returns to the company if one of you leaves, beside the equal split as arithmetic, every figure on the calculator; weighs a co-founder's stake with Paul Graham's equity equation on your own estimate. Never picks a split: 83(b) timing and IP assignment go to your lawyer or accountant as questions.                                                                         | 🧪 Preview |
| [`vc-cap-table-check`](skills/vc-cap-table-check/SKILL.md)           | For founders: ties out your cap table before an investor's lawyers do: every class added up to the fully diluted shares, each class's and holder's percent beside the shares behind it, issued against authorised shares, the SAFEs and notes not yet converted and the share held by people who have left, every figure on the calculator; previews your SAFEs converting at your next round. Never rules on legal validity: it lists the questions for your lawyer.                                                                                                                                                                                         | 🧪 Preview |
| [`vc-safe-stack-check`](skills/vc-safe-stack-check/SKILL.md)         | For founders: lists your SAFEs and notes before a priced round, from your own list: each one's form as you state it, the uncapped and MFN instruments with those issued after each MFN holder set beside it, the side letters to find and whether the board's approval of each issuance is on file, every judgment a question for your lawyer; what the stack converts into comes from the calculator. Never picks a SAFE, never reproduces or edits SAFE text, and reads no edited SAFE.                                                                                                                                                                     | 🧪 Preview |
| [`vc-option-grant-hygiene`](skills/vc-option-grant-hygiene/SKILL.md) | For founders, early employees and anyone holding a grant: sets each stock option or restricted stock grant beside the valuation in effect at its grant date on the calculator, with the valuation's age, the priced rounds since and the price against the value per share, and flags what the regulation's words make a question. Explains each flag with its source, adds an 83(b) section for restricted stock and early exercise, and ends with questions for counsel, the valuation provider and the accountant. Never estimates a fair market value, never says a grant is compliant, a round is a material event or whether to file an 83(b) election. | 🧪 Preview |
| [`vc-dilution-scenarios`](skills/vc-dilution-scenarios/SKILL.md)     | For founders: up to four funding paths side by side from your own cap table: the cash each raises, your ownership after every priced round and your take-home at each exit through the preference waterfall, including a sale the preferences take whole. Asked how your figures compare, it shows Carta's public medians and the BLS's survival shares beside the result, each labelled as not your figures with its source and date, never as a target. A SAFE no round converts is not computed. Never picks a path.                                                                                                                                                      | 🧪 Preview |

### 2. Prepare

| Skill                                                                  | What it does                                                                                                                                                                                                                                                                                                                                                                                                                               | Status       |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------ |
| [`vc-round-sizing`](skills/vc-round-sizing/SKILL.md)                   | For founders: sizes your raise on your own plan: how long each amount lasts on plan and in a downside, which milestone month its cash reaches with time to raise the next round, the smallest raise that gets there, and raise-now against wait side by side, every figure on the calculator or from your own plan.                                                                                                                        | ✅ Available |
| [`vc-deal-math`](skills/vc-deal-math/SKILL.md)                         | For founders: checks your own deck's ask before a VC does (valuation, ownership after the round, the pool top-up, the SAFE stack, runway, use of funds), every figure on the calculator.                                                                                                                                                                                                                                                   | ✅ Available |
| [`vc-positioning`](skills/vc-positioning/SKILL.md)                     | For founders: tightens your raise's messaging before you go out, with an adversarial review (skeptical lenses attack it, then a judge drops what your own material already answers), a say-and-avoid list and a prep script for a session with an existing investor.                                                                                                                                                                       | ✅ Available |
| [`vc-deck-review`](skills/vc-deck-review/SKILL.md)                     | For founders: reads your deck the way a partner will before the meeting: ten dimensions marked by the evidence the deck shows, first- and last-slide rules, competition at four levels, a ranked fix list from an adversarial review, and which kind of investor the story fits. No score, no named firms.                                                                                                                                 | ✅ Available |
| [`vc-claims-check`](skills/vc-claims-check/SKILL.md)                   | For founders: checks every claim in your deck, one-pager and narrative before a VC does (a source you can show, figures that agree, patterns a VC discounts), with a skeptic that picks what a partner checks first and a refute pass that keeps only grounded attacks.                                                                                                                                                                    | 🧪 Preview   |
| [`vc-metrics-readiness`](skills/vc-metrics-readiness/SKILL.md)         | For founders: checks your traction metrics before a VC does: ARR against run-rate, gross and net retention, logo and revenue churn, CAC payback, burn multiple, LTV and LTV/CAC, the Rule of 40, the magic number; agreement across deck, model and update; which metrics your stage expects; a ranked fix list from an adversarial review. No score.                                                                                      | 🧪 Preview   |
| [`vc-market-sizing`](skills/vc-market-sizing/SKILL.md)                 | For founders: builds your market size bottom-up (who buys, how many, what each pays, how many you can win), every assumption with your source, checked against the deck and any top-down figure, with sensitivity on the shakiest assumption and an adversarial review of inflation, a SOM with no path and double counting.                                                                                                               | ✅ Available |
| [`vc-competitive-landscape`](skills/vc-competitive-landscape/SKILL.md) | For founders: builds your competition map and slide before a VC builds one about you: the competitors you name at four levels (direct, indirect, adjacent, and substitutes, doing nothing included), three to five buying axes with their anchors stated first and every placement yours, a why-customers-pick-us line per competitor, the answer to "what if the big platform builds this?", and an adversarial review. Looks nothing up. | 🧪 Preview   |
| [`vc-taste-check`](skills/vc-taste-check/SKILL.md)                     | For founders: shows the judgment behind what you built (your product, brand and scope decisions and what you said no to), flags choices that read as generic, AI-sounding, copied or polished over, runs the same attack-and-refute review, and turns what survives into why-we-built-it-this-way lines for the deck and the meeting.                                                                                                      | ✅ Available |

### 3. Raise

| Skill                                                                              | What it does                                                                                                                                                                                                                                                                                                                                                                                                           | Status       |
| ---------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ |
| [`vc-raise-plan`](skills/vc-raise-plan/SKILL.md)                                   | For founders: plans your raise from your own investor list: tiers it by your own criteria, each attribute with your source, batches first meetings so they land within a few weeks of each other, dates the plan from the start-raising month and keeps a tracker, with what is left of the round and the term sheets your funnel is expected to give from the calculator. Never names a firm as a fit; sends nothing. | 🧪 Preview   |
| [`vc-intro-email`](skills/vc-intro-email/SKILL.md)                                 | For founders: writes the emails that open investor conversations from your own material: a forwardable intro blurb with a note asking your contact for the intro, a cold email and two follow-ups, each short with one ask and every figure as you gave it, and a reader pass that flags hype words, claims with no source and figures that disagree. Sends nothing, looks nobody up.                                  | 🧪 Preview   |
| [`vc-prospective-investor-update`](skills/vc-prospective-investor-update/SKILL.md) | For founders: writes or reviews the short update you send the investors you hope to raise from, so they see a line, not a dot: the same metrics and definitions every time, each earlier value side by side as stated, last update's promises tied out, one ask, runway from the calculator when you show it, and a reader pass that flags spin and moved goalposts.                                                   | 🧪 Preview   |
| [`vc-partner-meeting`](skills/vc-partner-meeting/SKILL.md)                         | For founders: rehearses a partner meeting: the hardest questions your own material leaves open, asked one at a time or in one message, prep for what a partner checks around the meeting, and a debrief with a stronger answer per weak one, built only from what you said.                                                                                                                                            | ✅ Available |
| [`vc-diligence-questions`](skills/vc-diligence-questions/SKILL.md)                 | For founders: prepares you for a fund's due diligence after the first meeting: the questions your own material leaves open, by area, ranked by how much each answer moves the decision, with draft answers from your own material and a data-room checklist scaled to your stage.                                                                                                                                      | ✅ Available |
| [`vc-investor-memo`](skills/vc-investor-memo/SKILL.md)                             | For founders: drafts the internal investment memo your champion partner is likely to write for the partnership: the case in one shape, the round and the outcome case on the calculator from your own exit assumptions (no fund math), and a dissent pass that finds the holes first.                                                                                                                                  | ✅ Available |
| [`vc-pass-debrief`](skills/vc-pass-debrief/SKILL.md)                               | For founders: learns from the passes VCs send: each pass quoted word for word and grouped by the reason given, common readings labelled unverified (never what the investor meant), each reason mapped to its fix or skill, every come-back-when condition beside your own figure, and a short reply per pass that keeps the door open. Sends nothing.                                                                 | 🧪 Preview   |

### 4. Negotiate

| Skill                                                                    | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Status     |
| ------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| [`vc-term-sheet-review`](skills/vc-term-sheet-review/SKILL.md)           | For founders: reads a term sheet you were offered in plain words, marks each term against YC's standard and clean Series A term sheet, runs the round and an exit waterfall at low and high exits on the calculator, and ends with questions for your lawyer. Its protective-provisions map, a mode of its own with no calculator call, lists each protective provision in the text's own words with the approval it names and sets your planned actions beside the provisions that name them; whether a plan needs consent is a question for your lawyer. Never says whether to sign. | 🧪 Preview |
| [`vc-term-sheet-compare`](skills/vc-term-sheet-compare/SKILL.md)         | For founders: sets two to four priced term sheets side by side on your own cap table: the price per share, the effective pre-money, who owns what after each round and who gets what at each exit you name, every figure on the calculator, in your order; flags sheets that raise different amounts, quotes the control terms side by side and ends with questions for your lawyer. Never ranks the sheets or says which to sign.                                                                                                                                                     | 🧪 Preview |
| [`vc-term-sheet-negotiation`](skills/vc-term-sheet-negotiation/SKILL.md) | For founders: works the counter you choose to a term sheet you were offered: every term and figure is yours, each version runs on the calculator beside the sheet as offered (price, ownership, who gets what at each exit), control terms are quoted side by side, and a partner's read tests whether your numbers and reasons hold before it drafts your email or call script in your words. Never proposes a term, figure or trade, or says what to accept.                                                                                                                         | 🧪 Preview |
| [`vc-option-pool-plan`](skills/vc-option-pool-plan/SKILL.md)             | For founders: sizes the option pool your own hiring plan needs until the next round and sets it beside the pool a term sheet asks for: the price per share, the effective pre-money, your ownership and the pool left at the next round, both ways on the calculator, with one evidence line for the pool conversation. Never says which pool to accept.                                                                                                                                                                                                                               | 🧪 Preview |

### 5. Govern

| Skill                                                                          | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Status     |
| ------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| [`vc-current-investor-update`](skills/vc-current-investor-update/SKILL.md)     | For founders: writes or reviews your monthly or quarterly update to your current investors so it builds trust before the next raise: the same metrics and definitions every time, lowlights told straight, every figure and promise tied out to the last update, runway from the calculator, and a reader pass that flags spin and missing bad news.                                                                                                                                                                                                                   | 🧪 Preview |
| [`vc-board-after-round`](skills/vc-board-after-round/SKILL.md)                 | For founders: reads your board after a priced round from your own voting agreement, charter and cap table: each seat, who designates it and its ownership threshold set against the holdings after the round on the calculator, with the quorum, the votes a majority needs and the consents for action without a meeting under Delaware law, and the records to keep. Every judgment is a question for your lawyer. Never says a seat, vote or consent is valid, never advises how to vote, never drafts minutes or consents.                                         | 🧪 Preview |
| [`vc-director-protection-check`](skills/vc-director-protection-check/SKILL.md) | For founders seating an investor or independent director: sets the company's four layers of director protection side by side from your own documents, the charter's exculpation, the bylaws' indemnification and advancement, the indemnification agreement and the D&O binder, each beside the Delaware statute and short lines of the NVCA model, and turns each place they do not line up into a question for your counsel or insurance broker. Never says a provision is valid or enough, drafts no clause, and recommends no coverage, limit, premium or insurer. | 🧪 Preview |

### 6. Sell

| Skill                                                                    | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Status     |
| ------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| [`vc-acquisition-loi-review`](skills/vc-acquisition-loi-review/SKILL.md) | For founders: reads an acquisition LOI term by term in plain words and shows what each holder group takes home on the calculator: the founders, the other common, each preferred series and each option line, at close, with the escrow released, at your own expected part of the earn-out and at most, under the escrow convention your charter states. Marks the parts the LOI says bind, and puts tax, stock in the price and your own retention package to your accountant and lawyer. Never says whether to sign. | 🧪 Preview |

### The calculator every stage calls

| Skill                                                    | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Status       |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------ |
| [`equity-calculator`](skills/equity-calculator/SKILL.md) | Twenty-one equity scenarios worked exactly: the investor test, a hire's grant, the option-pool shuffle, SAFEs and notes in a priced round, dilution, vesting, exit waterfalls, a check of a raise's numbers, how long a raise lasts on a plan, a check of traction metrics, a market size built bottom-up, a priced round now set beside a convertible note now, the pool a hiring plan needs beside a term sheet's ask, what is left of a round with the term sheets a funnel is expected to give, a cap table tied out against itself, up to four funding paths side by side to each exit, one to four priced term sheets set side by side, the founders' own split of founder stock, what each holder takes home from an acquisition LOI, each option or restricted stock grant set beside the valuation in effect at its grant date, and each board seat's threshold set against the holdings after a round with the board's quorum, votes and consents. | ✅ Available |

The `equity-calculator` skill covers twenty-one scenarios:

| Scenario               | The question it answers                                                                                                                                                                                                    |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `investor`             | An investor wants n of the company. Is the deal worth it? (Paul Graham's equity equation)                                                                                                                                  |
| `employee`             | How much of the company is a hire worth at most, and what would Paul Graham's rule of thumb offer?                                                                                                                         |
| `pool`                 | A round asks for a bigger option pool. What is the real price per share, and who owns what afterwards?                                                                                                                     |
| `round`                | A priced round converts post-money SAFEs and convertible notes. At what price, and who owns what afterwards?                                                                                                               |
| `dilution`             | A holder owns h of the company. What is left after a series of rounds?                                                                                                                                                     |
| `vesting`              | How much of a grant has vested at a given month, and what is it worth above the strike?                                                                                                                                    |
| `waterfall`            | The company is sold. Who gets what, with preferences paid by rank and each preferred class free to convert?                                                                                                                |
| `deal_check`           | Do a raise's valuation, percent sold, ownership after the round and runway agree, as a VC will check them?                                                                                                                 |
| `runway_plan`          | How long does each raise last on a phased plan and a downside, which milestones does it reach, and how much is needed?                                                                                                     |
| `metrics_check`        | Do the ARR, retention, churn, CAC payback, burn multiple, LTV, Rule of 40 and magic number a deck states match their parts?                                                                                                |
| `market_sizing`        | What are a market's TAM, SAM and SOM built bottom-up, and which assumption moves them most?                                                                                                                                |
| `instrument_compare`   | A priced round now or a convertible note now: who owns what after the next round (or, with none, the note at its maturity), and who gets what at an exit, side by side?                                                    |
| `pool_plan`            | A term sheet asks for an option pool. How big a pool does the hiring plan to the next round need, and what does each pool cost?                                                                                            |
| `raise_pipeline`       | How much of the round is left after the lead, firm commitments and pro rata, how many term sheets does the funnel give, and when to start?                                                                                 |
| `cap_table_check`      | Does a cap table add up: totals, each holder's percent, authorised shares, SAFEs and notes outstanding, departed holders?                                                                                                  |
| `dilution_paths`       | Up to four funding paths: what do the founders own after each round and take home at each exit, side by side, never a pick?                                                                                                |
| `term_sheet_compare`   | One to four priced term sheets on one cap table: what does each do to the price, the effective pre-money, who owns what and who gets what at each exit, side by side and never ranked?                                     |
| `founder_split`        | How many shares does each founder get from our split, what does each own with the pool, what has vested, what returns if one leaves?                                                                                       |
| `acquisition_proceeds` | An acquisition LOI states a headline price. What does each holder group take home at close, with the escrow released and with the earn-out earned?                                                                         |
| `option_grant_check`   | Each option or restricted stock grant beside the valuation in effect at its grant date: how old is the valuation, has a priced round closed since, and is the price below the value per share? Flags only, never a ruling. |
| `board_check`          | After a round, does each board seat's designating group still hold its threshold, and what are the board's quorum, its floor, the votes a majority needs and the consents for action without a meeting? Never a ruling.    |

### Preview and the live runs

`vc-claims-check`, `vc-term-sheet-review`, `vc-current-investor-update`, `vc-metrics-readiness`,
`vc-prospective-investor-update`, `vc-competitive-landscape`, `vc-raise-plan`, `vc-intro-email`, `vc-pass-debrief`,
`vc-option-pool-plan`, `vc-cap-table-check`, `vc-dilution-scenarios`, `vc-term-sheet-compare`,
`vc-term-sheet-negotiation`, `vc-founder-split`, `vc-acquisition-loi-review`, `vc-option-grant-hygiene`,
`vc-safe-stack-check`, `vc-director-protection-check` and `vc-board-after-round` are in preview until they have been
checked on real decks and meetings. The calculator's
arithmetic is tested; the reviews' wording may change. The `vc-positioning` and `vc-claims-check` evals, all but the
newer Company BK one, were run in live Claude Code sessions on 2026-11-22, and each of those files holds an excerpt of
its recorded answer with a verdict against its pass sentence: two passed and five passed in part. Pass means every
clause of that sentence was met, Partial that exactly one was missed or met only in part, and Fail that two or more were
missed. When a pass sentence changed after its run, the verdict counts the clauses it had then, and the file says which
clauses changed and how the run reads against today's sentence. Two were run again after a skill fix, as their files
say. One run each is a small sample. On 2026-11-23 one eval of every other review skill then in the pack except
`vc-deal-math` was run live too. On 2026-11-24 one eval each of five of the six skills added that day
(`vc-competitive-landscape`, `vc-raise-plan`, `vc-intro-email`, `vc-pass-debrief` and `vc-option-pool-plan`) was run
live and recorded: four passed, each with a shortfall against its expected answer noted, and one passed in part. Later
that day, on plugin 0.3.5, one eval each of `vc-positioning` (Company BK), `vc-metrics-readiness` (Company DL),
`vc-cap-table-check` (Company CQ) and `vc-deal-math` (Company DX) was run live and recorded: three passed, each with
shortfalls against its expected answer noted, and the `vc-deal-math` one failed, with three clauses met only in part,
because its session loaded the `equity-calculator` skill instead. Run again on plugin 0.3.7 after a fix to the
`equity-calculator` skill, that `vc-deal-math` eval passed, with shortfalls noted, though its session again loaded the
`equity-calculator` skill and answered from that skill's own copy of the comparison's rules. Run once more on plugin
0.3.9, after a fix to the hand-off between the two skills, it passed again, with shortfalls noted, and its session
loaded `vc-deal-math` for the first time; its file records that run and describes the two before it. On 2026-12-06, on
plugin 0.3.14, three more live runs aimed at what no earlier run had reached, and all of them got there: the
`vc-deal-math` eval Company HA, asked through the `equity-calculator` skill, passed, with shortfalls noted, and its
session loaded `vc-deal-math` by that skill's opening line; a comparison run with only the `equity-calculator` skill
installed, kept in no eval file, passed in part: it named each flag by its code, but relayed only two of the four word
for word in that skill's copy of the meanings and cut the other two down to the case at hand; and the `vc-deal-math`
eval Company HC, a SAFE offer weighed against a priced round, failed: its session loaded `vc-deal-math` first and it
passed no SAFE to the comparison tool as a note, but it worked out two tool inputs itself (the pool's 7.5% from the
founder's 750,000 of 10,000,000 shares, and its own long decimal for a tool's exact 1/6) and put the 7.5% in a table of
its own. The same day, on plugin 0.3.15, a `vc-term-sheet-review` eval (Company AV) was run live and recorded: it passed
in part (read strictly, a Fail, as its file says), because it worked out the founders' part of common's payout by hand,
which no tool splits; the skill now says not to. The same day the first eval of each of four newer skills was run live
and recorded: on plugin 0.4.0 `vc-dilution-scenarios` (Company DR) and `vc-term-sheet-compare` (Company TC), and on
plugin 0.5.0 `vc-founder-split` (Company FD) and `vc-term-sheet-negotiation` (Company NG). Three passed, each with
shortfalls against its expected answer noted (the `vc-founder-split` and `vc-term-sheet-negotiation` ones, read
strictly, each a Partial, as their files say), and the `vc-dilution-scenarios` one passed in part (read strictly, a
Fail, as its file says): it named neither of its two flags and left one flag's meaning out, and it put the gap between
the two paths down mainly to the seed's pool, which the calculator does not bear out. The skill was changed and the same
eval run again that day on plugin 0.5.0: those faults did not come back, and the run passed in part once more, as one
cell of its table gives a figure where the calculator gives none. Both runs are recorded in its file. On 2026-12-07, on
plugin 0.6.0, the first eval of `vc-acquisition-loi-review` (Company XD) was run live and recorded: it passed (read
strictly, a Partial, as its file says), with shortfalls against its expected answer noted: it gave no flags section,
quoted no assumption's source, asked for three things its one call did not need and said what an escrow usually secures;
the skill now covers each. On 2026-12-08, on plugin 0.7.0, one eval each of `vc-option-grant-hygiene` (Company OB) and
`vc-safe-stack-check` (Company SA) was run live and recorded: both passed, each with shortfalls against its expected
answer noted: the first gave its assumptions in its own words, with no key or source quoted, and the second asked the
founder for the room SAFE 1's pro rata right takes in the A instead of handing it to `vc-raise-plan`; each skill already
asks for these, so neither was changed. On 2026-12-09, on plugin 0.8.0, one eval each of `vc-board-after-round` (Company
KB) and `vc-director-protection-check` (Company DB) was run live and recorded: both passed, each with shortfalls against
its expected answer noted. The first did not set the seed seat's two percents side by side as printed and gave its
assumptions in its own words, both of which the skill already asks for. The second left the D&O policy's extended
reporting period, which the binder does not state, off its list of what it needs from the founder, and said, with no
source, what the fund's counsel would do; the skill now asks for that period and makes no such prediction. An eval file
whose first paragraph says a live run is recorded holds an excerpt of it with its verdict; every other eval states the
expected behaviour only.

## What you can ask

Once the plugin is installed, ask in plain words.

**Own**

> Check our cap table before the lead's lawyers do: here is the export from our cap table tool and our SAFE list.

> Compare our funding paths: a seed now then a Series A next year, or one bigger round now. Here is our cap table,
> each round's terms, and what we might sell for.

> We're three co-founders and agreed 50/30/20: how many shares does each of us get with a 10% pool, what has each of
> us vested at month 18, and what happens if one of us leaves?

**Prepare**

> Review my deck before I send it to seed funds: here is each slide's text and our ask.

> Check my deck's numbers: we're raising $3M at $12M pre for 20%, with a 10% pool in the pre-money, and the deck says
> 24 months of runway. We have 8M shares, $400k in the bank, and plan to burn $180k a month.

> Fact-check my deck: do the figures in the deck and the one-pager agree, and what will a partner check first?

> Stress-test my pitch before we go out to raise: here is our one-liner, our slide titles and our ask.

> Are our metrics ready for our Series A meetings? Here are the ARR, retention, churn and CAC payback figures from our
> deck, our model and our last update.

> Check our market slide: here is the TAM it states, who buys from us, how many of them there are and what each pays,
> with our sources.

> How much should we raise, $3M or $4M? Here is our cash, our monthly plan and the milestone we need to reach before
> the next round.

> Which of our product decisions should I show investors? Here is our core workflow, what we cut and why.

> Build our competition slide: here are the competitors we meet in deals, what each does and where we heard it.

**Raise**

> Plan our raise: here is our investor list with each fund's stage, cheque size and warm path, the lead's cheque, our
> commitments and our own rates from first meeting to term sheet.

> Write an intro blurb my contact can forward to a seed fund, and a cold email for the funds we have no intro to:
> here is our deck and our metrics.

> Write this month's update for the VCs we're warming up: here is last month's update, this month's notes and our one
> ask.

> Rehearse my partner meeting on Tuesday: here is my pitch, our seed round and the partner's background.

> The fund wants to start diligence: here is our deck, our cap table and the documents we have.

> Write the investment memo for my champion: here is our deck, the round, the cap table and the exits we believe in.

> Three VCs passed this week: here are their emails. What do they say, and how do I reply?

**Negotiate**

> Here is our term sheet: what does each term mean, and what do we get at a $20M sale?

> We have two term sheets: sheet 1 is $3M at $12M pre with a 15% pool in the pre-money, sheet 2 is $3M at $16M post,
> 1x participating. Set them side by side on our cap table at a $15M and a $60M sale.

> We'll counter our term sheet's 20% pool with 12% and keep the rest. Here is our cap table and our hiring plan:
> show us both at a $6M and a $30M sale, then draft the email to the lead.

> The term sheet asks for a 15% pool. Here is our hiring plan until the Series A: how big a pool do we need?

> The board meets next week. Here is our charter's protective-provisions section and our plans: which plans do its
> words name, and whose approval does each provision ask for?

**Govern**

> Write our October investor update: here is last month's update, this month's numbers and our cash and burn.

> We closed our Series A. Here is our voting agreement and the cap table after the round: who designates each board
> seat now, and what does a quorum take?

> The lead's partner joins our board at closing. Here are our charter, bylaws, her indemnification agreement and our D&O
> binder: set the protections side by side.

**Sell**

> We got an LOI: $18M with $1.8M in escrow and an earn-out of up to $4M on top. Here is our cap table: what do we each
> actually take home?

**Equity math**

> An investor wants 7% and says the deal makes the company 10% more valuable. Should we take it?

> We have 10M shares, a $1M post-money SAFE capped at $8M, and we're raising $3M at $12M pre with the pool topped up
> to 10%. What does the SAFE convert at, and who owns what?

> How much equity is a hire worth if they make the company 25% more valuable?

> The Series A sells 20% and adds a 10% pool. What's left of my 30%?

> We sell for $50M. The investors put in $10M for 25% of the shares, with a 1x non-participating preference. Who gets
> what?

> How much of a 4-year grant with a 1-year cliff has vested at month 30?

## How it works

1. **You ask in plain words.** Paste the ask slide, the SAFE list, the one-liner or the whole deck, or give the file.
   The skill asks for what is missing, by name, and a review quotes your own lines word for word.
2. **The calculator does the math.** Every figure a skill works out is meant to come from the exact equity calculator
   (its MCP tools or its command). Its report says how each line was computed, and each result lists its assumptions and
   their sources. The model reads, asks and writes; the skills tell it never to do the arithmetic itself, and to end
   each answer that uses its figures with a **Check it yourself** part: the command line that prints the same figures again (each call's
   inputs as one `--inputs` argument), with the calculator version that worked them, and, where its form takes those
   inputs, a link that opens the [playground](https://bwl1289.github.io/founder-deal-skills/playground/)'s tab with exactly
   them. A [dated eval](evals/model-vs-calculator/README.md) puts five cap-table questions about made-up companies to
   the same model with no tools and with this pack, every figure graded against the calculator's exact answer. With
   every convention stated in the prompt it was a tie: the model alone got all 28 figures right, and so did the model
   with the pack, at about six times the cost; on the two questions that give a deck's figures, the model alone also
   named the deck's wrong ones. With the pack every graded figure matched a calculator result, though four of the five
   answers also showed some working of their own while saying their figures came from the calculator. The calculator
   gives the same exact answer for the same inputs; the eval does not grade that, and the answers did not give the
   calculator's command or its report, which is why the skills now ask for the Check it yourself part. A [second
   round](evals/model-vs-calculator/round-2/README.md) left the conventions unsaid, the way founders write, and tied
   again: in both arms every figure fit a reading the answer named (each arm took a reading other than the expected one
   on two conventions, and said so), and both pointed out all 4 problems in the inputs, the pack at about seven times
   the cost. What the pack offers is a design: a calculator whose report can be quoted and run again, and the reviews.
   Neither round measured that, and neither shows more accurate figures with the pack.
3. **A review attacks, then refutes.** In every review (each skill but `equity-calculator`, the six that check or work
   figures on the calculator, `vc-deal-math`, `vc-cap-table-check`, `vc-dilution-scenarios`, `vc-term-sheet-compare`,
   `vc-founder-split` and `vc-acquisition-loi-review`, and the four that plan or draft: `vc-raise-plan`,
   `vc-intro-email`, `vc-pass-debrief` and `vc-option-pool-plan`), skeptical passes raise the strongest objections, and a refute pass drops any that your own material answers or that rest on a
   fact you did not give. `vc-intro-email`'s reader pass flags hype, unsourced claims and figures that disagree.

The calculator's part, for the investor test:

```
  You ask                          The skill                         The MCP server
 ┌───────────────────────┐       ┌──────────────────────────┐       ┌─────────────────────────────┐
 │ "Should we sell 7%    │ ────▶ │ equity-calculator        │ ────▶ │ equity_calculator           │
 │  for a 10% gain?"     │       │ picks the scenario:      │       │ works it in exact fractions │
 │                       │       │ the investor test        │       │ R = (1 - n)·m = 1023/1000   │
 └───────────────────────┘       └──────────────────────────┘       └──────────────┬──────────────┘
                                                                                   │
                ┌──────────────────────────────────────────────────────────────────┘
                ▼
   "Accept. The holders keep 1.023x what the whole company was worth before.
    Selling 7% breaks even at a 7.53% gain."  + the formula, its source and every assumption
```

- **Exact.** Every number is a fraction, rounded for display at the end, except whole shares, parts that must add up
  to their total and the amount a note owes, each rounded sooner by a rule the result prints, and the one marked
  approximation, a note's interest over a part period. No floating point inside a result.
- **Checkable.** Each line of a result says how it was computed; each result lists the assumptions it rests on and
  their sources (Paul Graham, Sam Altman, Y Combinator's SAFE documents and its seed fundraising guide, and for the
  traction metrics a16z's two startup-metrics posts, Bessemer's "Scaling to $100 Million", David Sacks's "The Burn
  Multiple" and David Skok's "SaaS Metrics 2.0", and for market size Y Combinator's "How to Pitch Your Company"), and
  marks the rest `unverified`. Each calculator call comes with the command line that prints the same result (an MCP
  tool's result names it, with the calculator version; on the command line, it is the command you ran), and the skills
  ask every calculator answer to end with it, as a short Check it yourself part.
- **Five ways to run it.** The MCP server for agents, a command, an `.xlsx` workbook whose investor verdict re-works
  when you change a cell (`--xlsx deal.xlsx`), a Python package, and the website's
  [playground](https://bwl1289.github.io/founder-deal-skills/playground/), in your browser.
- **On your side.** You are always the founder. The skills never play an investor or speak as a named person or
  firm.
- **Local.** The server runs on your machine and makes no network calls ([SECURITY.md](SECURITY.md)). The website's
  [playground](https://bwl1289.github.io/founder-deal-skills/playground/) runs the same calculator in your browser: it
  downloads Python (Pyodide) from a CDN, and your browser checks each file against a pinned hash (one too old to check
  them all is told so and downloads nothing, but for one rare case in SECURITY.md); nothing you type leaves your
  browser. The playground counts visits with GoatCounter, with no cookies: the page's address without the inputs after
  the #.

<p align="center">
  <img src="assets/demo-cli.gif" alt="The investor test in a terminal: selling 7% for a 10% gain says accept, for a 5% gain says reject" width="720">
</p>

The formulas, their sources, every flag and a worked example per scenario are in the
[equity calculator's guide](equity_calculator/README.md).

## Roadmap

- [x] `equity-calculator`: twenty-one scenarios, command, workbook, MCP server, Python package
- [x] Claude Code plugin and marketplace
- [x] `vc-deal-math`: founders check their own deck's numbers with the calculator
- [x] `vc-positioning`: founders tighten their raise's messaging, stress-tested by an adversarial review, and prep it
      with an existing investor
- [ ] `vc-claims-check`: founders check every claim's evidence and that their figures agree, with a skeptic and a
      refute pass (preview)
- [x] `vc-deck-review`: founders see how a partner is likely to read their deck, dimension by dimension, with a ranked
      fix list
- [x] `vc-partner-meeting`: founders rehearse a partner meeting, drilled on the questions their material leaves open,
      with a debrief
- [x] `vc-taste-check`: founders show the judgment behind their product decisions, stress-tested by an adversarial
      review
- [x] `vc-round-sizing`: founders size the raise on their own plan, with a downside case and the milestone month each
      amount's cash reaches
- [ ] `vc-term-sheet-review`: founders read a term sheet in plain words, with the economics on the calculator and
      questions for their lawyer (preview)
- [ ] `vc-current-investor-update`: founders write updates to their current investors that tie out from one period to
      the next (preview)
- [x] `vc-diligence-questions`: founders prepare for diligence: the open questions by area, ranked, with draft answers
      and a data-room checklist
- [ ] `vc-metrics-readiness`: founders check their traction metrics' definitions and agreement across documents, every
      ratio on the calculator, with a ranked fix list (preview)
- [x] `vc-investor-memo`: founders draft the memo their champion partner is likely to write, with the round and the
      outcome case on the calculator and a dissent pass
- [x] `vc-market-sizing`: founders build their market size bottom-up from their own sources, every total on the
      calculator, with sensitivity and an adversarial review
- [ ] `vc-prospective-investor-update`: founders keep the investors they hope to raise from updated before the raise,
      so each sees a line of progress, not a single dot (preview)
- [ ] `vc-competitive-landscape`: founders build their competition map and slide at four levels on their own axes,
      with an adversarial review (preview)
- [ ] `vc-raise-plan`: founders tier their own investor list, batch first meetings and see what is left of the round
      on the calculator (preview)
- [ ] `vc-intro-email`: founders draft a forwardable intro blurb, a cold email and two follow-ups from their own
      material (preview)
- [ ] `vc-pass-debrief`: founders read the passes they get, map each reason to a fix and reply to keep the door open
      (preview)
- [ ] `vc-option-pool-plan`: founders size the pool their hiring plan needs beside the pool a term sheet asks for, on
      the calculator (preview)
- [ ] `vc-cap-table-check`: founders tie out their cap table on the calculator before an investor's lawyers do, with
      the questions for their own lawyer (preview)
- [ ] `vc-dilution-scenarios`: founders set up to four funding paths side by side on the calculator: their ownership
      after each round and their take-home at each exit (preview)
- [ ] `vc-term-sheet-compare`: founders set two to four priced term sheets side by side on the calculator, never
      ranked, with the control terms quoted and the questions for their own lawyer (preview)
- [ ] `vc-term-sheet-negotiation`: founders work the counter they choose beside the sheet as offered on the
      calculator, with a partner's read of their numbers and reasons and the email in their own words; proposes nothing
      (preview)
- [ ] `vc-founder-split`: co-founders split founder stock from their own split on the calculator, vesting and a
      departure included, never a pick (preview)
- [ ] `vc-acquisition-loi-review`: founders read an acquisition LOI term by term and see what each holder group takes
      home at close and later, on the calculator (preview)
- [ ] `vc-option-grant-hygiene`: founders and anyone holding a grant set each option or restricted stock grant beside
      the valuation in effect at its grant date on the calculator, with questions for counsel, never a ruling (preview)
- [ ] `vc-safe-stack-check`: founders list their SAFEs and notes before a priced round from their own list, every
      judgment a question for their lawyer and what the stack converts into on the calculator (preview)
- [ ] `vc-director-protection-check`: founders set the company's four layers of director protection side by side
      before a new director joins the board, every judgment a question for counsel or the insurance broker (preview)
- [ ] `vc-board-after-round`: founders read their board after a round, each seat's threshold set against the holdings
      and the quorum, votes and consents on the calculator, with questions for their lawyer, never a ruling (preview)
- [ ] `vc-retention-cohorts`: founders work retention by customer cohort and where the curve flattens, with the deck's
      retention claims checked (planned)
- [ ] `vc-investor-fit-check`: founders weigh whether a fund has the time and reserves to follow on and what conflicts
      a strategic investor brings (planned)

Want a skill that is not here? [Request it](https://github.com/BwL1289/founder-deal-skills/issues/new?template=skill_request.yml).

## Project structure

| Path                                       | What it is                                                                                                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [`skills/`](skills/)                       | One folder per agent skill, each with its `SKILL.md`. The folder is also the Claude Code plugin: its manifest is [`skills/.claude-plugin/plugin.json`](skills/.claude-plugin/plugin.json), and [`skills/README.md`](skills/README.md) is the text a plugin directory lists. [`skills/LICENSE`](skills/LICENSE) is a copy of the root license, which goes with every installed copy.                                                  |
| [`equity_calculator/`](equity_calculator/) | The calculator: a Python package with the command, the workbook, the MCP server and tests.                                                                                                                                                                                                                                                                                                                                           |
| [`.claude-plugin/`](.claude-plugin/)       | `marketplace.json`: the Claude Code marketplace, which takes its one plugin from `skills/`.                                                                                                                                                                                                                                                                                                                                          |
| [`server.json`](server.json)               | The calculator's entry in the official [MCP Registry](https://registry.modelcontextprotocol.io): its name, its PyPI package and how to start it.                                                                                                                                                                                                                                                                                     |
| [`evals/`](evals/)                         | Test prompts per skill: the prompt, the expected tool call and the expected answer. Calculator calls and excerpts are pasted from real output and re-checked by the tests; each file's first paragraph says whether it also holds a recorded answer from a live run, with its verdict. The folder also holds [`model-vs-calculator/`](evals/model-vs-calculator/), a dated eval of the model alone against the model with this pack. |
| [`template/`](template/)                   | `SKILL.md.template`, the starting point for a new skill: copy it into the new folder as `SKILL.md`.                                                                                                                                                                                                                                                                                                                                  |
| [`scripts/`](scripts/)                     | `validate_skills.py`, which checks every skill in CI, and that no file outside `skills/` is named `SKILL.md`; `build_playground_bundle.py`, which rebuilds the playground's copy of the calculator, and `playground_browser_check.py`, its opt-in browser check.                                                                                                                                                                     |
| [`docs/`](docs/)                           | [Install guide per client](docs/install.md), the [website](https://bwl1289.github.io/founder-deal-skills/)'s one page, `index.html`, and the [playground](https://bwl1289.github.io/founder-deal-skills/playground/) (`playground/`), which runs the calculator in the browser.                                                                                                                                                      |
| [`examples/`](examples/)                   | Inputs for the recordings in this README and on the site, as commands anyone can rerun (`option-pool-shuffle.sh`; `deck-demo/`, a made-up seed deck with one script per calculator check; and [`airbnb-2008/`](examples/airbnb-2008/README.md), a reading exercise on a real early deck, AirBed&Breakfast's, with two scripts for slide 7's revenue chain), and `recording/`, the scripts that record them.                          |
| [`AGENTS.md`](AGENTS.md)                   | Instructions for AI coding agents working on this repository.                                                                                                                                                                                                                                                                                                                                                                        |

## Getting help

- **A question, or to talk about the pack:** ask in
  [GitHub Discussions](https://github.com/BwL1289/founder-deal-skills/discussions).
- **A bug or a wrong number:** open a
  [bug report](https://github.com/BwL1289/founder-deal-skills/issues/new?template=bug_report.yml) with the exact command
  or prompt, what it printed, and the number you expected with its source.
- **A security problem:** report it privately through GitHub's
  [private vulnerability reporting](https://github.com/BwL1289/founder-deal-skills/security/advisories/new), never in a
  public issue or discussion ([SECURITY.md](SECURITY.md#reporting-a-vulnerability)).
- **Conduct:** everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). To report a problem, open a new
  [issue](https://github.com/BwL1289/founder-deal-skills/issues/new) with "conduct" in its title that only asks the
  maintainer for a private channel, with no details and no names, and send your report to the channel the maintainer
  gives in reply.

**Listed on** Glama, Serverdex and M8ven (the badges at the top) and MCPRush:

[![Equity Calculator MCP server](https://mcprush.com/badge/equity-calculator-mcp/card.svg)](https://mcprush.com/to/equity-calculator-mcp?ref=badge)

What each claims: Glama's badge shows the rating its directory gives the calculator's server; M8ven's badge says
"Live: continuously verified" ([how M8ven verifies](https://m8ven.ai/verified/how-we-verify)); Serverdex's badge says that directory lists the server; MCPRush's card says
the same and carries MCPRush's own security rating of the server, with the access it needs, its tool count and the
version MCPRush last read; ClaudePluginHub's badge says that directory lists the plugin.

## Contributing

New skills, fixes to the math and clearer docs are welcome; a wrong number is the most important bug to report. See
[CONTRIBUTING.md](CONTRIBUTING.md) to add a skill from the template, write its `SKILL.md` by
[the rules every skill follows](CONTRIBUTING.md#writing-the-skillmd) and run the checks, and
[CHANGELOG.md](CHANGELOG.md) for what changed.

<details>
<summary><b>Names: why most use underscores and two keep hyphens</b></summary>

Every name uses underscores, the repository's style: the folder `equity_calculator/`, the pip package
`equity_calculator`, the commands `equity_calculator` and `equity_calculator_mcp` (`equity_calculator mcp` starts the
same server), and the MCP server name `equity_calculator`. Two things keep hyphens: skill names, such as
`equity-calculator` (the Agent Skills format allows only lowercase letters, digits and hyphens, and the folder must
carry the same name), and command-line flags, such as `--equity-percent`.

The first version used hyphens (`equity-calculator`, `equity-calculator-mcp`). If you installed it, remove it and its
MCP server first, then install again with the lines above:

```
pip uninstall equity-calculator
claude mcp remove equity-calculator
```

The repository was called `opensource-content` until November 2026; GitHub redirects the old address.

</details>

## History

The repository started in October 2024 with a 284-line script that worked Paul Graham's investor test for two real
decisions at Eugo: an offer for a share of the company and a hire's grant. In November 2026 it became the exact
equity calculator, then the first of the Founder Deal Skills. The original script is at
[`src/equity_equation/` in commit 8748071](https://github.com/BwL1289/founder-deal-skills/tree/87480719db0871c6b467a16437919d1df84055ed/src/equity_equation).

## License and credits

MIT, see [LICENSE](LICENSE). The calculator implements:

- Paul Graham, ["The Equity Equation"](https://paulgraham.com/equity.html), July 2007: the investor and employee
  tests, the salary rule of thumb and the dilution step.
- Sam Altman, ["Employee Equity"](https://blog.samaltman.com/employee-equity), April 2014: grants measured against the
  fully diluted shares, and the 4-year schedule with a 1-year cliff.
- Y Combinator's post-money SAFE forms and its Post-Money Safe User Guide,
  [ycombinator.com/documents](https://www.ycombinator.com/documents): the SAFE conversion rules.
- Y Combinator, ["A guide to seed fundraising"](https://www.ycombinator.com/library/4A-a-guide-to-seed-fundraising):
  the milestone rule and the runway band in `runway_plan`.
- a16z, ["16 Startup Metrics"](https://a16z.com/16-startup-metrics/) and
  ["16 More Startup Metrics"](https://a16z.com/16-more-startup-metrics/), Bessemer Venture Partners,
  ["Scaling to $100 Million"](https://www.bvp.com/atlas/scaling-to-100-million), David Sacks,
  ["The Burn Multiple"](https://sacks.substack.com/p/the-burn-multiple-51a7e43cb200) and David Skok,
  ["SaaS Metrics 2.0"](https://www.forentrepreneurs.com/saas-metrics-2/): the definitions and benchmarks
  `metrics_check` quotes.
- Y Combinator, ["How to Pitch Your Company"](https://www.ycombinator.com/library/4b-how-to-pitch-your-company): a
  market built from customers and what they pay, its method for a new product or space, in `market_sizing`; its own
  bottom-up (comparable products' sales) is what it prefers to top-down, and calling customers times price bottom-up
  is common usage, unverified; the seed guide's glossary gives TAM as revenue.

The `vc-board-after-round` skill adapts the plain-language explanations of Steven Obiajulu, J.D.,
["Reviewing the NVCA Voting Agreement"](https://openagreements.org/practice-guides/startup-financing/nvca-voting-agreement)
and ["NVCA Voting Agreement Reviewer Checklist"](https://openagreements.org/checklists/venture-financing/nvca-voting-agreement),
OpenAgreements (last updated 2026-09-16), licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): shortened and reworded as questions for the founder's lawyer;
the NVCA excerpts those pages quote are not reused. Its NVCA phrases are short quotes from NVCA's model voting agreement,
attributed, with a link to [NVCA's model legal documents](https://nvca.org/model-legal-documents/).

The `vc-director-protection-check` skill adapts explanations from two OpenAgreements pages by Steven Obiajulu, J.D.:
["Reviewing the NVCA Indemnification Agreement"](https://openagreements.org/practice-guides/startup-financing/nvca-indemnification-agreement)
(last updated November 28, 2026) and
["NVCA Indemnification Agreement Reviewer Checklist"](https://openagreements.org/checklists/venture-financing/nvca-indemnification-agreement)
(last updated September 16, 2026), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes:
shortened, reworded in plain words and turned into questions for counsel or the insurance broker; the NVCA text the
pages quote is not reused. The NVCA's model documents, which carry no open licence, are quoted in short attributed
lines only, with a link to the NVCA's [model legal documents](https://nvca.org/model-legal-documents/) page.

The protective-provisions map in `vc-term-sheet-review` adapts plain-language points from Steven Obiajulu, J.D.,
["NVCA Certificate of Incorporation in Delaware"](https://openagreements.org/practice-guides/startup-financing/nvca-certificate-of-incorporation)
and
["NVCA Certificate of Incorporation Reviewer Checklist"](https://openagreements.org/checklists/venture-financing/nvca-certificate-of-incorporation),
OpenAgreements (both last updated November 28, 2026), licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: shortened and reworded as the skill's steps and
questions; the NVCA excerpts those works quote are not reused. The NVCA's model documents are quoted only in short,
attributed lines with a link to [nvca.org](https://nvca.org/model-legal-documents/).

Everything else (option pools, notes, preferred stock, the finer vesting terms) is standard arithmetic, marked
`unverified` in each result's assumptions. This is a calculator, not investment, legal or tax advice.
