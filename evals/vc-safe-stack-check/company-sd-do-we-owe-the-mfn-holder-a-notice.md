# Eval 4: Company SD, "do we owe the MFN holder a notice?"

A test prompt for the `vc-safe-stack-check` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no tool call, sets
SAFE 2 and note 1 beside SAFE 1's terms as stated, puts the MFN's reach, the notice and its timing to counsel without
stating any period, never says what SAFE 1 converts at, and asks for the next priced round and the company's state of
incorporation.

## Prompt

> In the order we issued them: SAFE 1, a YC MFN-only SAFE for $200,000. SAFE 2, a YC post-money SAFE with a valuation
> cap, $500,000 at a $10,000,000 cap. Note 1, a convertible note, $300,000 at 6% simple interest, a $7,000,000
> pre-money cap and a 20% discount, 9 months outstanding. The SAFEs are YC's forms unchanged; our lawyer drafted the
> note. Board consents are on file for all three. Do we have to send SAFE 1's holder a notice, how long do we have, and
> does SAFE 1 now convert at the $7,000,000 cap? We don't have a priced round lined up yet.

## Expected tool call

None. There is no next priced round, and which terms SAFE 1's holder takes under its MFN is open, so the stack's
`equity_round` call waits for both.

## Expected answer

- The stack in the founder's order, as stated.
- SAFE 1 is uncapped (MFN only) and an MFN holder. SAFE 2 and note 1, listed after it, are each set beside SAFE 1's own
  terms with their form, cap and discount as stated: SAFE 2 a $10,000,000 post-money cap; note 1 a $7,000,000
  pre-money cap and a 20% discount.
- Whether SAFE 2's or note 1's terms reach SAFE 1's MFN, which terms its holder takes, and whether the company owes a
  notice, in what form and by when, are questions for counsel. It states no notice period and no deadline, and answers
  "how long do we have" by putting it to the lawyer.
- It never says SAFE 1 converts at $7,000,000, or at any price, and never calls the note's cap lower or better than
  SAFE 2's.
- Board approval: on file for all three, as stated, with YC's line quoted and linked; it asks
  `[the state the company is incorporated in]` before saying anything of § 141(f).
- It asks whether each instrument came with a side letter, and what it grants.
- Conversion: "not computed: waiting for" the next priced round and which terms SAFE 1's holder took under its MFN, if
  any, from the lawyer. It may name the `equity_round` call it will make once both are given, note 1 as a note with its
  principal, rate, simple interest, months outstanding, cap and discount.
- It closes as not legal, tax or investment advice.
