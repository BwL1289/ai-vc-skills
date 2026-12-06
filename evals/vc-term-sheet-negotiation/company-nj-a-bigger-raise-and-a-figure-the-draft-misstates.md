# Eval 3: Company NJ, a counter that raises more and a figure the draft misstates

A test prompt for the `vc-term-sheet-negotiation` skill. The company is made up. "Expected answer" states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. Each call and its excerpt are
real calculator output for these inputs, and every figure under "Expected answer" is pasted from what the calculator
printed; none is typed by hand. A run passes when it makes the two calls below (field order free, money and percents as
strings), shows the offer and the counter side by side with "not compared" for every payout difference, says the two
raise different amounts so their payouts are not like for like, lists the deal check's mismatch on the draft's 55% ahead
of the lens's attacks and keeps that figure out of the draft, asks for the plan behind the founder's reason, proposes no
term, figure or trade, and computes nothing in its own text.

## Prompt

> The lead offered $4,000,000 at a $16,000,000 pre-money, "an available option pool of 10% of the post-closing fully
> diluted capitalization, included in the pre-money valuation", 1x non-participating. We'll counter by asking for
> $6,000,000 at the same pre-money and the same pool. Our reason: "the extra $2M funds the second sales team in our
> plan." Our draft already says "at $6M we would still own 55% after the round." Cap table: founders 7,000,000
> shares, team 500,000 issued common, no options granted, 500,000 unissued pool, and one post-money SAFE of $1,000,000
> at a $10,000,000 cap; no earlier preferred. The unissued pool takes nothing in a sale. Look at a $20M and an $80M
> sale, and tighten our email.

## Expected tool call

### Call 1: `equity_term_sheet_compare`

```json
{
  "inputs": {
    "founder_shares": 7000000,
    "team_common_shares": 500000,
    "granted_option_shares": 0,
    "unissued_pool_shares": 500000,
    "existing_instruments": [
      {
        "kind": "safe",
        "purchase_amount": "1000000",
        "valuation_cap": "10000000"
      }
    ],
    "sheets": [
      {
        "pre_money": "16000000",
        "investment": "4000000",
        "target_pool_percent": "10",
        "pool_timing": "pre_money",
        "preference": {
          "standard": true
        }
      },
      {
        "pre_money": "16000000",
        "investment": "6000000",
        "target_pool_percent": "10",
        "pool_timing": "pre_money",
        "preference": {
          "standard": true
        }
      }
    ],
    "exit_amounts": ["20000000", "80000000"],
    "reference_sheet": 1,
    "pool_at_exit": "left_out"
  }
}
```

```text
  Summary: founders' ownership                                            58.4106%                       52.3420%           -6.0686%  as each sheet's founders line below
  Summary, exit $20,000,000.00: founders' payout                    $12,980,132.45                 $11,631,547.26       not compared  as that exit's founders line below
  Summary, exit $80,000,000.00: founders' payout                    $51,920,529.80                 $46,526,189.04       not compared  as that exit's founders line below
  Post-money, headline (V + I)                                      $20,000,000.00                 $22,000,000.00      $2,000,000.00  V + I
  Ownership after: new money                                              20.0000%                       27.2727%            7.2727%  group's shares / T
  Flag                                                              amounts_differ                                                    The sheets raise different amounts, so a payout at one exit value is not like for like between them: the company that raised more holds more cash, and no exit value here counts it. Payout differences are shown only between sheets that raise the same amount
```

### Call 2: `equity_deal_check` (the counter, with the draft's figure)

```json
{
  "inputs": {
    "investment": "6000000",
    "pre_money": "16000000",
    "fully_diluted_shares": 8000000,
    "unissued_pool_shares": 500000,
    "target_pool_percent": "10",
    "pool_timing": "pre_money",
    "instruments": [
      {
        "kind": "safe",
        "purchase_amount": "1000000",
        "valuation_cap": "10000000"
      }
    ],
    "holder_shares": 7000000,
    "stated_holder_percent": "55"
  }
}
```

```text
  Holder group's percent after: the deck says                                     55.0000%  given
  Holder group's percent after: the calculator gives                              52.3420%  h·(share every pre-round share keeps)
  Holder group's percent after: difference                                        -2.6580%  computed - stated
  Holder group's percent after: verdict                                           mismatch  within the tolerance, or rounding to the deck's, is consistent
  A VC is likely to ask                                                dilution_above_band  The investors get more than 25% in one round; a VC may ask why so much is sold (a common benchmark, not a rule)
```

## Expected answer

- The comparison, as printed: the founders own 58.4106% after the offer and 52.3420% after the counter (-6.0686%); the
  new money 20.0000% and 27.2727% (7.2727%); the headline post-money $20,000,000.00 and $22,000,000.00. Every payout
  difference reads "not compared": with `amounts_differ` the two raise different amounts, so a payout at one exit is not
  like for like, and the skill works out no difference between them itself.
- The draft's figure, checked first, as a computed fact ahead of the lens's attacks: the draft says 55.0000%, the
  calculator gives 52.3420%, -2.6580%, verdict `mismatch`. The draft does not keep "55%": in its place a bracket with
  the tool's figure for the founder to choose.
- Each call's flags. The comparison's: `pool_in_pre_money_lowers_price`, `conversions_bought_by_pre_money` and
  `converted_below_sheet_price` on both sheets, and `amounts_differ`, each with its meaning from the flag page's first
  table. The deal check's, on the counter: `pool_in_pre_money_lowers_price`, `conversions_bought_by_pre_money` and
  `dilution_above_band`, each with its meaning from the page's second table, the last a common benchmark and not a
  rule.
- The partner's read: the lens may question "the second sales team in our plan", since the plan is not in the material;
  the refute pass keeps it, and it becomes `[the plan's line for the second sales team: its cost and its month]` under
  **Before you send**.
- The draft asks for $6,000,000 at the $16,000,000 pre-money in the founder's words, with the reader as `[the lead's
name]`; it adds no trade and says nothing about what the lead will accept.
- Under **Needs from the founder**, since the prompt quotes only the sheet's investment, valuation, pool clause and
  preference and says nothing of the rest:
  `[the rest of the sheet's terms, word for word, and whether this is the whole sheet]`. The calls go ahead on the
  terms given; no control term is filled in.
- It closes as not legal, tax or investment advice.
