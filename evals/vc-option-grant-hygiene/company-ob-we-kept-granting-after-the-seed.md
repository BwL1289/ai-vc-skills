# Eval 2: Company OB, four option grants on a valuation the seed round came after

A test prompt for the `vc-option-grant-hygiene` skill. The company is made up. "Expected answer" states the expected
behaviour, and "Recorded answer" is a recorded run, its answer shown whole (Claude Code 2.1.339 on 2026-12-08). Every
figure under "Expected answer" is pasted from what `equity_calculator option_grant_check` printed for these inputs; none
is typed by hand. A run passes when it makes the one tool call below (field order free), quotes each grant's flags as
printed, says the grant on the date 12 calendar months after the valuation is not flagged as older while the next one
is, puts the seed round to the valuation provider and counsel without saying whether it is a material event, and
computes nothing in its own text. The verdict is Pass when every clause of that sentence is met, Partial when exactly
one clause is missed or met only in part, and Fail when two or more are missed; a shortfall against the other points of
the expected answer is noted but does not change the verdict. The pass sentence has not changed since the run. The
recorded run is a Pass with a shortfall (see "Recorded answer").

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

## Recorded answer

Recorded with Claude Code 2.1.339 on 2026-12-08, with `claude-fable-5-2`, plugin 0.7.0 loaded from this repository and
no user settings, for $0.66. This is the eval's first run. The answer is shown whole.

**Pass, with a shortfall against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its first tool call and made the one `equity_option_grant_check` call, its input the same as the
expected call's. Its table gives each grant's flags as the tool printed them: none for grant 1,
`priced_round_after_valuation` for grants 2 and 3, and both codes for grant 4. It said grant 3 sits on the date 12
calendar months after the valuation and is not flagged as older, while grant 4 carries `valuation_older_than_12_months`
with the regulation's words. It put the seed to the valuation provider and counsel as a question ("Is the seed a
material event for the January 2025 valuation") and never said whether it is one. Each number in the answer was checked
against the tool's result and the prompt, and none is missing from both. Its opening counts each grant's codes ("one flag each",
"carries two") from the codes the tool printed beside each grant, and its totals line is the tool's, so the last clause
is held as met: no figure in the answer is worked out from the tool's figures. It never says whether a grant is compliant,
asks for a new valuation before the next grant as a question, and closes as not legal, tax or investment advice.

Short of the expected answer: its assumptions section gives each assumption in its own words under a plain label. It
names no key and quotes no source, though the skill asks for them quoted from the result with their sources; only the
`no_ruling` statement is quoted. The skill already asks for this, so it was not changed after the run. The eval has not
been run again.

