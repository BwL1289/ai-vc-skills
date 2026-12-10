# Founder Deal Skills

Agent skills for Claude Code that take a startup founder from the first founder split to the final sale, worked from
the founder's side of the table, with an MCP server for exact startup equity math. This folder is the Claude Code
plugin: one folder per skill, each with its `SKILL.md`, and the plugin's manifest in `.claude-plugin/`.

## Install

On Claude Code 2.1.275 or later, one line adds the marketplace and installs the plugin:

```
/plugin install founder-deal-skills --marketplace BwL1289/founder-deal-skills
```

On an earlier version, the same in two steps: `/plugin marketplace add BwL1289/founder-deal-skills`, then
`/plugin install founder-deal-skills@founder-deal-skills`.

The plugin starts the `equity_calculator` MCP server with [`uvx`](https://docs.astral.sh/uv/) on Python 3.12, from
[PyPI](https://pypi.org/project/equity_calculator/), at the plugin's own version, so install uv first. The server runs
on your own machine and makes no network calls.

## What the skills do

The skills follow a founder's deals in six stages:

- **Own:** split founder stock, tie out the cap table, list the SAFEs and notes before a priced round, check each
  option or restricted stock grant against the valuation in effect when it was made, and set funding paths side by side
  to each exit.
- **Prepare:** size the round, check the deck's ask, and get skeptical reviews of the deck, messaging, claims, metrics,
  market size, competition and product decisions.
- **Raise:** plan the raise from your own investor list, draft intro emails and updates to prospective investors,
  rehearse the partner meeting and diligence, draft the champion's memo and debrief passes.
- **Negotiate:** read a term sheet in plain words, with a map of its protective provisions, set term sheets side by
  side, size the option pool a hiring plan needs and work your own counter.
- **Govern:** write updates to current investors, read the board after a round seat by seat, and set the company's
  director protections side by side before a new director joins the board.
- **Sell:** read an acquisition LOI term by term, with what each holder takes home.

Every computed figure comes from the calculator, worked in exact fractions, with its formula, its source and the
command line that prints the same result again. The skills never pick a term sheet, a funding path or a split for you,
and never speak as a named investor or firm. Not legal, tax or investment advice.

## Usage

Once the plugin is installed, start a new session and ask in plain words, with your own cap table, deck, term sheet or
offer; a skill asks for what is missing. Three examples, from first split to final sale:

**Own: split founder stock** (`vc-founder-split`)

> We're three co-founders and agreed 50/30/20: how many shares does each of us get with a 10% pool, what has each of
> us vested at month 18, and what happens if one of us leaves?

**Negotiate: set term sheets side by side** (`vc-term-sheet-compare`)

> We have two term sheets: sheet 1 is $3M at $12M pre with a 15% pool in the pre-money, sheet 2 is $3M at $16M post,
> 1x participating. Set them side by side on our cap table at a $15M and a $60M sale.

**Sell: read an acquisition LOI** (`vc-acquisition-loi-review`)

> We got an LOI: $18M with $1.8M in escrow and an earn-out of up to $4M on top. Here is our cap table: what do we each
> actually take home?

The skills ask every answer that uses the calculator's figures to end with a **Check it yourself** part: the command
line that prints the same figures again. More prompts for every stage, and worked examples with their expected answers:

- What you can ask: https://github.com/BwL1289/founder-deal-skills#what-you-can-ask
- Examples: https://github.com/BwL1289/founder-deal-skills#examples

## More

- The full README, with every skill and demos: https://github.com/BwL1289/founder-deal-skills
- The website and the in-browser playground: https://bwl1289.github.io/founder-deal-skills/
- Installing in other clients (Claude Desktop, Cursor, any MCP client):
  https://github.com/BwL1289/founder-deal-skills/blob/main/docs/install.md
- License: MIT, https://github.com/BwL1289/founder-deal-skills/blob/main/LICENSE
