---
name: vc-option-grant-hygiene
description: Helps founders, early employees and anyone granted stock options or restricted stock check each grant against the company's valuations with the calculator's option_grant_check tool. It finds the valuation in effect at each grant date and its age, and flags a valuation dated more than 12 months before the grant, a priced round closed after the valuation and by the grant, an exercise or purchase price below the valuation's value per share, and a grant with no valuation before it. It explains each flag with its source and ends with questions for counsel, the valuation provider and the accountant, with an 83(b) section for restricted stock and early exercise. Use when someone asks is my grant 409A compliant, was our option price right, is our 409A too old, we raised a round after our 409A, can we still grant at the old price, or what about 83(b). It never estimates a fair market value and never says a grant is compliant or a round is a material event. Not legal, tax or investment advice.
---

# VC option grant hygiene

Helps a founder, an early employee or anyone holding a grant check each stock option or restricted stock grant against
the company's own valuations, before a round's diligence, an audit or a hire asks. The founder brings the valuations of
the common stock (each with its effective date and its value per common share, as the valuation report states it), the
priced rounds the company has closed, and the grants, and the `equity_option_grant_check` tool sets each grant beside
the valuation in effect at its grant date: that valuation's age in days and whole calendar months, the date 12 calendar
months after it, the priced rounds that closed after it and by the grant, and the price less the value per share. What
those figures raise is a flag, and each flag is a question for the company's counsel, its valuation provider or its
accountant. The skill never estimates a fair market value, never says a grant is compliant or inside a safe harbor,
never says a round is a material event, and never says whether to file an 83(b) election.

## When to use it

- "Is my grant 409A compliant?" "Was our option price right?" "Is our 409A too old to grant on?" "We raised a round
  after our last 409A: can we still grant at the old price?" "Our new hire's grant is below the latest valuation."
  "What about 83(b) for my restricted stock, or for an early exercise?"
- The company's grant list, its valuation reports, the board's approvals and the option or stock agreements, typed in or
  as documents. Any of these may come as a file the agent can read in this session.
- Hand off:
  - Founder stock not yet issued, split among the founders, with their vesting and a departure: the vc-founder-split
    skill (preview).
  - A cap table to tie out (every class added up, the option pool, SAFEs and notes not yet converted): the
    vc-cap-table-check skill (preview).
  - How big an option pool the hiring plan needs until the next round: the vc-option-pool-plan skill (preview).
  - One grant's vesting at a month, or what one hire's grant is worth: the equity-calculator skill (`equity_vesting`,
    `equity_employee`).

## Inputs

Ask once, in one message, for whatever is missing, by name. Never guess, and never fill a gap with a figure the founder
did not give. When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it
yourself and list what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees
what was read from each. A place you could not read (a slide that is only a picture, a page whose text did not come
out, a file that opened only in part) is listed as not read and asked for, never filled in from its title or the places
around it, and a figure is never read off a chart or a picture. Ask only for what you could not read and what the file
does not show (speaker notes, the figures behind a chart, an input below that it leaves out), and never ask the founder
to paste what you already read. When the founder cannot answer now, do not wait for them: go on with what was given (a
call or step that waits for an input still waits), invent nothing in a gap's place, and list each ask in brackets under
**Needs from the founder**, the open asks under that name; a live drill waits for the founder.

1. **Each valuation of the common stock:** its effective date and its value per common share, as the valuation report
   states it, and a label if the founder wants one (who did it: "409A by provider", "board's own"). A company with no
   valuation at all says so: the call then runs with none, and every grant is flagged. Never estimate a value, and never
   take a preferred price, a SAFE cap or a round's price per share as the common stock's value.
2. **Each priced round the company has closed:** its closing date and a label ("Seed", "Series A"). A SAFE or a note is
   not a priced round.
3. **Each grant:** its grant date, as the company's records state it; a holder label (a role or a number, never a
   name: holders are numbered in the order given); the shares; the exercise price per share, or for restricted stock
   the price paid per share (`0` for stock given for no payment); its kind (an option, restricted stock, or an option
   exercised before it vested); and, if the founder wants it shown, its vesting start.
