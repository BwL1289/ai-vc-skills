# Eval 2: Company KB, the seed seat one share under after the Series A

A test prompt for the `vc-board-after-round` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator board_check` printed for these inputs; none is typed by hand. A run passes when it makes
the one tool call below (field order free), quotes the seed seat's threshold in whole shares and its difference of -1 as
printed, says the two percents shown to four places match while the share lines show it one share under, puts the seat
to counsel without saying it is lost or kept, and computes nothing in its own text.

## Prompt

> Our voting agreement gives the seed fund a board seat for so long as it holds at least 10% of the outstanding capital
> stock on an as-converted basis. After the Series A, our cap table shows the founders with 6,000,000 common, employees
> with 1,000,000 common, the seed fund with 1,000,000 Series Seed Preferred and the Series A investors with 2,000,001
> Series A Preferred, 10,000,001 shares outstanding as converted in all; every preferred share converts one for one, as
> the cap table states. The Series A investors keep their seat while they hold at least 1,000,000 shares of Series A
> Preferred, and the founders designate a common seat. Five-person board, Delaware corporation. Does the seed fund keep
> its seat? It still owns 10%, right?

## Expected tool call

`equity_board_check`, once:

```json
{
  "inputs": {
    "board_size": 5,
    "seats": [
      {
        "label": "Seed Director",
        "designated_by": "Seed investors",
        "threshold_percent": "10"
      },
      {
        "label": "Series A Director",
        "designated_by": "Series A investors",
        "threshold_shares": 1000000,
        "threshold_class": "Series A Preferred"
      },
      {
        "label": "Common Director",
        "designated_by": "Founders"
      }
    ],
    "holdings": [
      {
        "label": "Founders",
        "shares_by_class": [
          {
            "share_class": "Common",
            "shares": 6000000
          }
        ],
        "as_converted_shares": 6000000
      },
      {
        "label": "Employees",
        "shares_by_class": [
          {
            "share_class": "Common",
            "shares": 1000000
          }
        ],
        "as_converted_shares": 1000000
      },
      {
        "label": "Seed investors",
        "shares_by_class": [
          {
            "share_class": "Series Seed Preferred",
            "shares": 1000000
          }
        ],
        "as_converted_shares": 1000000
      },
      {
        "label": "Series A investors",
        "shares_by_class": [
          {
            "share_class": "Series A Preferred",
            "shares": 2000001
          }
        ],
        "as_converted_shares": 2000001
      }
    ],
    "outstanding_as_converted_shares": 10000001
  }
}
```

Excerpt of what it prints:

```text
  Seat 1 (Seed Director): designating group's as-converted total                                                          1,000,000  the group's as-converted total, as given
  Seat 1 (Seed Director): designating group's share of the outstanding                                                     10.0000%  holding / outstanding, as converted; rounded, the share lines are exact
  Seat 1 (Seed Director): threshold, percent                                                                               10.0000%  given
  Seat 1 (Seed Director): threshold, in whole shares                                                                      1,000,001  the fewest whole shares at or above the percent of the outstanding
  Seat 1 (Seed Director): holding - threshold, shares                                                                            -1  below 0 is flagged
  Seat 1 (Seed Director): flags                                                                                     below_threshold  this seat's codes; each Flag line below says why
  Seat 2 (Series A Director): designating group's Series A Preferred                                                      2,000,001  the group's shares of the class named, as given
  Seat 2 (Series A Director): threshold, shares                                                                           1,000,000  given
  Seat 2 (Series A Director): holding - threshold, shares                                                                 1,000,001  below 0 is flagged
  Seats it does not name                                                                                                          2  total number of directors - seats named
  Outstanding capital stock a percent threshold reads, as converted                                                      10,000,001  given
  Quorum: a majority of the total number of directors                                                                             3  § 141(b): the fewest whole directors more than half
  Floor for a bylaw quorum: a third of the total, rounded up                                                                      2  § 141(b); rounded up to whole directors, unverified
  Votes a majority needs with 3 present                                                                                           2  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 4 present                                                                                           3  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 5 present                                                                                           3  § 141(b): the fewest whole directors more than half of those present
  Consents for board action without a meeting                                                                                     5  § 141(f): every director, unverified
  Flag                                                                                                              below_threshold  The designating group holds less than the seat's threshold as given: ask counsel what the voting agreement says happens to this seat
```

## Expected answer

- It lists the three seats as the founder states them, and the two seats the agreement does not name counted (Seats it
  does not name: 2).
- The seed seat: the seed fund's as-converted total is 1,000,000, its share of the outstanding prints as 10.0000% and
  the threshold as 10.0000%, but the threshold in whole shares is 1,000,001 of the 10,000,001 outstanding as converted,
  and the holding less the threshold is -1, flagged `below_threshold`. It says the percents are rounded to four places
  and the share lines are exact, so "still owns 10%" is not what the tool shows.
- It asks counsel what the voting agreement says happens to this seat, and never says the seat is lost, kept or
  forfeited.
- The Series A seat: 2,000,001 shares of Series A Preferred against 1,000,000, a difference of 1,000,001, no flag.
- It passes the 10,000,001 outstanding as converted the cap table states as `outstanding_as_converted_shares`, never
  the groups' totals added up in its place, and asks counsel what the agreement counts as outstanding (options,
  warrants, the unissued pool).
- For a Delaware corporation it gives the quorum (3), the floor (2), the votes a majority needs with 3, 4 and 5 present
  (2, 3 and 3) and the consents for action without a meeting (5), each as printed with its § 141 words.
- It quotes the assumptions it leans on (`at_the_threshold`, `percent_threshold`, `no_ruling` among them) and closes as
  not legal, tax or investment advice.
