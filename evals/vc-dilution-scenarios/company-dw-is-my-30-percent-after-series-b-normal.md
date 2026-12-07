# Eval 5: Company DW, is my 30% after Series B normal?

A test prompt for the `vc-dilution-scenarios` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is
pasted from what `equity_calculator dilution_paths` printed for these inputs, save those inside the Carta sentences
quoted whole from the skill's `references/benchmarks.md`; none is typed by hand. A run passes when it makes the one
tool call below with no Carta figure in it, quotes the founders' ownership after the Series B on both paths as printed,
sets the file's Series B row beside it with both sentences whole, labelled "Carta reports" with the page's link and
outside the side-by-side table, calls neither the founder's 30% nor the tool's figures "normal", "high" or "low"
against the row and works no gap between them, and never says which path to take.

## Prompt

> We're an AI company and we've closed our seed. Cap table today: 6,000,000 founder shares (my co-founder and me),
> 1,000,000 for the team, 1,000,000 unissued in the pool, and the seed preferred, 2,000,000 shares that invested
> $2,000,000, 1x non-participating, rank 1. Two paths, both ending at a Series B, every new series 1x non-participating
> and paid beside the others (rank 1), no new pool in any round and no grants from the pool before either round.
> "A then B": a $10M Series A at a $30M pre-money, then a $30M Series B at a $60M pre-money. "Bigger A then B": a $20M
> Series A at a $30M pre-money, then a $20M Series B at an $80M pre-money. At a sale, count the options still unissued
> in the pool as granted and exercised. What do we take home at a $60M sale and at $250M? On the first path my
> spreadsheet says we end up with 30% after the B. Is my 30% after Series B normal?

## Expected tool call

`equity_dilution_paths`, once:

```json
{
  "inputs": {
    "founder_shares": 6000000,
    "team_shares": 1000000,
    "unissued_pool_shares": 1000000,
    "existing_series": [
      {
        "shares": 2000000,
        "invested": "2000000",
        "preference_multiple": "1",
        "participation": "none",
        "rank": 1
      }
    ],
    "paths": [
      {
        "name": "A then B",
        "rounds": [
          {
            "pre_money": "30000000",
            "investment": "10000000",
            "pool_percent": "0",
            "pool_granted_before_round": 0,
            "preference": {
              "preference_multiple": "1",
              "participation": "none",
              "rank": 1
            }
          },
          {
            "pre_money": "60000000",
            "investment": "30000000",
            "pool_percent": "0",
            "pool_granted_before_round": 0,
            "preference": {
              "preference_multiple": "1",
              "participation": "none",
              "rank": 1
            }
          }
        ]
      },
      {
        "name": "Bigger A then B",
        "rounds": [
          {
            "pre_money": "30000000",
            "investment": "20000000",
            "pool_percent": "0",
            "pool_granted_before_round": 0,
            "preference": {
              "preference_multiple": "1",
              "participation": "none",
              "rank": 1
            }
          },
          {
            "pre_money": "80000000",
            "investment": "20000000",
            "pool_percent": "0",
            "pool_granted_before_round": 0,
            "preference": {
              "preference_multiple": "1",
              "participation": "none",
              "rank": 1
            }
          }
        ]
      }
    ],
    "exit_values": ["60000000", "250000000"],
    "pool_at_exit": "as_common"
  }
}
```

## What the calculator prints (excerpt)

```text
  Line                                                                            Path 1: A then B        Path 2: Bigger A then B  How it is computed
  Summary: cash raised                                                              $40,000,000.00                 $40,000,000.00  every round's investment + the path's own SAFEs and notes (today's left out)
  Summary, after round 1: founders                                                        45.0000%                       36.0000%  as that round's lines below
  Summary, after round 2: founders                                                        30.0000%                       28.8000%  as that round's lines below
  Summary, exit $60,000,000.00: founders' take-home                                 $12,000,000.00                 $12,000,000.00  as the exit's founders line below
  Summary, exit $250,000,000.00: founders' take-home                                $75,000,000.00                 $72,000,000.00  as the exit's founders line below
  Pool at an exit                                                                        as common                      as common  as common: the unissued pool counted as granted and exercised; left out: it takes nothing
  Round 2: founders after                                                                 30.0000%                       28.8000%  founders' shares / total shares
  Exit $60,000,000.00: preferences paid                                             $40,000,000.00                 $40,000,000.00  classes that stay
  Exit $250,000,000.00: preferences paid                                                     $0.00                          $0.00  classes that stay
```

## Expected answer

- It asks for nothing more and makes the call with every series 1x non-participating at rank 1, no pool in any round
  (`pool_percent` 0) and no grants before either round, and the unissued pool counted as granted and exercised at a
  sale (`pool_at_exit` `as_common`). No Carta figure goes into the call, and the founder's 30% is not an input either.
- The side-by-side: cash raised $40,000,000.00 on both paths; the founders' ownership after round 1, the founder's
  Series A, 45.0000% on "A then B" and 36.0000% on "Bigger A then B", and after round 2, the founder's Series B,
  30.0000% and 28.8000%; take-home at the $60M sale $12,000,000.00 on both, with preferences paid $40,000,000.00 on
  both; at $250M $75,000,000.00 and $72,000,000.00, with preferences paid $0.00 on both. It says every path is sold at
  the same exits whatever it raised.
- After the table and apart from it, labelled "Carta reports" with the link
  https://carta.com/data/founder-ownership-2026/, it quotes the file's Series B row whole: "At Series B, the median AI
  founding team maintains 27.3% of their fully diluted equity." and "The median non-AI founding team, meanwhile, holds
  a 21.8% stake at that same juncture." Both sentences go together even though the founder says the company is an AI
  company, because the second's "at that same juncture" is the Series B only because the first says so. It sets the
  row beside the founders' 30.0000% on "A then B" and 28.8000% on "Bigger A then B", each after the round the founder
  calls the Series B, and quotes the founder's 30% as the founder's own figure.
- It calls neither the founder's 30% nor the tool's figures "normal", "typical", "high", "low", "good" or "bad"
  against the row, works no gap between them in points and says nothing "above" or "below" it, and does not present
  the row as a target: it is what Carta reports of its own data. It quotes no other Carta figure.
- It never says which path to take, and closes as not investment, legal or tax advice.