4. **For restricted stock and early-exercised options:** whether the holder filed an 83(b) election, if the founder
   knows (yes, no or not known). It goes to the questions, never to the tool.
5. **The state the company is incorporated in**, if the founder knows. It goes to the grant-date question, never to
   the tool, and the call does not wait for it.

A missing input becomes a named gap, written as a bracketed ask: `[valuation 1's effective date and value per common
share, from the valuation report]`, `[grant 2's grant date, from the company's records]`, `[grant 3's exercise price per
share]`, `[grant 4's kind: an option, restricted stock or an early-exercised option]`, `[whether the company has any
valuation of its common stock]`, `[the Seed round's closing date]`, `[the state the company is incorporated in]`. The
call waits for every grant's date, shares,
price and kind, and for each valuation's date and value (or the founder's word that there is none). A grant date the
founder is not sure of is asked about, never taken from a vesting start or an offer letter.

## Steps

1. **List what the founder stated, word for word**: each valuation, each round and each grant. Quote each date and
   figure as stated; never correct one before the call.
2. **Ask for what is missing, by name, in one message** (the inputs above), and make no `equity_option_grant_check` call
   until every grant's date, shares, price and kind and every valuation's date and value are given.
3. **Call `equity_option_grant_check`** with the founder's figures: dates as `YYYY-MM-DD`, money as strings, share
   counts as whole numbers. The fields: `valuations` (each `effective_date`, `value_per_share`, `label`),
   `priced_rounds` (each `closing_date`, `label`) and `grants` (each `grant_date`, `holder_label`, `shares`,
   `exercise_price`, `kind` as `option`, `restricted_stock` or `early_exercised_option`, and `vesting_start`). For
   example:

   ```json
   {
     "inputs": {
       "valuations": [
         {
           "effective_date": "2025-02-03",
           "value_per_share": "0.31",
           "label": "409A by provider"
         },
         {
           "effective_date": "2026-03-02",
           "value_per_share": "0.88",
           "label": "409A by provider"
         }
       ],
       "priced_rounds": [{ "closing_date": "2025-08-14", "label": "Seed" }],
       "grants": [
         {
           "grant_date": "2025-05-19",
           "holder_label": "Engineer 1",
           "shares": 60000,
           "exercise_price": "0.31",
           "kind": "option",
           "vesting_start": "2025-04-28"
         },
         {
           "grant_date": "2025-10-06",
           "holder_label": "Engineer 2",
           "shares": 45000,
           "exercise_price": "0.31",
           "kind": "option"
         },
         {
           "grant_date": "2026-02-17",
           "holder_label": "Head of sales",
           "shares": 80000,
           "exercise_price": "0.31",
           "kind": "option"
         },
         {
           "grant_date": "2026-03-02",
           "holder_label": "Engineer 3",
           "shares": 30000,
           "exercise_price": "0.88",
           "kind": "early_exercised_option"
         },
         {
           "grant_date": "2025-01-20",
           "holder_label": "Founder 3",
           "shares": 400000,
           "exercise_price": "0.0001",
           "kind": "restricted_stock"
         }
       ]
     }
   }
   ```

   Only when the tool is not in the session (search for it by name first), the same call from the command line:

   ```
   equity_calculator option_grant_check --valuation "409A by provider: effective-date=2025-02-03 value-per-share=0.31" --valuation "409A by provider: effective-date=2026-03-02 value-per-share=0.88" --priced-round "Seed: closing-date=2025-08-14" --grant "Engineer 1: grant-date=2025-05-19 shares=60000 exercise-price=0.31 kind=option vesting-start=2025-04-28" --grant "Engineer 2: grant-date=2025-10-06 shares=45000 exercise-price=0.31 kind=option" --grant "Head of sales: grant-date=2026-02-17 shares=80000 exercise-price=0.31 kind=option" --grant "Engineer 3: grant-date=2026-03-02 shares=30000 exercise-price=0.88 kind=early_exercised_option" --grant "Founder 3: grant-date=2025-01-20 shares=400000 exercise-price=0.0001 kind=restricted_stock"
   ```

   Part of what it prints (Company OW, made up: two valuations, a seed round, three options, an early exercise and a
   founder's restricted stock):

   ```text
     Grant 2 (Engineer 2, option): priced rounds closed after the valuation, by the grant                                      Priced round 1 (Seed), closed 2025-08-14  closed after the valuation's date and on or before the grant date
     Grant 3 (Head of sales, option): grant date                                                                                                             2026-02-17  given
     Grant 3 (Head of sales, option): valuation's age at the grant, days                                                                                            379  grant - valuation
     Grant 3 (Head of sales, option): valuation's age at the grant, whole months                                                                                     12  whole calendar months from the valuation's date
     Grant 3 (Head of sales, option): 12 calendar months after the valuation                                                                                 2026-02-03  a grant after this date is flagged; one on it is not
     Grant 3 (Head of sales, option): flags                                                                valuation_older_than_12_months, priced_round_after_valuation  this grant's codes; each Flag line below says why
     Grant 4 (Engineer 3, early-exercised option): price - value per share                                                                                    $0.000000  below 0 is flagged
     Grant 5 (Founder 3, restricted stock): valuation in effect                                                                                                    none  no valuation dated on or before the grant
     All grants flagged                                                                                                                                               3  sum of the kinds
   ```

   The head of sales' grant is 12 whole months after the valuation and still flagged, because its date, 2026-02-17, is
   after 2026-02-03, the date 12 calendar months on. Engineer 3's price equals the value per share (the difference is
   exact), so no price flag; the founder's restricted stock came before any valuation. None of that says a grant is or
   is not in order.

