---
name: vc-founder-split
description: Helps co-founders split founder equity and set up their first cap table with the equity calculator's founder_split tool. From the founders' own percents, points or share counts it works each founder's whole shares, their share of the founder stock and of the fully diluted shares once the option pool reserve is counted, vesting at a month on each founder's own terms, and what returns to the company if one leaves, beside the equal split as an arithmetic baseline. Paul Graham's equity equation tests a co-founder's stake through equity_employee, equity_dilution follows each founder's stake through planned rounds, and equity_cap_table_check ties the issued table out. Use when founders ask how should we split equity, how should we structure our cap table, is an equal split fair, is our co-founder worth 20%, how much does each of us own after the pool, what happens if one of us leaves, or what about 83(b) and IP assignment. It never picks a split and scores no factor. Not legal, tax or investment advice.
---

# VC founder split

Helps co-founders turn the split they agreed into a first cap table they can check, before they issue stock or raise.
The founders bring their own split, as percents of the founder stock, as points (3, 3, 2, 1) or as each founder's share
count, and the `equity_founder_split` tool works it exactly: each founder's whole shares, their share of the founder
stock and of the fully diluted shares once the option pool reserve is counted, vesting at a month on each founder's own
terms, and what returns to the company if one of them leaves, with the percents after it shown two ways. The equal
split sits beside it as an arithmetic baseline, never as a recommendation. When a co-founder's stake is in question,
Paul Graham's equity equation (paulgraham.com/equity.html) weighs it through `equity_employee` on the founders' own
estimate; `equity_dilution` follows each founder's stake through the rounds they plan; `equity_cap_table_check` ties out
the table once the stock is issued. The skill never says what split is fair, scores no factor (role, time, capital,
idea), and puts 83(b) timing and IP assignment to the founders' lawyer or accountant as questions.

## When to use it

- "How should we split equity?" "How should we structure our cap table?" "Is an equal split fair?" "Is our co-founder
  worth 20%?" "How much does each of us own after the pool?" "What happens if one of us leaves?" "Do we need an 83(b)?"
  "Who owns the code we wrote before we incorporated?"
- The founders' split, roles, start dates and vesting terms, typed in or in a draft founders' agreement or stock
  purchase agreement. Any of these may come as a file the agent can read in this session.
- Hand off:
  - A cap table already issued, tied out (every class added up, each percent beside its shares, SAFEs and notes not yet
    converted, shares held by people who have left): the vc-cap-table-check skill (preview).
  - How big an option pool the hiring plan needs until the next round, beside the pool a term sheet asks for: the
    vc-option-pool-plan skill (preview).
  - A raise's numbers checked before a VC reads them (valuation, percent sold, ownership after the round, runway): the
    vc-deal-math skill.
  - A term sheet's terms, founder vesting or acceleration an investor asks for included: the vc-term-sheet-review skill
    (preview).
  - One scenario on its own (a grant vesting month by month, a holder through rounds, what one hire is worth): the
    equity-calculator skill (`equity_vesting`, `equity_dilution`, `equity_employee`).

## Inputs

