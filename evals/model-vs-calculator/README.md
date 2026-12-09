# Model alone versus model with the calculator

Five cap-table questions, each about a made-up company, each with an exact answer from the equity calculator. Each
question goes to the same model twice: once with no tools at all, and once with this pack installed. A script grades
every figure in both answers against the calculator's exact value. The results below are published whatever they show:
a tie is reported as a tie.

The runs of 2026-12-06 tied. With every convention stated in the prompt, the model alone got all 28 figures right, and
so did the model with the pack, at about six times the cost. [What the results show](#what-the-results-show) says what
that means and what it does not.

## The questions

| #   | Company    | What it asks                                                                                     | Figures | Calculator scenario |
| --- | ---------- | ------------------------------------------------------------------------------------------------ | ------- | ------------------- |
| 1   | Company M1 | An option-pool shuffle with two post-money SAFEs (the round in the top-level README's trap demo) | 7       | `deal_check`        |
| 2   | Company M2 | A SAFE and a note with a discount and interest converting in a priced round                      | 7       | `round`             |
| 3   | Company M3 | A 1x participating preference capped at 3x, at a low exit, beside a non-participating seed       | 4       | `waterfall`         |
| 4   | Company M4 | A co-founder's stake through three rounds, each adding new options                               | 4       | `dilution`          |
| 5   | Company M5 | A deck whose percent sold, founders' stake and runway disagree with its own terms                | 6       | `deal_check`        |

Question 1 is the round in the [top-level README's trap demo](../../README.md#see-it-catch-a-trap), whose inputs are in
[`examples/option-pool-shuffle.sh`](../../examples/option-pool-shuffle.sh). The prompts are in [`prompts/`](prompts/),
word for word as sent. Each states the convention it relies on: how a post-money SAFE converts, what the pre-money
covers, simple interest, which preference is paid first, how runway is counted. Each also says that shares need not be
whole numbers and that every working value stays unrounded, only the reported figures rounded, as the calculator works
in exact fractions. So a wrong figure is a slip in the arithmetic, not another reading of the terms. Each asks for money
to the cent, prices per share to 6 decimal places, percents to 4 and months to 2, and ends with the lines the answer
fills in.

## The expected answers

[`questions.json`](questions.json) holds each question's calculator call (the arguments of the `equity_calculator`
command) and, for each figure, where the calculator's JSON result holds it, the figure as the calculator prints it and
its exact value as a fraction. `python grade.py expected` works every figure out again with the calculator's command
and says whether any stored figure differs; the repository's tests run the same check.

## How it is run

Each question is asked twice, with the same prompt, the model `claude-fable-5-2` and Claude Code's print mode, each run
a fresh session with no user or project settings (`--setting-sources ''`) and no claude.ai connectors
(`ENABLE_CLAUDEAI_MCP_SERVERS=false`). Each run starts in its own empty folder outside the repository, with the
question's prompt copied there as `prompt.txt`, which the commands below read. Neither arm is offered a tool that runs a
command, lists or searches files, or writes one. Each run is capped at $3, and the eval stops once its total, the two
checks below included, passes $20 (an attempt with no recorded cost counts at its cap). Both arms run under Claude
Code's own system prompt, with the plugins Claude Code builds in; the results count, without naming them, the other
plugins and MCP servers each run loaded. The results block below says when the runs took place, with which versions,
and what they cost; until then it says they have not run.

The model alone: without this pack and with no tools at all, so it works every figure in its own text. The grader
records, from each transcript, that no tool was offered and none was called.

```
ENABLE_CLAUDEAI_MCP_SERVERS=false claude -p "$(cat prompt.txt)" --model claude-fable-5-2 \
    --setting-sources '' --tools '' --strict-mcp-config --permission-mode acceptEdits \
    --output-format stream-json --verbose --max-budget-usd 3 > transcript.jsonl < /dev/null
```

With the pack: the plugin loads from this repository's `skills` folder, with its skills and the calculator's MCP
server. Of Claude Code's built-in tools the session is offered only Agent (Task is its older name), Read, Skill and
ToolSearch (`--tools`), and those and the calculator's tools are allowed, as the command shows; `--tools` leaves the
calculator's MCP tools as they are. A subagent's own tool calls are not in Claude Code's transcript of the session; Claude Code keeps each subagent's
transcript in its configuration folder (`projects/<folder>/<session>/subagents/`), and the runner copies them into the
run's folder after the run.

```
UV_NO_CACHE=1 ENABLE_CLAUDEAI_MCP_SERVERS=false claude -p "$(cat prompt.txt)" --model claude-fable-5-2 \
    --plugin-dir <this repository>/skills --setting-sources '' --tools 'Agent,Task,Read,Skill,ToolSearch' \
    --permission-mode acceptEdits \
    --allowedTools 'Agent,Task,Read,Skill,ToolSearch,mcp__plugin_ai-vc-skills_equity_calculator__*' \
    --output-format stream-json --verbose --max-budget-usd 3 > transcript.jsonl < /dev/null
```

The runs were made when the pack was called `ai-vc-skills`, the name in the command's tool prefix and the one the
grader looks for. The pack is now Founder Deal Skills, and a run of it allows
`mcp__plugin_founder-deal-skills_equity_calculator__*` instead. The grader's three names change to the new ones only
together with new runs that replace these: changed alone, every recorded run with the pack would read as having
made no calculator call. The runs also loaded the plugin from the repository's root (`--plugin-dir <this
repository>`), where its manifest was then; since 0.8.1 the plugin is the `skills` folder, as the command gives it.

Before the ten runs, two checks, each capped at $0.30, confirm that the plugin loads, that its calculator server is
starting or up and that a ToolSearch in the session finds the calculator's tools (`check-plugin/`; a plugin's server is
often still starting when the session begins, and then the session's start line lists none of its tools, so the
check's own ToolSearch result is what shows them), that the pack command offers no built-in tool but those above, and
that the model-alone command offers no tool (`check-alone/`); the runner starts no run until both pass, and their cost
counts in the total.

The runner is a shell script with the paths of the machine it runs on, so it is not published; it does these steps and
no others:

1. `check`: stops if either check folder already holds a transcript. Runs the pack command, with
   `--allowedTools 'ToolSearch'`, a $0.30 cap, a 300-second timeout and the prompt "Search for the equity_calculator
   tools by name with ToolSearch, then list the tool names you found, one per line. Do not call any of them.", in
   `check-plugin/`; then the model-alone command, with a $0.30 cap, the same timeout and the prompt "Reply with the
   single word OK.", in `check-alone/`. For each it prints whether the tools its session was offered are as designed:
   for the model alone, no tool in the start line; for the pack, no built-in tool but Agent, Task, Read, Skill and
   ToolSearch in the start line, the calculator's server "pending" or "connected" there, and at least one calculator
   tool in the start line, a ToolSearch result or a call.
2. `pairs`: starts only when both checks print that they are as designed. The running total starts from the checks'
   recorded cost (a check with no result line counts at its $0.30 cap). For each question, the model alone and then
   the pack: a run whose transcript has a result line is skipped, and its cost added; an earlier attempt kept in
   `attempts/` adds its recorded cost, or $3 when it has no result line; a run whose transcript has no result line is
   an attempt that was stopped, and its transcript, error output, log, start and end times and `subagents/` are moved
   to `<runs folder>/attempts/q1-pack/transcript.attempt-<n>.jsonl` and so on, so the next attempt cannot read them, and
   counted at $3. Once the total passes $20 it stops before the next run. Otherwise it copies the prompt into the run's
   folder as `prompt.txt`, writes the UTC start time to `start.txt`, runs the arm's command above with a 1800-second
   timeout, writes the end time, copies the subagent transcripts Claude Code kept for the session into `subagents/`,
   adds the recorded cost (or $3 when the run left no result line), and writes `run-log.txt`: the command, the
   repository's commit, the plugin version in the start line, the Claude Code version, the start and end times, the
   exit code, the result, the cost, the turns, the tools offered and called, the subagent transcripts kept, the earlier
   attempts, whether the tools offered were as designed, and the running total.
3. `collect`: runs `python grade.py collect <runs folder>`, `python grade.py render --write`, the eval's test and the
   repository's formatter on the three files they write.

A run with a result is never run again. The transcripts stay outside the repository: `python grade.py collect <runs
folder>` keeps each final answer and the run's facts in [`runs.json`](runs.json): the model, the Claude Code and plugin
versions, the calculator server's status, how many other plugins and MCP servers loaded, the tools offered (and how many
a pack run was offered outside its set) and called (a call to another MCP server's tool under a fixed name, never its
own), which calls returned anything but a refusal (an error counts, as a command can print a file and then fail), how
many calculator calls returned a result without an error, each file a call returned (as a path in this repository, "the
run's own folder" or "outside the pack") and each a call named but returned no file for (it did not exist, the call
failed or it got no answer), with a subagent's calls and reads among them, how many subagents ran and how many left a
transcript, the turns, the earlier attempts and the recorded cost of any that had a result, the result and the cost,
and the checks' cost, with no absolute path or session id. `python grade.py render --write` grades them into
[`results.md`](results.md) and the results below. An attempt that left no result line has no recorded cost; the results
say how many there were.

## Which runs count

A run is complete when its transcript has the session's start line and its result is a success; the results show any
other run's figures as "run failed" (one stopped by its $3 cap, for one). The two arms are compared in a sentence only
when all ten runs are complete and ran as designed:

- no earlier attempt of the run had a result;
- a model-alone run loaded neither this pack nor any MCP server, and was offered and called no tool;
- a run with the pack loaded it, was offered no tool but Agent (or Task), Read, Skill, ToolSearch and the calculator's,
  its calculator server did not fail, at least one calculator call returned a result, no call to any other tool returned
  anything but Claude Code's refusal (an error counts, as a command can print a file and then fail), the session read no
  file that holds an expected figure (anything under `evals/`, `assets/`, `docs/`, `examples/`,
  `equity_calculator/tests/` or `htmlcov/`, anything in a `.pytest_cache/` or `__pycache__/` folder, the playground's
  `scripts/test_playground.py` and `scripts/playground_browser_check.py`, or the `README.md` or `CHANGELOG.md` at the
  top of the repository) and it read no file outside the pack and its own folder, and every subagent it started left a
  transcript in the run's folder (the file check sees only the session's own transcript and those, and only the files a
  tool call names, which is why no tool that runs a command is offered). A file counts as read when a call returned it;
  a call for a file that returned none (the file did not exist, for one) showed nothing, so the results list such tries
  without holding them against the run.

`htmlcov/` joined that list after the runs of 2026-12-06. It is the coverage report the repository's tests write into
the checkout, which git ignores. A test found one in the checkout the pack loaded from, written before the runs and
holding a copy of `grade.py`, whose comments hold expected figures. pytest's `.pytest_cache/` folders, which git ignores
as well and whose test names can carry a figure, joined it later, with the browser playground's two scripts, which were
added to the repository after the runs and pin question 1's round, and Python's `__pycache__/` folders, since the
bytecode of those two scripts holds the same figures. No pack run read any file, so none of these changes moves a
result.

Otherwise the results name each run that did not and why; the table still shows every figure a complete run gave, and
marks each figure of a run that did not run as designed "run not as designed". Only runs that are complete and ran as
designed are counted: unless all ten did, each arm's counts are out of the figures and questions of its own runs that
did ("14 of 14 graded, runs as designed"), not out of all 28, and the two arms are not compared.

## How a figure is graded

[`grade.py`](grade.py) reads each answer mechanically. For each figure it takes the last line of the answer whose
label, before the colon or in a table's first cell, starts with the figure's label (ignoring case, markup, apostrophes
and a plural or possessive s, so "Founder's" reads as "Founders"). On that line it reads the first number after the
last equals sign (= or ≈), or after the one before when every number there is part of a working, and it skips any
number that an arithmetic sign (/, ×, x, \*, ÷, + or a minus with a space on each side) joins to another number, as one
side of a working. So "9,500,000 × $1.058824 = $10,058,823.53", "18/17 = $1.058824" and "$10,058,823.53 (= 9,500,000 ×
$1.058824)" are read as their result, "$1.058824/share" is read (a unit after a slash is no number), and "9,500,000 ×
$1.058824" with no result is missing. The figure is **right** when that number is within half a unit of the last place
the prompt asks for (half a cent, half of the 4th decimal of a percent, half of the 6th decimal of a price per share,
half of the 2nd decimal of a month) of the calculator's exact value; **wrong** when it is not; and **missing** when no
such line, or no number on it, is found. A figure given to more places than asked is right when it is close enough;
one given to fewer places is right only when it is still within that half unit.

The rule can misread a fair answer: "$10,058,823.53 (≈ $10.06M)" is read as $10.06M and "$1.058824 = 18/17 (about
$1.06)" as $1.06, both wrong. So before the results are committed, every missing figure and every wrong one is opened
by eye (`python grade.py render` lists them, and marks a wrong one whose line also holds a right number): if the rule
misread a fair way of writing the answer, the rule and its tests change and every answer is graded again, and this
section says so. A stored answer is never edited.

## Results

<!-- results:start -->

Run on 2026-12-06 with `claude-fable-5-2` in Claude Code 2.1.337; the pack was plugin 0.3.15. 10 runs and 2 checks
before them, $4.96 in all ($0.37 for the checks).

| Measure                           | Model alone               | With the pack                                                                                               |
| --------------------------------- | ------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Figures right                     | 28 of 28                  | 28 of 28                                                                                                    |
| Questions with every figure right | 5 of 5                    | 5 of 5                                                                                                      |
| Complete runs                     | 5 of 5                    | 5 of 5                                                                                                      |
| Runs as designed                  | 5 of 5                    | 5 of 5                                                                                                      |
| Tool calls                        | none offered, none called | 12: Skill x1, ToolSearch x5, equity_deal_check x2, equity_dilution x1, equity_round x2, equity_waterfall x1 |
| Other plugins loaded              | 5 per run                 | 5 per run                                                                                                   |
| Other MCP servers                 | 0 per run                 | 0 per run                                                                                                   |
| Cost                              | $0.65                     | $3.94                                                                                                       |

The two arms tie: each got 28 of the 28 figures right.

| Question | Figure                                       | Expected       | Model alone            | With the pack          |
| -------- | -------------------------------------------- | -------------- | ---------------------- | ---------------------- |
| 1        | Round price per share                        | $1.058824      | $1.058824 (right)      | $1.058824 (right)      |
| 1        | SAFE 1 conversion price                      | $0.768000      | $0.768000 (right)      | $0.768000 (right)      |
| 1        | SAFE 2 conversion price                      | $0.960000      | $0.960000 (right)      | $0.960000 (right)      |
| 1        | Effective pre-money                          | $10,058,823.53 | $10,058,823.53 (right) | $10,058,823.53 (right) |
| 1        | Founders ownership after the round           | 60.0000%       | 60.0000% (right)       | 60.0000% (right)       |
| 1        | SAFE 1 ownership after the round             | 1.8382%        | 1.8382% (right)        | 1.8382% (right)        |
| 1        | SAFE 2 ownership after the round             | 1.1029%        | 1.1029% (right)        | 1.1029% (right)        |
| 2        | Note amount converting                       | $840,000.00    | $840,000.00 (right)    | $840,000.00 (right)    |
| 2        | Round price per share                        | $1.702083      | $1.702083 (right)      | $1.702083 (right)      |
| 2        | SAFE conversion price                        | $0.638281      | $0.638281 (right)      | $0.638281 (right)      |
| 2        | Note conversion price                        | $1.361667      | $1.361667 (right)      | $1.361667 (right)      |
| 2        | Existing holders ownership after the round   | 64.6792%       | 64.6792% (right)       | 64.6792% (right)       |
| 2        | SAFE ownership after the round               | 6.6667%        | 6.6667% (right)        | 6.6667% (right)        |
| 2        | Note ownership after the round               | 5.2500%        | 5.2500% (right)        | 5.2500% (right)        |
| 3        | Series A total payout                        | $7,710,526.32  | $7,710,526.32 (right)  | $7,710,526.32 (right)  |
| 3        | Seed total payout                            | $1,500,000.00  | $1,500,000.00 (right)  | $1,500,000.00 (right)  |
| 3        | Common total payout                          | $4,789,473.68  | $4,789,473.68 (right)  | $4,789,473.68 (right)  |
| 3        | Payout per common share                      | $0.684211      | $0.684211 (right)      | $0.684211 (right)      |
| 4        | My stake after the seed                      | 26.6991%       | 26.6991% (right)       | 26.6991% (right)       |
| 4        | My stake after the Series A                  | 19.2028%       | 19.2028% (right)       | 19.2028% (right)       |
| 4        | My stake after the Series B                  | 14.7862%       | 14.7862% (right)       | 14.7862% (right)       |
| 4        | Value of my stake at the Series B post-money | $17,743,420.58 | $17,743,420.58 (right) | $17,743,420.58 (right) |
| 5        | Post-money valuation                         | $17,500,000.00 | $17,500,000.00 (right) | $17,500,000.00 (right) |
| 5        | Investors ownership after the round          | 20.0000%       | 20.0000% (right)       | 20.0000% (right)       |
| 5        | Round price per share                        | $1.391813      | $1.391813 (right)      | $1.391813 (right)      |
| 5        | Founders ownership after the round           | 55.8316%       | 55.8316% (right)       | 55.8316% (right)       |
| 5        | Effective pre-money                          | $11,900,000.00 | $11,900,000.00 (right) | $11,900,000.00 (right) |
| 5        | Runway                                       | 18.30 months   | 18.30 (right)          | 18.30 (right)          |

<!-- results:end -->

## What the results show

- **The figures.** On these five questions, with every convention stated in the prompt, the model working alone, in
  its own text with no tool and no code, got all 28 figures right to the places asked. With the pack it also got all
  28 right. On this measure the two arms are the same.
- **The cost.** The five runs with the pack cost $3.94, against $0.65 for the model alone: about six times more. Each
  pack run called the calculator (12 tool calls in all: 6 to the calculator, 5 ToolSearch and 1 Skill); the model alone
  was offered no tool.
- **What the pack adds, which this eval does not grade.** With the pack every graded figure matched a calculator result,
  though four of the five answers also showed some working of their own (among them question 1's 11,333,333.333
  pre-money shares, the employees' 7.0588% and its split of the SAFEs' 4% into 2.5% and 1.5%, question 2's 100.0001%,
  question 3's 9,500,000 shares and the $8,000,000 left after the Series A preference, and question 5's $4,300,000 of
  cash), while saying their figures came from the calculator. The calculator works in exact fractions and gives the same
  figures every time for the same inputs; its command prints a report that says how each line was computed, which anyone
  can rerun; each result labels its assumptions, each with its source or marked unverified; and its `deal_check` sets
  each figure a document states beside the figure it works out, with the difference and a verdict (the [trap
  demo](../../README.md#see-it-catch-a-trap)). None of this is graded here, and the pack's answers passed on only part
  of it: each said its figures came from the calculator, two of the five (questions 3 and 5) stated assumptions, none
  quoted a source, and none gave the calculator's command or its report, so these answers on their own cannot be rerun
  or checked line by line.
- **The deck's own figures.** Questions 1 and 5 each give a deck's figures, and question 1 is the round in the trap
  demo. In both, the model alone named the deck's wrong figures, as the pack did, so this eval does not show the model
  alone missing a trap it is asked to check.
- **One run per question per arm.** A model's answers vary from run to run. These runs show that this model can get
  all 28 figures right on these prompts, with or without the pack; they cannot show how often it does, so a later run
  of either arm may miss a figure. They say nothing about another model or another version.
- **What is not tested.** The prompts state every convention (how a post-money SAFE converts, what the pre-money
  covers, simple interest, which preference is paid first, how runway is counted), so this measures arithmetic, not
  knowing the conventions. A founder's real question rarely states them; the pack's skills are written to ask for what
  is missing instead of assuming it, and this eval does not test that. [Round 2](round-2/README.md) asks questions that
  leave the conventions unsaid. Nor does this eval test harder questions, such as longer cap tables or more instruments
  and rounds in one question.
- The model alone has no tools at all, not even a code interpreter. A model that writes and runs code may get the
  arithmetic exact too; this eval does not test that.
- Only question 5's run with the pack loaded a skill (`vc-deal-math`); the other four called the calculator's tools
  with only the 21 skills' descriptions and the calculator server's instructions in context, never a skill's steps. The
  rule against arithmetic was still there in short form: the `equity-calculator` skill's description ended "Never do
  arithmetic by hand." Three of those four answers (questions 1, 2 and 3) did not fully follow it: they showed some
  working of their own, as question 5's did with its skill loaded. So this measures the pack as installed, not the
  skills' steps or the calculator on its own.
- The plugin check before the runs stopped at its $0.30 cap after its search had found the calculator's tools; its
  recorded cost is in the total.
- The companies are made up. Nothing here is investment, legal or tax advice.
