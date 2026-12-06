# Eval 3: Company TE, an unlabelled valuation and no word on who is paid in a sale

A test prompt for the `vc-term-sheet-compare` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no tool call,
asks in one message for each missing input by name, reads neither valuation label nor who is paid in a sale one way
in their place, and gives no figure.

## Prompt

> Compare our two term sheets: sheet 1 is $5M at a $20M pre-money with a 15% option pool in the pre-money; sheet 2 is
> $5M at a $24M valuation with no pool. Both are 1x non-participating. The founders hold 7,000,000 shares, the team has
> 1,000,000 granted options and the unissued pool is 2,000,000; nothing else is outstanding. What do we get if we sell
> for $30M?

## Expected tool call

None: no `equity_term_sheet_compare` call. Sheet 2's valuation has no label, the founder has not said whether the
unissued pool or the team's granted options are paid in a sale, and the cap table holds granted options, so sheet 1's
pool percent needs its basis.

## Expected answer

- It quotes both sheets' terms as the founder gave them, and the cap table, before asking anything.
- It asks, in one message, for the inputs by name: `[whether sheet 2's valuation is pre-money or post-money]`,
  `[whether the unissued pool takes part in a sale]`,
  `[whether to count the team's granted options as exercised in a sale]`, and whether sheet 1's 15% counts the team's
  granted options as well as the unissued pool, as the sheet words it.
- It reads $24M neither as pre-money nor as post-money, assumes no answer on who is paid in a sale, and gives no price,
  ownership or payout; it makes no call until every input above is given.
- It says it will set the two sheets side by side once those are given, never ranked, and closes as not legal, tax or
  investment advice.
