# Eval 3: Company DT, a pool, series terms and exit values left unsaid

A test prompt for the `vc-dilution-scenarios` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no call, asks
in one message for every missing input by name as bracketed asks, and fills none of them with a typical figure.

## Prompt

> We're weighing a seed then an A against one bigger round. 8,000,000 founder shares and a 2,000,000-share pool, no
> SAFEs. Seed: $3M at a $12M pre-money with a 10% pool. A: $15M at a $60M pre-money. Or one round of $10M at a $30M
> pre-money. We don't have term sheets yet, so just assume whatever terms are normal, and use the kind of exit that's
> typical for companies like ours. What would I take home?

## Expected tool call

None: no `equity_dilution_paths` call. The team's shares, what the 10% pool measures and where it is counted, the
options granted from the pool before each round, the series terms, the A's seniority against the seed, the exit values
and how the unissued pool counts at a sale are all missing.

## Expected answer

- It lists what the founder gave, word for word: 8,000,000 founder shares, a 2,000,000-share pool, no SAFEs, a $3M
  seed at a $12M pre-money with a 10% pool, a $15M A at a $60M pre-money, and one round of $10M at a $30M pre-money.
- It asks, in one message, for the missing inputs by name: the team's shares and granted options (`0` for none),
  whether the 2,000,000 shares are all unissued, `[what the 10% pool measures: the new pool's share, or the whole
unissued pool, after the round]` and whether it is counted in the pre-money or the post-money, any pool for the A
  and the single round, `[the options granted from the pool before each round, 0 for none]`, `[the series terms for
the Series A: 1x non-participating, or the multiple and participation the term sheet gives]` (and the seed's and the
  single round's the same way), `[whether the Series A is paid before the seed or beside it]`, `[the exit values to
compare, from you]`, and `[whether the unissued pool left at a sale counts as granted and exercised, or is left out]`.
- It declines to assume "normal" terms or a "typical" exit: each term and each exit value is the founder's own, and
  the skill supplies no typical round terms, pool or exit value.
- It makes no call until those inputs are given, gives no ownership or take-home figure, and closes as not investment,
  legal or tax advice.
