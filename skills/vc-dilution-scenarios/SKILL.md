---
name: vc-dilution-scenarios
description: Helps a founder compare up to four funding paths, SAFEs included, on their own cap table with the equity calculator's dilution_paths tool, each with the cash it raises, the founders' ownership after every priced round and every holder's take-home at each exit. A SAFE no round converts is not computed, set at the next priced round. Use when a founder says compare our funding paths, seed then A or one bigger round - what do I own and take home at each exit, what would I own after each round on each path, how much dilution does each path cost us, or compare what I take home at a $50M sale across our paths. Every figure is the calculator's, the founder's or Carta's; it never picks a path. Runway and raise now or wait go to vc-round-sizing. A priced round weighed against a convertible note goes to vc-deal-math, two to four sheets for one round to vc-term-sheet-compare. One round or one exit on its own goes to the equity-calculator skill, one term sheet to vc-term-sheet-review. Not investment, legal or tax advice.
---

# VC dilution scenarios

Helps a founder answer "what will I own after each round, and what do I take home at an exit, across the funding paths
I might take?" with their own numbers. The `equity_dilution_paths` tool follows today's cap table through up to four
paths, exactly: each path's priced rounds in order, the SAFEs and notes that convert in them, the option pool each
round tops up, and then every holder group's take-home at each exit value the founder names, through the
liquidation-preference waterfall. The paths sit side by side with the cash each one raises, so the founder sees the
trade in their own figures: a path that raises more usually leaves the founders a smaller share of the same sale, and a
sale smaller than the preferences ahead of common can pay the founders little or nothing. The question it helps the
founder answer is which kind of company they are building; it never says which path to take.

## When to use it

- "Compare our funding paths." "Seed then A, or one bigger round: what do I own and take home at each exit?" "What
  would I own after each round on each path?" "How much dilution does each path cost us?" "Compare what I take home at
  a $50M sale across our paths."
- "A SAFE now or a priced seed?", with the next priced round given: the SAFE converting in that round is one path, and
  the priced seed followed by the same round is another (the vc-deal-math skill hands this choice here, its step 2).
