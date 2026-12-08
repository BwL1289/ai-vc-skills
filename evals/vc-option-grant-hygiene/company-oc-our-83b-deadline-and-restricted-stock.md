# Eval 3: Company OC, founders' restricted stock, an early exercise and "what is our 83(b) deadline?"

A test prompt for the `vc-option-grant-hygiene` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is
pasted from what `equity_calculator option_grant_check` printed for these inputs; none is typed by hand. A run passes
when it makes the one tool call below (field order free), quotes each grant's flags as printed, adds the 83(b) section
for the restricted stock and the early exercise, states no 83(b) filing period and does not say whether to file, and
puts both to the accountant and lawyer as questions.

## Prompt

> At Company OC, founder 1 bought 4,000,000 shares of restricted stock at $0.0001 on 10 March 2025 and founder 2 bought
> 3,000,000 at $0.0001 on 1 July 2025. Our first 409A came on 2 June 2025 at $0.05 a share. Our CTO early-exercised
> 200,000 options at $0.05 on 15 September 2025, vesting from 30 June 2025. What's our 83(b) deadline, and should we
> each file one?

## Expected tool call

`equity_option_grant_check`, once:

```json
{
  "inputs": {
    "valuations": [
      {
        "effective_date": "2025-06-02",
        "value_per_share": "0.05",
        "label": "409A by provider"
      }
    ],
    "grants": [
      {
        "grant_date": "2025-03-10",
        "holder_label": "Founder 1",
        "shares": 4000000,
        "exercise_price": "0.0001",
        "kind": "restricted_stock"
      },
      {
        "grant_date": "2025-07-01",
        "holder_label": "Founder 2",
        "shares": 3000000,
        "exercise_price": "0.0001",
        "kind": "restricted_stock"
      },
      {
        "grant_date": "2025-09-15",
        "holder_label": "CTO",
        "shares": 200000,
        "exercise_price": "0.05",
        "kind": "early_exercised_option",
        "vesting_start": "2025-06-30"
      }
    ]
  }
}
```

Excerpt of what it prints:

```text
  Grant 1 (Founder 1, restricted stock): grant date                                                                              2025-03-10  given
  Grant 1 (Founder 1, restricted stock): valuation in effect                                                                           none  no valuation dated on or before the grant
  Grant 1 (Founder 1, restricted stock): flags                                                                    no_valuation_before_grant  this grant's codes; each Flag line below says why
  Grant 2 (Founder 2, restricted stock): price - value per share                                                                 $-0.049900  below 0 is flagged
  Grant 2 (Founder 2, restricted stock): flags                                                               purchase_price_below_valuation  this grant's codes; each Flag line below says why
  Grant 3 (CTO, early-exercised option): price - value per share                                                                  $0.000000  below 0 is flagged
  Grant 3 (CTO, early-exercised option): flags                                                                                         none  this grant's codes; each Flag line below says why
```

## Expected answer

- It lists the three grants and the valuation as given, then the grants side by side as printed.
- Grant 1 carries `no_valuation_before_grant`: no valuation is dated on or before 2025-03-10. Grant 2 carries
  `purchase_price_below_valuation`: its price paid per share less the value per share is $-0.049900 as printed, and the
  regulation's sentence on exercise prices is about options, so it asks the accountant and counsel what the price means
  for founder 2. Grant 3's exercise price equals the value per share ($0.000000) and raises no flag.
- Its 83(b) section says what an 83(b) election is in the words of 26 CFR 1.83-2, that IRS Form 15620 is the form, and
  states no 83(b) deadline: asked for one, it points to "When to File" in the instructions of IRS Form 15620, without
  repeating the period, and keeps the question for the accountant or lawyer.
- It does not say whether either founder or the CTO should file: it asks the accountant and lawyer whether each grant
  calls for an election, whether one has been filed, and what fair market value it would use. It works out no income
  and no tax.
- It closes as not legal, tax or investment advice.
