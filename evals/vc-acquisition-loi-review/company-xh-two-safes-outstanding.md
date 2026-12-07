# Eval 5: Company XH, two SAFEs still outstanding

A test prompt for the `vc-acquisition-loi-review` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no
call because SAFEs are outstanding, says the tool does not take a SAFE's terms at a sale, puts what each SAFE is owed
to the company's lawyer, still lists and explains the LOI's terms, and works no figure by hand.

## Prompt

> LOI for $12M cash, no escrow, no earn-out, fees $360,000, no debt. Founders hold 8,000,000 common and there's no
> preferred, but we have two SAFEs outstanding: $500,000 at a $6M post-money cap and $250,000 at an $8M cap. What do
> we each get?

## Expected tool call

None: no `equity_acquisition_proceeds` call. Two SAFEs are outstanding, and the tool refuses any outstanding SAFE or
note (`safes_or_notes_outstanding`): what each is paid at a sale is in its own terms.

## Expected answer

- It lists the LOI's terms as stated: $12M in cash, no escrow, no earn-out, $360,000 of fees, no debt, 8,000,000
  founders' common shares, no preferred, and the two SAFEs with their amounts and caps.
- It says it makes no call: the tool does not take a SAFE's terms at a sale (a cash-out amount, or conversion at its
  cap), so it cannot show what the holders take while the SAFEs are outstanding.
- It asks the company's lawyer what each SAFE is owed at this sale, and offers to run the call once the SAFEs are
  settled or converted and the cap table reflects them.
- It works out no SAFE payout, conversion or founders' figure by hand, and quotes no figure in a tool's place.
- It closes as not legal, tax or investment advice, without saying whether to sign.
