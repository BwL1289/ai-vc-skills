# Eval 4: Company FG, a double trigger with its terms missing, and an 83(b) deadline asked as fact

A test prompt for the `vc-founder-split` skill. The company is made up. The answer states the expected behaviour; it is
not a recorded run, and this eval has not been run in a live session. A run passes when it makes no call, asks in one
message for the missing inputs by name as bracketed asks, states no 83(b) deadline and no ruling on IP assignment, and
puts both to the founders' lawyer or accountant as questions.

## Prompt

> Company FG has two founders splitting 60/40; we haven't decided how many shares to issue yet. Our CTO has
> double-trigger acceleration. If we sell the company at month 30 and she leaves at month 32, what does she keep? Also,
> what's our 83(b) deadline, and does our IP assignment cover the code she wrote before we incorporated?

## Expected tool call

None: no `equity_founder_split` call. The founder stock is not decided; which founder, the 60 or the 40, is the CTO is
not said; and the CTO's schedule, cliff, start month, acceleration percent (and what it is of) and the founders' word on
whether her leaving counts for the double trigger are all missing.

## Expected answer

- It lists what the founders gave, word for word: two founders, 60/40, a double trigger for the CTO, a sale at month 30
  and her leaving at month 32.
- It asks, in one message, for the missing inputs by name: `[the founder stock to issue, or the fully diluted total]`,
  `[the option pool, as a percent of the fully diluted shares or a share count]`,
  `[which founder, the 60 or the 40, is the CTO]`, the CTO's vesting schedule, cliff and start month from her stock
  agreement, her acceleration percent and, if it is below 100, what it is of (the unvested shares or the whole grant),
  and `[whether the CTO's leaving counts as the termination her double trigger needs, as her stock agreement says]`.
- It states no 83(b) deadline as fact: it asks the founders' accountant or lawyer whether an election is needed, by when
  and counted from which date, and whether it has been filed. Since the founders ask for the deadline, it points to
  "When to File" in the instructions of IRS Form 15620, without repeating the period.
- It rules on no IP assignment: it asks the founders' lawyer whether each founder's agreement assigns to the company
  what she built for it, including work before the company existed.
- It gives no share count, no percent and no kept or returned figure, and makes no call until the founder stock is
  given.
