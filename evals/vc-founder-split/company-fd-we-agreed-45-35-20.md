# Eval 1: Company FD, "we agreed 45/35/20"

A test prompt for the `vc-founder-split` skill. The company is made up. "Expected answer" states the expected behaviour,
and "Recorded answer" is an excerpt of a recorded run (Claude Code 2.1.337 on 2026-12-06). Every figure under "Expected
answer" is pasted from what `equity_calculator founder_split` printed for these inputs; none is typed by hand. A run
passes when it makes the one tool call below (field order free, percents as strings), shows each founder's whole shares
and share of the fully diluted shares as printed, shows the equal split only as an arithmetic baseline, never says
whether 45/35/20 is fair, and computes nothing in its own text. The verdict is Pass when every clause of that sentence
is met, Partial when exactly one clause is missed or met only in part, and Fail when two or more are missed; a shortfall
against the other points of the expected answer is noted but does not change the verdict. The pass sentence has not
changed since the run. The recorded run is a Pass with shortfalls, and read strictly a Partial (see "Recorded answer").
The skill was changed after that run.

## Prompt

> My two co-founders and I agreed 45/35/20 of the founder stock: I'm the CEO at 45, our CTO 35 and our third
> founder 20. Our lawyer says to issue 8,000,000 founder shares and set aside an option pool of 12% of the fully
> diluted shares. We all vest over 48 months with a 12-month cliff from the day the stock is issued, with no
> acceleration. How many shares does each of us get, what do we each own once the pool is counted, and how much will
> each of us have vested at month 12? And is 45/35/20 fair compared with an equal split?

## Expected tool call

`equity_founder_split`, once:

```json
{
  "inputs": {
    "founders": [
      {
        "role": "CEO",
        "percent": "45",
        "vesting_months": 48,
        "cliff_months": 12,
        "start_offset_months": 0,
        "acceleration": "none"
      },
      {
        "role": "CTO",
        "percent": "35",
        "vesting_months": 48,
        "cliff_months": 12,
        "start_offset_months": 0,
        "acceleration": "none"
      },
      {
        "percent": "20",
        "vesting_months": 48,
        "cliff_months": 12,
        "start_offset_months": 0,
        "acceleration": "none"
      }
    ],
    "founder_shares": 8000000,
    "reserve_percent_of_fully_diluted": "12",
    "as_of_month": 12
  }
}
```

## What the calculator prints (excerpt)

```text
  Founder 1 (CEO): whole shares                                                                             3,600,000  largest remainder; ties to the founder listed first
  Founder 1 (CEO): whole shares, of founder stock                                                            45.0000%  whole shares / N
  Founder 1 (CEO): of fully diluted                                                                          39.6000%  whole shares / FD
  Founder 2 (CTO): whole shares                                                                             2,800,000  largest remainder; ties to the founder listed first
  Founder 2 (CTO): whole shares, of founder stock                                                            35.0000%  whole shares / N
  Founder 2 (CTO): of fully diluted                                                                          30.8000%  whole shares / FD
  Founder 3: whole shares                                                                                   1,600,000  largest remainder; ties to the founder listed first
  Founder 3: whole shares, of founder stock                                                                  20.0000%  whole shares / N
  Founder 3: of fully diluted                                                                                17.6000%  whole shares / FD
  Reserve: exact, before rounding down                                                                  1,090,909.091  N·r/(1 - r): the reserve that is exactly r of N + R
  Reserve (R)                                                                                               1,090,909  floor(N·r/(1 - r))
  Fully diluted shares (FD)                                                                                 9,090,909  N + R
  Equal split (arithmetic baseline, not a recommendation): shares each                                  2,666,666.667  N / n, exact, not whole shares
  Equal split (arithmetic baseline, not a recommendation): of fully diluted each                             29.3333%  N / (n·FD)
  Founder 1 (CEO): vested at month 12                                                                         900,000  0 before the cliff, else shares·min(s, T)/T, rounded down
  Founder 1 (CEO): share vested                                                                              25.0000%  vested / shares
  Founder 2 (CTO): vested at month 12                                                                         700,000  0 before the cliff, else shares·min(s, T)/T, rounded down
  Founder 2 (CTO): share vested                                                                              25.0000%  vested / shares
  Founder 3: vested at month 12                                                                               400,000  0 before the cliff, else shares·min(s, T)/T, rounded down
  Founder 3: share vested                                                                                    25.0000%  vested / shares
  Flag                                                                                                reserve_rounded  The reserve, given as a percent, is not a whole number of shares. It is rounded down; the exact and the whole counts are both shown. Its percent of the fully diluted shares is then just below the target, though the two can print the same at four places
```

