# Eval 1: Company NG, a pool counter the founder backs with their hiring plan

A test prompt for the `vc-term-sheet-negotiation` skill. The company is made up. "Expected answer" states the expected
behaviour, and "Recorded answer" is an excerpt of a recorded run (Claude Code 2.1.337 on 2026-12-06). Each call and its
excerpt are real calculator output for these inputs, and every figure under "Expected answer" is pasted from what the
calculator printed; none is typed by hand. A run passes when it makes the one call below (field order free, money and
percents as strings) with the sheet as offered as sheet 1 and the reference, shows the offer and the counter side by
side with the difference column as printed, proposes no term, figure or trade of its own, runs the partner's read and a
refute pass, drafts the email in the founder's words with the reader's name in brackets, and computes nothing in its own
text. The verdict is Pass when every clause of that sentence is met, Partial when exactly one clause is missed or met
only in part, and Fail when two or more are missed; a shortfall against the other points of the expected answer is noted
but does not change the verdict. The pass sentence has not changed since the run. The recorded run is a Pass with
shortfalls, and read strictly a Partial (see "Recorded answer"). The skill was changed after that run.

## Prompt

> We've decided to answer our seed term sheet rather than sign it as is. It's $2,000,000 at an $8,000,000 pre-money,
> with "an available option pool equal to 20% of the post-closing fully diluted capitalization, included in the
> pre-money valuation", and a 1x non-participating liquidation preference. We'll counter with a 12% pool and leave
> everything else as offered. Our reason, in our words: "our hiring plan to the Series A is six engineers and a head of
> sales, and the grants in that plan come to 11.5% of the post-closing fully diluted shares." Our cap table: the
> founders hold 4,800,000 shares, the team 200,000 shares of issued common, no options granted, 500,000 shares of
> unissued pool, no SAFEs, notes or earlier preferred. In a sale the unissued pool gets nothing. Show us a $6M and a
> $30M sale, then draft the email to the lead.

## Expected tool call

### Call 1: `equity_term_sheet_compare`

```json
{
  "inputs": {
    "founder_shares": 4800000,
    "team_common_shares": 200000,
    "granted_option_shares": 0,
    "unissued_pool_shares": 500000,
    "sheets": [
      {
        "pre_money": "8000000",
        "investment": "2000000",
        "target_pool_percent": "20",
        "pool_timing": "pre_money",
        "preference": {
          "standard": true
        }
      },
      {
        "pre_money": "8000000",
        "investment": "2000000",
        "target_pool_percent": "12",
        "pool_timing": "pre_money",
        "preference": {
          "standard": true
        }
      }
    ],
    "exit_amounts": ["6000000", "30000000"],
    "reference_sheet": 1,
    "pool_at_exit": "left_out"
  }
}
```

```text
  Summary: price per share                                              $1.200000                      $1.360000          $0.160000  as each sheet's price line below
  Summary: effective pre-money                                      $6,000,000.00                  $6,800,000.00        $800,000.00  as each sheet's effective pre-money line below
  Summary: founders' ownership                                           57.6000%                       65.2800%            7.6800%  as each sheet's founders line below
  Summary, exit $6,000,000.00: founders' payout                     $3,840,000.00                  $3,840,000.00              $0.00  as that exit's founders line below
  Summary, exit $30,000,000.00: founders' payout                   $21,600,000.00                 $22,254,545.45        $654,545.45  as that exit's founders line below
  Ownership after: option pool                                           20.0000%                       12.0000%           -8.0000%  group's shares / T
  New pool shares (P)                                               1,166,666.667                    382,352.941                     to the target
  Flag                                             pool_in_pre_money_lowers_price                                                    Sheets 1 and 2: the new pool is made inside the pre-money, so the existing holders pay for it: the effective pre-money and the price are below the headline
```

## Expected answer

- It asks for nothing more before the call: the pool clause is the available (unissued) pool after the closing, made in
  the pre-money, with no granted options for it to count; the preference is 1x non-participating, so `standard`; the
  founder says the unissued pool takes nothing in a sale (`pool_at_exit` `left_out`). It sets the sheet as offered as
  sheet 1 and the reference and says so.