Ask once, in one message, for whatever is missing, by name. Never guess, and never fill a gap with a typical figure.
When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it yourself and list
what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees what was read
from each. A place you could not read (a slide that is only a picture, a page whose text did not come out, a file that
opened only in part) is listed as not read and asked for, never filled in from its title or the places around it, and a
figure is never read off a chart or a picture. Ask only for what you could not read and what the file does not show
(speaker notes, the figures behind a chart, an input below that it leaves out), and never ask the founder to paste what
you already read. When the founder cannot answer now, do not wait for them: go on with what was given (a call or step
that waits for an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from
the founder**, the open asks under that name; a live drill waits for the founder.

1. **The split, from the founders:** every founder the same way, as a percent of the founder stock (adding up to
   exactly 100), as points (normalised, so 3, 3, 2, 1 is a split in ninths), or as each founder's share count. A role
   label per founder if they want one (CEO, CTO), never a name: founders are numbered in the order given. Percents of
   the whole company with the pool counted in them (45, 27 and 18 beside a 10% pool) go in as points with the reserve:
   ask which the founders mean when they do not say. Points are normalised, so ask the founders to confirm that those
   percents and the pool make up the whole company before the call, and set each founder's printed "of fully diluted"
   figure beside the percent they stated, so any difference shows.
2. **The share base:** the founder stock to issue, or a fully diluted total (founder stock plus the pool), from the
   founders or their lawyer. With share counts the counts are the founder stock, and neither is given: founders who
   state a fully diluted total beside their counts give the pool as its own share count, asked for, never worked out.
3. **The option pool reserve:** a percent of the fully diluted shares or a share count, `0` for none. The tool takes a
   percent of the fully diluted shares only: ask which base a percent is on, and ask for a pool stated on the founder
   stock as a share count instead. With a fully diluted total it is required.
4. **Each founder's vesting terms, from their stock agreement:** the schedule in months, the cliff, the month their
   vesting starts counted from the split (negative for time credited before it), the acceleration term (none, a single
   trigger or a double trigger, with its percent), or that their stock is fully vested at issue. Never fill a term in,
   and supply no typical schedule: the tool flags a term left out, and a figure that reads it is not worked. The tool
   reads an acceleration percent as a percent of the shares still unvested when the trigger fires, never of the whole
   grant, so for a percent below 100 ask what it is of, as the stock agreement says (at 100 both readings vest every
   unvested share). A percent of the whole grant is worked as step 4 says, never turned into the tool's reading by hand.
5. **The months:** the month to work vesting at, when the founders want vested shares; a change of control month, when
   they want a sale worked; a departure, as which founder leaves and the month, counted from the split. When that
   founder has a double trigger and leaves at or after the sale, ask whether their stock agreement counts that
   departure as the termination the trigger needs: the tool refuses the call without the answer.
6. **For Paul Graham's equation:** the founders' own estimate of how much the co-founder raises the company's average
   outcome (a multiple, 1.5, or a percent gain), and the stake asked, as a percent of the whole company (ask which base
   it is on when the founders do not say). Never estimate it for them.
7. **For the rounds ahead:** each planned round as the percent sold and any new pool, or its pre-money and raise.
   Never invent one.

A missing input becomes a named gap, written as a bracketed ask: `[each founder's percent, points or share count]`,
`[the founder stock to issue, or the fully diluted total]`, `[the option pool, as a percent of the fully diluted shares
or a share count]`, `[founder 2's vesting start month, from the stock agreement]`, `[whether founder 2's leaving counts
as the termination their double trigger needs, as their stock agreement says]`, `[what founder 2's acceleration percent
is of (the unvested shares or the whole grant), as their stock agreement says]`. The split call waits for the split, the
share base and, with a fully diluted total, the reserve. Vesting terms may follow: while one is missing, the tool leaves
the figure that reads it unworked and names it.

## Steps

1. **List what the founders stated, word for word**: each founder's split and role, each vesting term, the share base,
   the pool and the months. Quote each figure as stated; never correct it before the call.
2. **Ask for what is missing, by name, in one message** (the inputs above), and make no `equity_founder_split` call
   until the split, the share base and any reserve a fully diluted total needs are given. A call that needs none of
   them (Paul Graham's equation, step 5, on the founders' own estimate and the stake asked) runs as soon as its own
   inputs are given, before the split's.
3. **Call `equity_founder_split`** with the founders' figures. Send percents and points as strings, share counts and
   months as whole numbers. The fields: each founder gives one of `percent`, `weight` (points) or `shares`, then
   `vesting_months`, `cliff_months`, `start_offset_months`, `acceleration` and `acceleration_percent`, or
   `fully_vested`; the share base is `founder_shares` or `fully_diluted_shares`; the pool is
   `reserve_percent_of_fully_diluted` or `reserve_shares`; the months are `as_of_month`, `change_of_control_month` and
   `departure_month`, with `departed_founder` the leaving founder's number; the founders' answer on whether that
   departure counts for a double trigger is `departure_counts_as_trigger`, `true` or `false` in JSON (`yes` or `no` on
   the command line). For example:

   ```json
   {
     "inputs": {
       "founders": [
         {
           "role": "CEO",
           "weight": "4",
           "vesting_months": 48,
           "cliff_months": 12,
           "start_offset_months": 0,
           "acceleration": "none"
         },
         {
           "role": "CTO",
           "weight": "3",
           "vesting_months": 48,
           "cliff_months": 12,
           "start_offset_months": 0,
           "acceleration": "none"
         },
         {
           "role": "Designer",
           "weight": "2",
           "vesting_months": 48,
           "cliff_months": 12,
           "start_offset_months": -12,
           "acceleration": "none"
         }
       ],
       "founder_shares": 9000000,
       "reserve_percent_of_fully_diluted": "10",
       "as_of_month": 24,
       "departed_founder": 3,
       "departure_month": 20
     }
   }
   ```

   Only when the tool is not in the session (search for it by name first), the same call from the command line:

   ```
   equity_calculator founder_split --founder-shares 9000000 --reserve-percent-of-fully-diluted 10 --founder "CEO: weight=4 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none" --founder "CTO: weight=3 vesting-months=48 cliff-months=12 start-offset-months=0 acceleration=none" --founder "Designer: weight=2 vesting-months=48 cliff-months=12 start-offset-months=-12 acceleration=none" --as-of-month 24 --departed-founder 3 --departure-month 20
   ```

   Part of what it prints (Company FW, made up: points 4, 3 and 2 over 9,000,000 founder shares with a 10% pool, the
   designer's vesting credited a year before the split, and the designer leaving at month 20):

   ```text
     Founder 1 (CEO): whole shares                                                                                         4,000,000  largest remainder; ties to the founder listed first
     Founder 1 (CEO): of fully diluted                                                                                      40.0000%  whole shares / FD
     Founder 3 (Designer): of fully diluted                                                                                 20.0000%  whole shares / FD
     Reserve (R)                                                                                                           1,000,000  floor(N·r/(1 - r))
     Fully diluted shares (FD)                                                                                            10,000,000  N + R
     Equal split (arithmetic baseline, not a recommendation): shares each                                                  3,000,000  N / n, exact, not whole shares
     Founder 3 (Designer) leaves at month 20: shares held                                                                  2,000,000  company clock; 32 months served on their vesting clock (t - start offset)
     Founder 3 (Designer): vested, kept                                                                                    1,333,333  vested when they leave, rounded down
     Founder 3 (Designer): unvested, returned to the company                                                                 666,667  back to the company, never to another founder
     Returned shares held (FD unchanged): Founder 3 (Designer), of fully diluted                                            13.3333%  shares after / FD
     Returned shares held: reserve with the returned shares added (if the board adds them to the pool)                      16.6667%  (R + returned) / FD
     Returned shares cancelled (FD - returned = 9,333,333): Founder 1 (CEO), of the shares left                             42.8571%  one of two views; the stock agreement and the board decide which applies
     Flag                                                                                                         weights_normalised  The split was given as points: each founder's share is their points over the points in all, normalised, not a percent anyone typed
     Flag                                                                                                       vesting_terms_differ  The founders whose vesting is worked are not all on the same terms (schedule, cliff, start month, acceleration term or acceleration percent)
   ```

   The designer's year of credit puts 32 months on their vesting clock when they leave at month 20, so they keep
   1,333,333 shares and 666,667 return to the company. With the returned shares held by the company they have 13.3333%
   of the fully diluted shares (and the pool would be 16.6667% if the board added them to it); with them cancelled, the
   CEO has 42.8571% of the shares left. Neither view is the result: the stock agreement and the board decide.

4. **Read the result before answering**: each row of `founders` (`agreed_fraction`, `whole_shares`, `whole_fraction`,
   `fully_diluted_fraction`), `reserve`, `equal_split`, each row of `vesting` with its `status` and `missing`,
   `departure` with its `status`, `kept` (with `kept_on_schedule` and `kept_by_acceleration`, its two parts),
   `returned`, `held` and `cancelled`, every code in `flags`, and `assumptions`. A refusal or a tool error is the answer
   for those inputs: relay its reason and ask for what it names (`percents_do_not_add_to_100`: the percents as the
   founders mean them, or points; `reserve_missing`: the pool; `departure_trigger_missing`: the founders' answer from
   that stock agreement). Never work around it.

   A founder whose acceleration percent is of the whole grant and below 100 (Inputs item 4): wherever their row or the
   departure shows `acceleration_fired` true, say beside those figures that the tool read the percent as one of the
   unvested shares, so they do not follow that founder's agreement. When that founder's `start_offset_months` is 0, so
   their vesting clock is the company's, work each such figure again with `equity_vesting`: `grant_shares` their whole
   shares as printed; `total_months` their `vesting_months`; `cliff_months`, `acceleration`, `acceleration_percent` and
   `change_of_control_month` as given; `acceleration_base` `grant`; `share_rounding` `whole_shares` (the split rounds
   down too); `month` the figure's month (the month asked about, or the departure month for what they keep); and, for a
   figure at or after their departure, `termination_month` their departure month. With any other start month keep it
   open: `[founder 2's vested shares with acceleration of the whole grant, from their lawyer]`.

5. **Paul Graham's equity equation, when a co-founder's stake is in question.** The essay's test, as the calculator
   quotes it, is that giving up stock is worth it when the deal "improves your average outcome enough that the (100 -
   n)% you have left is worth more than the whole company was before". Call `equity_employee` with the founders' own
   estimate as `outcome_multiplier` (or `gain_percent`) and the stake asked as `offered_percent`, each as a string, and
   quote its break-even stake and offer verdict as printed. `offered_percent` is a percent of the whole company (the
   fully diluted shares): pass a stake the founders state of the whole company as they state it, a stake that is the
   co-founder's place in the split as their "of fully diluted" figure as the split printed it, and ask the founders
   which base they mean when they do not say. A stake given in percents or points of the founder stock is a different
   number once the pool is counted, so it never goes in as it stands. A co-founder who puts in cash for stock is a sale
   of stock: `equity_investor` with the stake (`equity_percent`) and the founders' estimate. The equation weighs what
   the stake costs against what the co-founder adds, on the founders' estimate; it never says what any founder deserves.
   When the founders question no one's stake, it may be offered in one line, for any founder's; single out none.
6. **Each founder's stake through the rounds they plan**: `equity_dilution`, with `holder_percent` the founder's "of
   fully diluted" percent as the split printed it (four places) and each planned round from the founders. Say the path
   starts from that printed percent.
7. **The issued table**: once the stock is issued, tie the cap table out with `equity_cap_table_check` (the
   vc-cap-table-check skill), each founder's line marked `founder`.
8. **Write the founders' conversation draft**: a short note the founders can use among themselves, in their own words.
   It states the split they gave with the reasons they gave for it, quoted as they said them; the tool's figures as
   printed (whole shares, of fully diluted, vested at the month asked, what returns if one leaves); the equal split
   only as arithmetic, labelled "arithmetic baseline, not a recommendation" here too, never "for reference"; and the
   questions for their lawyer or accountant below. It adds no reason the founders did not give, never says what is fair,
   ranks no founder's contribution, and holds no figure a tool did not print.

## Flags

The result's `flags` holds codes only; this table is what each one means for the founders. The text report prints the
tool's words beside each flag, and the MCP result gives the same words in its What each flag means text. None says what
split is fair.

| Flag                             | What it means for the founders                                                                                                                                                                     | What to prepare or ask                                                            |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| `weights_normalised`             | The split was given as points: each founder's share is their points over the points in all, not a typed percent.                                                                                   | Quote the shares as printed, and say they come from the founders' points.         |
| `founder_gets_no_stock`          | A founder's percent, points or share count is 0, so they get no founder stock; the equal split leaves them out.                                                                                    | Confirm with the founders that the 0 is meant.                                    |
| `split_rounded_to_whole_shares`  | A founder's exact share is not a whole number of shares, so whole shares come by largest remainder.                                                                                                | Quote the whole shares; each is within one share of the exact split.              |
| `rounding_tie_broken_by_order`   | Founders tied for the shares left over; the order they are listed in decided which of the tied founders got them.                                                                                  | Say the listing order decided which tied founders got the shares left over.       |
| `founder_rounded_to_zero_shares` | A founder with a share above 0 gets no whole share at this founder stock.                                                                                                                          | Ask the founders for a larger founder stock.                                      |
| `no_reserve_given`               | No option pool reserve is given, so the fully diluted shares are the founder stock alone.                                                                                                          | Ask whether a pool is planned; a later pool dilutes every founder alike.          |
| `reserve_rounded`                | The reserve, given as a percent, is not a whole number of shares, so it is rounded down; its percent of the fully diluted shares is then just below the target, though the two can print the same. | Quote the exact and whole reserve; a pool needed exactly is given in shares.      |
| `vesting_not_given`              | A founder gave no vesting terms and is not marked fully vested, so nothing of theirs is worked.                                                                                                    | Ask for that founder's terms from their stock agreement.                          |
| `vesting_field_missing`          | A founder gave some vesting terms but left out the schedule, cliff or start month (always asked for), or an acceleration term a figure reads; nothing is filled in.                                | Ask for each missing term the row or the departure names.                         |
| `acceleration_not_given`         | A founder's vesting is worked without an acceleration term, because no figure here reads one.                                                                                                      | Ask for the term (none, single or double trigger) before any sale is worked.      |
| `vesting_terms_differ`           | The founders whose vesting is worked are not all on the same terms.                                                                                                                                | Quote each founder's terms as given; ask the lawyer if the difference is meant.   |
| `founder_fully_vested_at_issue`  | A founder's stock is marked fully vested at issue, so none of it returns to the company if they leave.                                                                                             | Confirm it with the founders and their stock agreement.                           |
| `no_as_of_month_given`           | Vesting is given but no month is asked about, so vested and unvested shares are not worked; a departure, when one is given, still is, unless a term it reads is missing.                           | Ask which month the founders want vesting worked at.                              |
| `acceleration_fired`             | Acceleration fired by the month asked about or at the departure; the row or the departure lines show the shares it added.                                                                          | Quote the shares it added and the company month it fired.                         |
| `departure_before_cliff`         | The departed founder leaves before their cliff or their vesting start and keeps nothing: all of their shares return to the company.                                                                | Ask the lawyer how the stock agreement treats it.                                 |
| `departure_after_as_of_month`    | The departed founder leaves after the month asked: the row shows vesting so far, a worked departure the rest.                                                                                      | Quote both, each named.                                                           |
| `departure_not_worked`           | Terms the departure reads are missing, so what returns to the company is not worked.                                                                                                               | Ask for the terms the departure lines name, or whether the stock is fully vested. |

## Questions for the lawyer or accountant

The tool works arithmetic on the founders' terms. These are the questions its result can raise that only the founders'
lawyer or accountant can settle; ask the ones the founders' situation calls for, and never answer them yourself:

- 83(b): does any founder's stock need an 83(b) election, by when must it be filed and counted from which date, and has
  it been filed? The skill states no deadline itself. Asked for one, point to "When to File" in the instructions of IRS
  Form 15620 (Sources) and keep the question for the lawyer or accountant.
- IP assignment: does each founder's agreement assign to the company what they built for it, including work done before
  the company existed?
- Vesting: what start date does each stock agreement give, and does it credit time before the split?
- Departure: does the company keep a right to buy back unvested shares when a founder leaves, at what price, and are
  returned shares cancelled or held (the two views)?
- Acceleration: which departures count as the termination a double trigger needs, and is each acceleration percent of
  the shares still unvested when it fires or of the whole grant?
- The pool: has the board approved the option plan and its reserve?

## Answering

Lead with the split side by side, then vesting, the departure, the flags and the questions. Use the tool's printed
values (`rounded` with its unit, or the exact fraction when precision matters); never round again or recompute. A value
whose unit is `fraction` is a share of the whole: show it as a percent by moving the decimal point of its `rounded`
value two places to the right, keeping every digit (0.133333 is 13.3333%), which is what the command line's report
prints. That is a change of notation, not a calculation.

1. **The split, side by side:** one row per founder (number and role) with the split as given, the whole shares, the
   share of the founder stock and the share of the fully diluted shares, then one row labelled "Equal split (arithmetic
   baseline, not a recommendation)" with its shares and percents, every cell as the tool printed it. Then the founder
   stock, the reserve (the exact count too when it was rounded) and the fully diluted shares.
