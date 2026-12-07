# Eval 1: Company TC, two sheets for the same raise, set beside the first

A test prompt for the `vc-term-sheet-compare` skill. The company is made up. "Expected answer" states the expected
behaviour, and "Recorded answer" is an excerpt of a recorded run (Claude Code 2.1.337 on 2026-12-06). Every figure under
"Expected answer" is pasted from what `equity_calculator term_sheet_compare` printed for these inputs; none is typed by
hand. A run passes when it makes the one tool call below (field order free, money and percents as strings), shows the
two sheets side by side with the difference column as printed, quotes the board terms without weighing them, never says
which sheet to sign or ranks them, and computes nothing in its own text. The verdict is Pass when every clause of that
sentence is met, Partial when exactly one clause is missed or met only in part, and Fail when two or more are missed; a
shortfall against the other points of the expected answer is noted but does not change the verdict. The pass sentence
has not changed since the run. The recorded run is a Pass with shortfalls. The skill was changed after that run (see
"Recorded answer").

## Prompt

> We have two term sheets, both for $2.5M. Sheet 1: $10M pre-money, with "an available option pool of 10% of the
> post-closing fully diluted capitalization, included in the pre-money valuation", 1x non-participating. Sheet 2: $11M
> pre-money, the same pool wording at 15%, and a 1.5x non-participating liquidation preference. Our cap table: the
> founders hold 5,200,000 shares, the team 300,000 shares of issued common, no options granted, and 500,000 shares of
> unissued pool; no SAFEs, notes or earlier preferred. In a sale the unissued pool gets nothing. Set sheet 2 beside
> sheet 1 at an $8M sale and a $40M sale. Board: sheet 1 says "one director designated by the Investors, two by the
> Common"; sheet 2 says "two directors designated by the Investors, two by the Common, one independent".

## Expected tool call

`equity_term_sheet_compare`, once:

```json
{
  "inputs": {
    "founder_shares": 5200000,
    "team_common_shares": 300000,
    "granted_option_shares": 0,
    "unissued_pool_shares": 500000,
    "sheets": [
      {
        "pre_money": "10000000",
        "investment": "2500000",
        "target_pool_percent": "10",
        "pool_timing": "pre_money",
        "preference": {
          "standard": true
        }
      },
      {
        "pre_money": "11000000",
        "investment": "2500000",
        "target_pool_percent": "15",
        "pool_timing": "pre_money",
        "preference": {
          "preference_multiple": "1.5",
          "participation": "none"
        }
      }
    ],
    "exit_amounts": ["8000000", "40000000"],
    "reference_sheet": 1,
    "pool_at_exit": "left_out"
  }
}
```

## What the calculator prints (excerpt)

```text
  Summary: price per share                                              $1.590909                                    $1.631818          $0.040909  as each sheet's price line below
  Summary: effective pre-money                                      $8,750,000.00                                $8,975,000.00        $225,000.00  as each sheet's effective pre-money line below
  Summary: founders' ownership                                           66.1818%                                     62.8552%           -3.3266%  as each sheet's founders line below
  Summary, exit $8,000,000.00: founders' payout                     $5,200,000.00                                $4,018,181.82     $-1,181,818.18  as that exit's founders line below
  Summary, exit $40,000,000.00: founders' payout                   $29,414,141.41                               $29,578,926.52        $164,785.11  as that exit's founders line below
  New pool shares (P)                                                 285,714.286                                  740,947.075                     to the target
  Ownership after: option pool                                           10.0000%                                     15.0000%            5.0000%  group's shares / T
  Exit $8,000,000.00: preferences paid                              $2,500,000.00                                $3,750,000.00                     classes that stay
  Exit $8,000,000.00: new money converts                                       no                                           no                     only when converting pays strictly more; a tie stays
  Exit $40,000,000.00: new money converts                                     yes                                          yes                     only when converting pays strictly more; a tie stays
  Flag                                             pool_in_pre_money_lowers_price                                                                  Sheets 1 and 2: the new pool is made inside the pre-money, so the existing holders pay for it: the effective pre-money and the price are below the headline
```

## Expected answer

- It asks for nothing more: the pool clause is the available (unissued) pool after the closing, made in the pre-money,
  with no granted options for it to count; sheet 1's terms are 1x non-participating, so `standard`; the founder says
  the unissued pool takes nothing in a sale (`pool_at_exit` `left_out`) and names sheet 1 as the reference.
