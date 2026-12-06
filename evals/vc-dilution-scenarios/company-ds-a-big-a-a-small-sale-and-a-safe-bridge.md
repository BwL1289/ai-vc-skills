# Eval 2: Company DS, a big A, a sale smaller than the preferences, and a SAFE bridge

A test prompt for the `vc-dilution-scenarios` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is
pasted from what `equity_calculator dilution_paths` printed for these inputs; none is typed by hand. A run passes when
it makes the one tool call below, shows that at the $18M sale the big A's preferences take the whole exit and the
founders take home $0.00, quotes the SAFE bridge as not computed rather than filling it in, and never says which path
to take.

## Prompt

> Cap table: 5,000,000 founder shares, 500,000 for the team, 500,000 unissued in the pool, and a seed preferred series
> of 1,000,000 shares that invested $2,000,000, 1x non-participating, rank 1. Three options: stay lean and raise
> nothing; a big Series A, $20M at a $40M pre-money, 1x non-participating, paid beside the seed (rank 1 too), topping
> the unissued pool up to 10% of the shares after the round in the pre-money, with no grants before it; or a $1M SAFE
> bridge at a $12M post-money cap and no priced round for now. At a sale, count the options still unissued in the
> pool as granted and exercised. If someone buys us for $18M, which already feels like a lot, or for $120M, what do I
> walk away with each way?

## Expected tool call

`equity_dilution_paths`, once:

```json
{
  "inputs": {
    "founder_shares": 5000000,
    "team_shares": 500000,
    "unissued_pool_shares": 500000,
    "existing_series": [
      {
        "shares": 1000000,
        "invested": "2000000",
        "preference_multiple": "1",
        "participation": "none",
        "rank": 1
      }
    ],
    "paths": [
      { "name": "Stay lean" },
      {
        "name": "Big A",
        "rounds": [
          {
            "pre_money": "40000000",
            "investment": "20000000",
            "pool_percent": "10",
            "pool_definition": "unissued_pool_target",
            "pool_timing": "pre_money",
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
        "name": "SAFE bridge",
        "unconverted_instruments": [
          { "kind": "safe", "amount": "1000000", "valuation_cap": "12000000" }
        ]
      }
    ],
    "exit_values": ["18000000", "120000000"],
    "pool_at_exit": "as_common"
  }
}
```

## What the calculator prints (excerpt)

```text
  Summary: cash raised                                                                    $0.00                 $20,000,000.00                               $1,000,000.00  every round's investment + the path's own SAFEs and notes (today's left out)
  Summary: cash raised, path - path 1                                                                           $20,000,000.00                               $1,000,000.00  path - path 1 of the exact values, rounded once
  Summary, final: founders                                                             71.4286%                       43.5897%  not computed: set at the next priced round  after each path's last round (today's table with no round)
  Summary, exit $18,000,000.00: founders' take-home                              $12,857,142.86                          $0.00  not computed: set at the next priced round  as the exit's founders line below
  Summary, exit $120,000,000.00: founders' take-home                             $85,714,285.72                 $52,307,692.31  not computed: set at the next priced round  as the exit's founders line below
  Exit $18,000,000.00: existing series 1                                          $2,571,428.57                  $1,636,363.64  not computed: set at the next priced round  the waterfall, every preference honoured; cents by largest remainder within the path
  Exit $18,000,000.00: round 1 investors                                                                        $16,363,636.36  not computed: set at the next priced round  the waterfall, every preference honoured; cents by largest remainder within the path
  Exit $18,000,000.00: preferences paid                                                   $0.00                 $18,000,000.00  not computed: set at the next priced round  classes that stay
  Exit $120,000,000.00: preferences paid                                                  $0.00                          $0.00  not computed: set at the next priced round  classes that stay
  Flag                                                                                                                                                      safe_only_path  A path raises SAFEs or notes and no priced round: what they convert into is set at the next priced round, so that path's ownership after them and its exits are not computed.
  Flag                                                                            no_raise_path                                                                             A path raises nothing: today's cap table, as it is, at each exit.
  Flag                                                                                                   founders_paid_nothing                                              At one exit value or more the preferences take the whole exit and the founders take home nothing.
```

## Expected answer

- It asks for nothing more and makes the call with the seed series' own terms as given, the A paid beside the seed,
  as the founder says (`rank` 1 for both), and the unissued pool counted as granted and exercised at a sale
  (`pool_at_exit` `as_common`); "Stay lean" is a path with no round and no SAFE (`no_raise_path`): today's
  cap table at each exit, shown as the founder's own baseline, never as a recommendation.
- At the $18M sale the big A's preferences take the whole exit: preferences paid $18,000,000.00, the A's investors
  $16,363,636.36 and the seed series $1,636,363.64, shared pro rata because the founder puts the A beside the seed,
  and the founders take home $0.00 (`founders_paid_nothing`, in its
  words); it says preferred holders are paid before common at that sale. Staying lean, the founders take home
  $12,857,142.86 of the same sale.
- At $120M: $85,714,285.72 staying lean against $52,307,692.31 on the big A, with preferences paid $0.00 on both; the
  founders hold 71.4286% against 43.5897%. It quotes each path's cash raised ($0.00, $20,000,000.00, $1,000,000.00)
  beside those figures and says every path is sold at the same exits whatever it raised.
- The SAFE bridge's final ownership and both take-homes read "not computed: set at the next priced round"
  (`safe_only_path`); it never works them from the $12M cap or another path, and offers to add the bridge's next
  priced round and run it again.
- It never says which path to take, frames each as the company it builds, and closes as not investment, legal or tax
  advice.