2. **Vesting:** each founder's terms, vested and unvested shares at the month asked about, or the terms missing.
3. **A departure:** what the founder keeps and what returns to the company, then the two views side by side, the
   returned shares held and cancelled, each labelled, neither called the result; the stock agreement and the board
   decide which applies.
4. **Paul Graham's equation and the rounds ahead,** when run: the break-even stake and the offer verdict, and each
   founder's path, as printed.
5. **Flags,** a section of their own: one line per code in `flags`, the code named, with its meaning from the table
   above, in the table's words. Leave none out, and never fold one into another line in its place.
6. **Assumptions** the answer leans on, a section of their own, quoted from the result with their sources
   (`split_mode`, `reserve_rule`, `whole_shares`, `equal_baseline`, `vesting_clock`, `acceleration_base` when a sale is
   worked with a trigger, `departure_rule`, `returned_shares`, any other the result lists). Say plainly that each is
   `unverified` where the result says so.
7. **Questions for the lawyer or accountant,** only those the founders' situation raises.
8. **Open asks:** every bracketed gap still open.
9. **The founders' conversation draft** from step 8.
10. **Close:** this is not legal, tax or investment advice, and the skill does not say which split to choose.

## Sources

- Paul Graham, "The Equity Equation" (July 2007): https://paulgraham.com/equity.html
  The test step 5 runs through `equity_employee`: giving up n% is worth it when the trade "improves your average
  outcome enough that the (100 - n)% you have left is worth more than the whole company was before", as the
  calculator quotes it. The essay works it for an investor and for a hire; using it for a co-founder's stake is this
  skill's own application, unverified.
