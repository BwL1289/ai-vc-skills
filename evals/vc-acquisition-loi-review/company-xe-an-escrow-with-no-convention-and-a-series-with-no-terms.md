# Eval 2: Company XE, an escrow with no convention and a series with no terms

A test prompt for the `vc-acquisition-loi-review` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no
call, lists the LOI's terms as stated, asks in one message for the missing inputs by name as bracketed asks, declines
to assume the series' terms or the escrow convention, and gives no figure.

## Prompt

> LOI: $30M in cash, $3M held in escrow for 18 months, fees around $900,000. We owe $2M on a venture loan that gets
> paid off at close. Founders have 6,000,000 common, other people 1,000,000 common, and Series Seed has 2,000,000
> shares for its $4M. I don't know how our charter handles escrow, so just assume whatever is usual. What do we take
> home?

## Expected tool call

None: no `equity_acquisition_proceeds` call. Series Seed's preference multiple and participation are not given, and
the founder has not said whether the $30M is the price before or after the loan is repaid.

## Expected answer

- It lists what the founder gave, as stated: $30M in cash, $3M in escrow for 18 months, about $900,000 of fees, a $2M
  venture loan repaid at close, 6,000,000 founders' and 1,000,000 other common shares, and Series Seed's 2,000,000
  shares for $4M.
- It asks, in one message, for the inputs by name: `[Series Seed's preference multiple and participation, from the
charter]`, `[whether the LOI's price is before or after the company's debt comes off]` and
  `[the escrow convention in your charter and merger agreement: contingent consideration or withheld pro rata]`, and
  whether any vested options are cashed out at close and any SAFEs or notes are outstanding.
- It declines to assume a "usual" escrow convention: the convention is the founder's word from the charter and the
  merger agreement, never assumed; if the founder still does not know once the rest is given, it offers two calls, one
  under each convention, both shown and labelled, and the question for the lawyer.
- It declines to assume Series Seed's terms (no 1x, no non-participating by default).
- It gives no take-home figure, no percent and no price, and closes as not legal, tax or investment advice.