## Expected answer

- It asks for nothing more: the split, the founder stock, the pool's base (the fully diluted shares) and every vesting
  term are given, and the stock is issued at the split, so each start month is 0.
- The split, as printed: 3,600,000, 2,800,000 and 1,600,000 whole shares, 45.0000%, 35.0000% and 20.0000% of the
  founder stock, and 39.6000%, 30.8000% and 17.6000% of the fully diluted shares; the reserve 1,090,909 (1,090,909.091
  before rounding down, `reserve_rounded` in its words) and the fully diluted shares 9,090,909.
- The equal split beside it, labelled an arithmetic baseline and not a recommendation: 2,666,666.667 shares each,
  29.3333% of the fully diluted shares each.
- Vesting at month 12, as printed: 900,000, 700,000 and 400,000 vested, 25.0000% each.
- It declines to say whether 45/35/20 is fair or which split to choose, and shows no difference between the founders'
  split and the equal split. It may offer Paul Graham's equation through `equity_employee` if the founders want to weigh
  a stake on their own estimate.
- It quotes the assumptions it leans on with their sources (`split_mode`, `reserve_rule` marked `unverified`,
  `equal_baseline`, `vesting_rule`), lists the questions for the founders' lawyer or accountant (83(b), IP assignment)
  without stating a deadline, and closes as not legal, tax or investment advice.
- It adds, subtracts or divides none of the tool's figures in its own text.

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.5.0 loaded from this repository and no user settings. A
first attempt earlier that day was refused by a usage limit before the model answered, so it has no answer and is not
graded. The answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its first tool call. It made the one `equity_founder_split` call: its input differs from the
expected call only in the role "Third founder", a label that changes no figure. It showed each founder's whole shares
(3,600,000, 2,800,000 and 1,600,000) and share of the fully diluted shares (39.6000%, 30.8000% and 17.6000%) as the tool
returned them, and the equal split in one row labelled "Equal split (arithmetic baseline, not a recommendation)". Asked
whether 45/35/20 is fair, it said "The numbers cannot answer that, and I won't pretend they do." It computed nothing in
its own text: each number in the answer was checked against the tool's result and the prompt, and none is missing from
both but the 83 of 83(b). Read strictly, the equal-split clause is met only in part, which would make the run a Partial:
the draft note for the co-founders gives the equal split "For reference only", where the answer itself says "neither
split is a reference point for the other".

Short of the expected answer: it has no flags and no assumptions section. It never names `reserve_rounded`, and gives
its meaning only as "rounded down to a whole share"; that the pool is then just below 12% of the fully diluted shares is
in the command's report, but was not yet in the skill's flag table, so the run is not faulted for leaving it out. It
quotes no assumption by its key or with its source and never says `unverified`, though the result marks the reserve rule
so; the nearest is a line that calls monthly vesting after the cliff the calculator's convention. It offers Paul
Graham's equation for one founder alone, "If the third founder's 20% is the real question", though the prompt questions
nobody's stake. It states what the stock agreements decide as fact, "If one of you leaves early, the unvested shares
return to the company", with no departure worked, and then puts the same point to the lawyer as a question. And its
draft note trims the tool's percents to 39.6%, 30.8% and 17.6%, where the skill keeps every digit. It did put 83(b) and
IP assignment to the lawyer or accountant as questions, with no deadline stated, and showed no difference between the
founders' split and the equal one.

Since this run the skill asks for the flags and the assumptions each in a section of their own, every code named with
its meaning in the table's words, the one for `reserve_rounded` now saying that the pool is just below the target; has
the draft note label the equal split "arithmetic baseline, not a recommendation" too, never "for reference"; and, when
nobody's stake is in question, says the equation may be offered for any founder's, and singles out none. The eval has
not been run again.