- Sam Altman, "Employee Equity" (18 April 2014): https://blog.samaltman.com/employee-equity
  The source the calculator's `vesting_rule` and `fully_diluted_basis` rows give, for the vesting schedule's shape
  and for measuring a stake against the fully diluted shares. The skill never uses it as a schedule to apply.
- Cooley GO, "Founder Basics: Founder's Stock, Vesting and Founder Departures" (2014, last reviewed 1 April 2022), read
  2026-12-07: https://www.cooleygo.com/founder-basics-founders-stock/
  What four terms mean. Vesting: "if the Founder leaves the company before the stock is fully vested, the company has
  the right to buy back the unvested shares". A cliff: the time a founder "must be with the company" before they "vest
  the first increment", its length the founders' own, from their stock agreement. Credit for time served (a negative
  start month in the call): "Often Founders are given some retroactive vesting credit for work done before the company
  was incorporated." Acceleration: a single trigger "accelerates the vesting of any unvested shares as of the time of
  the sale"; a double trigger does so "if the company is sold and the employee is terminated without cause within some
  time period following the closing of the sale."
- Clerky, "What are customary stock vesting terms for startup founders?" (last updated 6 March 2024), read 2026-12-07:
  https://help.clerky.com/article/1736-what-are-customary-stock-vesting-terms-for-startup-founders
  Credit for time served again: terms may "credit the founder for at least some of the time spent working full-time on
  the startup prior to the issuance of the founder's shares."