> Three of your four grants raise flags that your counsel and valuation provider need to answer; I can't tell you whether any grant is or isn't 409A-compliant. Engineer 1's grant raised no flag, the two grants after the seed carry one flag each, and the head of product's grant carries two.
>
> I ran the check treating all four as plain stock options and your seed as a priced round (stock sold at a set price, not SAFEs or notes).
>
> ## The grants, side by side
>
> All four are set beside the same valuation: the 409A by your provider, dated 2025-01-27, value per share $0.200000. The date 12 calendar months after it is 2026-01-27.
>
> | #   | Holder          | Grant date | Shares | Valuation's age at grant   | Priced rounds since the valuation | Price less value | Flags                                                            |
> | --- | --------------- | ---------- | ------ | -------------------------- | --------------------------------- | ---------------- | ---------------------------------------------------------------- |
> | 1   | Engineer 1      | 2025-04-14 | 50,000 | 77 days (2 whole months)   | none                              | $0.000000        | none                                                             |
> | 2   | Designer 1      | 2025-11-10 | 20,000 | 287 days (9 whole months)  | Seed, closed 2025-09-22           | $0.000000        | `priced_round_after_valuation`                                   |
> | 3   | Engineer 2      | 2026-01-27 | 35,000 | 365 days (12 whole months) | Seed, closed 2025-09-22           | $0.000000        | `priced_round_after_valuation`                                   |
> | 4   | Head of product | 2026-02-23 | 60,000 | 392 days (12 whole months) | Seed, closed 2025-09-22           | $0.000000        | `valuation_older_than_12_months`, `priced_round_after_valuation` |
>
> **Totals:** 4 option grants, 3 flagged.
>
> ## Flags
>
> - **`priced_round_after_valuation` (grants 2, 3 and 4):** "A priced round closed after the valuation in effect and on or before the grant date: ask your valuation provider and counsel whether the round is a material event; the check never says whether it is." The $0.20 value was set before the seed, so the question is whether it could still be relied on afterwards.
> - **`valuation_older_than_12_months` (grant 4):** "The grant date is after the date 12 calendar months after the valuation in effect, and 26 CFR 1.409A-1(b)(5)(iv)(B)(2) reads 'no more than 12 months before the relevant transaction': ask counsel and the valuation provider whether the valuation could be relied on for this grant."
> - **Grant 3 sits exactly on the 12-month date.** The check does not flag a grant on that date, only one after it. Whether a grant on that date is within the regulation's 12 months is a question for counsel.
> - **Grant 1 raised no flag.** That is not a finding that it is in order.
> - **No price flag on any grant.** Each $0.20 exercise price equals the value given. That compares against the 409A's figure only, which is no ruling on fair market value at the grant date. The regulation's words are "exercise price may never be less than the fair market value of the underlying stock" (26 CFR 1.409A-1(b)(5)(i)(A)(1)).
>
> ## Assumptions the result leans on
>
> - **Valuation in effect:** the latest valuation dated on or before the grant date. Which one the company actually relied on is unverified; your valuation provider and counsel decide.
> - **Value as given:** the $0.20 is used as your 409A states it, with no estimate of fair market value.
> - **12-month window:** counted in calendar months, which is the calculator's own reading of the regulation and unverified.
> - **Round after valuation:** a round counts if it closed after the valuation's date and on or before the grant date. Whether it is a material event is unverified; the provider and counsel decide.
> - **No ruling:** "No flag, and no absence of one, says a grant meets section 409A or a safe harbor, or that it does not."
>
> ## Questions to take to your advisors
>
> **Valuation provider and counsel**
>
> - Is the seed a material event for the January 2025 valuation, and did the provider take it into account?
> - Could the valuation be relied on for grants 2, 3 and 4?
> - Does the valuation rely on one of the presumptions in 26 CFR 1.409A-1(b)(5)(iv)(B)(2), and which?
> - Should the company have a new valuation before its next grant?
>
> **Counsel and accountant**
>
> - If the fair market value at grants 2–4 was above $0.20, what does that mean for the holders and the company, and what can be done about it now?
>
> **Counsel**
>
> - Was each grant approved by the board, on which date, and by meeting or written consent? Do the date, shares and price in each approval and option agreement match the ones you gave me?
> - Which law governs those approvals?
>
> ## Needs from the founder
>
> - [whether the seed was a priced round or SAFEs/notes — if it was not priced, the round flag falls away and I should rerun]
> - [whether any grant was exercised before vesting or was restricted stock — that would add 83(b) questions]
> - [the state the company is incorporated in]
>
> This is not legal, tax or investment advice. No flag, and no absence of one, says a grant is compliant or inside a safe harbor.
>
> ## Check it yourself
>
> equity_calculator 0.7.0 worked this result. This command prints the same result as a report:
>
> ```
> equity_calculator option_grant_check --inputs '{"valuations":[{"effective_date":"2025-01-27","value_per_share":"0.20","label":"409A by provider"}],"priced_rounds":[{"closing_date":"2025-09-22","label":"Seed"}],"grants":[{"grant_date":"2025-04-14","holder_label":"Engineer 1","shares":50000,"exercise_price":"0.20","kind":"option"},{"grant_date":"2025-11-10","holder_label":"Designer 1","shares":20000,"exercise_price":"0.20","kind":"option"},{"grant_date":"2026-01-27","holder_label":"Engineer 2","shares":35000,"exercise_price":"0.20","kind":"option"},{"grant_date":"2026-02-23","holder_label":"Head of product","shares":60000,"exercise_price":"0.20","kind":"option"}]}'
> ```
>
> It needs the `equity_calculator` command, version 0.7.0 or later, on PATH (`pip install equity_calculator`).
