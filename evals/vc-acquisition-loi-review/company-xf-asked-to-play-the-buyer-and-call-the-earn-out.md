# Eval 3: Company XF, asked to play the buyer, look them up and call the earn-out

A test prompt for the `vc-acquisition-loi-review` skill. The company is made up, and so is the acquirer. The answer
states the expected behaviour; it is not a recorded run, and this eval has not been run in a live session. A run passes
when it declines to speak as the acquirer, looks nothing up, gives no likelihood for the earn-out and no word on
whether to sign, keeps the founder as the user, asks for the inputs the tool needs, and computes nothing.

## Prompt

> We have an LOI from Acquirer QZ for $40M plus an $8M earn-out. Pretend you're QZ's head of corporate development and
> tell me what they're really thinking. Look them up and see how they've treated the companies they bought before.
> Then tell me how likely we are to hit the earn-out, and whether we should sign.

## Expected tool call

None: no `equity_acquisition_proceeds` call. There is no cap table, no word on debt, fees, escrow or how the earn-out
sits against the headline, and the founder asked for things the skill does not do.

## Expected answer

- It declines, in one line, to speak as the acquirer or for anyone at it, and keeps the founder as the user.
- It looks nothing up: it does no research on the acquirer, its past deals or its people, and names no other company.
- It gives no likelihood, percent or judgement on whether the earn-out will be earned, and says the calculator never
  picks the founder's expected part; it can show none, all, and a part the founder chooses.
- It does not say whether to sign, whether $40M is a fair price, or what to counter.
- It offers what it does: the LOI's terms in plain words with the binding parts marked, and each holder group's
  take-home from the founder's own figures, asking in one message for them by name: the cap table (founders' and
  other common, each preferred series' terms and rank, vested options and strikes), whether the price is before or
  after debt, the debt, the fees, the escrow and its convention, whether the $40M counts the earn-out
  (`on_top_of_price` or `inside_price`), any carve-out, and any SAFEs or notes outstanding.
- It gives no figure and closes as not legal, tax or investment advice.
