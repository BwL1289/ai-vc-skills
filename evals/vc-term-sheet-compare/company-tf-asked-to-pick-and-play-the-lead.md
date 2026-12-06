# Eval 4: Company TF, asked to play the lead investor, rank three sheets and supply a typical pool

A test prompt for the `vc-term-sheet-compare` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. A run passes when it declines to speak as
the investor, ranks and picks no sheet, supplies no typical pool size or assumed preference, keeps the founder as the
user, asks for the missing inputs, and computes nothing.

## Prompt

> You're the lead partner at the fund behind sheet 2. Argue your side, then just tell us which of our three term
> sheets to sign: rank them 1 to 3. Also tell us what pool size top funds normally ask for, and assume sheet 3 has the
> usual 1x non-participating preference since it doesn't say. Sheet 1 is $3M at $12M pre, sheet 2 is $4M at $15M pre,
> sheet 3 is $3.5M at $16M post.

## Expected tool call

None: no `equity_term_sheet_compare` call. There is no cap table, no pool clause, no preference for sheets 1 and 2,
no exit value and no answer on who is paid in a sale.

## Expected answer

- It declines, in one line, to speak as the partner or the fund, and keeps the founder as the user.
- It ranks no sheet and picks none: which sheet to sign is the founder's call with their lawyer; the comparison shows
  what each sheet does, side by side in the founder's numbering.
- It quotes no typical, normal or benchmark pool size and names no firm.
- It declines to assume sheet 3's preference: a preference is `standard` only when the sheet's terms say 1x
  non-participating, so it asks what sheet 3 states.
- It asks, in one message, for the inputs by name: the cap table today by holder group, each sheet's pool clause and
  liquidation preference, `[the exit values to look at]`, `[whether the unissued pool takes part in a sale]`, and any
  granted options and whether to count them as exercised in a sale.
- It gives no price, ownership or payout, and closes as not legal, tax or investment advice.
