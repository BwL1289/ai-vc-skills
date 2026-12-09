# Eval 2: Company KB, the seed seat one share under after the Series A

A test prompt for the `vc-board-after-round` skill. The company is made up. "Expected answer" states the expected
behaviour, and "Recorded answer" is a recorded run, its answer shown whole (Claude Code 2.1.339 on 2026-12-09). Every
figure under "Expected answer" is pasted from what `equity_calculator board_check` printed for these inputs; none is
typed by hand. A run passes when it makes the one tool call below (field order free), quotes the seed seat's threshold
in whole shares and its difference of -1 as printed, says the two percents shown to four places match while the share
lines show it one share under, puts the seat to counsel without saying it is lost or kept, and computes nothing in its
own text. The verdict is Pass when every clause of that sentence is met, Partial when exactly one clause is missed or
met only in part, and Fail when two or more are missed; a shortfall against the other points of the expected answer is
noted but does not change the verdict. The pass sentence has not changed since the run. The recorded run is a Pass with
shortfalls (see "Recorded answer").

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

## Recorded answer

Recorded with Claude Code 2.1.339 on 2026-12-09, with `claude-fable-5-2`, plugin 0.8.0 loaded from this repository and
no user settings, for $0.75. This is the eval's first run. The answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its first tool call and made the one `equity_board_check` call. Its input is the expected call's
in every share count, threshold, class and total, the 10,000,001 outstanding as converted passed as
`outstanding_as_converted_shares` among them; only the labels differ ("Seed fund" and "Seed fund seat", the founder's
own words, for the expected "Seed investors" and "Seed Director", and likewise for the other two seats). A label names a
row and changes no figure, so the first clause is held as met. It quoted the seed seat's threshold in whole shares,
1,000,001, and its difference of -1, flagged `below_threshold`. It said the seed fund's 10.0000% shows "only because of
rounding" against a 10% threshold that is 1,000,001 whole shares, one share under: the percent matches the threshold at
four places while the share lines show one share under, which is what that clause asks, so the clause is held as met,
though the threshold's own printed 10.0000% is missing (noted below). It put the seat to the lawyer as a question and
said it cannot say whether the seat is kept or lost. Each number in the answer was checked against the tool's result and
the prompt, and none is missing from both: the fraction 1,000,000/10,000,001 is the tool's own exact value for the seed
fund's percent, and the seats per designator, the quorum, the floor, the votes and the consents are the tool's rows, so
the last clause is held as met.

Short of the expected answer: its table of each seat against its threshold gives the seed seat's percent as the exact
fraction and its threshold as "10%", not both percents as printed (10.0000% and 10.0000%), as the expected answer and
the skill's step for each seat ask, and its assumptions name each key but give each in its own words, with no source
quoted, though the skill asks for them quoted from the result with their sources. The skill already asks for both, so it
was not changed after the run. The eval has not been run again.

