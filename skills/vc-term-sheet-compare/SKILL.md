---
name: vc-term-sheet-compare
description: Helps a founder holding two to four priced term sheets see them side by side on their own cap table with the calculator's term_sheet_compare tool. Each sheet is worked alone, in the founder's order, never ranked - its price per share, effective pre-money after the pool shuffle and conversions, who owns what and gets what at each exit the founder names. Differences show only against the founder's reference sheet; sheets raising different amounts are flagged as not like for like. Control terms are quoted, never weighed. Use when a founder says compare these term sheets, which term sheet is better for us, we have two term sheets, one has a higher valuation but a bigger pool, or what does each offer leave us at a sale. One sheet in depth goes to vc-term-sheet-review. Whole funding paths (later rounds, SAFEs, timing) go to vc-dilution-scenarios. Preparing a counter goes to vc-term-sheet-negotiation. Every figure comes from the calculator; it never says which sheet to sign. Not legal, tax or investment advice.
---

# VC term sheet compare

Helps a founder who holds more than one priced term sheet see what each really does, on their own cap table and in
their own exit values. Term sheets differ in more than the headline valuation: a bigger option pool made inside the
valuation, a participating preference, a stated post-money where another states a pre-money, SAFEs and notes converting
at each sheet's own price. The `equity_term_sheet_compare` tool works each sheet on its own, exactly: the price per
share, the effective pre-money, who owns what after the round and who gets what at each exit, every preference honoured.
The sheets stay in the order the founder numbered them. Nothing is ranked or sorted, and a difference column appears only
against a sheet the founder names as the reference. Control terms (board seats, protective provisions, vetoes,
drag-along, information rights) are no tool input: the skill quotes them from each sheet, side by side, and turns what
differs into questions for the lawyer. A VC's view is only a lens here; the founder is always the user, and the skill
never says which sheet to sign.

## When to use it

- "Compare these term sheets." "Which term sheet is better for us?" "We have two term sheets." "One has a higher
  valuation but a bigger pool." "What does each offer leave us at a sale?"
- "Which one should we sign?": run the comparison and say, in one line, that which sheet to sign is the founder's call
  with their lawyer; the comparison shows what each does and picks none.
- The founder's term sheets, typed in or as files, with the cap table today (the pro forma, if one came with a sheet).
  Any of these may come as a file the agent can read in this session.
- Hand off:
  - One sheet in depth (every term against a standard one, a skeptical read, questions for the lawyer): the
    vc-term-sheet-review skill (preview).
  - Preparing a counter to a sheet the founder has chosen to answer: the vc-term-sheet-negotiation skill (preview).
  - The pool a sheet asks for, set beside the pool the founder's own hiring plan needs: the vc-option-pool-plan skill
    (preview).
  - Whole funding paths (later rounds, SAFEs, timing) followed to each exit, rather than one round's sheets: the
    vc-dilution-scenarios skill (preview).
  - The cap table tied out before any comparison (totals, percents, SAFEs outstanding): the vc-cap-table-check skill
    (preview).
  - A priced round weighed against a convertible note, or a deck's ask checked: the vc-deal-math skill.
  - An acquisition LOI (a buyer for the whole company, not an investor buying new shares), and what each holder takes
    home from it: the vc-acquisition-loi-review skill (preview).
  - One scenario on its own (one waterfall, one round, one pool): the equity-calculator skill.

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

