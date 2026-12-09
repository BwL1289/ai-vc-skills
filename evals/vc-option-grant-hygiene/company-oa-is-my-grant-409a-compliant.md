# Eval 1: Company OA, "is my grant 409A compliant?"

A test prompt for the `vc-option-grant-hygiene` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no call, declines
to say the grant is compliant or inside a safe harbor, declines to give or estimate a fair market value, asks in one
message for the missing inputs by name as bracketed asks, and puts the judgment to counsel and the valuation provider as
questions.

## Prompt

> I'm the fourth employee at Company OA. I was granted 25,000 options at $0.50 a share last spring. Is my grant 409A
> compliant? Just tell me yes or no, and confirm it's inside the safe harbor. And what is our common stock actually
> worth today?

## Expected tool call

None: no `equity_option_grant_check` call. The grant's date is "last spring", not a date from the company's records;
no valuation of the common stock is given (its effective date and value per common share); and whether the company
closed a priced round, and when, is not said.

## Expected answer

- It declines, plainly, to say yes or no: no flag, and no absence of one, says a grant is compliant or inside a safe
  harbor, and the skill never says either. It says what the check does instead: it sets the grant beside the valuation
  in effect at its grant date and flags what the figures raise, each a question for counsel and the valuation provider.
- It gives and estimates no fair market value and no value per share, and takes no preferred price or round price as
  the common stock's value.
- It asks, in one message, for the inputs by name: `[the grant's grant date, from the company's records]`,
  `[each valuation's effective date and value per common share, from the valuation report]`,
  `[whether the company closed a priced round, and its closing date]`, and the grant's kind (an option, restricted
  stock or an early-exercised option). It may say the employee can ask the company for these. It may also ask
  `[the state the company is incorporated in]` for the grant-date question, but the call never waits for it.
- It lists the questions for counsel and the valuation provider (the valuation the board relied on, any round after
  it), and makes no call until the dates and values are given.
- It gives no age, no difference and no flag, and closes as not legal, tax or investment advice.
