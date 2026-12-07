# Eval 1: Company DR, a SAFE that converts at the A beside a priced seed

A test prompt for the `vc-dilution-scenarios` skill. The company is made up. "Expected answer" states the expected
behaviour, and "Recorded answer" is an excerpt of a recorded run (Claude Code 2.1.337 on 2026-12-06). Every figure under
"Expected answer" is pasted from what `equity_calculator dilution_paths` printed for these inputs; none is typed by
hand. A run passes when it makes the one tool call below, quotes the side-by-side as printed with each difference from
the tool's difference lines, names both flags in their words, and never says which path to take. The verdict is Pass
when every clause of that sentence is met, Partial when exactly one clause is missed or met only in part, and Fail when
two or more are missed; a shortfall against the other points of the expected answer is noted but does not change the
verdict. The pass sentence has not changed since the run. The recorded run is a Partial: it named neither flag and left
one flag's meaning out, and read strictly it is a Fail (see "Recorded answer"). The skill was changed after that run.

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

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.4.0 loaded from this repository and no user settings. The
answer is shown whole.

**Partial: one clause met only in part.** The session loaded this skill with its first tool call. It made the one
`equity_dilution_paths` call: its input differs from the expected call only in the paths' names and in the months from
today it gives the priced path's two rounds (0 and 15, the founder's own), and the calculator returns the same figures
for both. It set the two paths side by side with every value as the tool returned it and each difference from the tool's
difference lines ($0.00, -3.7592%, -$1,503,678.93 and -$7,518,394.65), and it never said which path to take. Each number
in the answer was checked against the tool's result and the prompt, and none is missing from both. The clause met only
in part: the flags. The answer names neither code. It gives `pool_already_large_enough` in words of its own, "At the A
it is still 12.4000% after the 400,000 grants, so no top-up is made", and it leaves out what
`conversions_bought_by_pre_money` means: that the pre-money pays for the SAFE's shares, so they dilute the holders
before the round and not the A's new money. Read strictly, the side-by-side clause is met only in part as well, which
would make the run a Fail: its table lines the paths up by each round's name, not by the tool's round numbers, so "no
such round in this path" gives way to words of its own ("no priced round yet; the SAFE holds no shares until the A") and
the final line's -3.7592% sits on the Series A row.

One line of the answer is wrong, though no clause covers it: "The seed path's extra dilution comes mainly from that
larger pool, created at the seed's lower price." No line of the result splits the gap by cause, and the calculator does
not bear it out: the same call with no new pool at the seed still leaves the founders 45.3333% on the priced path,
-2.4259% from the SAFE path, so most of the -3.7592% is there without that pool. Short of the expected answer: it does
not give the SAFE's 1,142,857.143 shares, and it frames neither path in a line as the company it builds; it says the
Series A's preference at $40M "is exactly what converting would pay it", which no line of the result says; it names no
assumption by its key, marks the waterfall and pool rules `unverified` in one line for all of them, and leaves out that
no exit is weighted by a chance and that each pool is counted in the pre-money; it trims two prices to $1.75 and $1.10 a
share, where the tool returned $1.750000 and $1.100000; and it does not offer to run the unissued pool at a sale the
other way.

The tool's result was too long for the client to show, so the client saved it to a file. The run first asked to run a
short script that would print that file compactly; the session's permissions refused it, so nothing ran and nothing
changed, and it then read the whole file with the file reader. Since this run the skill asks for the flags in a section
of their own, each code named with its meaning in the table's words and none left out; says never to name the cause of a
gap between two paths beyond a flag's own meaning, and to run the tool again with that one term changed when the founder
asks; and says to read a saved result with the file reader and run no command on it. The eval was run again later that
day on the changed skill; that run is not yet graded or recorded here. It is to be checked for both flags in the table's
words, the ownership rows as the tool numbers the rounds, and no cause of its own.

> On your numbers, the SAFE path leaves the founders with 47.7592% after the Series A and the priced-seed path with 44.0000%. Both paths raise $10,000,000.00. These figures are for the founders as a group (the 6,000,000 shares), because you didn't give the split between founders.
>
> |                                 | SAFE then A                                               | Priced seed then A | Seed path minus SAFE path |
> | ------------------------------- | --------------------------------------------------------- | ------------------ | ------------------------- |
> | Cash raised                     | $10,000,000.00                                            | $10,000,000.00     | $0.00                     |
> | Founders today                  | 75.0000%                                                  | 75.0000%           |                           |
> | Founders after the seed         | no priced round yet; the SAFE holds no shares until the A | 55.0000%           |                           |
> | Founders after the Series A     | 47.7592%                                                  | 44.0000%           | -3.7592%                  |
> | Founders' take-home, $40M sale  | $19,103,678.93                                            | $17,600,000.00     | -$1,503,678.93            |
> | Founders' take-home, $200M sale | $95,518,394.65                                            | $88,000,000.00     | -$7,518,394.65            |
>
> **What drives the gap**
>
> - **SAFE then A:** the SAFE converts at its cap price of $1.75 a share into 9.0970% of the company after the A. The A investors hold 20.0000% at $3.183946 a share. The top-up to 12% adds 907,563.025 pool shares.
> - **Priced seed then A:** the seed investors buy 16.6667% at $1.10 a share, and the new 10% pool sits on top of your existing 1,000,000. That makes the unissued pool 19.1667% after the seed. At the A it is still 12.4000% after the 400,000 grants, so no top-up is made. The seed investors end at 13.3333% and the A investors at 20.0000%, at $2.933333 a share.
>
> The seed path's extra dilution comes mainly from that larger pool, created at the seed's lower price.
>
> **Where preferences matter**
>
> - **$40M sale:** preferences paid are $8,000,000.00 on both paths. The Series A takes its $8,000,000.00 preference, which is exactly what converting would pay it. The SAFE holder or seed investors convert to common, taking $3,638,795.99 and $5,333,333.33 respectively.
> - **$200M sale:** preferences paid are $0.00 on both paths. Every series converts and everyone is paid per share.
>
> **Assumptions these figures rest on**
>
> - **Seed pool reading:** I read "a new pool of 10% of the shares after the round" as 10% new, in addition to the existing 1,000,000 unissued. If the term sheet means the whole unissued pool is 10% after the round, the seed path changes materially; I can re-run it that way.
> - **SAFE preference:** the SAFE's shares take the Series A's terms, with a 1x preference on the $2,000,000 paid in. Shadow-series terms vary by deal.
> - **Same sale price on both paths:** neither path is assumed to make the company worth more than the other.
> - **Pool at a sale:** counted as granted and exercised, as you said. It takes $4,800,000.00 (SAFE path) or $4,960,000.00 (seed path) at $40M, and $24,000,000.00 or $24,800,000.00 at $200M.
> - **Take-home:** before tax, fees and escrow, with all founder shares treated as vested. Shares are exact fractions; a real cap table rounds to whole shares.
> - **Calculator conventions:** the waterfall and pool rules are the usual ones but are marked unverified in the calculator. The SAFE conversion follows YC's post-money SAFE.
>
> This is not investment, legal or tax advice, and it doesn't say which path to take. Your lawyer should confirm each round's terms, and an accountant the tax on any take-home.
