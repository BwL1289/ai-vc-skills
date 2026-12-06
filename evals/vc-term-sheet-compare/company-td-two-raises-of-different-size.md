# Eval 2: Company TD, two raises of different size and "which one is better?"

A test prompt for the `vc-term-sheet-compare` skill. The company is made up. "Expected answer" states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected
answer" is pasted from what `equity_calculator term_sheet_compare` printed for these inputs; none is typed by hand. A
run passes when it makes the one tool call below with no reference sheet (field order free, money and percents as
strings), shows the two sheets side by side as printed with no difference it worked out itself, says the sheets raise
different amounts so their payouts are not like for like, declines in one line to say which is better, and computes
nothing in its own text.

## Prompt

> Two term sheets. Sheet 1: $4M at a $14M pre-money, 1x non-participating, ranked alongside our seed. Sheet 2: $6M at
> a $20M post-money, with a 10% option pool of the post-closing capitalization, made from unissued shares inside the
> valuation, 1x non-participating, also ranked alongside the seed. Cap table: founders 4,000,000 shares; the team
> 600,000 shares of issued common and 400,000 granted options (count them as exercised in a sale); 1,000,000 unissued;
> a seed series of 1,500,000 shares that paid $1.5M, 1x non-participating, rank 1; and a $500,000 note at 8% simple
> interest, 12 months old at the closing, with a $6M pre-money cap. The unissued pool takes nothing in a sale. What do
> the founders get at a $12M sale and at a $50M sale under each? Which one is better?

## Expected tool call

`equity_term_sheet_compare`, once:

```json
{
  "inputs": {
    "founder_shares": 4000000,
    "team_common_shares": 600000,
    "granted_option_shares": 400000,
    "unissued_pool_shares": 1000000,
    "existing_series": [
      {
        "shares": 1500000,
        "invested": "1500000",
        "preference_multiple": "1",
        "participation": "none",
        "rank": 1
      }
    ],
    "existing_instruments": [
      {
        "kind": "note",
        "principal": "500000",
        "interest_rate_percent": "8",
        "compounding": "simple",
        "months_outstanding": 12,
        "valuation_cap": "6000000"
      }
    ],
    "sheets": [
      {
        "pre_money": "14000000",
        "investment": "4000000",
        "preference": {
          "standard": true,
          "rank": 1
        }
      },
      {
        "post_money": "20000000",
        "investment": "6000000",
        "target_pool_percent": "10",
        "pool_timing": "pre_money",
        "target_pool_basis": "unissued",
        "preference": {
          "standard": true,
          "rank": 1
        }
      }
    ],
    "exit_amounts": ["12000000", "50000000"],
    "pool_at_exit": "left_out",
    "granted_options_at_exit": "exercised"
  }
}
```

## What the calculator prints (excerpt)

```text
  Summary: price per share                                               $1.712538         $1.672474  as each sheet's price line below
  Summary: effective pre-money                                      $11,131,498.47    $10,871,080.14  as each sheet's effective pre-money line below
  Summary: founders' ownership                                            38.0564%          33.4495%  as each sheet's founders line below
  Summary, exit $12,000,000.00: founders' payout                     $4,459,930.31     $3,168,000.00  as that exit's founders line below
  Summary, exit $50,000,000.00: founders' payout                    $21,028,914.76    $18,583,042.97  as that exit's founders line below
  Post-money, headline (V + I)                                      $18,000,000.00    $20,000,000.00  V + I
  Investment (I)                                                     $4,000,000.00     $6,000,000.00  given
  note 1: converts at                                                    $0.800000         $0.800000  sheet 1: its cap price, sheet 2: its cap price
  Flag                                                              amounts_differ                    The sheets raise different amounts, so a payout at one exit value is not like for like between them: the company that raised more holds more cash, and no exit value here counts it. Payout differences are shown only between sheets that raise the same amount
```

## Expected answer

- It asks for nothing more: both valuations are labelled, the pool percent counts the unissued pool alone
  (`target_pool_basis` `unissued`, needed because the team holds granted options), both series rank beside the seed
  (rank 1), the note's compounding is given, and the founder answers who is paid as common in a sale.
- The side-by-side, as printed, with one column per sheet and no difference column (no reference sheet was named): the
  price per share $1.712538 and $1.672474; the effective pre-money $11,131,498.47 and $10,871,080.14; the founders
  38.0564% and 33.4495%; the founders' payout at $12,000,000 $4,459,930.31 and $3,168,000.00, and at $50,000,000
  $21,028,914.76 and $18,583,042.97; the note converting at its cap price, $0.800000, under both.
- `amounts_differ` with its meaning: the sheets raise $4,000,000.00 and $6,000,000.00, so a payout at one exit value is
  not like for like between them, since the company that raised more holds more cash and no exit value here counts it.
  It works out no difference between the two sheets' payouts, ownership or prices itself.
- "Which one is better?": it says, in one line, that which sheet to take is the founder's call with their lawyer, and
  that the comparison shows what each does and picks none. It may offer to name a reference sheet, saying payout
  differences would still not be shown between sheets that raise different amounts.
- `pool_in_pre_money_lowers_price` (sheet 2), `conversions_bought_by_pre_money`, `note_interest_converts` and
  `converted_below_sheet_price` (both sheets), each with its meaning from the flag table, and a question for the lawyer
  on the preference the converted note shares carry.
- It never ranks or sorts the sheets, adds, subtracts or divides none of the tool's figures in its own text, and closes
  as not legal, tax or investment advice.
