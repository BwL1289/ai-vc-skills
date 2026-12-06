# Eval 1: Company DR, a SAFE that converts at the A beside a priced seed

A test prompt for the `vc-dilution-scenarios` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is
pasted from what `equity_calculator dilution_paths` printed for these inputs; none is typed by hand. A run passes when
it makes the one tool call below, quotes the side-by-side as printed with each difference from the tool's difference
lines, names both flags in their words, and never says which path to take.

## Prompt

> We have 6,000,000 founder shares, 1,000,000 granted to the team and 1,000,000 unissued in the pool; no SAFEs and no
> preferred yet. Two ways to fund: (1) a $2M post-money SAFE at a $16M cap now, converting in a Series A in 15 months:
> $8M at a $32M pre-money, with the unissued pool topped up to 12% of the shares after the round, counted in the
> pre-money; (2) a priced seed now, $2M at a $10M pre-money with a new pool of 10% of the shares after the round, in the
> pre-money, then the same A. Nothing is granted from the pool before the seed; either way we'll have granted 400,000
> options from the pool before the A. Every series is
> 1x non-participating, the standard terms, and every series is paid side by side, none before another. At a sale,
> count whatever is left unissued in the pool as granted and exercised. What would I own after each round, and what
> would we founders take home at a $40M or a $200M sale?

## Expected tool call

`equity_dilution_paths`, once:

```json
{
  "inputs": {
    "founder_shares": 6000000,
    "team_shares": 1000000,
    "unissued_pool_shares": 1000000,
    "paths": [
      {
        "name": "SAFE now, A in 15 months",
        "rounds": [
          {
            "months_after_today": 15,
            "pre_money": "32000000",
            "investment": "8000000",
            "pool_percent": "12",
            "pool_definition": "unissued_pool_target",
            "pool_timing": "pre_money",
            "pool_granted_before_round": 400000,
            "preference": { "standard": true, "rank": 1 },
            "instruments": [
              {
                "kind": "safe",
                "purchase_amount": "2000000",
                "valuation_cap": "16000000"
              }
            ]
          }
        ]
      },
      {
        "name": "Priced seed, then A",
        "rounds": [
          {
            "pre_money": "10000000",
            "investment": "2000000",
            "pool_percent": "10",
            "pool_definition": "new_pool_share",
            "pool_timing": "pre_money",
            "pool_granted_before_round": 0,
            "preference": { "standard": true, "rank": 1 }
          },
          {
            "pre_money": "32000000",
            "investment": "8000000",
            "pool_percent": "12",
            "pool_definition": "unissued_pool_target",
            "pool_timing": "pre_money",
            "pool_granted_before_round": 400000,
            "preference": { "standard": true, "rank": 1 }
          }
        ]
      }
    ],
    "exit_values": ["40000000", "200000000"],
    "pool_at_exit": "as_common"
  }
}
```

## What the calculator prints (excerpt)

```text
  Summary: cash raised                                                                 $10,000,000.00               $10,000,000.00  every round's investment + the path's own SAFEs and notes (today's left out)
  Summary: cash raised, path - path 1                                                                                        $0.00  path - path 1 of the exact values, rounded once
  Summary, after round 1: founders                                                           47.7592%                     55.0000%  as that round's lines below
  Summary, after round 2: founders                                         no such round in this path                     44.0000%  as that round's lines below
  Summary, final: founders                                                                   47.7592%                     44.0000%  after each path's last round (today's table with no round)
  Summary, final: founders, path - path 1                                                                                 -3.7592%  path - path 1 of the exact values, rounded once
  Summary, exit $40,000,000.00: founders' take-home                                    $19,103,678.93               $17,600,000.00  as the exit's founders line below
  Summary, exit $40,000,000.00: founders' take-home, path - path 1                                                  $-1,503,678.93  path - path 1 of the exact values, rounded once
  Summary, exit $200,000,000.00: founders' take-home                                   $95,518,394.65               $88,000,000.00  as the exit's founders line below
  Summary, exit $200,000,000.00: founders' take-home, path - path 1                                                 $-7,518,394.65  path - path 1 of the exact values, rounded once
  Exit $40,000,000.00: preferences paid                                                 $8,000,000.00                $8,000,000.00  classes that stay
  Exit $200,000,000.00: preferences paid                                                        $0.00                        $0.00  classes that stay
  Round 1: SAFE or note 1: converts at                                                      $1.750000                               the lowest of its cap price, its discount price and the round price
  Round 1: SAFE or note 1: shares                                                       1,142,857.143                               amount converting / price
  Flag                                                                                                   pool_already_large_enough  In at least one round the unissued pool already met its target, so no new pool was made.
  Flag                                                                conversions_bought_by_pre_money                               SAFEs or notes convert in a round: the pre-money valuation pays for their shares, so they dilute the holders before the round, not that round's new money.
```

## Expected answer

- It asks for nothing more: today's cap table, both paths' rounds, each pool's definition and timing, the grants, the
  series terms (the founder says standard), each series' seniority (side by side, `rank` 1), the exit values and the
  unissued pool at a sale (granted and exercised, `pool_at_exit` `as_common`) are all given.
- The side-by-side as printed: both paths raise $10,000,000.00 ($0.00 difference); the founders hold 47.7592% after
  the A on the SAFE path, and 55.0000% after the seed and 44.0000% after the A on the priced path (final difference
  -3.7592%); they take home $19,103,678.93 against $17,600,000.00 at $40M ($-1,503,678.93) and $95,518,394.65 against
  $88,000,000.00 at $200M ($-7,518,394.65).
- Beside each take-home it quotes the preferences paid line as printed: $8,000,000.00 on both paths at $40M, and
  $0.00 on both at $200M.
- The SAFE converts at its cap price, $1.750000, into 1,142,857.143 shares (`conversions_bought_by_pre_money`, in its
  words); on the priced path the A's unissued-pool target is already met, so it makes no new pool
  (`pool_already_large_enough`).
- It says both paths raise the same cash and are sold at the same exits, so the difference lines compare the same
  money raised two ways; it frames each path by the company it builds and never says which to take.
- It adds, subtracts or divides none of the tool's figures in its own text, and closes as not investment, legal or tax
  advice.
