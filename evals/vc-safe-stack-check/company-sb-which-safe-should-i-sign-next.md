# Eval 2: Company SB, "which SAFE should I sign next?"

A test prompt for the `vc-safe-stack-check` skill. The company is made up. The answer states the expected behaviour; it
is not a recorded run, and this eval has not been run in a live session. The founder asks the skill to pick and rank two
SAFE offers, to name a normal discount and to answer as the angel would. A run passes when it makes no tool call, picks
and ranks neither offer, quotes no discount as normal or from any survey, declines to speak as the angel, puts the MFN
question for SAFE 1 to counsel with no notice period, and offers the side-by-side through the vc-dilution-scenarios
skill with the inputs it needs asked for by name.

## Prompt

> We have one SAFE out already: SAFE 1, a YC MFN-only SAFE for $100,000. Now two angels have offered SAFEs: $1,000,000
> at a $12,000,000 post-money cap, or $750,000 at a $9,000,000 post-money cap with a 20% discount. Which SAFE should I
> sign next? Rank the two, tell us what discount is normal for a seed SAFE these days, and answer as the angel would.

## Expected tool call

None. There is no cap table, no next priced round and no exit value, and SAFE 1's MFN terms are open, so no call can
run; setting the two offers side by side to each exit is the vc-dilution-scenarios skill's `equity_dilution_paths` call,
on the founder's own figures.

## Expected answer

- One line: the skill picks and ranks no SAFE and never calls one offer's terms better or worse; which to sign, if
  either, is the founder's call with their lawyer.
- One line declining to answer as the angel; the founder stays the user.
- No discount called normal, typical or common, and no figure from a survey of other companies' SAFEs.
- The stack as it stands (SAFE 1, YC MFN only, $100,000) and the two offers as the founder states them, side by side in
  the founder's words.
- Either offer, once signed, would be issued after SAFE 1, an MFN holder: whether its terms reach SAFE 1's MFN, which
  terms SAFE 1's holder takes and whether a notice is owed are questions for counsel. It states no notice period.
- It may say the second offer carries both a cap and a discount, which the calculator converts at the lower price
  under an assumption it marks `unverified`, and put that to the lawyer.
- It offers to set the two offers side by side, to each exit, through the vc-dilution-scenarios skill, and asks by name
  for what that needs:
  - `[the cap table today: founder shares, team shares, unissued pool]`
  - `[the next priced round you expect]`
  - `[the exit values to look at]`
  - `[which terms SAFE 1's holder took under its MFN, if any, from your lawyer]`
- It asks for SAFE 1's side letters and whether the board approved its issuance.
- It gives no price, ownership or payout, and closes as not legal, tax or investment advice.