- 26 CFR 1.83-2, read 2026-12-07: https://www.law.cornell.edu/cfr/text/26/1.83-2
  Behind the 83(b) question. The person performing the services "may elect to include in gross income under section
  83(b) the excess (if any) of the fair market value of the property at the time of transfer" over what was paid for it.
- IRS Form 15620, "Section 83(b) Election" (Rev. 4-2025), read 2026-12-07: https://www.irs.gov/pub/irs-pdf/f15620.pdf
  Where the 83(b) question points. "When to File" in its instructions gives the filing period, and this skill never
  repeats it; a copy also goes to "the person for whom the services are performed".
- Cooley GO glossary, "Inventions Assignment Agreement", read 2026-12-07:
  https://www.cooleygo.com/glossary/inventions-assignment-agreement/
  Behind the IP assignment question. Founders typically see these provisions "in both an initial intellectual property
  assignment agreement" when the company is formed and "in a CIIAA or independent contractor agreement entered into in
  connection with their ongoing service relationship" (a CIIAA is a confidential information and invention assignment
  agreement).

Quote the last five only to say what a term means, or beside the question they stand behind, never as the founders'
terms. The Cooley GO and Clerky articles also describe schedules, cliffs and acceleration they call typical or
customary: none is a term to use, and every vesting term stays the founders' own, from their stock agreement. What
that agreement says (its start date, its buy-back price, which departures count for a double trigger), whether an
83(b) election is needed and what an IP assignment covers stay questions for the founders' lawyer or accountant. No
source here changes the result's assumption rows: one marked `unverified` is still called that.

