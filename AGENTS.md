# AGENTS.md

Instructions for AI coding agents working on this repository. Humans: see [CONTRIBUTING.md](CONTRIBUTING.md).

## What this repository is

AI VC skills: agent skills that help a founder get a raise ready and read an offer to buy the company (exact equity
math, skeptical reviews of the deck, claims, competition, metrics, round and term sheet, and help planning the raise,
writing intro emails, reading passes, sizing the option pool, tying out the cap table, comparing funding paths side by
side to each exit, setting term sheets side by side, working the founder's own counter to one, splitting founder stock
and reading an acquisition LOI term by term with what each holder takes home), shipped as one Claude Code plugin.
Skills live in `skills/<name>/SKILL.md`; the exact math lives in the `equity_calculator` Python package, which the
skills call through its MCP server first, with its command as the fallback.

## Layout

| Path                                  | What it is                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `skills/<name>/SKILL.md`              | One agent skill per folder; the folder name is the skill's `name`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `evals/<skill>/*.md`                  | Test prompts for a skill: the expected tool call and answer. Calculator calls and excerpts are real output; each file says whether it also holds a recorded run's answer, with its verdict.                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `evals/model-vs-calculator/`          | The model alone against the model with this pack: prompts, expected answers from the calculator, the grader, the results.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `template/SKILL.md.template`          | The starting point for a new skill, copied in as `skills/<name>/SKILL.md`; its own name keeps installers from listing it. [CONTRIBUTING.md](CONTRIBUTING.md#writing-the-skillmd) has the rules for writing one.                                                                                                                                                                                                                                                                                                                                                                                                      |
| `equity_calculator/`                  | The Python package: scenarios, command, workbook, MCP server, tests.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `.claude-plugin/`                     | `marketplace.json` (the marketplace) and `plugin.json` (the one plugin).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `server.json`                         | The calculator's entry in the official MCP Registry: its name, its PyPI package and how to start it.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `scripts/validate_skills.py`          | Checks every skill's frontmatter, that the README lists it, and that no other file is named `SKILL.md`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `docs/`                               | Install guide per client and the website GitHub Pages serves: the one page (`index.html` and its assets; every file the page uses lives here but the M8ven trust badge, loaded from m8ven.ai) and the playground (`playground/`), which runs the calculator in the browser from `playground/equity_calculator.zip` and loads only two things from outside the repository: Pyodide, from one pinned jsDelivr folder with a Subresource Integrity hash for each file, and GoatCounter's visit counter (`count.v5.js`, pinned to its hash; it counts a fixed path with no cookies, never the inputs after the #, and the main page has no counter); it refuses a browser that does not check import-map hashes (`playground/integrity-probe.mjs`, beside `playground/integrity-ok.mjs`, pinned to its own hash). |
| `scripts/build_playground_bundle.py`  | Rebuilds `docs/playground/equity_calculator.zip`, the playground's copy of the calculator, from `equity_calculator/src`; `--check` reports differences.                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `scripts/playground_browser_check.py` | Opt-in: checks the playground in a real browser with Playwright (not run in CI).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `examples/`                           | Inputs for the recordings in the README and on the site, as commands anyone can rerun (`sh examples/option-pool-shuffle.sh`; `examples/deck-demo/`, a made-up seed deck with one script per calculator check; `examples/airbnb-2008/`, a reading exercise on a real early deck, with two scripts for slide 7's revenue chain), and `recording/trap_demo.py`, `recording/deck_demo.py` and `recording/airbnb_2008_demo.py`, which record them.                                                                                                                                                                        |

## Rules

- The founder is the user of every skill. An investor's view is a lens a review applies, never the role a skill plays.
- Every number a skill gives comes from a tool, from the user's document or from a confirmed, cited quote in the
  skill's own references (shown beside a result, never used as an input), never from the model's own arithmetic.
- A skill never presents investment, legal or tax advice as fact, never speaks as a named investor or firm, and never
  sends a user's document anywhere.
- Keep `SKILL.md` under 500 lines; move long reference material to files beside it and link them.
- Name no file `SKILL.md` outside `skills/<name>/`: `npx skills add` listed `template/SKILL.md` as a skill, and other
  installers and skill directories may search the same way (the validator checks).
- A new skill gets a row in the README's skills table (the validator checks) and a line in CHANGELOG.md.
- A release moves five versions together (CONTRIBUTING.md, "Releasing"): the plugin's, the marketplace's, the
  `equity_calculator` package's (its `pyproject.toml` and its `__version__`), `server.json`'s, and the PyPI version the
  plugin starts its server from. That version goes to PyPI before the pull request that names it is merged; merged
  first, every new install's server fails to start.
  Never merge while CI's check "The plugin's server is on PyPI" fails, and open a release's pull request as a draft:
  GitHub refuses to merge a draft, and no branch rule requires that check.
- The plugin runs the published server, not the folder's: to test a calculator change through MCP, start the server from
  the folder (CONTRIBUTING.md, "Changing the calculator").
- Use underscores in Python names and hyphens only in skill names and command-line flags (README, "Names").
- After any change under `equity_calculator/src`, run `python scripts/build_playground_bundle.py`:
  `scripts/test_playground.py` fails until the playground's copy matches src byte for byte.

## Before you finish

```
python scripts/validate_skills.py
pre-commit run --all-files
pytest
claude plugin validate .
```