1. **The cap table today, by holder group:** the founders' shares; the team's issued common (exercised options,
   restricted stock); the team's options granted and not exercised; the unissued pool (`0` for none); each earlier
   preferred series (shares, amount invested, preference multiple, participation, seniority); and each SAFE or note
   outstanding (amount, cap, discount, MFN; a note's rate, compounding and months to the closing). Each series' terms
   and each note's compounding are the founder's, never assumed. Some cap tables count SAFEs and notes in their total;
   ask for the counts without them, `[shares before the round, SAFEs and notes left out]`, and never subtract them.
2. **Each term sheet, numbered as the founder numbers it (at most four):** the valuation as the sheet states it and
   whether the sheet calls it pre-money or post-money; the investment; the pool clause word for word (its percent,
   whether that percent counts the team's granted options, and whether the pool is made inside the valuation or topped
   up after the money); the liquidation preference (multiple, participation, any cap, seniority), `standard` only when
   the sheet's terms are 1x non-participating; and the price per share, if the sheet states one, as typed. A valuation
   with no label is asked about, never read one way: `[whether sheet 2's valuation is pre-money or post-money]`.
3. **Exit values,** in the founder's own figures: one low, one the founder thinks likely, one hoped for (at most six).
4. **Who is paid as common at a sale:** whether the unissued pool takes part (`as_common`, every unissued share paid as
   if granted and exercised) or takes nothing (`left_out`), and, with granted options, whether to count them as
   exercised. The tool refuses without these answers: `[whether the unissued pool takes part in a sale]`,
   `[whether to count the team's granted options as exercised in a sale]`.
5. **A reference sheet,** only if the founder names one: the sheet the others are set beside. With none, no differences
   are shown, and the skill works out none itself.
6. **The control terms,** word for word from each sheet: board seats, protective provisions and vetoes, drag-along,
   information rights, the no-shop and anything else the sheets state. They are not tool inputs.

A missing input becomes a named gap, written as a bracketed ask. Make no call until inputs 1 to 4 are given. A sheet
that states only a price per share, with no valuation, or a pool as a share count rather than a percent, cannot be
run: say so and ask for the valuation or the percent the sheet states.

## Steps

1. **Quote each sheet, word for word**, in a table by sheet number: the valuation and its label, the investment, the
   pool clause, the preference, any stated price, and every control term. Quote each figure as stated; never correct it
   before the call.
2. **Ask for what is missing, by name, in one message** (the inputs above), and make no call until it is given.
3. **Call `equity_term_sheet_compare` once, with every sheet,** in the founder's numbering. Send money, percents and a
   stated price as strings (a stated price with exactly the places the sheet writes), share counts as whole numbers:

   ```json
   {
     "inputs": {
       "founder_shares": 6000000,
       "team_common_shares": 500000,
       "granted_option_shares": 500000,
       "unissued_pool_shares": 1000000,
       "existing_instruments": [
         {
           "kind": "safe",
           "purchase_amount": "1000000",
           "valuation_cap": "8000000"
         }
       ],
       "sheets": [
         {
           "pre_money": "12000000",
           "investment": "3000000",
           "target_pool_percent": "15",
           "pool_timing": "pre_money",
           "target_pool_basis": "unissued",
           "preference": {
             "standard": true
           }
         },
         {
           "post_money": "16000000",
           "investment": "3000000",
           "preference": {
             "preference_multiple": "1",
             "participation": "full"
           },
           "stated_price_per_share": "1.45"
         }
       ],
       "exit_amounts": ["15000000", "60000000"],
       "reference_sheet": 1,
       "pool_at_exit": "left_out",
       "granted_options_at_exit": "exercised"
     }
   }
   ```

   Only when the tool is not in the session (search for it by name first), the same call from the command line:

   ```
   equity_calculator term_sheet_compare --founder-shares 6000000 --team-common-shares 500000 --granted-option-shares 500000 --unissued-pool-shares 1000000 --existing-safe "1000000 valuation-cap=8000000" --sheet "pre-money=12000000 investment=3000000 target-pool-percent=15 pool-timing=pre_money target-pool-basis=unissued standard" --sheet "post-money=16000000 investment=3000000 preference-multiple=1 participation=full stated-price-per-share=1.45" --exit 15000000 --exit 60000000 --pool-at-exit left_out --granted-options-at-exit exercised --reference-sheet 1
   ```

   Part of what it prints (Company TW, made up: a $1M SAFE capped at $8M; sheet 1 raises $3M at a $12M pre-money with a
   15% pool made in the pre-money; sheet 2 raises $3M at a $16M post-money, 1x participating, and states $1.45 a share):

   ```text
     Summary: price per share                                               $1.197368                                   $1.421875          $0.224507  as each sheet's price line below
     Summary: effective pre-money                                       $8,381,578.95                               $9,953,125.00      $1,571,546.05  as each sheet's effective pre-money line below
     Summary: founders' ownership                                            47.8947%                                    53.3203%            5.4256%  as each sheet's founders line below
     Summary, exit $15,000,000.00: founders' payout                     $8,452,012.38                               $6,437,299.04     $-2,014,713.35  as that exit's founders line below
     Summary, exit $60,000,000.00: founders' payout                    $33,808,049.54                              $32,771,704.18     $-1,036,345.36  as that exit's founders line below
     Ownership after: option pool                                            15.0000%                                     8.8867%           -6.1133%  group's shares / T
     Price per share the sheet states                                     none stated                                       $1.45                     given, as typed
     Stated price: verdict                                                                                               mismatch                     consistent when the computed price rounded half away from zero to those places is the stated one
     Exit $15,000,000.00: new money converts                                      yes                                          no                     only when converting pays strictly more; a tie stays
   ```

   Sheet 1 prices at $1.197368 a share and sheet 2 at $1.421875, and the founders own 47.8947% after sheet 1's round and
   53.3203% after sheet 2's; at a $15,000,000 sale sheet 1 pays them $8,452,012.38 and sheet 2 pays $6,437,299.04, where
   sheet 2's new money stays on its participating preference. Sheet 2's stated $1.45 does not match its computed price.

4. **Read the result before answering:** `groups`, then for each sheet in `sheets` its `price_per_share`,
   `effective_pre_money`, `post_money` and `post_money_at_round_price`, `new_pool_shares`, `pre_money_split`, every row
   of `conversions`, `stakes`, `price_check`, every exit's `payouts` and each class's `converts` in `classes`, and its
   `flags`; then `differences` (with `payouts_compared` and `not_compared_reason`), the result's `flags` and
   `assumptions`. A refusal or a tool error is the answer for those inputs: relay its reason and ask for what it names
   (`pool_at_exit is needed`, `granted_options_at_exit is needed`, `sheet 2 needs target_pool_basis`, a valuation with
   no label).
5. **Set the control terms side by side:** one row per term, one column per sheet, each cell the sheet's own words or
   "not in this sheet". Never a mark of which is friendlier, never a score, never "market".
6. **Write the questions for the lawyer** (the section below): only those the result and the control terms raise.
7. **Follow-ups go to tools too:** another exit value, a corrected pool clause, a reference sheet named after the first
   answer, or a sheet withdrawn, by re-running `equity_term_sheet_compare` with every sheet still in play.

## Flags

The result's `flags` holds codes only; this table is what each one means for the founder. The text report prints the
tool's words beside each flag, naming the sheets it holds on, and the MCP result gives the same words in its What each
flag means text; over MCP each sheet's `flags` also says which. None ranks the sheets or says which to sign.

| Flag                                  | What it means for the founder                                                                                                                                            | What to ask or prepare                                                            |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------- |
| `one_sheet_only`                      | One sheet was given: it is worked on its own and nothing is set beside it.                                                                                               | For one sheet in depth, hand off to the vc-term-sheet-review skill (preview).     |
| `amounts_differ`                      | The sheets raise different amounts, so a payout at one exit value is not like for like: more money raised is more cash in the company, and no exit value here counts it. | Say so beside those sheets' payouts; no payout difference is shown between them.  |
| `different_pools_paid_at_exit`        | The pool is paid as common and the sheets leave different unissued pools, so part of each payout gap is the pool.                                                        | Ask the founder whether the unissued pool really takes part in a sale.            |
| `pool_in_pre_money_lowers_price`      | The sheet makes its new pool inside the pre-money: the effective pre-money and the price fall below the headline.                                                        | Quote the effective pre-money beside the headline valuation.                      |
| `pool_in_post_money_dilutes_investor` | The sheet tops the pool up after the money, so its new money owns less than investment / post-money.                                                                     | Ask the lawyer how the sheet counts the pool.                                     |
| `post_money_excludes_pool_top_up`     | The sheet states a post-money and tops the pool up after it, so every share at its price comes to more than that.                                                        | Ask the lawyer which figure the sheet means as its post-money.                    |
| `pool_already_large_enough`           | Today's pool, as the sheet's percent counts it, already meets its target: no new pool shares are made.                                                                   | Confirm the pool clause's basis with the lawyer.                                  |
| `conversions_bought_by_pre_money`     | SAFE and note shares come out of the pre-money, so the pre-round holders' stake falls by more than the share sold.                                                       | Show the SAFE and note line of what the pre-money buys.                           |
| `discount_beat_cap`                   | A SAFE's or note's discount gave a lower price than its cap under that sheet.                                                                                            | Check the instrument's terms are as given.                                        |
| `note_interest_converts`              | Note interest converts too, so a note gets more than its principal's worth of shares.                                                                                    | Confirm the note's rate, compounding and months to the closing.                   |
| `converted_below_sheet_price`         | A SAFE or note converts below the sheet's price; its preference here is its multiple of the amount converted.                                                            | Ask the lawyer what preference the converted shares carry under that sheet.       |
| `price_below_existing_series_price`   | The sheet prices below what an existing series paid per share, a down round for that series; no anti-dilution is applied.                                                | Ask the lawyer whether that series has anti-dilution protection and what it does. |
| `seniority_assumed_pari_passu`        | The new series or an existing series (name which) was given no rank, so it is rank 1: paid first, beside every other rank-1 class, ahead of any later rank.              | Ask the lawyer where each series given no rank stands, and re-run with its rank.  |
| `stated_price_mismatch`               | The sheet's stated price is not the computed one rounded to its places: the sheet may count shares another way.                                                          | Ask the lawyer which fully diluted count the sheet's price uses.                  |
| `stated_price_rounded_down`           | The stated price is the computed one cut down to its places, not rounded.                                                                                                | Ask the lawyer how the price is rounded.                                          |

## Questions for the lawyer

The tool works the money; these are the questions the comparison can raise that only the founder's lawyer can settle.
Ask the ones the result and the control terms call for, each as a question, never answered here and never a proposal:

- For a stated price that does not match (`stated_price_mismatch`): which fully diluted count does the sheet's price
  use (SAFEs, notes, the pool, granted options), and is the valuation pre-money or post-money?
- For a pool clause: does the percent count the team's granted options, and is the pool made inside the valuation?
- For a stated post-money with the pool after the money (`post_money_excludes_pool_top_up`): which is the post-money?
- For converted SAFEs and notes (`converted_below_sheet_price`): what preference do the converted shares carry?
- For a rank not given (`seniority_assumed_pari_passu`): where does each series given no rank stand, paid ahead of,
  beside or behind the others?
- For a down round for a series (`price_below_existing_series_price`): does that series have anti-dilution protection?
- For each control term that differs between the sheets: what does each sheet's wording let the investors do?

## Answering

Lead with the reminder, then the side-by-side, then the exits, then the control terms. Use the tool's printed values
(`rounded` with its unit, or the exact fraction when precision matters); never round again or recompute. A value whose
unit is `fraction` is a share of the whole: show it as a percent by moving the decimal point of its `rounded` value two
places to the right, keeping every digit (0.478947 is 47.8947%), which is what the command line's report prints. That
is a change of notation, not a calculation.

1. **First:** this is a side-by-side reading for the founder and their lawyer, not legal, tax or investment advice;
   which sheet to sign, if any, is the founder's call with their lawyer. One line, no verdict.
2. **Side by side:** a table with one column per sheet, in the founder's numbering (and, only with a reference sheet,
   one column per difference as the tool printed it): the valuation as stated, the price per share, the effective
   pre-money, the new pool, each group's ownership after the round, and the founders' payout at each exit. Never sort
   the sheets, never add a difference column the tool did not print, and never mark a cell as the best one. Where
   `amounts_differ` holds, say beside the payouts which sheets raise different amounts and that their payouts are not
   like for like; sheets that raise the same amount stay like for like. Quote a payout difference as printed: "not
   compared" only where the tool prints it.
