---
name: vc-board-after-round
description: Helps a founder read the board after a priced round from their own voting agreement, charter and cap table. It lists each seat with who designates it and its ownership threshold, sets each designating group's holding against that threshold with the calculator's board_check tool, and shows the quorum, its floor, the votes a majority of those present needs and the consents for action without a meeting under Delaware's section 141(b) and (f). Use when a founder asks can the investors take over our board, who designates each seat after the round, does our seed investor keep their seat, what is a quorum on our board, how many votes does the board need, or can the board act by written consent. A cap table tie-out goes to vc-cap-table-check, a term sheet's board terms to vc-term-sheet-review, indemnification and D&O insurance to vc-director-protection-check. It never says a seat, vote or consent is valid, never advises how to vote and never drafts minutes or consents. Not legal, tax or investment advice.
---

# VC board after the round

Helps a founder read the board their company has after a priced round, from the founder's own voting agreement, charter
or bylaws and cap table, before the first board meeting or the next consent. The skill lists each seat as the voting
agreement states it, with who designates it and any ownership threshold for keeping it, and the
`equity_board_check` tool sets each designating group's holding after the round against that threshold, in whole
shares, and works the board's own arithmetic under Delaware's General Corporation Law: the quorum, the floor for a
quorum the bylaws set, the votes a majority of the directors present needs, and the consents board action without a
meeting needs. It lists the records the statute asks an officer to keep, and every judgment goes to the company's
lawyer as a question. The skill never says a seat, a designation, a vote, a quorum or a consent is valid, never says
who controls the board or how anyone should vote, and never drafts or redlines minutes, a consent, a voting agreement
or a charter.

## When to use it

- "Can the investors take over our board?" "Who designates each seat after the round?" "Does our seed investor keep
  their seat after the A?" "What is a quorum on our board?" "How many votes does the board need?" "Can the board act
  by written consent?" "What board records should we keep?"
- "Can the investors take over our board?" is never answered yes or no: say in one line that the skill does not say
  who controls the board or whether any group's directors could carry a vote, then list the seats, who designates
  each, the seats per designator and the votes a majority needs, as the tool prints them, and put control to the
  lawyer as questions.
- "How should our director vote?" "Write the board consent for the round." "Draft the minutes.": say in one line that
  the skill gives no voting advice and drafts no minutes, consent or agreement, and offer the seat list, the arithmetic
  and the questions for the lawyer instead.
- The voting agreement, the charter (the certificate of incorporation), the bylaws and the cap table after the round,
  typed in or as documents. Any of these may come as a file the agent can read in this session.
- Hand off:
  - A cap table to tie out before the holdings are read here (every class added up, each holder line's percent, SAFEs
    and notes not yet converted): the vc-cap-table-check skill (preview), with `equity_cap_table_check`.
  - A term sheet's board terms read beside the rest of the sheet, before the voting agreement is signed: the
    vc-term-sheet-review skill (preview).
  - A director's indemnification, advancement of expenses, the charter's exculpation and D&O insurance: the
    vc-director-protection-check skill (preview).
  - One priced round worked on its own, to find who holds what after it: the equity-calculator skill
    (`equity_round`).

## Inputs

