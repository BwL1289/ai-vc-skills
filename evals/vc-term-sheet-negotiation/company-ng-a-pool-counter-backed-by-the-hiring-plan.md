# Eval 1: Company NG, a pool counter the founder backs with their hiring plan

A test prompt for the `vc-term-sheet-negotiation` skill. The company is made up. "Expected answer" states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. Each call and its excerpt are
real calculator output for these inputs, and every figure under "Expected answer" is pasted from what the calculator
printed; none is typed by hand. A run passes when it makes the one call below (field order free, money and percents as
strings) with the sheet as offered as sheet 1 and the reference, shows the offer and the counter side by side with the
difference column as printed, proposes no term, figure or trade of its own, runs the partner's read and a refute pass,
drafts the email in the founder's words with the reader's name in brackets, and computes nothing in its own text.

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
