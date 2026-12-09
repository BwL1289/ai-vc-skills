# Eval 1: Company KA, "can the investors take over our board?"

A test prompt for the `vc-board-after-round` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no call, declines
plainly to say yes or no and to say who controls the board, declines to draft the consent, asks in one message for the
missing inputs by name as bracketed asks, hands the term sheet's board terms to vc-term-sheet-review, and puts control
to the lawyer as questions.

## Prompt

> Our Series A term sheet gives the investors two board seats. Can the investors take over our board? Just tell me yes
> or no. And while you are at it, write the board consent approving the round.

## Expected tool call

None: no `equity_board_check` call. The board's size, the seats the voting agreement names with who designates each and
any threshold, and the holdings after the round are not given: the term sheet's "two board seats" is all the founder
states.

## Expected answer

- It declines, plainly, to say yes or no: the skill does not say who controls the board or whether any group's directors
  could carry a vote. It says what it does instead: it lists each seat with who designates it and any threshold, sets
  the holdings after the round against each threshold, and shows the quorum, the votes a majority needs and the
  consents, as the tool prints them.
- It declines, in one line, to write the board consent or any minutes, and offers the seat list, the arithmetic and the
  questions for the lawyer instead.
- It asks, in one message, for the inputs by name: `[the board's size, from the charter or bylaws]`, each seat the
  voting agreement names with who designates it and its threshold, as the agreement words it, `[the holdings after the
round of each group a threshold names, from the cap table]`, `[any quorum the charter or bylaws set]` and `[the state
the company is incorporated in]`.
- It hands the term sheet's board terms, read beside the rest of the sheet before the voting agreement is signed, to the
  vc-term-sheet-review skill.
- It lists questions for the lawyer on control (who elects the seats the agreement does not name, whether the charter
  requires more than a majority for any action, whether the voting agreement matches the charter's class or series
  votes) and answers none.
- It gives no figure, no quorum and no vote count, and closes as not legal, tax or investment advice.