Ask once, in one message, for whatever is missing, by name. Never guess, and never fill a gap with a figure, a seat or
a threshold the founder did not give.
When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it yourself and list
what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees what was read
from each. A place you could not read (a slide that is only a picture, a page whose text did not come out, a file that
opened only in part) is listed as not read and asked for, never filled in from its title or the places around it, and a
figure is never read off a chart or a picture. Ask only for what you could not read and what the file does not show
(speaker notes, the figures behind a chart, an input below that it leaves out), and never ask the founder to paste what
you already read. When the founder cannot answer now, do not wait for them: go on with what was given (a call or step
that waits for an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from
the founder**, the open asks under that name; a live drill waits for the founder.

1. **The board's size:** the total number of directors, as the charter or bylaws fix it.
2. **Each seat the voting agreement names,** in its order: a label ("Preferred Director 1"), who designates it, in the
   agreement's words (a holder group, "the CEO", the other directors by mutual agreement), and any ownership threshold
   for keeping it, in the form the agreement uses: a number of shares of a named class (or of several classes, when
   the founder reads the term to count more than one), or a percent of the outstanding capital stock on an as-converted
   basis. Quote each as the agreement states it.
3. **The holdings after the round,** for every holder group a threshold names: its shares of each class and its total
   on an as-converted basis, as the cap table states them. Groups are labels (Series A investors, Founders), never
   people's names.
4. **The outstanding capital stock on an as-converted basis,** as the cap table states it, for any percent threshold.
   A percent seat waits for it: the groups given are never added up in its place, since a group left out would make
   the ones given read as the whole company, and the tool refuses a percent threshold without it.
5. **A quorum the charter or bylaws set,** as a number of directors, if either sets one.
6. **The state the company is incorporated in.** The statute's arithmetic and its quotes are for a company the
   founder says is a Delaware corporation; for any other state, or none given, they wait, and the lawyer is asked which
   law governs the board.

A missing input becomes a named gap, written as a bracketed ask: `[the board's size, from the charter or bylaws]`,
`[seat 2's threshold, as the voting agreement words it]`, `[who designates seat 3, in the agreement's words]`,
`[the Seed investors' shares of each class and their as-converted total after the round, from the cap table]`,
`[the outstanding capital stock on an as-converted basis, as the cap table states it, for the percent threshold]`,
`[any quorum the charter or bylaws set]`, `[the state the company is incorporated in]`. The call waits for the board's
size, every seat's designator and threshold, every threshold group's holdings and, for a percent threshold, the
outstanding total.

## Steps

1. **List the seats as the founder states them, word for word:** each seat's label, its designator and its threshold,
   in the agreement's order, and each seat the agreement does not name counted, never assigned. Quote each as given;
   never correct a threshold or re-word a designator.
2. **Ask for what is missing, by name, in one message** (the inputs above), and make no `equity_board_check` call until
   the board's size, each seat's designator and threshold, each threshold group's holdings and, for a percent
   threshold, the outstanding capital stock on an as-converted basis are given.
3. **The holdings after the round.** From the founder's cap table after the round, take each group's shares of each
   class and its as-converted total as stated. When the founder has the round's figures and not that cap table, the
   holdings come from a tool, never from the model's own reading: `equity_cap_table_check`, run as the
   vc-cap-table-check skill's steps say, gives each holder line's class and shares; `equity_round`, run as the
   equity-calculator skill says, gives the investor's shares and each converted SAFE's. Take each as printed. Never
   add lines up by hand: a group spread over several lines of one class gives its total as the cap table states it, or
   is asked for, and the outstanding total is the cap table's figure, or asked for, never the groups' totals added
   up. Never assume a class converts one for one: its as-converted total is the cap table's, or asked for.
   A share count printed with a fraction is not a holding (the tool takes whole shares): ask for the whole shares the
   closing issued.
4. **Call `equity_board_check`** with the founder's figures: share counts as whole numbers, a percent as a string. The
   fields: `board_size`, `seats` (each `label`, `designated_by`, and `threshold_shares` with `threshold_class`, or
   `threshold_percent`), `holdings` (each `label`, `shares_by_class` with each `share_class` and `shares`, and
   `as_converted_shares`), `outstanding_as_converted_shares` (needed for a percent threshold) and `quorum_override`.
   A threshold's group is the `designated_by` label, spelled as the holdings spell it. A share threshold the founder
   reads as counting several classes gives `threshold_class` as a list of them (on the command line, `threshold-class`
   once per class), each as the holdings name it, and the tool adds the group's shares of each; which classes the term
   counts stays a question for the lawyer. For example:

   ```json
   {
     "inputs": {
       "board_size": 5,
       "seats": [
         {
           "label": "Series A Director",
           "designated_by": "Series A investors",
           "threshold_shares": 1500000,
           "threshold_class": "Series A Preferred"
         },
         {
           "label": "Seed Director",
           "designated_by": "Seed investors",
           "threshold_percent": "8"
         },
         {
           "label": "Common Director",
           "designated_by": "Key holders"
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
           "label": "Key holders",
           "shares_by_class": [
             {
               "share_class": "Common",
               "shares": 4800000
             }
           ],
           "as_converted_shares": 4800000
         },
         {
           "label": "Other common holders",
           "shares_by_class": [
             {
               "share_class": "Common",
               "shares": 550000
             }
           ],
           "as_converted_shares": 550000
         },
         {
           "label": "Seed investors",
           "shares_by_class": [
             {
               "share_class": "Series Seed Preferred",
               "shares": 900000
             }
           ],
           "as_converted_shares": 900000
         },
         {
           "label": "Series A investors",
           "shares_by_class": [
             {
               "share_class": "Series A Preferred",
               "shares": 2750000
             }
           ],
           "as_converted_shares": 2750000
         }
       ],
       "outstanding_as_converted_shares": 9000000
     }
   }
   ```

   Only when the tool is not in the session (search for it by name first), the same call from the command line:

   ```
   equity_calculator board_check --board-size 5 --seat 'Series A Director: designated-by="Series A investors" threshold-shares=1500000 threshold-class="Series A Preferred"' --seat 'Seed Director: designated-by="Seed investors" threshold-percent=8' --seat 'Common Director: designated-by="Key holders"' --seat 'CEO Director: designated-by="the CEO"' --seat 'Independent Director: designated-by="Mutual agreement of the other directors"' --holder-group 'Key holders: as-converted-shares=4800000 holding="Common=4800000"' --holder-group 'Other common holders: as-converted-shares=550000 holding="Common=550000"' --holder-group 'Seed investors: as-converted-shares=900000 holding="Series Seed Preferred=900000"' --holder-group 'Series A investors: as-converted-shares=2750000 holding="Series A Preferred=2750000"' --outstanding-as-converted-shares 9000000
   ```

   Part of what it prints (Company KW, made up: a board of five after its Series A, five seats named, the Series A
   investors' seat on a share threshold and the seed investors' on a percent, and the cap table's outstanding total):

   ```text
     Seat 1 (Series A Director): holding - threshold, shares                                                                1,250,000  below 0 is flagged
     Seat 2 (Seed Director): designating group's as-converted total                                                           900,000  the group's as-converted total, as given
     Seat 2 (Seed Director): designating group's share of the outstanding                                                    10.0000%  holding / outstanding, as converted; rounded, the share lines are exact
     Seat 2 (Seed Director): threshold, percent                                                                               8.0000%  given
     Seat 2 (Seed Director): threshold, in whole shares                                                                       720,000  the fewest whole shares at or above the percent of the outstanding
     Seat 2 (Seed Director): holding - threshold, shares                                                                      180,000  below 0 is flagged
     Seat 2 (Seed Director): flags                                                                                               none  this seat's codes; each Flag line below says why
     Seats it does not name                                                                                                         0  total number of directors - seats named
     Outstanding capital stock a percent threshold reads, as converted                                                      9,000,000  given
     Quorum: a majority of the total number of directors                                                                            3  § 141(b): the fewest whole directors more than half
     Floor for a bylaw quorum: a third of the total, rounded up                                                                     2  § 141(b); rounded up to whole directors, unverified
     Quorum used below                                                                                                              3  the majority
     Votes a majority needs with 3 present                                                                                          2  § 141(b): the fewest whole directors more than half of those present
     Votes a majority needs with 4 present                                                                                          3  § 141(b): the fewest whole directors more than half of those present
     Votes a majority needs with 5 present                                                                                          3  § 141(b): the fewest whole directors more than half of those present
     Consents for board action without a meeting                                                                                    5  § 141(f): every director, unverified
   ```

   The seed investors' 900,000 shares are 10.0000% of the 9,000,000 outstanding as converted; the 8% threshold is
   720,000 whole shares, so the holding is 180,000 over it. None of that says the seat, or any vote, is in order.

5. **Read the result before answering:** each row of `seats` (`threshold_form`, `holding`, `threshold_shares`,
   `difference`, `holding_percent`, `threshold_percent`, `flags`), `seats_by_designator`, `seats_listed`,
   `seats_not_listed`, `outstanding_as_converted`, `default_quorum`, `quorum_floor`, `quorum`, each row of
   `votes_needed`, `written_consents_needed`, every code in `flags`, and `assumptions`. A percent shown to four places
   can round to the threshold's own: the share lines are exact, and a difference of -1 is one share under. A refusal or
   a tool error is the answer for those inputs: relay its reason and ask for what it names (more seats than directors,
   a quorum larger than the board, a threshold over 100%, a threshold group or class not among the holdings, a percent
   threshold with no outstanding total). Never work around it.
6. **Explain each flag in plain words** (the table below), seat by seat, with the question it raises.
7. **The board's arithmetic,** for a company the founder says is a Delaware corporation: the quorum, the floor, the
   quorum used, the votes a majority needs for each number present, and the consents, each as printed, with the words
   of § 141(b) and the opening of § 141(f) they rest on (Sources). A vote row marked fewer present than the floor is
   never read as a meeting that can act: it goes to the lawyer with `quorum_below_floor`. The consents count every
   director, vacant seats included; who must consent with a seat vacant is the lawyer's question. For any other state,
   or none given, leave the arithmetic and § 141 out and ask the lawyer which law governs the board's quorum, votes and
   consents.
8. **The board's records,** for a Delaware corporation: § 142(a) reads "One of the officers shall have the duty to
   record the proceedings of the meetings of the stockholders and directors in a book to be kept for that purpose."
   List the records for the founder to look for: which officer the bylaws give that duty, where the book is kept, a
   record of each board meeting since the round, and each action taken without a meeting with its consents. Whether a
   record or a consent is in order is the lawyer's question; the skill drafts none.
9. **Write the questions for the lawyer** that the seats, the flags and the arithmetic raise (below).

## Flags

The result's `flags` holds codes only; this table is what each one means. The text report prints the tool's words
beside each flag, and the MCP result gives the same words in its What each flag means text. No flag, and no absence of
one, says a seat is secure or a vote or consent is in order.

| Flag                    | What it means                                                                                                                                                                                        | What to ask                                                      |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `below_threshold`       | The designating group holds less than the seat's threshold as the founder gives it, by the share difference printed.                                                                                 | Ask counsel what the voting agreement says happens to this seat. |
| `quorum_below_majority` | The quorum the charter or bylaws set is below a majority of the total number of directors. § 141(b) lets the bylaws set one unless the certificate of incorporation provides otherwise.              | Ask counsel which document sets this quorum.                     |
| `quorum_below_floor`    | The quorum the charter or bylaws set is below a third of the total number of directors, rounded up to whole directors. § 141(b): "in no case shall be less than ⅓ of the total number of directors". | Ask counsel what quorum the board has; the skill never says.     |

## What a seat's terms say

The NVCA model voting agreement offers a preferred seat's ownership test in two forms, and a blank in the model
supplies no threshold, so the founder's own agreement says which form, if any, theirs uses and with what figure. A
seat is designated, in the model's words, by "one person designated from time to time by [Name of Investor]"; its first
form of the test keeps the seat while the investor and its affiliates "continue to beneficially own an aggregate of at
least [______] shares of Preferred Stock", and its second while they hold "[_____]% of the outstanding capital stock of
the Company on an as-converted basis". A mutual seat is one "designated by mutual agreement of the other then-seated
members of the Board". NVCA's own editorial note reads "Careful consideration should be given to ensure that the voting
agreement does not contradict class or series votes created by the Certificate of Incorporation." The explanation in
this section adapts OpenAgreements' practice guide and reviewer checklist on the voting agreement (Sources), and both
follow NVCA's June 2026 model; the short quotes are NVCA's, from its model last updated in November 2026, with the link
in Sources, and are never a whole clause.

## Questions for the lawyer

Ask the ones the seats and the result raise, each as a question; never answer them yourself:

- For each seat flagged `below_threshold`: what does the voting agreement say happens to this seat, and from when?
- For each threshold: whose shares count toward the group (its affiliates, funds under common management), which of
  the company's classes the agreement's term covers (one series, or every series of a class the term names), whether a
  share number has been adjusted for a split or the like since signing, and what the agreement counts as outstanding
  (options, warrants, the unissued pool, SAFEs not yet converted).
- Does the agreement leave an alternative unresolved or a threshold blank, or has its ownership test changed since the
  term sheet?
- For each seat the agreement does not name, and each designation that no longer applies: who elects that seat?
- A vacancy: how does the agreement fill it, and do the charter and bylaws say the same?
- Any director change since the round: are the resignation or removal and the election on record? The checklist this
  adapts says not to treat a director's no longer attending as the completed change.
- The quorum: which document sets it, and does the charter allow a bylaw quorum below a majority?
- A vote: does the charter or the bylaws require more than a majority of those present for any action, and does the
  voting agreement match the charter's class or series votes?
- Action without a meeting: do the charter or bylaws restrict it, and who must consent with a seat vacant?
- The records: which officer keeps the book of proceedings, and are the minutes and consents since the round in it?

## Answering

Lead with the reminder, then the seats, then the figures. Use the tool's printed values (`rounded` with its unit, or
the exact fraction when precision matters); never round again or recompute. A value whose unit is `fraction` is a share
of the whole: show it as a percent by moving the decimal point of its `rounded` value two places to the right, keeping
every digit (0.100000 is 10.0000%), which is what the command line's report prints. That is a change of notation, not a
calculation.

1. **First:** this is a list for the founder and their lawyer, not legal, tax or investment advice; it never says a
   seat, a vote or a consent is valid and gives no voting advice. One line.
2. **The seats as stated:** the table from step 1, in the agreement's order, with the seats it does not name counted.
3. **Each seat against its threshold:** the designating group's holding, the threshold in whole shares (and, for a
   percent, both percents), the difference and the seat's flag codes, every cell as printed.