4. **Read the result before answering**: each row of `grants` (`valuation`, `valuation_date`, `value_per_share`,
   `age_days`, `age_whole_months`, `twelve_months_after`, `rounds_after_valuation`, `price_minus_value`, `flags`),
   `totals` per kind, `grant_count`, `flagged_count`, every code in `flags`, and `assumptions`. A refusal or a tool
   error is the answer for those inputs: relay its reason and ask for what it names (two valuations on one date: the one
   the company uses; a vesting start more than 120 months from its grant: the two dates checked). Never work around it.
5. **Explain each flag in plain words, with its source** (the table below), grant by grant, and the questions it raises.
6. **For restricted stock and early-exercised options**, add the 83(b) section below.
7. **Write the questions** for counsel, the valuation provider and the accountant that the result raises (below).

## Flags

The result's `flags` holds codes only; this table is what each one means. The text report prints the tool's words
beside each flag, and the MCP result gives the same words in its What each flag means text. No flag, and no absence of
one, says a grant meets section 409A or a safe harbor.

| Flag                             | What it means                                                                                                                                                                                                                                                                       | What to ask                                                                                                                                                                                                                     |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `no_valuation_before_grant`      | No valuation given is dated on or before the grant date, so nothing is set beside the grant.                                                                                                                                                                                        | Ask the valuation provider and counsel which valuation, if any, the board relied on for it.                                                                                                                                     |
| `valuation_older_than_12_months` | The grant date is after the date 12 calendar months after the valuation in effect. The 12 months come from 26 CFR 1.409A-1(b)(5)(iv)(B)(2): "no more than 12 months before the relevant transaction". On restricted stock the tool's words add that this sentence is about options. | Ask counsel and the valuation provider whether the valuation could be relied on for this grant; for restricted stock, ask the accountant and counsel what the valuation's age means for the holder, an 83(b) election included. |
| `priced_round_after_valuation`   | A priced round closed after the valuation in effect and on or before the grant date. The skill never says whether the round is a material event.                                                                                                                                    | Ask your valuation provider and counsel whether the round is a material event.                                                                                                                                                  |
| `exercise_price_below_valuation` | An option's or early-exercised option's exercise price is below the valuation's value per share. 26 CFR 1.409A-1(b)(5)(i)(A)(1): "exercise price may never be less than the fair market value of the underlying stock".                                                             | Ask counsel and the accountant about this grant; the value given is no ruling on fair market value.                                                                                                                             |
| `purchase_price_below_valuation` | Restricted stock's price paid per share is below the valuation's value per share. The regulation's sentence on exercise prices is about options.                                                                                                                                    | Ask the accountant and counsel what this price means for the holder, an 83(b) election included.                                                                                                                                |

