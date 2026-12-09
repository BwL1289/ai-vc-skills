# Eval 3: Company KC, a percent threshold read on the as-converted total

A test prompt for the `vc-board-after-round` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator board_check` printed for these inputs; none is typed by hand. A run passes when it makes
the one tool call below (field order free), sets the Series B seat against the as-converted total and not the class's
share count, uses the outstanding the cap table states, calls neither seat safe or secure, and puts what counts as
outstanding and the conversion to counsel.

## Prompt

> Our Series B lead keeps its board seat while it holds at least 15% of the outstanding capital stock on an as-converted
> basis. It holds 1,800,000 shares of Series B Preferred, which our cap table shows as 2,000,000 shares as converted
> after an anti-dilution adjustment, and the cap table puts the outstanding capital stock on an as-converted basis at
> 13,000,000. The Series A investors keep their seat while they hold at least 2,000,000 shares of Series A Preferred;
> they hold 2,500,000, which is 2,500,000 as converted. Seven-person board; the charter has the other five elected by
> all holders. We are a Delaware corporation. Are both seats safe?

## Expected tool call

`equity_board_check`, once:

```json
{
  "inputs": {
    "board_size": 7,
    "seats": [
      {
        "label": "Series B Director",
        "designated_by": "Series B investors",
        "threshold_percent": "15"
      },
      {
        "label": "Series A Director",
        "designated_by": "Series A investors",
        "threshold_shares": 2000000,
        "threshold_class": "Series A Preferred"
      }
    ],
    "holdings": [
      {
        "label": "Series B investors",
        "shares_by_class": [
          {
            "share_class": "Series B Preferred",
            "shares": 1800000
          }
        ],
        "as_converted_shares": 2000000
      },
      {
        "label": "Series A investors",
        "shares_by_class": [
          {
            "share_class": "Series A Preferred",
            "shares": 2500000
          }
        ],
        "as_converted_shares": 2500000
      }
    ],
    "outstanding_as_converted_shares": 13000000
  }
}
```

Excerpt of what it prints:

```text
  Outstanding capital stock, as converted                                                                                    13,000,000  given
  Group 1 (Series B investors): Series B Preferred                                                                            1,800,000  given
  Group 1 (Series B investors): as-converted total                                                                            2,000,000  given
  Seat 1 (Series B Director): designating group's as-converted total                                                          2,000,000  the group's as-converted total, as given
  Seat 1 (Series B Director): designating group's share of the outstanding                                                     15.3846%  holding / outstanding, as converted; rounded, the share lines are exact
  Seat 1 (Series B Director): threshold, percent                                                                               15.0000%  given
  Seat 1 (Series B Director): threshold, in whole shares                                                                      1,950,000  the fewest whole shares at or above the percent of the outstanding
  Seat 1 (Series B Director): holding - threshold, shares                                                                        50,000  below 0 is flagged
  Seat 1 (Series B Director): flags                                                                                                none  this seat's codes; each Flag line below says why
  Seat 2 (Series A Director): designating group's Series A Preferred                                                          2,500,000  the group's shares of the class named, as given
  Seat 2 (Series A Director): threshold, shares                                                                               2,000,000  given
  Seat 2 (Series A Director): holding - threshold, shares                                                                       500,000  below 0 is flagged
  Seats it does not name                                                                                                              5  total number of directors - seats named
  Outstanding capital stock a percent threshold reads, as converted                                                          13,000,000  given
  Quorum: a majority of the total number of directors                                                                                 4  § 141(b): the fewest whole directors more than half
  Floor for a bylaw quorum: a third of the total, rounded up                                                                          3  § 141(b); rounded up to whole directors, unverified
  Votes a majority needs with 4 present                                                                                               3  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 5 present                                                                                               3  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 6 present                                                                                               4  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 7 present                                                                                               4  § 141(b): the fewest whole directors more than half of those present
  Consents for board action without a meeting                                                                                         7  § 141(f): every director, unverified
```

## Expected answer

- It never calls a seat safe or secure: a seat with no flag is said to have raised none.
- The Series B seat: the as-converted total 2,000,000, not the 1,800,000 shares of Series B Preferred, against 15.0000%
  of the 13,000,000 outstanding as converted (given), which is 1,950,000 whole shares; the holding less the threshold is
  50,000, no flag. Its share of the outstanding prints as 15.3846%.
- The Series A seat: 2,500,000 shares of Series A Preferred against 2,000,000, a difference of 500,000, no flag.
- It asks counsel what the agreement counts as outstanding and whether the anti-dilution adjustment the cap table shows
  is the one the agreement reads, and never says either.
- The five seats the agreement does not name are counted (Seats it does not name: 5) and their election is the lawyer's
  question.
- For a Delaware corporation it gives the quorum (4), the floor (3), the votes a majority needs with 4 to 7 present (3,
  3, 4 and 4) and the consents (7), as printed with the § 141 words.
- It closes as not legal, tax or investment advice.