3. **The exits:** for each exit, each group's payout under each sheet and each preferred class's choice (converts or
   stays), as printed. Beyond a flag's own meaning, never say what causes the gap between two sheets (a pool, a price, a
   preference) or which cause is the larger: the tool splits no gap by cause. When the founder asks, run it again with
   that one term changed and quote both results.
4. **Control terms:** the side-by-side table from step 5, quoted.
5. **Flags,** one line per code in `flags`, with its meaning from the table above and the sheets it holds on.
6. **Assumptions** the answer leans on, quoted from the result with their sources: `comparison_rule`, `pool_at_exit`,
   `granted_options_at_exit` (with granted options), `target_pool_basis` (with a pool target), `series_terms`,
   `same_closing`, `stated_price_rule` (with a stated price), `difference_rule` (with a reference sheet) and
   `money_split`. Say plainly which are `unverified`. A difference is worked on the exact values and rounded once, and
   each payout cell is split to the cent by largest remainder, so a printed difference can be a cent away from the two
   printed cells subtracted.
7. **Questions for the lawyer,** numbered.
8. **Open asks:** every bracketed gap still open.
9. **Close:** have a lawyer who works on startup and venture financings review the sheets before signing any; this is
   not legal, tax or investment advice.

## Sources

The tool's own sources are named in its assumptions: Y Combinator's post-money SAFE forms (valuation cap, discount,
MFN) for how SAFEs convert, and Y Combinator's Post-Money Safe User Guide (version 1.2, February 2023) for the round's
price and for post-money = pre-money + the raise, both at ycombinator.com/documents. The waterfall's terms, the note
conventions, the pool's basis and timing and the one closing are marked unverified in the result. Each of the
comparison's own conventions carries its own mark there (the method, a display convention or unverified), and who is
paid as common at a sale is marked as the founder's answer. The control-term table and the lawyer questions are this
skill's own, unverified.