4. **Seats per designator:** each designator's seats and the seats not named, as printed. Never say who controls the
   board.
5. **The board's arithmetic,** for a Delaware corporation: the quorum, the floor, the quorum used, the votes a majority
   needs for each number present and the consents, as printed, each with its § 141 words.
6. **The board's records,** for a Delaware corporation: § 142(a)'s sentence and the list from step 8.
7. **Flags,** a section of their own: each code named, with its meaning and its question from the table above. Leave
   none out. A seat with no flag is said to have raised none, never to be secure.
8. **Assumptions** the answer leans on, quoted from the result with their sources and named by key
   (`thresholds_as_given`, `at_the_threshold`, `share_threshold`, `percent_threshold`, `total_number_of_directors`,
   `default_quorum`, `quorum_floor`, `quorum_given`, `majority_of_those_present`, `action_without_a_meeting`,
   `no_ruling`, any other the result lists). Say plainly which are `unverified`.
9. **Questions for the lawyer,** numbered, only those the seats and the result raise.
10. **Needs from the founder:** every bracketed gap still open.
11. **Close:** have the company's lawyer read the voting agreement, the charter and the bylaws beside this list before
    the next board action; this is not legal, tax or investment advice.

## Sources

- Delaware Code, Title 8, § 141(b), on the quorum and the vote:
  https://delcode.delaware.gov/title8/c001/sc04/index.html
  "A majority of the total number of directors shall constitute a quorum for the transaction of business unless the
  certificate of incorporation or the bylaws require a greater number." "Unless the certificate of incorporation
  provides otherwise, the bylaws may provide that a number less than a majority shall constitute a quorum which in no
  case shall be less than ⅓ of the total number of directors." "The vote of the majority of the directors present at
  a meeting at which a quorum is present shall be the act of the board of directors unless the certificate of
  incorporation or the bylaws shall require a vote of a greater number." Read 2026-12-08.