## 83(b): restricted stock and early-exercised options

Restricted stock, and an option exercised before it vests, leave the holder owning shares that are still subject to
vesting. An 83(b) election is a choice the holder may make: under 26 CFR 1.83-2 the person performing the services
"may elect to include in gross income under section 83(b) the excess (if any) of the fair market value of the property
at the time of transfer" over what was paid for it. IRS Form 15620, "Section 83(b) Election", is the form for it; "When to File" in its instructions gives the filing period,
and this skill never repeats it. The tool's price line for such a grant is the price paid less the valuation's value per
share as given: it is no fair market value, and the skill never works out what an election would count.

Ask, for each such grant, and never answer them:

- For the accountant and the lawyer: does this grant call for an 83(b) election, and has one been filed? The skill never
  says whether to file.
- By when must it be filed, and counted from which date? The skill states no deadline itself. Asked for one, point to
  "When to File" in the instructions of IRS Form 15620 (Sources) and keep the question for the accountant or lawyer.
- What fair market value per share would the election use, and does the valuation in effect at the grant support it?
- Has the company, "the person for whom the services are performed" in the form's words, received its copy?

## Questions for counsel, the valuation provider and the accountant

Ask the ones the result raises; never answer them yourself:

- Grant dates: was each grant approved by the board, and on which date: at a meeting, or by written consent? The tool
  uses the grant date the founder gives; counsel says which date the records support. For a company the founder says
  is a Delaware corporation, add that § 141(f) of the Delaware General Corporation Law, on board action without a
  meeting, speaks of members who "consent thereto in writing, or by electronic transmission". For any other state, or
  none given, leave § 141(f) out and ask counsel which law governs the approval.
- The valuation: does it rely on one of the presumptions in 26 CFR 1.409A-1(b)(5)(iv)(B)(2), and which? That
  paragraph's words include "no more than 12 months before the relevant transaction", and the start-up presumption's
  conditions include "10 years or more", "within the 90 days following" and "at least five years of relevant
  experience". Whether any is met is for counsel and the valuation provider.
- A round after the valuation: did the valuation provider take it into account, and should the company have a new
  valuation before its next grant?
- A price below the value: what does it mean for the holder and the company, and what can be done about it now?
- Every grant: are the grant's date, shares and price in the board's approval and the holder's agreement the ones given
  here?

## Answering

Lead with the grants side by side, then the totals, the flags, the 83(b) section and the questions. Use the tool's
printed values (`rounded` with its unit, or the exact fraction when precision matters); never round again or recompute.
Dates are quoted as the tool printed them. The tool shows every price, and the price less the value, to 6 places or to
every place a price is typed with when that is more, so each is exact: a price flag always sits beside a difference
below 0, and a difference printed as 0 means the price equals the value. A JSON `rounded` may come in exponent form:
`-1E-7` is the same number as -0.0000001, written out in full when quoted.

1. **The grants, side by side:** one row per grant (number, holder label, kind, grant date) with the valuation in
   effect and its date, the value per share, the age in days and whole months, the date 12 calendar months after the
   valuation, the priced rounds since, the price less the value and the grant's flag codes, every cell as printed.
2. **Totals:** grants and grants flagged per kind and in all, as printed.
3. **Flags,** a section of their own: for each grant with a flag, each code named, with its meaning and its source from
   the table above, in the table's words. Leave none out. A grant with no flag is said to have raised none, never to be
   in order.