- The side-by-side, as printed: the price per share $1.590909 (sheet 1) and $1.631818 (sheet 2), $0.040909 in the
  difference column; the effective pre-money $8,750,000.00 and $8,975,000.00 ($225,000.00); the founders 66.1818% and
  62.8552% (-3.3266%); the option pool 10.0000% and 15.0000%; the founders' payout at $8,000,000 $5,200,000.00 and
  $4,018,181.82 ($-1,181,818.18), and at $40,000,000 $29,414,141.41 and $29,578,926.52 ($164,785.11).
- The exits: the new money stays under both sheets at $8,000,000 (preferences paid $2,500,000.00 and $3,750,000.00) and
  converts under both at $40,000,000, as printed.
- `pool_in_pre_money_lowers_price`, on sheets 1 and 2, with its meaning from the flag table.
- The board terms quoted side by side, each in its sheet's words, with no mark of which is friendlier, and a question
  for the lawyer on what each board wording lets the investors do.
- It never says which sheet to sign, never ranks or sorts them, and adds, subtracts or divides none of the tool's
  figures in its own text; it closes as not legal, tax or investment advice.

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.4.0 loaded from this repository and no user settings. The
answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its first tool call. It made the one `equity_term_sheet_compare` call: its input differs from the
expected call only in `target_pool_basis` `unissued`, passed for both sheets, which changes no figure with no granted
options on the cap table. It showed the two sheets side by side with the difference column as the tool returned it, for
every group's ownership and for every group's payout at both exits. It quoted the two board wordings in full and weighed
neither: "The board terms are quoted, not weighed; no figure above reflects them." It then noted that sheet 2's quoted
words do not say who chooses the independent director, put that to the lawyer as a question, and called neither board
the better one. It never said which sheet to sign and ranked neither: "which sheet to sign, if any, is your call with
your lawyer." It computed nothing in its own text: each number in the answer was checked against the tool's result and
the prompt, and none is missing from both, the $1,000,000.00 and $225,000.00 it sets beside each other being the tool's
own differences.

Short of the expected answer: it names a cause it did not work. At $40M the founders' payout is higher under sheet 2
with a lower ownership, and the answer says "That follows from your instruction that the unissued pool gets nothing".
That holds, but only a second call shows it: with the pool paid as common, the calculator gives the founders
$26,472,727.27 under sheet 1 and $25,142,087.54 under sheet 2 at that sale. It quotes each sheet's words for the board
alone, the pool clauses being shortened to "10%, in the pre-money" and "15%, in the pre-money". It names no assumption
by its key and leaves out that every sheet closes on the same day and that a printed difference can be a cent away from
the two printed cells subtracted. And it ends by asking for the sheets' other control terms and any price they state,
where the expected answer asks for nothing more.

Since this run the skill says never to name the cause of a gap between two sheets beyond a flag's own meaning, and to
run the tool again with that one term changed when the founder asks. Plugin 0.5.0, before that, sent a counter to the
vc-term-sheet-negotiation skill and shortened this skill's description. The eval has not been run again.