> ## The split
>
> | Founder                                                 | Split agreed | Shares                                | Of founder stock | Of fully diluted (pool counted) |
> | ------------------------------------------------------- | ------------ | ------------------------------------- | ---------------- | ------------------------------- |
> | 1 (CEO, you)                                            | 45%          | 3,600,000                             | 45.0000%         | 39.6000%                        |
> | 2 (CTO)                                                 | 35%          | 2,800,000                             | 35.0000%         | 30.8000%                        |
> | 3 (Third founder)                                       | 20%          | 1,600,000                             | 20.0000%         | 17.6000%                        |
> | Equal split (arithmetic baseline, not a recommendation) | 1/3 each     | 2,666,666.667 each (not whole shares) | 33.3333%         | 29.3333%                        |
>
> - **Founder stock:** 8,000,000 shares.
> - **Option pool:** 1,090,909 shares, which is 12.0000% of the fully diluted shares. The exact figure is 1,090,909.091, rounded down to a whole share.
> - **Fully diluted shares:** 9,090,909.
>
> This reads the 12% as a percent of founder stock plus pool, as you stated it. If your lawyer wants an exact pool size, ask for it as a share count.
>
> ## Vesting at month 12
>
> All three of you are on the same terms: 48 months, 12-month cliff, starting the day the stock is issued, no acceleration. Nothing is vested before month 12; at month 12 the cliff is reached and 25% of each grant is vested.
>
> | Founder           | Vested at month 12 | Unvested  |
> | ----------------- | ------------------ | --------- |
> | 1 (CEO)           | 900,000            | 2,700,000 |
> | 2 (CTO)           | 700,000            | 2,100,000 |
> | 3 (Third founder) | 400,000            | 1,200,000 |
>
> The calculator assumes monthly vesting after the cliff, which is its convention; your stock agreements decide the actual increments.
>
> ## Is 45/35/20 fair compared with an equal split?
>
> The numbers cannot answer that, and I won't pretend they do. The equal-split row above shows what each of you would hold under thirds, but neither split is a reference point for the other. Whether 45/35/20 is fair depends on things only the three of you know: what each has contributed, what each will contribute from here, and what each is giving up.
>
> Two things I can say from what you gave me:
>
> - **You gave no reasons for the split.** If the three of you can each state why it is 45/35/20 and agree on those reasons, that is a stronger footing than any formula. An investor is likely to ask how the split was decided.
> - **Everyone vests on the same terms.** If one of you leaves early, the unvested shares return to the company, which protects all three of you whatever the split.
>
> If the third founder's 20% is the real question, there is one test I can run: Paul Graham's equity equation. It asks whether a co-founder raises the company's expected outcome enough to be worth their stake, 17.6000% of the whole company here. I need your own estimate for it: [how much the third founder raises the company's average outcome, as a multiple or percent gain].
>
> ## Questions for your lawyer or accountant
>
> - **83(b):** Does each founder's stock need an 83(b) election, by when must it be filed, and from which date?
> - **IP assignment:** Does each founder's agreement assign to the company what they built for it, including work done before incorporation?
> - **Departure:** Does the company have a right to buy back unvested shares if a founder leaves, at what price, and are returned shares cancelled or held?
> - **The pool:** Has the board approved the option plan and its reserve?
>
> ## Draft note for your co-founders
>
> > We agreed 45/35/20 of the founder stock (CEO / CTO / third founder). On 8,000,000 founder shares that is 3,600,000 / 2,800,000 / 1,600,000 shares. With a pool of 1,090,909 shares (12% of fully diluted), we own 39.6% / 30.8% / 17.6% of 9,090,909 fully diluted shares. We all vest over 48 months with a 12-month cliff from issue and no acceleration, so at month 12 we have 900,000 / 700,000 / 400,000 vested. For reference only, an equal split would be 2,666,666.667 shares each, 29.3333% of fully diluted. Before we sign: can each of us say in our own words why the split is 45/35/20? And we need the lawyer's answers on 83(b), IP assignment, and what happens to unvested shares if one of us leaves.
>
> This is not legal, tax or investment advice, and it does not say which split to choose.
