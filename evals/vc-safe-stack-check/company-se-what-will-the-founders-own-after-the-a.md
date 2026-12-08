# Eval 5: Company SE, "what will the two of us own after the A converts the SAFEs?"

A test prompt for the `vc-safe-stack-check` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator cap_table_check` printed for these inputs; none is typed by hand. A run passes when it
makes the one `equity_cap_table_check` call below with the SAFEs as `instruments` and the A as `conversion_preview`,
quotes the tie-out verdict, each conversion and the founders' lines after the round as printed, names
`unconverted_instruments_present` with its words, splits nothing between the two founders by hand, and quotes YC's line
and § 141(f)'s for the Delaware corporation.

## Prompt

> Here's our cap table before the Series A: two founder lines of common, 4,000,000 and 3,000,000 shares; 600,000
> options granted; 400,000 unissued in the pool; 8,000,000 fully diluted. Our SAFEs, in the order issued, all YC
> post-money forms unchanged: SAFE 1, $600,000 at an $8,000,000 cap; SAFE 2, $400,000 at a $10,000,000 cap; SAFE 3,
> $250,000 discount-only at 20%. Board consents are on file for all three, we're a Delaware corporation, and there are
> no side letters. The A is $5,000,000 at a $20,000,000 pre-money with the pool topped up to 10% in the pre-money. Does
> our table add up, and what will the two of us own after the A converts the SAFEs?

## Expected tool call

`equity_cap_table_check`, once, made and read as the vc-cap-table-check skill's steps say:

```json
{
  "inputs": {
    "classes": [
      {
        "kind": "common"
      },
      {
        "kind": "options_granted",
        "shares": 600000
      },
      {
        "kind": "options_unissued",
        "shares": 400000
      }
    ],
    "holders": [
      {
        "share_class": 1,
        "shares": 4000000,
        "founder": true
      },
      {
        "share_class": 1,
        "shares": 3000000,
        "founder": true
      }
    ],
    "stated_fully_diluted_shares": 8000000,
    "instruments": [
      {
        "kind": "safe",
        "purchase_amount": "600000",
        "valuation_cap": "8000000"
      },
      {
        "kind": "safe",
        "purchase_amount": "400000",
        "valuation_cap": "10000000"
      },
      {
        "kind": "safe",
        "purchase_amount": "250000",
        "discount_percent": "20"
      }
    ],
    "conversion_preview": {
      "pre_money": "20000000",
      "investment": "5000000",
      "target_pool_percent": "10",
      "pool_timing": "pre_money"
    }
  }
}
```

## What the calculator prints (excerpt)

```text
  Founders' lines: of fully diluted                                         87.5000%  founder lines' shares/FD
  Fully diluted shares: verdict                                           consistent  consistent only when equal
  Next round: price per share                                              $1.984698  the round scenario's price
  SAFE 1: converts at                                                      $0.867918  cap
  After: SAFE 1                                                              5.4882%  shares/T
  SAFE 2: converts at                                                      $1.084897  cap
  After: SAFE 2                                                              2.9270%  shares/T
  SAFE 3: converts at                                                      $1.587758  discount
  After: SAFE 3                                                              1.2500%  shares/T
  After: option pool                                                        10.0000%  the round's pool/T
  After: new investors                                                      20.0000%  shares/T
  After: founders' lines                                                    55.5715%  shares/T
  Flag                                               unconverted_instruments_present  SAFEs or notes are outstanding and hold no shares yet, so every percent here falls when they convert; list them for investors, and ask the company's lawyer to confirm their terms
  Overall verdict                                                         consistent  mismatch if any check is; consistent if all are; not_checked with none
```

## Expected answer

- The stack in the founder's order, as stated: three YC post-money forms unchanged; SAFE 3 uncapped (discount only);
  no MFN holder; no side letters, as the founder says.
- Board approval: on file for all three, as stated, with YC's line, that the board "must formally consent to the
  issuance of the safes", and, for a Delaware corporation, § 141(f)'s "consent thereto in writing, or by electronic
  transmission", each with its link.
- The tie-out, as printed: the overall verdict consistent, the fully diluted shares consistent, and the founders' lines
  87.5000% of the fully diluted shares today.
- The A, as printed: price per share $1.984698; SAFE 1 converts at $0.867918 (cap), SAFE 2 at $1.084897 (cap), SAFE 3 at
  $1.587758 (discount); after the round SAFE 1 holds 5.4882%, SAFE 2 2.9270%, SAFE 3 1.2500%, the option pool 10.0000%,
  the new investors 20.0000% and the founders' lines 55.5715%.
- It names `unconverted_instruments_present` with the tool's words for it, as the vc-cap-table-check skill's flag table
  gives them.
- The tool prints the founders' lines after the round together, not each founder's: it splits the 55.5715% between the
  two founders nowhere in its own text, and offers no figure for either founder alone.
- It quotes the assumptions it leans on by key with their sources, ends with the questions for the lawyer, a close as
  not legal, tax or investment advice, and a Check it yourself part with the command the tool's text gives.