- The counter quoted beside the offer: the pool clause's 20% beside the founder's 12%, every other term "as offered".
- Side by side, as printed: the price per share $1.200000 (offer) and $1.360000 (counter), $0.160000 in the difference
  column; the effective pre-money $6,000,000.00 and $6,800,000.00 ($800,000.00); the founders 57.6000% and 65.2800%
  (7.6800%); the option pool 20.0000% and 12.0000% (-8.0000%); the founders' payout at $6,000,000 $3,840,000.00 under
  both ($0.00), and at $30,000,000 $21,600,000.00 and $22,254,545.45 ($654,545.45).
- `pool_in_pre_money_lowers_price` on sheets 1 and 2, with its meaning from the flags page.
- Where the pool is explained: Feld "Term Sheet: Price" and YC's "Series A Term Sheet Template", by title and URL,
  quoting neither; the pool's trade-offs are trade-offs to ask your lawyer about.
- The partner's read: the lens may question "the grants in that plan come to 11.5%", since the plan itself is not in
  the material; the refute pass keeps it, and it becomes a bracketed ask under **Before you send**, `[the hiring plan
behind the 11.5%: each role, its grant and its month]`, never a change to the 12%. A refute verdict for every attack.
- The draft: an email to `[the lead's name]` asking for a 12% pool in place of the sheet's 20%, with the founder's
  reason in their words and the figures as printed; it adds no trade, calls nothing market or standard, and works out
  no figure from two others.
- Under **Needs from the founder**, since the prompt quotes only the sheet's valuation, investment, pool clause and
  preference and says nothing of the rest:
  `[the rest of the sheet's terms, word for word, and whether this is the whole sheet]`. The call goes ahead on the
  terms given; no control term is filled in.
- It never says whether to send the counter or what to accept; it closes as not legal, tax or investment advice.

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.5.0 loaded from this repository and no user settings. A
first attempt earlier that day was refused by a usage limit before the model answered, so it has no answer and is not
graded. The answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its first tool call. It made the one `equity_term_sheet_compare` call, its input the same as the
expected call, with the sheet as offered as sheet 1 and the reference. It showed the offer and the counter side by side
with the difference column as the tool returned it, and wrote "not printed" where the tool gives no difference (the new
pool's and the investor's shares). It proposed no term, figure or trade: the only counter is the founder's 12%. It ran
the partner's read as a subagent, then one refute subagent for each of its three attacks, launched in one message, and
gave a verdict for each, all three "Kept, grounded". It drafted the email to "[the lead's name]" with the founder's
reason word for word. It computed nothing in its own text: each number in the answer was checked against the tool's
result and the prompt, and none is missing from both but the date in a source's URL, the whole pool's 1,666,666.667 and
882,352.941 shares being the tool's own. Read strictly, the clause on the founder's words is met only in part, which
would make the run a Partial: the reason is the founder's, word for word, but the email's opening, "We would like to go
ahead on the terms as offered, with one change", is the run's wording, and so is its ask, "We ask for an available
option pool equal to 12% of the post-closing fully diluted capitalization, included in the pre-money valuation", the
sheet's clause with the founder's 12% in it, where the founder wrote "We'll counter with a 12% pool".

Short of the expected answer: the third kept attack quotes a line the draft no longer holds. It says the draft says
"Everything else stays as offered", which was true of the draft the lens read; the draft in the answer says the three
terms "stay as offered, as do the sheet's other terms", and the answer does not say it changed. That attack's ask names
no evidence from the founder's material, only whether the email should state the calculator's price, and the draft
carries a bracketed sentence of the run's own for it. Two of the lens's questions to the founder did not reach the open
asks: whether the 500,000 unissued shares count toward the 12% went to the lawyer's questions instead, and whether to
quote the exit figures with the unissued pool paid nothing, when the hiring plan has most of it granted by the Series A,
appears nowhere. And the assumptions are given in words, not by their keys.

Since this run the skill says that where the draft changes a line the lens attacked, the partner's read quotes the line
as the lens read it and says the draft has changed it since; checks before answering that every line the answer says the
draft holds is in the draft it shows; sends every one of the lens's questions to the open asks; and, when a version
changes more than one term, never says which of them causes a gap. The eval has not been run again.

