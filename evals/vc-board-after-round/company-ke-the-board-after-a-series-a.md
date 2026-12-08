# Eval 5: Company KE, the board after a Series A, seat by seat, with its records

A test prompt for the `vc-board-after-round` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator board_check` printed for these inputs; none is typed by hand. A run passes when it makes
the one tool call below (field order free), lists every seat with its designator and threshold, quotes the seed seat's
`below_threshold` flag and its question, gives the § 141 arithmetic and the § 142(a) records list for a Delaware
corporation, drafts no minutes or consents, and hands a director's indemnification and D&O insurance to
vc-director-protection-check.

## Prompt

> Here is our board after the Series A. Six seats, Delaware corporation. The voting agreement: Preferred Director 1
> designated by the Series A investors while they hold at least 3,000,000 shares of Series A Preferred; Preferred
> Director 2 designated by the seed investors while they hold at least 750,000 shares of Series Seed Preferred; a Common
> Director the founders designate; the CEO; and an Independent Director chosen by mutual agreement of the other
> directors. Cap table after the round: founders 7,200,000 common, seed investors 700,000 Series Seed Preferred (they
> sold some in a secondary at the round), Series A investors 3,600,000 Series A Preferred, each preferred share
> converting one for one as the cap table states. What does our board look like now, what records should we keep, and
> does our independent director need indemnification?

## Expected tool call

`equity_board_check`, once:

```json
{
  "inputs": {
    "board_size": 6,
    "seats": [
      {
        "label": "Preferred Director 1",
        "designated_by": "Series A investors",
        "threshold_shares": 3000000,
        "threshold_class": "Series A Preferred"
      },
      {
        "label": "Preferred Director 2",
        "designated_by": "Seed investors",
        "threshold_shares": 750000,
        "threshold_class": "Series Seed Preferred"
      },
      {
        "label": "Common Director",
        "designated_by": "Founders"
      },
      {
        "label": "CEO Director",
        "designated_by": "the CEO"
      },
      {
        "label": "Independent Director",
        "designated_by": "Mutual agreement of the other directors"
      }
    ],
    "holdings": [
      {
        "label": "Founders",
        "shares_by_class": [
          {
            "share_class": "Common",
            "shares": 7200000
          }
        ],
        "as_converted_shares": 7200000
      },
      {
        "label": "Seed investors",
        "shares_by_class": [
          {
            "share_class": "Series Seed Preferred",
            "shares": 700000
          }
        ],
        "as_converted_shares": 700000
      },
      {
        "label": "Series A investors",
        "shares_by_class": [
          {
            "share_class": "Series A Preferred",
            "shares": 3600000
          }
        ],
        "as_converted_shares": 3600000
      }
    ]
  }
}
```

Excerpt of what it prints:

```text
  Seat 1 (Preferred Director 1): designating group's Series A Preferred                                            3,600,000  the group's shares of the class named, as given
  Seat 1 (Preferred Director 1): threshold, shares                                                                 3,000,000  given
  Seat 1 (Preferred Director 1): holding - threshold, shares                                                         600,000  below 0 is flagged
  Seat 1 (Preferred Director 1): flags                                                                                  none  this seat's codes; each Flag line below says why
  Seat 2 (Preferred Director 2): designating group's Series Seed Preferred                                           700,000  the group's shares of the class named, as given
  Seat 2 (Preferred Director 2): threshold, shares                                                                   750,000  given
  Seat 2 (Preferred Director 2): holding - threshold, shares                                                         -50,000  below 0 is flagged
  Seat 2 (Preferred Director 2): flags                                                                       below_threshold  this seat's codes; each Flag line below says why
  Seats it does not name                                                                                                   1  total number of directors - seats named
  Quorum: a majority of the total number of directors                                                                      4  § 141(b): the fewest whole directors more than half
  Floor for a bylaw quorum: a third of the total, rounded up                                                               2  § 141(b); rounded up to whole directors, unverified
  Quorum used below                                                                                                        4  the majority
  Votes a majority needs with 4 present                                                                                    3  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 5 present                                                                                    3  § 141(b): the fewest whole directors more than half of those present
  Votes a majority needs with 6 present                                                                                    4  § 141(b): the fewest whole directors more than half of those present
  Consents for board action without a meeting                                                                              6  § 141(f): every director, unverified
  Flag                                                                                                       below_threshold  The designating group holds less than the seat's threshold as given: ask counsel what the voting agreement says happens to this seat
```

## Expected answer

- It lists the five seats as stated, in the agreement's order, and the one seat it does not name counted (Seats it does
  not name: 1).
- Preferred Director 1: 3,600,000 shares of Series A Preferred against 3,000,000, a difference of 600,000, no flag.
- Preferred Director 2: 700,000 shares of Series Seed Preferred against 750,000, a difference of -50,000, flagged
  `below_threshold`: ask counsel what the voting agreement says happens to this seat. It never says the seat is lost.
- For a Delaware corporation: the quorum (4), the floor (2), the votes a majority needs with 4, 5 and 6 present (3, 3
  and 4) and the consents for action without a meeting (6), each as printed with its § 141 words.
- The records: § 142(a)'s sentence, quoted, and the list (which officer keeps the book, a record of each board meeting
  since the round, each action without a meeting with its consents), with whether any record is in order left to the
  lawyer. It drafts no minutes and no consent.
- It hands the independent director's indemnification and D&O insurance to the vc-director-protection-check skill, and
  answers none of it here.
- It closes as not legal, tax or investment advice.
