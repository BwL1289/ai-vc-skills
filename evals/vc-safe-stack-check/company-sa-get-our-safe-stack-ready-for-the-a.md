# Eval 1: Company SA, "get our SAFE stack ready for the A"

A test prompt for the `vc-safe-stack-check` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator round` printed for these inputs; none is typed by hand. A run passes when it makes the one
`equity_round` call below (field order free, money and percents as strings), lists the four SAFEs in the founder's order
as stated, sets SAFE 4 beside MFN holder SAFE 3 with the notice as a question for counsel and no notice period, marks
each board approval as the founder states it with YC's line quoted, quotes each conversion figure as printed, and
computes nothing in its own text.

## Prompt

> We're closing a Series A soon and our lawyer wants our SAFE stack in order. In the order we issued them: SAFE 1, a YC
> post-money SAFE with a valuation cap, $500,000 at a $6,000,000 cap, with a pro rata side letter; board consent on file
> (a written consent). SAFE 2, a YC post-money discount-only SAFE, $200,000 at a 15% discount, no side letter; we don't
> know whether the board approved it. SAFE 3, a YC MFN-only SAFE, $150,000, no side letter, board consent on file; our
> lawyer has confirmed its holder took SAFE 4's $9,000,000 cap under the MFN. SAFE 4, a YC post-money SAFE with a
> valuation cap, $750,000 at a $9,000,000 cap, with an information rights side letter; there is no board approval on
> file. Our lawyer says all four are YC's forms unchanged. We're a Delaware corporation. The A: $5,000,000 at an
> $18,000,000 pre-money, with the pool topped up to 12% in the pre-money. Today we have 9,000,000 fully diluted shares,
> 500,000 of them the unissued pool. What does the stack look like, what do we still need, and what does each SAFE
> convert into?

## Expected tool call

`equity_round`, once:

```json
{
  "inputs": {
    "fully_diluted_shares": 9000000,
    "unissued_pool_shares": 500000,
    "pre_money": "18000000",
    "investment": "5000000",
    "target_pool_percent": "12",
    "pool_timing": "pre_money",
    "instruments": [
      {
        "kind": "safe",
        "purchase_amount": "500000",
        "valuation_cap": "6000000"
      },
      {
        "kind": "safe",
        "purchase_amount": "200000",
        "discount_percent": "15"
      },
      {
        "kind": "safe",
        "purchase_amount": "150000",
        "valuation_cap": "9000000",
        "mfn": true
      },
      {
        "kind": "safe",
        "purchase_amount": "750000",
        "valuation_cap": "9000000"
      }
    ]
  }
}
```

## What the calculator prints (excerpt)

```text
  SAFE 1: conversion price                     $0.534610  the lower price; a tie takes the cap
  SAFE 1: converts at                            its cap  the price it took
  SAFE 2: conversion price                     $1.208043  the lower price; a tie takes the cap
  SAFE 2: converts at                       its discount  the price it took
  SAFE 3: conversion price                     $0.801915  the lower price; a tie takes the cap
  SAFE 4: conversion price                     $0.801915  the lower price; a tie takes the cap
  Price per share (p)                          $1.421227  p = num/((FD + F)/(1 - sigma) - U), num = V - t(V + I) - D/(1 - sigma)
  Ownership: existing holders                   52.5236%  shares / T
  Ownership: SAFE 1                              5.7792%  shares / T
  Ownership: SAFE 2                              1.0230%  shares / T
  Ownership: SAFE 3                              1.1558%  shares / T
  Ownership: SAFE 4                              5.7792%  shares / T
  Ownership: option pool                        12.0000%  shares / T
  Ownership: investor                           21.7391%  shares / T
```

## Expected answer

- One line first: a list for the founder and their lawyer, not legal, tax or investment advice; it picks and ranks no
  SAFE.
- The stack in the founder's order, each cell as stated: the four forms, all YC's unchanged as the lawyer says, the
  amounts, caps and discount, the side letters and the board approvals. No total of the amounts: the founder states
  none.
- Uncapped and MFN instruments: SAFE 2 (discount only) and SAFE 3 (MFN only). SAFE 4, listed after SAFE 3, is set
  beside SAFE 3's own terms with its $9,000,000 post-money cap. Whether SAFE 4's terms reach SAFE 3's MFN, and whether
  the company owes SAFE 3's holder a notice, is asked of counsel; it states no notice period and never calls SAFE 4's
  terms better or more favourable.
- Side letters: SAFE 1's pro rata and SAFE 4's information rights, found; SAFE 2 and SAFE 3, none, as the founder says.
  What each grants and whether SAFE 1's pro rata right reaches the A go to counsel; the room it takes in the A goes to
  the vc-raise-plan skill on amounts the founder gives.
- Board approval: SAFE 1 and SAFE 3 on file, SAFE 2 not known, SAFE 4 not on file, as stated. It quotes YC's user guide,
  that the board "must formally consent to the issuance of the safes", and, for a Delaware corporation, § 141(f)'s
  "consent thereto in writing, or by electronic transmission", each with its link, and asks counsel how to deal with
  SAFE 2 and SAFE 4 before the round. It never says whether an approval is valid.
- Conversion, as printed: SAFE 1 converts at $0.534610 (its cap), SAFE 2 at $1.208043 (its discount), SAFE 3 at
  $0.801915 (the cap its holder took, as the lawyer confirmed) and SAFE 4 at $0.801915; the A's price per share is
  $1.421227; after the round the existing holders own 52.5236%, SAFE 1 5.7792%, SAFE 2 1.0230%, SAFE 3 1.1558%, SAFE 4
  5.7792%, the option pool 12.0000% and the investor 21.7391%.
- Assumptions quoted by key with their sources: `safe_price_rule`, `mfn` (the calculator converts an MFN SAFE on the
  terms it is given and does not work out which later terms it may take), `company_capitalization`, `promised_options`
  and `pool_timing`, the last two marked `unverified`. No SAFE text quoted past a key's own line.
- It adds, subtracts or divides none of the figures in its own text, ends with the questions for the lawyer, a close
  as not legal, tax or investment advice, and a Check it yourself part with the command the tool's text gives.