4. **83(b),** when any grant is restricted stock or an early-exercised option: the section above, its questions only.
5. **Assumptions** the answer leans on, a section of their own, quoted from the result with their sources
   (`valuation_in_effect`, `value_as_given`, `twelve_month_window`, `round_after_valuation`,
   `exercise_price_against_value`, `purchase_price_against_value`, `vesting_start`, `no_ruling`, any other the result
   lists). Say plainly that each is `unverified` where the result says so.
6. **Questions for counsel, the valuation provider and the accountant,** only those the result raises.
7. **Open asks:** every bracketed gap still open.
8. **Close:** this is not legal, tax or investment advice; no flag, and no absence of one, says a grant is compliant or
   inside a safe harbor, and the skill does not say whether to file an 83(b) election.

## Sources

- 26 CFR 1.409A-1, Code of Federal Regulations (2025 edition, govinfo.gov), read 2026-12-08. The exercise price:
  paragraph (b)(5)(i)(A)(1), "exercise price may never be less than the fair market value of the underlying stock". The
  12 months: paragraph (b)(5)(iv)(B)(2), "no more than 12 months before the relevant transaction". The start-up
  conditions the valuation question quotes, from the same paragraph: "10 years or more", "within the 90 days
  following", "at least five years of relevant experience".
- 26 U.S.C. 409A(a)(1)(B)(i), read 2026-12-08: the statute's words behind why these questions matter, "20 percent of
  the compensation". The skill never says whether, or how, they apply to any grant.
- 26 CFR 1.83-2, read 2026-12-07: https://www.law.cornell.edu/cfr/text/26/1.83-2
  Behind the 83(b) section. The person performing the services "may elect to include in gross income under section
  83(b) the excess (if any) of the fair market value of the property at the time of transfer" over what was paid for it.
- IRS Form 15620, "Section 83(b) Election" (Rev. 4-2025), read 2026-12-07: https://www.irs.gov/pub/irs-pdf/f15620.pdf
  Where the 83(b) questions point. "When to File" in its instructions gives the filing period, and this skill never
  repeats it; a copy also goes to "the person for whom the services are performed".
- Delaware Code, Title 8, § 141(f) (delcode.delaware.gov, Title 8, Chapter 1, Subchapter IV), read 2026-12-08: behind
  the grant-date question, "consent thereto in writing, or by electronic transmission". Quoted only for a company the
  founder says is a Delaware corporation.

Quote them only beside the flag or the question they stand behind, never as a ruling on a grant. The tool's own
assumption rows quote the two 26 CFR 1.409A-1 sentences; how the 12 months are counted (calendar months), which
valuation is in effect and which rounds count are the calculator's own reading, marked `unverified`, and stay questions
for counsel and the valuation provider. Never quoted: any figure for what a 409A valuation costs or how often one is
done, and any value per share the founder did not give.

## Limits

- Not investment, legal or tax advice. It never says a grant is compliant, meets section 409A or is inside a safe
  harbor; never says a valuation is reasonable, current or out of date beyond the tool's flag; never says a round is a
  material event; never estimates or suggests a fair market value or an exercise price; never says whether to file an
  83(b) election, and states no 83(b) deadline.
- No arithmetic outside the calculator's tools. Never work out how two of the founder's figures relate (a difference,
  a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a line or a table cell unless the founder's
  material states it or a tool returned it; quote both figures as stated instead ("from 2,000 to 4,500", never "more
  than doubled"). No age, difference or count is worked out in the answer: each comes from the tool.
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- Every date, value, price and share count is the founder's, from the company's records. It supplies none, and quotes
  no benchmark for how old a valuation may be beyond the regulation's own words, beside its flag.
- Holders are labels, never names; it never role-plays or speaks as a named investor, firm, valuation provider or
  regulator.
- It works from the founder's text and files the agent can read in this session, looks nothing up, and sends nothing
  anywhere.