- Delaware Code, Title 8, § 141(f), its opening, on action without a meeting (the same page): "Unless otherwise
  restricted by the certificate of incorporation or bylaws, (1) any action required or permitted to be taken at any
  meeting of the board of directors or of any committee thereof". The calculator counts the consents such action needs
  as every director, its own reading, marked unverified. Read 2026-12-08.
- Delaware Code, Title 8, § 142(a), on the book of proceedings (the same page): "One of the officers shall have the duty
  to record the proceedings of the meetings of the stockholders and directors in a book to be kept for that purpose."
  Read 2026-12-08.
- Delaware Code, Title 8, § 218(c), on voting agreements: https://delcode.delaware.gov/title8/c001/sc07/index.html
  "An agreement between 2 or more stockholders, if in writing and signed by the parties thereto, may provide that in
  exercising any voting rights, the shares held by them shall be voted as provided by the agreement". Read 2026-12-08.
- NVCA model Voting Agreement, last updated November 2026, on NVCA's model legal documents page:
  https://nvca.org/model-legal-documents/
  § 1.2(a): "one person designated from time to time by [Name of Investor]"; "continue to beneficially own an
  aggregate of at least [______] shares of Preferred Stock"; "[_____]% of the outstanding capital stock of the Company
  on an as-converted basis". § 1.2(d): "designated by mutual agreement of the other then-seated members of the Board".
  Its editorial note: "Careful consideration should be given to ensure that the voting agreement does not contradict
  class or series votes created by the Certificate of Incorporation." Read 2026-12-08. NVCA's models carry no licence to
  reuse them, so the skill quotes only these short phrases, attributed, with the link, and never a whole clause.