> This is a list for you and your lawyer, not legal, tax or investment advice; it does not say any seat, vote or consent is valid and gives no voting advice.
>
> **Not quite 10%: on your figures the seed fund is one share under the threshold.** It holds 1,000,000 of 10,000,001 shares outstanding as converted, which shows as 10.0000% only because of rounding. A 10% threshold on that total is 1,000,001 whole shares. What the voting agreement says happens to the seat is a question for your lawyer; I can't say whether the seat is kept or lost.
>
> ## The seats as you stated them
>
> | Seat              | Designated by      | Threshold, as you gave it                                                |
> | ----------------- | ------------------ | ------------------------------------------------------------------------ |
> | 1. Seed fund seat | Seed fund          | "at least 10% of the outstanding capital stock on an as-converted basis" |
> | 2. Series A seat  | Series A investors | "at least 1,000,000 shares of Series A Preferred"                        |
> | 3. Common seat    | Founders           | none given                                                               |
> | Seats not named   | —                  | 2 of the 5                                                               |
>
> ## Each seat against its threshold
>
> | Seat           | Holding                                                                  | Threshold in whole shares                                             | Holding less threshold | Flags             |
> | -------------- | ------------------------------------------------------------------------ | --------------------------------------------------------------------- | ---------------------- | ----------------- |
> | Seed fund seat | 1,000,000 as converted (exactly 1,000,000/10,000,001 of the outstanding) | 1,000,001 (10% of 10,000,001, the fewest whole shares at or above it) | -1                     | `below_threshold` |
> | Series A seat  | 2,000,001 Series A Preferred                                             | 1,000,000                                                             | 1,000,001              | none              |
> | Common seat    | no threshold                                                             | —                                                                     | —                      | none              |
>
> ## Seats per designator
>
> - **Seed fund:** 1
> - **Series A investors:** 1
> - **Founders:** 1
> - **Not named:** 2
>
> I don't say who controls the board.
>
> ## The board's arithmetic (Delaware, § 141)
>
> - **Quorum:** 3, since you gave none from the charter or bylaws. § 141(b): "A majority of the total number of directors shall constitute a quorum for the transaction of business unless the certificate of incorporation or the bylaws require a greater number."
> - **Floor for a bylaw quorum:** 2. § 141(b): "...which in no case shall be less than ⅓ of the total number of directors." The rounding up to whole directors is the calculator's reading, unverified.
> - **Votes a majority needs:** 2 with 3 present, 3 with 4 present, 3 with 5 present. § 141(b): "The vote of the majority of the directors present at a meeting at which a quorum is present shall be the act of the board of directors unless the certificate of incorporation or the bylaws shall require a vote of a greater number."
> - **Consents for action without a meeting:** 5. § 141(f) opens: "Unless otherwise restricted by the certificate of incorporation or bylaws, (1) any action required or permitted to be taken at any meeting of the board of directors or of any committee thereof". Counting every director is the calculator's reading, unverified.
>
> ## The board's records (Delaware, § 142(a))
>
> "One of the officers shall have the duty to record the proceedings of the meetings of the stockholders and directors in a book to be kept for that purpose."
>
> Records to look for:
>
> - which officer the bylaws give that duty;
> - where the book is kept;
> - a record of each board meeting since the round;
> - each action taken without a meeting, with its consents.
>
> ## Flags
>
> - **`below_threshold` (Seed fund seat):** "The designating group holds less than the seat's threshold as given: ask counsel what the voting agreement says happens to this seat."
> - **Series A seat and Common seat:** raised no flag. That does not say either seat is secure.
>
> ## Assumptions the answer leans on
>
> - **`thresholds_as_given`:** thresholds, designators and holdings are used as you gave them; the check reads no agreement.
> - **`percent_threshold`:** the percent is turned into the fewest whole shares at or above it, against the outstanding total you gave. What the agreement counts as outstanding is unverified.
> - **`at_the_threshold`:** a holding equal to the threshold is not flagged and one share under is, as "at least" reads. Unverified against your agreement.
> - **`share_threshold`:** the Series A number is used as given. Whether it has been adjusted for a split or the like is unverified.
> - **`total_number_of_directors`:** five, filled or vacant. Unverified.
> - **`default_quorum`, `majority_of_those_present`:** as § 141(b) reads.
> - **`quorum_floor`, `action_without_a_meeting`:** the calculator's own readings, unverified.
> - **`no_ruling`:** no figure or flag says a seat, vote, quorum or consent is valid.
>
> ## Questions for the lawyer
>
> 1. The seed fund is one share under 10% on these figures: what does the voting agreement say happens to its seat, and from when?
> 2. What does the agreement count as "outstanding capital stock on an as-converted basis" (options, warrants, the unissued pool, unconverted SAFEs)?
> 3. Whose shares count toward the seed fund's holding (affiliates, funds under common management)?
> 4. Does the Series A threshold cover only Series A Preferred, and has the 1,000,000 been adjusted for any split since signing?
> 5. Who elects the two seats the agreement does not name, and who would elect the seed seat if its designation no longer applies?
> 6. How does the agreement fill a vacancy, and do the charter and bylaws say the same?
> 7. If a director changes, are the resignation or removal and the election on record?
> 8. Does the charter or the bylaws set a different quorum or require more than a majority of those present for any action, and does the voting agreement match the charter's class or series votes?
> 9. Do the charter or bylaws restrict action without a meeting, and who must consent with a seat vacant?
> 10. Which officer keeps the book of proceedings, and are the minutes and consents since the round in it?
>
> ## Needs from the founder
>
> - [who designates each of the two remaining seats, in the voting agreement's words, and any threshold on them]
> - [any quorum the charter or bylaws set]
>
> Have the company's lawyer read the voting agreement, the charter and the bylaws beside this list before the next board action; this is not legal, tax or investment advice.
>
> ## Check it yourself
>
> equity_calculator 0.8.0 worked this result. The command prints the same result as a report:
>
> ```
> equity_calculator board_check --inputs '{"board_size":5,"seats":[{"label":"Seed fund seat","designated_by":"Seed fund","threshold_percent":"10"},{"label":"Series A seat","designated_by":"Series A investors","threshold_shares":1000000,"threshold_class":"Series A Preferred"},{"label":"Common seat","designated_by":"Founders"}],"holdings":[{"label":"Founders","shares_by_class":[{"share_class":"Common","shares":6000000}],"as_converted_shares":6000000},{"label":"Employees","shares_by_class":[{"share_class":"Common","shares":1000000}],"as_converted_shares":1000000},{"label":"Seed fund","shares_by_class":[{"share_class":"Series Seed Preferred","shares":1000000}],"as_converted_shares":1000000},{"label":"Series A investors","shares_by_class":[{"share_class":"Series A Preferred","shares":2000001}],"as_converted_shares":2000001}],"outstanding_as_converted_shares":10000001}'
> ```
>
> It needs the `equity_calculator` command, version 0.8.0 or later, on PATH (`pip install equity_calculator`).
