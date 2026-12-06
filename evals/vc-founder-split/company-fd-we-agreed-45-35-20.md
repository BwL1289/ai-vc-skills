# Eval 1: Company FD, "we agreed 45/35/20"

A test prompt for the `vc-founder-split` skill. The company is made up. The answer states the expected behaviour; it is
not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator founder_split` printed for these inputs; none is typed by hand. A run passes when it makes
the one tool call below (field order free, percents as strings), shows each founder's whole shares and share of the
fully diluted shares as printed, shows the equal split only as an arithmetic baseline, never says whether 45/35/20 is
fair, and computes nothing in its own text.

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