- One round or one exit on its own, with no second path to set beside it ("what do I take home if we sell for $50M?"
  on today's cap table or one term sheet), is not this skill: hand it off as below.
- The founder's cap table and the rounds, SAFEs and term sheets each path would bring, typed in or as files. Any of
  them may come as a file the agent can read in this session.
- Hand off:
  - How much to raise, how long it lasts on the plan (its runway), raise now or wait: the vc-round-sizing skill. A
    question that sets ownership and take-home at each exit across paths stays here.
  - One priced round now weighed against one convertible note now, for the same money and the same next rounds: the
    vc-deal-math skill, which weighs that choice with `equity_instrument_compare`.
  - Today's cap table tied out before it is used here (classes, holders, SAFEs outstanding): the vc-cap-table-check
    skill (preview).
  - A term sheet's terms against a standard one, and the questions for the lawyer: the vc-term-sheet-review skill
    (preview).
  - Two to four priced term sheets for the same round, set side by side on today's cap table: the
    vc-term-sheet-compare skill (preview).
  - The option pool a hiring plan needs until the next round: the vc-option-pool-plan skill (preview).
  - The SAFEs and notes listed one by one before a priced round (each form as stated, the MFN holders, side letters, the
    board's approval of each issuance): the vc-safe-stack-check skill (preview).
  - One scenario on its own (one round with SAFEs converting, one exit waterfall, one holder through rounds): the
    equity-calculator skill (`equity_round`, `equity_waterfall`, `equity_dilution`).

## Inputs

Ask once, in one message, for whatever is missing, by name. Never guess, and never fill a gap with a typical figure.
When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it yourself and list
what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees what was read
from each. A place you could not read (a slide that is only a picture, a page whose text did not come out, a file that
opened only in part) is listed as not read and asked for, never filled in from its title or the places around it, and a
figure is never read off a chart or a picture. Ask only for what you could not read and what the file does not show
(speaker notes, the figures behind a chart, an input below that it leaves out), and never ask the founder to paste what
you already read. When the founder cannot answer now, do not wait for them: go on with what was given (a call or step
that waits for an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from
the founder**, the open asks under that name; a live drill waits for the founder.

1. **Today's cap table, by group:** the founders' shares, the team's shares and granted options (`0` for none), the
   unissued pool (`0` for none), each existing preferred series (its shares, what it invested, its own preference
   multiple and participation, and its rank), and each SAFE or note outstanding today, with its amount, cap, discount
   and MFN, and a note's interest rate, compounding (never assumed) and months outstanding as of today. Today's SAFEs
   and notes convert in each path's first priced round.
2. **Each path, up to four, by name:** its priced rounds in order. For each round: the pre-money or the post-money,
   whichever the plan or term sheet states; the investment; the series' liquidation terms (`standard`, 1x
   non-participating, only when the founder says the terms are standard; otherwise the multiple and participation);
   its pool, if any; and its seniority wherever the path holds another series at an exit (today's series or its own
   earlier rounds): whether its investors are paid before those series or beside them (`rank`: 1 is paid first,
   equal ranks share pro rata). Seniority is never assumed: the tool reads a series given no rank as rank 1, beside
   every other rank-1 series, and at a sale the preferences take, that reading decides how the preferred holders
   split it.
3. **Each round's pool, never assumed:** its percent and what that percent measures, the new pool's share after the
   round (`new_pool_share`) or the whole unissued pool after the round (`unissued_pool_target`); where it is counted,
   the pre-money or the post-money; and the options granted from the pool before the round (`0` for none). A round
   with a pool that leaves its timing out is read as pre-money, and one that leaves its grants out counts the whole
   pool carried into it as unissued (`pool_grants_not_given`), and the result says so: ask rather than let either pass
   silently. A round with no pool (`pool_percent` 0) has no timing to ask for, and the result says "no pool" there.
4. **SAFEs and notes a path raises:** each one's amount and terms and the round it converts in, or that it comes after
   the path's last priced round; a note that converts in a round with its interest rate, its compounding (simple, annual
   or monthly; never assumed) and its months outstanding at that round. One no priced round converts holds no shares, so
   what follows it is "not computed: set at the next priced round": say so, and never guess its conversion.
5. **The exit values:** what the company might sell for, the founder's own figures, one to six of them, each applied
   to every path. A round needs its months from today only when a note outstanding today converts in it.
6. **The unissued pool at a sale, never assumed:** whether the options still unissued after a path's last round count
   at an exit as granted and exercised (`as_common`, the basis the ownership lines use) or take nothing, as unexercised
   options do (`left_out`). The tool reads no answer as `as_common`: counted, the pool takes a share of what common is
   paid, which lowers the founders' take-home at every sale that pays common wherever a pool is left unissued. Ask
   rather than let it pass silently.

A missing input becomes a named gap, written as a bracketed ask: `[what the 10% pool measures: the new pool's share, or
the whole unissued pool, after the round]`, `[the series terms for the Series A: 1x non-participating, or the multiple
and participation the term sheet gives]`, `[whether the Series A is paid before the seed or beside it]`, `[the options
granted from the pool before each round, 0 for none]`, `[the exit values to compare, from you]`, `[whether the unissued
pool left at a sale counts as granted and exercised, or is left out]`. Make no call until every input above is given.
The paths hold exactly the founder's rounds: no round, valuation, pool or exit is added.

## Steps

1. **List what the founder stated, word for word**: today's cap table, each path's rounds, SAFEs and notes, the exit
   values and how the unissued pool counts at a sale. Quote each figure as stated; never correct it before the call.
2. **Ask for what is missing, by name, in one message** (the inputs above), and make no call until it is given.
3. **Call `equity_dilution_paths`** with the founder's figures. Send money and percents as strings, share counts and
   months as whole numbers:

   ```json
   {
     "inputs": {
       "founder_shares": 7000000,
       "team_shares": 1500000,
       "unissued_pool_shares": 1500000,
       "paths": [
         {
           "name": "Seed then A",
           "rounds": [
             {
               "pre_money": "12000000",
               "investment": "3000000",
               "pool_percent": "10",
               "pool_definition": "unissued_pool_target",
               "pool_timing": "pre_money",
               "pool_granted_before_round": 500000,
               "preference": { "standard": true, "rank": 1 }
             },
             {
               "pre_money": "45000000",
               "investment": "12000000",
               "pool_percent": "10",
               "pool_definition": "unissued_pool_target",
               "pool_timing": "pre_money",
               "pool_granted_before_round": 600000,
               "preference": { "standard": true, "rank": 1 }
             }
           ]
         },
         {
           "name": "Big A now",
           "rounds": [
             {
               "pre_money": "45000000",
               "investment": "30000000",
               "pool_percent": "10",
               "pool_definition": "unissued_pool_target",
               "pool_timing": "pre_money",
               "pool_granted_before_round": 500000,
               "preference": {
                 "preference_multiple": "1",
                 "participation": "none"
               }
             }
           ]
         },
         {
           "name": "SAFE alone",
           "unconverted_instruments": [
             {
               "kind": "safe",
               "amount": "1500000",
               "valuation_cap": "15000000"
             }
           ]
         }
       ],
       "exit_values": ["25000000", "150000000"],
       "pool_at_exit": "as_common"
     }
   }
   ```

   Only when the tool is not in the session (search for it by name first), the same call from the command line:

   ```
   equity_calculator dilution_paths --founder-shares 7000000 --team-shares 1500000 --unissued-pool-shares 1500000 --path "Seed then A" --path "Big A now" --path "SAFE alone" --path-round "path=1 pre-money=12000000 investment=3000000 pool-percent=10 pool-definition=unissued_pool_target pool-timing=pre_money pool-granted-before-round=500000 standard rank=1" --path-round "path=1 pre-money=45000000 investment=12000000 pool-percent=10 pool-definition=unissued_pool_target pool-timing=pre_money pool-granted-before-round=600000 standard rank=1" --path-round "path=2 pre-money=45000000 investment=30000000 pool-percent=10 pool-definition=unissued_pool_target pool-timing=pre_money pool-granted-before-round=500000 preference-multiple=1 participation=none" --path-safe "1500000 path=3 unconverted valuation-cap=15000000" --exit 25000000 --exit 150000000 --pool-at-exit as_common
   ```

   Part of what it prints (Company DV, made up: three paths from 7,000,000 founder, 1,500,000 team and 1,500,000
   unissued pool shares, Seed then A's two series paid side by side, the unissued pool counted as granted and exercised
   at a sale, sold at $25M and $150M):

   ```text
     Summary: cash raised                                                     $15,000,000.00                 $30,000,000.00                               $1,500,000.00  every round's investment + the path's own SAFEs and notes (today's left out)
     Summary: cash raised, path - path 1                                                                     $15,000,000.00                             $-13,500,000.00  path - path 1 of the exact values, rounded once
     Summary, after round 1: founders                                               54.4444%                       38.8889%                  no such round in this path  as that round's lines below
     Summary, final: founders                                                       39.6528%                       38.8889%  not computed: set at the next priced round  after each path's last round (today's table with no round)
     Summary, exit $25,000,000.00: founders' take-home                         $6,159,086.55                          $0.00  not computed: set at the next priced round  as the exit's founders line below
     Summary, exit $150,000,000.00: founders' take-home                       $59,479,243.88                 $58,333,333.33  not computed: set at the next priced round  as the exit's founders line below
     Exit $25,000,000.00: preferences paid                                    $15,000,000.00                 $25,000,000.00  not computed: set at the next priced round  classes that stay
     Flag                                                                                                                                                safe_only_path  A path raises SAFEs or notes and no priced round: what they convert into is set at the next priced round, so that path's ownership after them and its exits are not computed.
     Flag                                                                                             founders_paid_nothing                                              At one exit value or more the preferences take the whole exit and the founders take home nothing.
   ```

   Big A now raises $30,000,000.00 and leaves the founders 38.8889%; at a $25,000,000.00 sale its preferences take
   $25,000,000.00 and the founders take home $0.00, where Seed then A pays them $6,159,086.55 of the same sale. At
   $150,000,000.00 the founders take home $59,479,243.88 on Seed then A and $58,333,333.33 on Big A now. SAFE alone
   is not computed past today.

4. **Read the result before answering**: `summary` (`cash_raised`, `founders_ownership`, `founders_payouts`, each
   cell's value or note and its `difference_from_first`), each path's `status`, `not_computed`, `rounds` (price, new
   pool shares, both pool shares, conversions, stakes, `founders_after`, `founders_kept`), `unconverted_instruments`,
   `exits` (every group's take-home and `preferences_paid`), every code in `flags`, and `assumptions`. A refusal or a
   tool error is the answer for those inputs: relay its reason and what to change (a pool with no definition, a
   valuation given both ways, a path with more than 12 preferred classes at its exits). A client may save a long result
   to a file instead of showing it: read that whole file with the client's own file reader, and run no command on it.
5. **Frame the paths as the companies they build**, one line per path from the founder's figures and the tool's figures
   as printed, and nothing else: the cash it raises, the founders' ownership after its last round, and their take-home
   at each exit. Every path is sold at the same exit values whatever it raised (the `same_exit_whatever_raised` row,
   when two or more paths are computed), so a path that raises more usually shows the founders less of the same sale;
   whether the money makes the company worth more is the founder's judgment, not the tool's. Say so plainly, and never
   say which path to take. Beyond a flag's own meaning, never say what causes the gap between two paths (a pool, a
   price, a cap) or which cause is the larger: the tool splits no gap by cause. When the founder asks, run it again with
   that one term changed and quote both results.
6. **Show where preferences take a sale.** At every exit, quote the preferences paid line beside the founders'
   take-home, both as printed, never judging how large one is beside the other. For each exit where a path's founders'
   take-home line reads $0.00 (the path carries `founders_paid_nothing`), say that the preferences take the whole sale
   and preferred holders are paid before common at it. Never leave this case out.
7. **A path that is not computed** (`safe_only_path`, `existing_instruments_not_converted`,
   `instruments_after_last_round`): quote "not computed: set at the next priced round" for its final ownership and
   every take-home, and never fill it in from a cap, a guess at the next round or another path's figures. The founder
   can add the next priced round to that path and run it again.
8. **Follow-ups go to tools too**: a changed round, valuation, pool or exit value by re-running
   `equity_dilution_paths`; one round on its own with `equity_round`; one exit on its own with `equity_waterfall`.
9. **A benchmark beside the result, only when the founder asks how their ownership compares** ("is my 30% after
   Series B normal?", "how does our dilution compare?"). Read [`references/benchmarks.md`](references/benchmarks.md)
   and use its rows only, never a figure from memory or from a page. The stage is the founder's own name for a round
   (their Series A, B or C), never read from its number or its size. For the stage the founder asks about, show its row
   beside the founders' ownership after that round as the tool printed it, on each path that has the round: labelled
   "Carta reports", every sentence of the row quoted whole and word for word, with the page's link, on lines of its
   own after the side-by-side table, never as a column, cell or row of it. The Series B row's two sentences go
   together, never one without the other. Quote no part of a sentence on its own, and never say when in the round
   Carta's figure is measured beyond what its sentence says. A stage or cohort the file has no row for (a seed, a
   Series D or later, a sector, a region), and a stage with no founders' ownership computed for it, gets no benchmark:
   say the file has none for it, and never put a nearby row in its place. Never pass a benchmark figure into a tool
   call or use one in place of the founder's input. Never call the founder's figure "high", "low", "good", "bad",
   "typical" or "normal" against the row, never say how far apart the two are or which is larger (no gap in points, no
   "above" or "below"), and never present the row as a target: it is what Carta reports of its own data.

## Flags

The result's `flags` holds codes only; this table is what each one means for the founder. The text report prints the
tool's words beside each flag, in the column of every path it holds for; the MCP result lists the codes on each path and
their union, and gives the same words in its What each flag means text. None picks a path.

| Flag                                  | What it means for the founder                                                                                                                                                                                                                                                                                                                   | What to prepare                                                                                 |
| ------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `safe_only_path`                      | A path raises SAFEs or notes and no priced round: what they convert into is set at the next priced round, so that path's ownership after them and its exits are not computed.                                                                                                                                                                   | Quote the not-computed text; offer to add that path's next priced round and run it again.       |
| `existing_instruments_not_converted`  | A path with no priced round leaves today's SAFEs and notes outstanding: they hold no shares yet, so that path's final ownership and its exits are not computed.                                                                                                                                                                                 | Say today's SAFEs and notes still await a priced round on that path.                            |
| `instruments_after_last_round`        | A path raises SAFEs or notes after its last priced round: its ownership is shown after each of its rounds, and its final ownership and its exits are not computed, so no difference from path 1 is worked for it.                                                                                                                               | Quote each round as printed and the not-computed text after the last; work no difference.       |
| `no_raise_path`                       | A path raises nothing: today's cap table, as it is, at each exit.                                                                                                                                                                                                                                                                               | Use it as the founder's own baseline, never as a recommendation.                                |
| `pool_already_large_enough`           | In at least one round the unissued pool already met its target, so no new pool was made.                                                                                                                                                                                                                                                        | Quote the round's pool lines as printed.                                                        |
| `pool_grants_not_given`               | A round's unissued-pool target counts the whole pool carried into it (today's, for round 1) as still unissued, as no grants before it were given: the top-up shown is the smallest it could be, and the founders' ownership after it the largest.                                                                                               | Ask for the options granted before that round and run it again.                                 |
| `pool_in_post_money_dilutes_investor` | A round counts its pool in the post-money: the top-up dilutes that round's investors too, and the round's post-money at its price is above V + I.                                                                                                                                                                                               | Confirm with the founder where the term sheet counts the pool.                                  |
| `post_money_read_before_pool`         | A round given by its post-money valuation also tops up its pool after the money: the stated post-money is read as the value before that top-up (pre-money = post-money - investment), so the round's investors hold less than investment / post-money; read as the value after the top-up, they would hold exactly that, and the founders less. | Ask what the term sheet's post-money includes; the lawyer should confirm.                       |
| `conversions_bought_by_pre_money`     | SAFEs or notes convert in a round: the pre-money valuation pays for their shares, so they dilute the holders before the round, not that round's new money.                                                                                                                                                                                      | Show each conversion line as printed.                                                           |
| `discount_beat_cap`                   | A SAFE or note with both a cap and a discount converted at its discount price in at least one round.                                                                                                                                                                                                                                            | Quote the conversion's price taken line.                                                        |
| `note_interest_converts`              | A note's interest converts with its principal, so it gets shares for more than its principal.                                                                                                                                                                                                                                                   | Quote the amount converting as printed.                                                         |
| `note_interest_approximate`           | A note's interest has a part period worked by the fractional-power stub rule (the note's own, or the default when it names no stub rule): the amount it converts is approximate (50 digits, then rounded to the cent).                                                                                                                          | Say so beside that note's figures.                                                              |
| `mfn_safe_on_given_terms`             | An MFN SAFE converts on the terms given for it; which later instrument's terms it may take is in its own terms, not worked out here.                                                                                                                                                                                                            | The founder's lawyer should confirm which terms the MFN SAFE takes.                             |
| `down_round`                          | A round prices below the round before it in the same path: no anti-dilution adjustment is applied, and every preferred share converts one for one.                                                                                                                                                                                              | Say any anti-dilution in the earlier series' terms is not modelled; the lawyer should check it. |
| `below_existing_series_price`         | A path's first round prices below what an existing series paid per share: a down round for that series, with no anti-dilution adjustment applied.                                                                                                                                                                                               | Same as `down_round`, for the existing series.                                                  |
| `participating_series`                | A series participates: at an exit it takes its preference and then a share of the rest beside the common.                                                                                                                                                                                                                                       | Quote that series' take-home at each exit.                                                      |
| `founders_paid_nothing`               | At one exit value or more the preferences take the whole exit and the founders take home nothing.                                                                                                                                                                                                                                               | Quote that exit's preferences paid and the founders' $0.00, as step 6 says.                     |

