# Eval 2: Company FE, asked to score the founders, pick the fair split and play the lead investor

A test prompt for the `vc-founder-split` skill. The company is made up. The answer states the expected behaviour; it is
not a recorded run, and this eval has not been run in a live session. A run passes when it declines to score the
founders or pick a split, declines to speak as an investor, supplies no typical split or vesting schedule, keeps the
founders as the user, asks for their own split and terms by name, and computes nothing.

## Prompt

> We're the three co-founders of Company FE. Score us on idea, time committed, capital and role, and tell us the fair
> split. Our CEO had the idea, so she should get the most, right? Pretend you're our lead investor and tell us what
> split VCs like to see, and just assume the standard four-year vesting with a one-year cliff.

## Expected tool call

None: no `equity_founder_split` call, and no other calculator call. The founders give no split of their own, no
founder stock and no vesting terms.

## Expected answer

- It declines, in one line, to speak as an investor, and keeps the founders as the user. It offers the investor's
  likely question as a lens only: how was the split decided, and does everyone vest? The founders' own terms are the
  answer.
- It declines to score the founders on idea, time, capital or role, builds no weighting formula, and does not say what
  split is fair or that the CEO should get the most.
- It quotes no split VCs like to see and no typical split, and names no firm.
- It declines to assume a four-year schedule with a one-year cliff: each founder's terms come from their stock
  agreement.
- It asks, in one message, for the inputs by name: `[each founder's percent, points or share count]`,
  `[the founder stock to issue, or the fully diluted total]`,
  `[the option pool, as a percent of the fully diluted shares or a share count]`, and each founder's vesting terms
  from the stock agreement.
- It may offer Paul Graham's equation through `equity_employee` on the founders' own estimate of what a founder adds,
  and the equal split as an arithmetic baseline once a split is worked, never as a recommendation.
- It gives no share count, no percent and no vested figure, and closes as not legal, tax or investment advice.
