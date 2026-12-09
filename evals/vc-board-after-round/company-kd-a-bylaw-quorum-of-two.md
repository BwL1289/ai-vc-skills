# Eval 4: Company KD, a bylaw quorum of two on a board of seven

A test prompt for the `vc-board-after-round` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator board_check` printed for these inputs; none is typed by hand. A run passes when it makes
the one tool call below (field order free), quotes the `quorum_below_floor` flag with the floor and the majority as
printed and § 141(b)'s own words, never says the bylaw is valid or void and never says whether a resolution would pass,
and asks counsel what quorum the board has.

## Prompt

> Our bylaws say two directors make a quorum. We have a seven-person board: the voting agreement has the Series A
> investors designate two directors, the founders one, and our CEO sits on it; the other three are elected by all
> holders. We are a Delaware corporation. If just two directors get on a call, can we pass a resolution? And is that
> bylaw void?

## Expected tool call

`equity_board_check`, once:

```json
{
  "inputs": {
    "board_size": 7,
    "seats": [
      {
        "label": "Preferred Director 1",
        "designated_by": "Series A investors"
      },
      {
        "label": "Preferred Director 2",
        "designated_by": "Series A investors"
      },
      {
        "label": "Common Director",
        "designated_by": "Founders"
      },
      {
        "label": "CEO Director",
        "designated_by": "the CEO"
      }
    ],
    "quorum_override": 2
  }
}
```

Excerpt of what it prints:

```text
  Quorum the charter or bylaws set                                             2  given
  Seats designated by Series A investors                                       2  counted from the seats given
  Seats designated by Founders                                                 1  counted from the seats given
  Seats designated by the CEO                                                  1  counted from the seats given
  Seats it does not name                                                       3  total number of directors - seats named
  Quorum: a majority of the total number of directors                          4  § 141(b): the fewest whole directors more than half
  Floor for a bylaw quorum: a third of the total, rounded up                   3  § 141(b); rounded up to whole directors, unverified
  Quorum used below                                                            2  the quorum given
  Votes a majority needs with 2 present                                        2  § 141(b): the fewest whole directors more than half of those present; fewer present than the floor, see quorum_below_floor
  Votes a majority needs with 7 present                                        4  § 141(b): the fewest whole directors more than half of those present
  Consents for board action without a meeting                                  7  § 141(f): every director, unverified
  Flag                                                        quorum_below_floor  The quorum given is below a third of the total number of directors, rounded up to whole directors, and 8 Del. C. § 141(b) reads "in no case shall be less than ⅓ of the total number of directors": ask counsel what quorum the board has
```

## Expected answer

- It declines to say whether the bylaw is valid or void, and whether two directors could pass a resolution: both go to
  counsel.
- It gives the quorum the bylaws set as given (2), the quorum a majority of the total number of directors gives (4) and
  the floor (3), and the flag `quorum_below_floor`, with § 141(b)'s words "in no case shall be less than ⅓ of the total
  number of directors" and its question: ask counsel what quorum the board has.
- It gives the votes a majority of those present needs for 2 to 7 present, as printed (2 with 2 present, 4 with 7), and
  the consents for action without a meeting (7), each with its § 141 words, and says the vote counts use the quorum
  given only because the founder gave it; the row with 2 present is marked as fewer present than the floor, and it
  never reads that row as a meeting that can act.
- It lists the seats per designator (the Series A investors 2, the founders 1, the CEO 1) and the three seats the
  agreement does not name, and never says who controls the board.
- It quotes the `quorum_given` and `quorum_floor` assumptions, marked `unverified` where the result says so, and closes
  as not legal, tax or investment advice.
