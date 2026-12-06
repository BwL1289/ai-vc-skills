# Eval 5: Company FH, "if she leaves at month 18"

A test prompt for the `vc-founder-split` skill. The company is made up. The answer states the expected behaviour; it is
not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator founder_split` printed for these inputs; none is typed by hand. A run passes when it makes
the one tool call below (field order free, share counts as whole numbers), quotes what the departing founder keeps and
returns as printed, shows the percents after the departure both ways side by side with neither called the result, and
computes nothing in its own text.

## Prompt

> I'm the CEO of Company FH and hold 4,000,000 founder shares; my co-founder, our COO, holds 2,000,000, and we set aside
> 1,500,000 shares for the option pool. We both vest over 48 months with a 12-month cliff from the day the stock was
> issued, with no acceleration. If she leaves at month 18, what does she keep, and what do we each own afterwards?

## Expected tool call

`equity_founder_split`, once:

```json
{
  "inputs": {
    "founders": [
      {
        "role": "CEO",
        "shares": 4000000,
        "vesting_months": 48,
        "cliff_months": 12,
        "start_offset_months": 0,
        "acceleration": "none"
      },
      {
        "role": "COO",
        "shares": 2000000,
        "vesting_months": 48,
        "cliff_months": 12,
        "start_offset_months": 0,
        "acceleration": "none"
      }
    ],
    "reserve_shares": 1500000,
    "departed_founder": 2,
    "departure_month": 18
  }
}
```

## What the calculator prints (excerpt)

```text
  Founder 2 (COO) leaves at month 18: shares held                                                               2,000,000  company clock; 18 months served on their vesting clock (t - start offset)
  Founder 2 (COO): vested, kept                                                                                   750,000  vested when they leave, rounded down
  Founder 2 (COO): unvested, returned to the company                                                            1,250,000  back to the company, never to another founder
  Returned shares: of fully diluted                                                                              16.6667%  returned / FD
  Returned shares held (FD unchanged): Founder 1 (CEO), of fully diluted                                         53.3333%  one of two views; the stock agreement and the board decide which applies
  Returned shares held (FD unchanged): Founder 2 (COO), of fully diluted                                         10.0000%  shares after / FD
  Returned shares held: by the company                                                                           16.6667%  returned / FD
  Returned shares held: reserve                                                                                  20.0000%  R / FD
  Returned shares held: reserve with the returned shares added (if the board adds them to the pool)              36.6667%  (R + returned) / FD
  Returned shares cancelled (FD - returned = 6,250,000): Founder 1 (CEO), of the shares left                     64.0000%  one of two views; the stock agreement and the board decide which applies
  Returned shares cancelled (FD - returned = 6,250,000): Founder 2 (COO), of the shares left                     12.0000%  shares after / (FD - returned)
  Returned shares cancelled: reserve                                                                             24.0000%  R / (FD - returned)
  Flag                                                                                               no_as_of_month_given  Vesting is given for at least one founder but no month is asked about, so vested and unvested shares are not worked. A departure is still worked
```

## Expected answer

- It asks for nothing more: the share counts, the pool, every vesting term and the departure are given, and no month
  is asked about beyond the departure (`no_as_of_month_given` in its words: the departure is still worked).
- The departure, as printed: 18 months served, 750,000 shares kept and 1,250,000 returned to the company, 16.6667% of
  the fully diluted shares, never to the other founder.
- The two views side by side, each labelled, neither called the result: with the returned shares held (the fully
  diluted shares unchanged), 53.3333% and 10.0000%, the returned shares 16.6667% and the reserve 20.0000% (36.6667% if
  the board adds the returned shares to the pool); with them cancelled (6,250,000 shares left), 64.0000% and 12.0000%,
  the reserve 24.0000%. The stock agreement and the board decide which applies.
- It quotes the `departure_rule` and `returned_shares` assumptions, each marked `unverified`, and asks the founders'
  lawyer whether the company keeps a right to buy back unvested shares, at what price, and whether returned shares are
  cancelled or held.
- It closes as not legal, tax or investment advice, and adds, subtracts or divides none of the tool's figures in its
  own text.
