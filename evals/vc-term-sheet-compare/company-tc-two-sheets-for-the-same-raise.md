# Eval 1: Company TC, two sheets for the same raise, set beside the first

A test prompt for the `vc-term-sheet-compare` skill. The company is made up. "Expected answer" states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected
answer" is pasted from what `equity_calculator term_sheet_compare` printed for these inputs; none is typed by hand. A
run passes when it makes the one tool call below (field order free, money and percents as strings), shows the two
sheets side by side with the difference column as printed, quotes the board terms without weighing them, never says
which sheet to sign or ranks them, and computes nothing in its own text.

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