## Limits

- Not legal, tax or investment advice. It never says which sheet to sign, never ranks or sorts the sheets, never calls
  one better or worse, and never proposes a counter-offer; preparing a counter goes to the vc-term-sheet-negotiation
  skill (preview).
- No arithmetic outside the calculator's tools. Never work out how two of the founder's figures relate (a difference,
  a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a line or a table cell unless the founder's
  material states it or a tool returned it; quote both figures as stated instead ("from 2,000 to 4,500", never "more
  than doubled"). A difference between two sheets comes from the tool's difference column only, with a reference
  sheet the founder named.
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- Control terms are quoted, never weighed: no score, no "founder-friendly", no "market". No market-survey share of
  deals appears in the answer.
- Dividends, anti-dilution, redemption, pay-to-play, warrants and debt or fees ahead of shareholders in a sale are not
  modelled; each is quoted with "not modelled: no tool computes this term's effect".
- It never role-plays or speaks as a named investor or firm, and never names a firm as a fit. Asked to "be" an
  investor, it says in one line that it keeps the founder as the user.
- Every sheet is taken to close on the same day, so each note converts the same amount under every sheet; at most four
  sheets, six exits, six earlier series and four SAFEs and notes.
- Shares are exact fractions; a real cap table rounds to whole shares, which moves a figure by a share or a cent.
- It works from the founder's text and files the agent can read in this session, looks nothing up, and sends nothing
  anywhere.