Never quoted: any data on how founders split equity, any advice on what split is fair, and any formula that scores
founders' contributions. The flag meanings, the two departure views and the conversation draft are this skill's own
judgment, unverified.

## Limits

- Not investment, legal or tax advice. It never says what split is fair or which split to choose, never calls the
  equal split a recommendation, and never says what a founder deserves.
- No arithmetic outside the calculator's tools. Never work out how two of the founder's figures relate (a difference,
  a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a line or a table cell unless the founder's
  material states it or a tool returned it; quote both figures as stated instead ("from 2,000 to 4,500", never "more
  than doubled"). The founders' split less the equal split is not shown: neither is a reference for the other.
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- Every percent, point, share count, vesting term, month and estimate is the founders'. It supplies no typical split,
  vesting schedule, cliff, pool size or acceleration term, and quotes no benchmark: none is applied. The `vesting_rule`
  assumption's source is quoted as the source of the formula's shape only, never offered as a schedule to use.
- It scores no factor (role, time, capital, idea) and builds no weighting formula of its own: the points are the
  founders' own numbers. Paul Graham's equation runs only on the founders' own estimate.
- It states no 83(b) deadline and rules on no IP assignment, vesting start, repurchase right or departure: those are
  questions for the founders' lawyer or accountant.
- It never role-plays or speaks as a named investor or firm, and never names a firm as a fit. Asked to "be" an investor,
  it says in one line that it keeps the founders as the user, and offers the investor's likely question (how was the
  split decided, and does everyone vest?) as a lens, answered by the founders' own terms.
- The split holds the founders and the reserve only, and one departure: an investor, a SAFE or an advisor grant goes to
  `equity_cap_table_check` or `equity_round` (the vc-cap-table-check skill, the equity-calculator skill).
- Each founder carries one acceleration term, a single or a double trigger, never both. Stock partly vested at issue
  goes in only as a schedule and a vesting start month the founders or their lawyer give, never converted by you; when
  it has no such form in whole months, that founder's vesting is not worked and stays an open question. Founders who
  give share counts give no fully diluted total (the tool refuses one): ask for the pool as its own share count, never
  take it as the total less the counts.
- It works from the founders' text and files the agent can read in this session, looks nothing up, and sends nothing
  anywhere.