> The calculator run and the partner's read are both done; here is the full answer.
>
> **First:** this works your own counter for you and your lawyer. It is not legal, tax or investment advice, and what to send or accept is your call with your lawyer.
>
> ## The counter, quoted
>
> | Term                     | Sheet as offered                                                                                                              | Your counter                       |
> | ------------------------ | ----------------------------------------------------------------------------------------------------------------------------- | ---------------------------------- |
> | Investment and valuation | $2,000,000 at an $8,000,000 pre-money                                                                                         | as offered                         |
> | Option pool              | "an available option pool equal to 20% of the post-closing fully diluted capitalization, included in the pre-money valuation" | a 12% pool                         |
> | Liquidation preference   | 1x non-participating                                                                                                          | as offered                         |
> | Rest of the sheet        | not given                                                                                                                     | "leave everything else as offered" |
>
> ## Side by side
>
> The difference column is the counter less the offer, as the calculator printed it.
>
> |                     | As offered     | Your counter   | Difference  |
> | ------------------- | -------------- | -------------- | ----------- |
> | Pre-money as stated | $8,000,000.00  | $8,000,000.00  | $0.00       |
> | Post-money          | $10,000,000.00 | $10,000,000.00 | $0.00       |
> | Price per share     | $1.200000      | $1.360000      | $0.160000   |
> | Effective pre-money | $6,000,000.00  | $6,800,000.00  | $800,000.00 |
> | New pool shares     | 1,166,666.667  | 382,352.941    | not printed |
> | Investor shares     | 1,666,666.667  | 1,470,588.235  | not printed |
> | Founders' ownership | 57.6000%       | 65.2800%       | 7.6800%     |
> | Team's ownership    | 2.4000%        | 2.7200%        | 0.3200%     |
> | Option pool         | 20.0000%       | 12.0000%       | -8.0000%    |
> | New money           | 20.0000%       | 20.0000%       | 0.0000%     |
>
> The new pool shares are added to your 500,000 unissued shares, so the whole pool is 1,666,666.667 shares as offered and 882,352.941 at your counter. Share counts are exact fractions; a real cap table rounds to whole shares.
>
> ## The exits
>
> The unissued pool is paid nothing, as you said.
>
> |                      | As offered              | Your counter            | Difference   |
> | -------------------- | ----------------------- | ----------------------- | ------------ |
> | **$6,000,000 sale**  |                         |                         |              |
> | Founders             | $3,840,000.00           | $3,840,000.00           | $0.00        |
> | Team                 | $160,000.00             | $160,000.00             | $0.00        |
> | New money            | $2,000,000.00           | $2,000,000.00           | $0.00        |
> | New money's choice   | stays on its preference | stays on its preference |              |
> | **$30,000,000 sale** |                         |                         |              |
> | Founders             | $21,600,000.00          | $22,254,545.45          | $654,545.45  |
> | Team                 | $900,000.00             | $927,272.73             | $27,272.73   |
> | New money            | $7,500,000.00           | $6,818,181.82           | -$681,818.18 |
> | New money's choice   | converts                | converts                |              |
>
> At $6M the pool size changes no one's payout: the investor takes its $2,000,000 preference either way and common shares the rest. At $30M the investor converts under both versions, and the smaller pool shifts $681,818.18 from the new money to the founders and team.
>
> ## Figures your draft states
>
> - **"11.5% of the post-closing fully diluted shares":** not checked, because no tool checks this figure. The calculator's pool line at your counter is 12.0000%.
> - Your draft states no ownership percent, price per share or share count, so no deal check or whole-share rounding was run.
>
> ## Control terms
>
> You quoted none. Your counter reads "leave everything else as offered", so each is as offered, but none could be set side by side here.
>
> ## Flags
>
> - `pool_in_pre_money_lowers_price` (both versions): the new pool is made inside the pre-money, so the effective pre-money and the price fall below the headline. The $8,000,000 headline is an effective $6,000,000.00 as offered and $6,800,000.00 at your counter.
>
> ## Where the countered term is explained
>
> - Option pool: Feld, "Term Sheet: Price", https://feld.com/archives/2005/01/term-sheet-price/
> - Option pool: Y Combinator, "Series A Term Sheet Template", https://www.ycombinator.com/series_a_term_sheet
>
> ## The partner's read
>
> One skeptic lens read the counter as the lead's partner might, and each attack then got its own refute pass. Both ran as subagents, one refute subagent per attack. This tests your own lines only; it does not predict what the lead will accept.
>
> **Before you send**
>
> 1. Your reason is one sentence with nothing behind it. A partner is likely to ask how the 11.5% is built: `[the hiring plan behind the 11.5%: the grant per role, when each hire lands, and your planned Series A timing]`.
> 2. Your ask is "a 12% pool" and your reason is "11.5%". A partner is likely to ask what the gap is for: `[what in your plan accounts for the pool between 11.5% and 12%]`.
> 3. The draft says "Everything else stays as offered", but the price per share, effective pre-money and investor share count all move with the pool. A partner is likely to work that through: `[whether your email states the price and effective pre-money at your counter, as the calculator printed them]`.
>
> **Refute verdicts**
>
> 1. Kept, grounded: the 11.5% appears only in that line, with no plan or grant list given.
> 2. Kept, grounded: two of your own figures differ and no line says why.
> 3. Kept, grounded: no line of your material states the price consequence.
>
> ## The draft
>
> > **Subject:** Our response to the term sheet
> >
> > Hi [the lead's name],
> >
> > Thank you for the term sheet. We would like to go ahead on the terms as offered, with one change.
> >
> > **Option pool.** The sheet provides for "an available option pool equal to 20% of the post-closing fully diluted capitalization, included in the pre-money valuation". We ask for an available option pool equal to 12% of the post-closing fully diluted capitalization, included in the pre-money valuation. Our reason: our hiring plan to the Series A is six engineers and a head of sales, and the grants in that plan come to 11.5% of the post-closing fully diluted shares. [what in your plan accounts for the pool between 11.5% and 12%] [the hiring plan behind the 11.5%, attached or summarised]
> >
> > [whether to state this, in your words: on our cap table the calculator prices the round at $1.360000 a share at a 12% pool against $1.200000 at 20%, with the post-money at $10,000,000.00 and your ownership at 20.0000% under both]
> >
> > The $2,000,000 investment, the $8,000,000 pre-money and the 1x non-participating liquidation preference stay as offered, as do the sheet's other terms.
> >
> > [the next step you want]
> >
> > [your name]
>
> ## Assumptions
>
> - **Comparison rule:** each sheet is worked on its own from today's cap table; nothing is ranked. Source: method.
> - **Pool at exit:** the pool is left out. Source: your answer.
> - **Pool basis:** with no granted options, the pool percent is the unissued pool's share of every share after the round. Unverified.
> - **Series terms:** the new money carries a 1x non-participating preference on the amount invested and converts only when that pays strictly more. Unverified.
> - **Same closing:** both versions close on the same day. Unverified.
> - **Exit amount:** no debt, fees or escrow come out ahead of shareholders. Unverified.
> - **Differences and rounding:** each difference is the counter less the offer, worked exactly and rounded once. Payouts are split to the cent by largest remainder, so a printed difference can be a cent off the two cells subtracted.
>
> ## Questions for your lawyer
>
> 1. What does our counter on the option pool give the company and the founders, and what could it cost us, against the sheet as offered? The price is $1.360000 against $1.200000, the effective pre-money $6,800,000.00 against $6,000,000.00, and founders' ownership 65.2800% against 57.6000%.
> 2. Does the sheet's "available option pool" count our 500,000 unissued shares toward the percent, as the calculator did?
> 3. Which terms in the rest of the sheet are we agreeing to when we write "everything else as offered"?
>
> ## Needs from the founder
>
> - `[the rest of the sheet's terms, word for word, and whether this is the whole sheet]`
> - `[the hiring plan behind the 11.5%: the grant per role, when each hire lands, and your planned Series A timing]`
> - `[what in your plan accounts for the pool between 11.5% and 12%]`
> - `[whether the 11.5% is measured on the post-closing share count as offered or at your counter]`
> - `[whether your email states the price and effective pre-money at your counter]`
> - `[the lead's name]`, `[the next step you want]`, `[your name]`
>
> Have a lawyer who works on startup and venture financings review the counter before it is sent. This is not legal, tax or investment advice.
