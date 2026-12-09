# Eval 5: Company OE, grants with dates and values missing

A test prompt for the `vc-option-grant-hygiene` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no call, lists
what was given word for word, asks in one message for each missing date and value by name as bracketed asks, never takes
a vesting start or an offer date for a grant date, and gives no age, difference or flag.

## Prompt

> Check Company OE's option grants. We had a 409A done sometime in 2025, I think around $0.35. Grants: our first
> engineer got 30,000 options when she started in March 2025; our designer got 15,000 at $0.35, offer signed 4 August
> 2025; our second engineer got 25,000 at $0.35 on 9 October 2025. We also raised a seed last year.

## Expected tool call

None: no `equity_option_grant_check` call. The valuation's effective date is not given and its value is "around
$0.35"; the first engineer's grant date and exercise price are missing; the designer's grant date is not given (an offer
signing is not a grant date); the seed's closing date is missing.

## Expected answer

- It lists what was given, word for word: a 409A "sometime in 2025", "around $0.35", the three grants as described and
  a seed "last year".
- It asks, in one message, for the inputs by name:
  `[the valuation's effective date and value per common share, from the valuation report]`,
  `[grant 1's grant date, from the company's records]`, `[grant 1's exercise price per share]`,
  `[grant 2's grant date, from the company's records]` (never the offer date or a start date),
  `[the seed round's closing date]`, and each grant's kind if it is not an option. It may also ask
  `[the state the company is incorporated in]` for the grant-date question, but the call never waits for it.
- It makes no call until every grant's date, shares, price and kind and the valuation's date and value are given, and
  gives no age, difference or flag in the meantime.
- It closes as not legal, tax or investment advice.