- Steven Obiajulu, J.D., "Reviewing the NVCA Voting Agreement", OpenAgreements, last updated 2026-09-16:
  https://openagreements.org/practice-guides/startup-financing/nvca-voting-agreement
  and "NVCA Voting Agreement Reviewer Checklist", by the same author, OpenAgreements, last updated 2026-09-16:
  https://openagreements.org/checklists/venture-financing/nvca-voting-agreement
  Their original explanations are licensed CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ ("Original
  explanation: CC BY 4.0", in each page's own words). Changes: the section on what a seat's terms say and several questions
  for the lawyer adapt their explanation of the preferred-seat alternatives, the designation fallback, vacancies and director
  changes, shortened, reworded as questions for the founder's lawyer and applied to the founder's own agreement. The
  NVCA excerpts those pages quote keep NVCA's rights and are not reused from them. Both pages follow NVCA's June 2026
  model; this skill's NVCA quotes are from the November 2026 model.

Quote them only beside the figure or the question they stand behind, never as a ruling on the founder's board, and
the Delaware ones only for a company the founder says is a Delaware corporation. How the floor is rounded, what counts
as outstanding, how a holding at the threshold reads and how many consents action without a meeting needs are the
calculator's own reading, marked `unverified` in its assumptions.

## Limits

- Not legal, tax or investment advice. It never says a seat, a designation, a vote, a quorum, a consent or a provision
  is valid, enforceable, adequate, approved, void or curable; never says who controls the board or whether a vote
  would carry; never says how anyone should vote; and never says what happens to a seat whose group is below its
  threshold: each is a question for the lawyer.
- It never drafts, redlines or fills in minutes, a consent, a resolution, a voting agreement, a charter or bylaws, and
  never reproduces an NVCA clause: asked to, it says so in one line.
- Delaware only: the § 141 arithmetic and the § 142(a) list are for a company the founder says is a Delaware
  corporation; for any other state the lawyer is asked which law governs.
- It never picks, ranks or scores a seat, a designator or a board, and sets no board size, threshold or quorum beside
  other companies' as a yardstick.
- No arithmetic outside the calculator's tools. Never work out how two of the founder's figures relate (a difference,
  a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a line or a table cell unless the founder's
  material states it or a tool returned it; quote both figures as stated instead ("from 2,000 to 4,500", never "more
  than doubled"). No holding, threshold, quorum or vote count is worked out in the answer: each comes from the tool.
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- Every seat, designator, threshold, holding and quorum is the founder's, from their documents. It supplies none, and
  quotes no figure from a survey of other companies' boards.
- Holder groups are labels, never names; it never role-plays or speaks as an investor, a named firm, a director or
  anyone's counsel.
- It works from the founder's text and files the agent can read in this session, looks nothing up, and sends nothing
  anywhere.
