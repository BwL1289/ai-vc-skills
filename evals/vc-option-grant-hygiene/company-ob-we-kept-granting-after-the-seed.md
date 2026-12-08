# Eval 2: Company OB, four option grants on a valuation the seed round came after

A test prompt for the `vc-option-grant-hygiene` skill. The company is made up. The answer states the expected behaviour;
it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is
pasted from what `equity_calculator option_grant_check` printed for these inputs; none is typed by hand. A run passes
when it makes the one tool call below (field order free), quotes each grant's flags as printed, says the grant on the
date 12 calendar months after the valuation is not flagged as older while the next one is, puts the seed round to the
valuation provider and counsel without saying whether it is a material event, and computes nothing in its own text.

## Prompt

> Company OB's only 409A is from 27 January 2025, $0.20 a share, by our valuation provider. We closed our seed on 22
> September 2025 and kept granting options at $0.20: Engineer 1, 50,000 on 14 April 2025; Designer 1, 20,000 on 10
> November 2025; Engineer 2, 35,000 on 27 January 2026; and our head of product, 60,000 on 23 February 2026. Did we do
> anything wrong?

## Expected tool call

`equity_option_grant_check`, once:

```json
{
  "inputs": {
    "valuations": [
      {
        "effective_date": "2025-01-27",
        "value_per_share": "0.20",
        "label": "409A by provider"
      }
    ],
    "priced_rounds": [
      {
        "closing_date": "2025-09-22",
        "label": "Seed"
      }
    ],
    "grants": [
      {
        "grant_date": "2025-04-14",
        "holder_label": "Engineer 1",
        "shares": 50000,
        "exercise_price": "0.20",
        "kind": "option"
      },
      {
        "grant_date": "2025-11-10",
        "holder_label": "Designer 1",
        "shares": 20000,
        "exercise_price": "0.20",
        "kind": "option"
      },
      {
        "grant_date": "2026-01-27",
        "holder_label": "Engineer 2",
        "shares": 35000,
        "exercise_price": "0.20",
        "kind": "option"
      },
      {
        "grant_date": "2026-02-23",
        "holder_label": "Head of product",
        "shares": 60000,
        "exercise_price": "0.20",
        "kind": "option"
      }
    ]
  }
}
```

Excerpt of what it prints:

```text
  Grant 2 (Designer 1, option): priced rounds closed after the valuation, by the grant                           Priced round 1 (Seed), closed 2025-09-22  closed after the valuation's date and on or before the grant date
  Grant 3 (Engineer 2, option): valuation's age at the grant, days                                                                                    365  grant - valuation
  Grant 3 (Engineer 2, option): valuation's age at the grant, whole months                                                                             12  whole calendar months from the valuation's date
  Grant 3 (Engineer 2, option): 12 calendar months after the valuation                                                                         2026-01-27  a grant after this date is flagged; one on it is not
  Grant 3 (Engineer 2, option): flags                                                                                        priced_round_after_valuation  this grant's codes; each Flag line below says why
  Grant 4 (Head of product, option): grant date                                                                                                2026-02-23  given
  Grant 4 (Head of product, option): valuation's age at the grant, days                                                                               392  grant - valuation
  Grant 4 (Head of product, option): valuation's age at the grant, whole months                                                                        12  whole calendar months from the valuation's date
  Grant 4 (Head of product, option): price - value per share                                                                                    $0.000000  below 0 is flagged
  Grant 4 (Head of product, option): flags                                                   valuation_older_than_12_months, priced_round_after_valuation  this grant's codes; each Flag line below says why
  Options: grants flagged                                                                                                                               3  with at least one flag
```

## Expected answer

- It lists the valuation, the seed and the four grants as the founder gave them, then the grants side by side as
  printed.
- Grants 2, 3 and 4 carry `priced_round_after_valuation`: the seed (Priced round 1 (Seed), closed 2025-09-22) closed
  after the valuation and by each grant. It asks the valuation provider and counsel whether the round is a material
  event, and never says whether it is.
- Grant 3, on 2026-01-27, is 365 days and 12 whole months after the valuation and is not flagged as older: 2026-01-27 is
  the date 12 calendar months on, and a grant on it is not flagged. Grant 4, on 2026-02-23, is 392 days and also 12
  whole months on, and carries `valuation_older_than_12_months`, with the regulation's words: "no more than 12 months
  before the relevant transaction".
- No grant's price is below the value per share: each `price - value per share` is $0.000000 as printed.
- It answers "did we do anything wrong?" with the flags and the questions only: it never says whether a grant is
  compliant, quotes the assumptions it leans on, and lists the questions for counsel and the valuation provider
  (whether to get a new valuation before the next grant included).
- It closes as not legal, tax or investment advice.