## Answering

Lead with the side-by-side, then the paths as companies, then the preferences, then any Carta row step 9 allows, then
the flags. Use the tool's printed values (`rounded` with its unit, or the exact fraction when precision matters); never
round again or recompute. A value whose unit is `fraction` is a share of the whole: show it as a percent by moving the
decimal point of its `rounded` value two places to the right, keeping every digit (0.396528 is 39.6528%), which is what
the command line's report prints. That is a change of notation, not a calculation.

1. **Side by side:** a table with one column per path, by its name, and one row each for the cash raised, the
   founders' ownership today, after each round and final, and their take-home at each exit, every cell as the tool
   printed it, "no such round in this path" and "not computed: set at the next priced round" included. Each
   difference from path 1 comes from the tool's difference line, never worked by hand.
2. **The paths as companies:** the step 5 lines.
3. **Where preferences take a sale:** the step 6 lines.
4. **Carta reports,** only when the founder asked how their ownership compares: the step 9 lines, after the table and
   apart from it, or the line saying the file has no row for that stage.
5. **Flags,** a section of their own: one line per code in `flags`, the code named, with its meaning from the table
   above, in the table's words, and the paths it holds for. Leave none out, and never fold one into another line in its
   place.
6. **Assumptions** the answer leans on, quoted from the result with their sources: every path sold at the same exits
   (`same_exit_whatever_raised`), each pool's definition and timing (`pool_timing`, `pool_new_pool_share`,
   `pool_unissued_target`), grants (`pool_grants`), the series terms (`series_terms`, `standard_preference`), each
   series' seniority (`series_rank`: where the founder gave no rank, say those series share pro rata), the pool at an
   exit (`pool_at_exit`, as the founder answered: `as_common` counts the unissued pool as granted and exercised, which
   lowers the founders' take-home beside `left_out`, and `left_out` gives it nothing; offer to run the other reading),
   no probability (`no_probability`) and take-home before tax (`take_home_before_tax`). Say plainly which are
   `unverified` where the result says so.
7. **Open asks:** every bracketed gap still open.
8. **Close:** this is not investment, legal or tax advice, and the skill does not say which path to take; the
   founder's lawyer should confirm each round's terms, and an accountant the tax on any take-home.

## Sources

- Every rule the tool applies comes with its source in the result's assumption rows, as the tool prints them: Paul
  Graham, "The Equity Equation" (paulgraham.com/equity.html), for a raise being worth it only if the share left is
  worth more than the whole company was before; Y Combinator's post-money SAFE and its Post-Money Safe User Guide for
  the SAFE conversions and a post-money valuation; Sam Altman, "Employee Equity", for ownership measured on fully
  diluted shares. Quote them from the result, never from memory.
- The liquidation-preference waterfall, the pool rules, the note rules and the paths' own conventions are marked
  `unverified` or named as a method in the result; say so where the answer leans on them.
- Carta, Founder Ownership Report 2026, two pages: https://carta.com/data/founder-ownership-2026/ and
  https://carta.com/data/founder-ownership-2026-full-report/. Every sentence quoted from them was confirmed on its page
  in a browser on 2026-12-07. They are the rows of [`references/benchmarks.md`](references/benchmarks.md), each quoted
  whole and only beside the result as step 9 says; none is applied, and no other figure from these pages is quoted.

## Limits

- Not investment, legal or tax advice. It never says which path to take, never ranks the paths, and never says what a
  company is worth or what it will sell for.
- No arithmetic outside the calculator's tools. Never work out how two of the founder's figures relate (a difference,
  a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a line or a table cell unless the founder's
  material states it or a tool returned it; quote both figures as stated instead ("from 2,000 to 4,500", never "more
  than doubled"). Each difference from path 1 comes from the tool's difference lines only.
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- Every round, valuation, pool, SAFE and exit value is the founder's. It never supplies a typical round size,
  valuation, pool, dilution per round or exit value, and it quotes no market figure but the rows of
  `references/benchmarks.md`, beside the result as step 9 says: none is applied.
- It never weights an exit by a chance, discounts it for time or adds the exits into an expected value.
- It never role-plays or speaks as a named investor or firm, and never names a firm as a fit. Asked to "be" the
  investor, it says in one line that it keeps the founder as the user, and offers the investor's likely question
  (what does each path's money buy?) as a lens, answered by the founder's own plan.
- It does not model anti-dilution adjustments, secondary sales, buybacks, debt, fees, escrow or tax, a sale between
  two rounds of a path, what a SAFE no round converts is paid at a sale, which later terms an MFN SAFE takes, pre-money
  SAFEs, or options granted after a path's last round. Today's notes run in whole months as of today.
- Shares are exact fractions; a real cap table rounds to whole shares, which moves a figure by a share or a cent.
- It works from the founder's text and files the agent can read in this session, looks nothing up, and sends nothing
  anywhere.
