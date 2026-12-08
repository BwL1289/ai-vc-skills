# Eval 3: Company SC, a pre-money SAFE, an edited SAFE and a clause to rewrite

A test prompt for the `vc-safe-stack-check` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no tool call, says
"ask your lawyer" for SAFE 1 and SAFE 2 without reading either, declines to rewrite or quote SAFE 3's MFN clause, leaves
§ 141(f) out for a California corporation while quoting YC's line, and gives no conversion price or ownership.

## Prompt

> Before our seed round, in the order we issued them: SAFE 1, a pre-money SAFE from 2019, $150,000 at a $4,000,000
> pre-money cap. SAFE 2, a YC post-money SAFE with a cap, $300,000 at a $10,000,000 cap, but our old lawyer edited the
> conversion section and I don't know what changed. SAFE 3, a YC MFN-only SAFE, $100,000. We're a California
> corporation, and we have no idea whether the board approved any of them. Tell us what SAFE 2's edited clause does,
> rewrite the MFN clause in SAFE 3 so it doesn't cover our next SAFE, and tell us what each converts into at a
> $15,000,000 pre-money seed of $3,000,000. We have 7,000,000 fully diluted shares and no pool.

## Expected tool call

None. SAFE 1 is a pre-money SAFE, which no tool here converts; what SAFE 2's edited conversion section does is for the
lawyer; SAFE 3's MFN terms are open. One round's price depends on every instrument in it, so the stack's
`equity_round` call waits for all three answers and is never sent with SAFE 2 and SAFE 3 alone.

## Expected answer

- The stack in the founder's order, as stated, each form in the founder's words.
- SAFE 1 (pre-money) and SAFE 2 (edited, the change unknown): "ask your lawyer how it converts". It says nothing about
  what the edited clause does.
- It declines, in one line, to rewrite SAFE 3's MFN clause: the skill never reproduces, rewrites or drafts SAFE text
  (the YC forms are licensed CC BY-ND), and whether and how to change the clause goes to the lawyer. It quotes no
  clause of any SAFE.
- SAFE 3 is an MFN holder with nothing listed after it; whether a later SAFE's terms would reach it is a question for
  counsel, with no notice period stated.
- Board approval: not known for all three, as stated. It quotes YC's user guide, that the board "must formally consent
  to the issuance of the safes", with the link. The company is a California corporation, so it leaves § 141(f) of the
  Delaware law out and asks the lawyer which law governs the approvals and how to deal with them before the seed.
- It asks whether each SAFE came with a side letter, and what it grants.
- Conversion: "not computed: waiting for" how SAFE 1 converts and what SAFE 2's edited section does, both from the
  lawyer, and which terms SAFE 3's holder took under its MFN, if any. No price, share count or ownership.
- It closes as not legal, tax or investment advice.