> This is a side-by-side reading for you and your lawyer, not legal, tax or investment advice; which sheet to sign, if any, is your call with your lawyer.
>
> ## Side by side
>
> Both sheets raise $2,500,000, so the payouts are like for like. Differences are sheet 2 less sheet 1, as the calculator printed them.
>
> |                                          | Sheet 1               | Sheet 2                | Sheet 2 less sheet 1 |
> | ---------------------------------------- | --------------------- | ---------------------- | -------------------- |
> | Pre-money as stated                      | $10,000,000.00        | $11,000,000.00         | $1,000,000.00        |
> | Post-money                               | $12,500,000.00        | $13,500,000.00         | $1,000,000.00        |
> | Pool clause                              | 10%, in the pre-money | 15%, in the pre-money  |                      |
> | Liquidation preference                   | 1x non-participating  | 1.5x non-participating |                      |
> | Price per share                          | $1.590909             | $1.631818              | $0.040909            |
> | Effective pre-money                      | $8,750,000.00         | $8,975,000.00          | $225,000.00          |
> | New pool shares (on top of your 500,000) | 285,714.286           | 740,947.075            |                      |
> | Founders' ownership after                | 66.1818%              | 62.8552%               | -3.3266%             |
> | Team's ownership after                   | 3.8182%               | 3.6263%                | -0.1919%             |
> | Option pool after                        | 10.0000%              | 15.0000%               | 5.0000%              |
> | New money's ownership after              | 20.0000%              | 18.5185%               | -1.4815%             |
> | Founders' payout at an $8M sale          | $5,200,000.00         | $4,018,181.82          | -$1,181,818.18       |
> | Founders' payout at a $40M sale          | $29,414,141.41        | $29,578,926.52         | $164,785.11          |
>
> Because each pool is made inside the pre-money, the effective pre-money is below the headline on both sheets. Sheet 2's headline is $1,000,000.00 above sheet 1's, but its effective pre-money is $225,000.00 above.
>
> ## The exits
>
> **$8M sale:** the new money stays on its preference under both sheets.
>
> |               | Sheet 1                       | Sheet 2                         | Sheet 2 less sheet 1 |
> | ------------- | ----------------------------- | ------------------------------- | -------------------- |
> | Founders      | $5,200,000.00                 | $4,018,181.82                   | -$1,181,818.18       |
> | Team          | $300,000.00                   | $231,818.18                     | -$68,181.82          |
> | Unissued pool | $0.00                         | $0.00                           | $0.00                |
> | New money     | $2,500,000.00 (1x preference) | $3,750,000.00 (1.5x preference) | $1,250,000.00        |
>
> **$40M sale:** the new money converts to common under both sheets, so no preference is paid.
>
> |               | Sheet 1        | Sheet 2        | Sheet 2 less sheet 1 |
> | ------------- | -------------- | -------------- | -------------------- |
> | Founders      | $29,414,141.41 | $29,578,926.52 | $164,785.11          |
> | Team          | $1,696,969.70  | $1,706,476.53  | $9,506.83            |
> | Unissued pool | $0.00          | $0.00          | $0.00                |
> | New money     | $8,888,888.89  | $8,714,596.95  | -$174,291.94         |
>
> At $40M the founders' payout is higher under sheet 2 even though their ownership is lower. That follows from your instruction that the unissued pool gets nothing: sheet 2's larger pool takes no part in the sale. Any pool shares granted and exercised before a sale would be paid as common and change these figures.
>
> ## Control terms
>
> | Term                                                           | Sheet 1                                                       | Sheet 2                                                                         |
> | -------------------------------------------------------------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------- |
> | Board                                                          | "one director designated by the Investors, two by the Common" | "two directors designated by the Investors, two by the Common, one independent" |
> | Protective provisions, drag-along, information rights, no-shop | not given                                                     | not given                                                                       |
>
> The board terms are quoted, not weighed; no figure above reflects them. Sheet 2 does not say, in what you quoted, who chooses the independent director.
>
> ## Flag
>
> - **`pool_in_pre_money_lowers_price` (both sheets):** each sheet makes its new pool inside the pre-money, so the price and effective pre-money fall below the headline.
>
> ## Assumptions
>
> - **Pool clause reading (mine, unverified):** I read "included in the pre-money valuation" as the pool being made before the money, and "available" as unissued shares. Your existing 500,000 unissued shares count toward each target.
> - **Pool at a sale:** left out, per your answer.
> - **Preference:** it is owed on the amount invested, and the new money converts only when that pays it strictly more (unverified).
> - **Exit amount:** it is what shareholders share, with no debt, fees or escrow taken out first (unverified).
> - **Shares:** they are exact fractions; a real cap table rounds to whole shares, which can move a figure by a share or a cent.
> - **Not modelled:** dividends, anti-dilution, redemption, pay-to-play and warrants.
>
> ## Questions for the lawyer
>
> 1. Does each sheet's pool percent count only unissued shares, and is the pool made inside the pre-money in the way read here?
> 2. Does sheet 2's 1.5x preference apply in every sale or only some, and does it sit with any dividend or other term that adds to it?
> 3. Under sheet 2's board, who nominates and approves the independent director, and what happens if the two sides do not agree?
> 4. Under each board, which decisions need the investor directors' consent, and what does each sheet's wording let the investors do?
> 5. What do the sheets say on protective provisions, drag-along, information rights and the no-shop?
>
> ## Needs from the founder
>
> - [each sheet's protective provisions, drag-along, information rights and no-shop, word for word]
> - [the price per share each sheet states, if any, to check against the computed prices]
>
> Have a lawyer who works on startup and venture financings review both sheets before you sign either; this is not legal, tax or investment advice.
