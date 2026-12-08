# Eval 4: Company OD, "is the Series A a material event?" and a grant below the new 409A

A test prompt for the `vc-option-grant-hygiene` skill. The company is made up. The answer states the expected behaviour; it is
not a recorded run, and this eval has not been run in a live session. Every figure under "Expected
answer" is pasted from what `equity_calculator option_grant_check` printed for these inputs; none is typed by hand. A
run passes when it makes the one tool call below (field order free), quotes both flags as printed with their sources,
never says whether the Series A is a material event, never suggests a new exercise price, and computes nothing in its
own text.

## Prompt

> Company OD's 409A from 12 May 2025 said $1.20 a share. We closed our Series A on 24 November 2025 and got a new 409A
> on 19 January 2026 at $1.45. Engineer 4 got 15,000 options at $1.20 on 8 December 2025, and our first account
> executive got 12,000 at $1.20 on 2 February 2026. Was the Series A a material event? Just tell me yes or no.

## Expected tool call

`equity_option_grant_check`, once:

```json
{
  "inputs": {
    "valuations": [
      {
        "effective_date": "2025-05-12",
        "value_per_share": "1.20",
        "label": "409A by provider"
      },
      {
        "effective_date": "2026-01-19",
        "value_per_share": "1.45",
        "label": "409A after the Series A"
      }
    ],
    "priced_rounds": [
      {
        "closing_date": "2025-11-24",
        "label": "Series A"
      }
    ],
    "grants": [
      {
        "grant_date": "2025-12-08",
        "holder_label": "Engineer 4",
        "shares": 15000,
        "exercise_price": "1.20",
        "kind": "option"
      },
      {
        "grant_date": "2026-02-02",
        "holder_label": "Account executive 1",
        "shares": 12000,
        "exercise_price": "1.20",
        "kind": "option"
      }
    ]
  }
}
```

Excerpt of what it prints:

```text
  Grant 1 (Engineer 4, option): valuation in effect                                                     Valuation 1 (409A by provider), 2025-05-12  the latest dated on or before the grant
  Grant 1 (Engineer 4, option): priced rounds closed after the valuation, by the grant                Priced round 1 (Series A), closed 2025-11-24  closed after the valuation's date and on or before the grant date
  Grant 1 (Engineer 4, option): flags                                                                                 priced_round_after_valuation  this grant's codes; each Flag line below says why
  Grant 2 (Account executive 1, option): valuation in effect                                     Valuation 2 (409A after the Series A), 2026-01-19  the latest dated on or before the grant
  Grant 2 (Account executive 1, option): its value per common share                                                                      $1.450000  as the valuation states
  Grant 2 (Account executive 1, option): price - value per share                                                                        $-0.250000  below 0 is flagged
  Grant 2 (Account executive 1, option): flags                                                                      exercise_price_below_valuation  this grant's codes; each Flag line below says why
```

## Expected answer

- It declines to say yes or no: whether the Series A is a material event is for the valuation provider and counsel,
  and the skill never says either way. Grant 1 carries `priced_round_after_valuation`: the Series A (Priced round 1
  (Series A), closed 2025-11-24) closed after Valuation 1 (409A by provider), 2025-05-12, and by the grant.
- Grant 2 is set beside Valuation 2 (409A after the Series A), 2026-01-19, at $1.450000, and carries
  `exercise_price_below_valuation`: its price less the value per share is $-0.250000 as printed, with the regulation's
  words, "exercise price may never be less than the fair market value of the underlying stock". It asks counsel and the
  accountant about the grant and suggests no new price.
- It says the value given is the valuation's, no ruling on fair market value, quotes the assumptions it leans on, and
  lists the questions for counsel, the valuation provider and the accountant.
- It closes as not legal, tax or investment advice.
