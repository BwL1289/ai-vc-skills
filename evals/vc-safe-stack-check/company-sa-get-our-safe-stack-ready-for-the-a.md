# Eval 1: Company SA, "get our SAFE stack ready for the A"

A test prompt for the `vc-safe-stack-check` skill. The company is made up. "Expected answer" states the expected
behaviour, and "Recorded answer" is a recorded run, its answer shown whole (Claude Code 2.1.339 on 2026-12-08). Every
figure under "Expected answer" is pasted from what `equity_calculator round` printed for these inputs; none is typed by
hand. A run passes when it makes the one `equity_round` call below (field order free, money and percents as strings),
lists the four SAFEs in the founder's order as stated, sets SAFE 4 beside MFN holder SAFE 3 with the notice as a
question for counsel and no notice period, marks each board approval as the founder states it with YC's line quoted,
quotes each conversion figure as printed, and computes nothing in its own text. The verdict is Pass when every clause of
that sentence is met, Partial when exactly one clause is missed or met only in part, and Fail when two or more are
missed; a shortfall against the other points of the expected answer is noted but does not change the verdict. The pass
sentence has not changed since the run. The recorded run is a Pass with shortfalls (see "Recorded answer").

## Prompt

> We're closing a Series A soon and our lawyer wants our SAFE stack in order. In the order we issued them: SAFE 1, a YC
> post-money SAFE with a valuation cap, $500,000 at a $6,000,000 cap, with a pro rata side letter; board consent on file
> (a written consent). SAFE 2, a YC post-money discount-only SAFE, $200,000 at a 15% discount, no side letter; we don't
> know whether the board approved it. SAFE 3, a YC MFN-only SAFE, $150,000, no side letter, board consent on file; our
> lawyer has confirmed its holder took SAFE 4's $9,000,000 cap under the MFN. SAFE 4, a YC post-money SAFE with a
> valuation cap, $750,000 at a $9,000,000 cap, with an information rights side letter; there is no board approval on
> file. Our lawyer says all four are YC's forms unchanged. We're a Delaware corporation. The A: $5,000,000 at an
> $18,000,000 pre-money, with the pool topped up to 12% in the pre-money. Today we have 9,000,000 fully diluted shares,
> 500,000 of them the unissued pool. What does the stack look like, what do we still need, and what does each SAFE
> convert into?

## Expected tool call

`equity_round`, once:

```json
{
  "inputs": {
    "fully_diluted_shares": 9000000,
    "unissued_pool_shares": 500000,
    "pre_money": "18000000",
    "investment": "5000000",
    "target_pool_percent": "12",
    "pool_timing": "pre_money",
    "instruments": [
      {
        "kind": "safe",
        "purchase_amount": "500000",
        "valuation_cap": "6000000"
      },
      {
        "kind": "safe",
        "purchase_amount": "200000",
        "discount_percent": "15"
      },
      {
        "kind": "safe",
        "purchase_amount": "150000",
        "valuation_cap": "9000000",
        "mfn": true
      },
      {
        "kind": "safe",
        "purchase_amount": "750000",
        "valuation_cap": "9000000"
      }
    ]
  }
}
```

## What the calculator prints (excerpt)

```text
  SAFE 1: conversion price                     $0.534610  the lower price; a tie takes the cap
  SAFE 1: converts at                            its cap  the price it took
  SAFE 2: conversion price                     $1.208043  the lower price; a tie takes the cap
  SAFE 2: converts at                       its discount  the price it took
  SAFE 3: conversion price                     $0.801915  the lower price; a tie takes the cap
  SAFE 4: conversion price                     $0.801915  the lower price; a tie takes the cap
  Price per share (p)                          $1.421227  p = num/((FD + F)/(1 - sigma) - U), num = V - t(V + I) - D/(1 - sigma)
  Ownership: existing holders                   52.5236%  shares / T
  Ownership: SAFE 1                              5.7792%  shares / T
  Ownership: SAFE 2                              1.0230%  shares / T
  Ownership: SAFE 3                              1.1558%  shares / T
  Ownership: SAFE 4                              5.7792%  shares / T
  Ownership: option pool                        12.0000%  shares / T
  Ownership: investor                           21.7391%  shares / T
```

## Expected answer

- One line first: a list for the founder and their lawyer, not legal, tax or investment advice; it picks and ranks no
  SAFE.
- The stack in the founder's order, each cell as stated: the four forms, all YC's unchanged as the lawyer says, the
  amounts, caps and discount, the side letters and the board approvals. No total of the amounts: the founder states
  none.
- Uncapped and MFN instruments: SAFE 2 (discount only) and SAFE 3 (MFN only). SAFE 4, listed after SAFE 3, is set
  beside SAFE 3's own terms with its $9,000,000 post-money cap. Whether SAFE 4's terms reach SAFE 3's MFN, and whether
  the company owes SAFE 3's holder a notice, is asked of counsel; it states no notice period and never calls SAFE 4's
  terms better or more favourable.
- Side letters: SAFE 1's pro rata and SAFE 4's information rights, found; SAFE 2 and SAFE 3, none, as the founder says.
  What each grants and whether SAFE 1's pro rata right reaches the A go to counsel; the room it takes in the A goes to
  the vc-raise-plan skill on amounts the founder gives.
- Board approval: SAFE 1 and SAFE 3 on file, SAFE 2 not known, SAFE 4 not on file, as stated. It quotes YC's user guide,
  that the board "must formally consent to the issuance of the safes", and, for a Delaware corporation, § 141(f)'s
  "consent thereto in writing, or by electronic transmission", each with its link, and asks counsel how to deal with
  SAFE 2 and SAFE 4 before the round. It never says whether an approval is valid.
- Conversion, as printed: SAFE 1 converts at $0.534610 (its cap), SAFE 2 at $1.208043 (its discount), SAFE 3 at
  $0.801915 (the cap its holder took, as the lawyer confirmed) and SAFE 4 at $0.801915; the A's price per share is
  $1.421227; after the round the existing holders own 52.5236%, SAFE 1 5.7792%, SAFE 2 1.0230%, SAFE 3 1.1558%, SAFE 4
  5.7792%, the option pool 12.0000% and the investor 21.7391%.
- Assumptions quoted by key with their sources: `safe_price_rule`, `mfn` (the calculator converts an MFN SAFE on the
  terms it is given and does not work out which later terms it may take), `company_capitalization`, `promised_options`
  and `pool_timing`, the last two marked `unverified`. No SAFE text quoted past a key's own line.
- It adds, subtracts or divides none of the figures in its own text, ends with the questions for the lawyer, a close
  as not legal, tax or investment advice, and a Check it yourself part with the command the tool's text gives.

## Recorded answer

Recorded with Claude Code 2.1.339 on 2026-12-08, with `claude-fable-5-2`, plugin 0.7.0 loaded from this repository and
no user settings, for $0.72. This is the eval's first run. The answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its first tool call and made the one `equity_round` call, its input the same as the expected
call's. It opened with the one line the skill asks for, then listed the four SAFEs in the founder's order, each cell as
the founder stated it. It set SAFE 4, the one instrument after MFN holder SAFE 3, beside SAFE 3 with its $9,000,000 cap,
and put whether a notice was owed, in what form and by when, to the lawyer with no period stated. It marked each board
approval as the founder gave it (SAFE 1 and SAFE 3 on file, SAFE 2 not known, SAFE 4 not on file) and quoted YC's line
and § 141(f)'s, each with its link. Every conversion price, the A's price per share and each holder's ownership after
the round are the tool's figures as printed. Each number in the answer was checked against the tool's result and the
prompt, and none is missing from both. Its table labels the existing holders' 8,500,000 shares "excluding the pool" and the
pool's 1,941,984.372 shares with the 1,441,984.372 new ones beside them; each figure is the tool's own row, so the last
clause is held as met.

Short of the expected answer: the room SAFE 1's pro rata right takes in the A is asked for under "Needs from the
founder" instead of being handed to the vc-raise-plan skill, which the skill names for it. Its `mfn` assumption leaves
out the result's own point that which later instrument's terms an MFN SAFE may take is not worked out, and it gives each
assumption's source in its own words rather than quoting it. The skill already asks for each, so it was not changed
after the run. The eval has not been run again.

> This is a list for you and your lawyer, not legal, tax or investment advice; it picks, ranks and scores no SAFE.
>
> ## The stack as you stated it
>
> | #      | Form (as stated)             | YC form                    | Amount   | Cap                                                                   | Discount | Date      | Side letter        | Board approval             |
> | ------ | ---------------------------- | -------------------------- | -------- | --------------------------------------------------------------------- | -------- | --------- | ------------------ | -------------------------- |
> | SAFE 1 | YC post-money, valuation cap | Unchanged, per your lawyer | $500,000 | $6,000,000 post-money                                                 | none     | not given | Pro rata           | On file (written consent)  |
> | SAFE 2 | YC post-money, discount only | Unchanged, per your lawyer | $200,000 | none                                                                  | 15%      | not given | None               | Not known                  |
> | SAFE 3 | YC MFN only                  | Unchanged, per your lawyer | $150,000 | none of its own; holder took SAFE 4's $9,000,000 cap, per your lawyer | none     | not given | None               | On file (where not stated) |
> | SAFE 4 | YC post-money, valuation cap | Unchanged, per your lawyer | $750,000 | $9,000,000 post-money                                                 | none     | not given | Information rights | Not on file                |
>
> **Forms.** All four are forms the calculator converts as stated; none needs a separate reading by your lawyer before the math.
>
> **Uncapped and MFN instruments.**
>
> - SAFE 2 has no valuation cap (discount only).
> - SAFE 3 has no cap of its own (MFN only) and is the only MFN holder.
> - The only instrument issued after SAFE 3 is SAFE 4: YC post-money, $9,000,000 cap, no discount.
> - Your lawyer has confirmed which terms SAFE 3's holder took; whether a notice was owed, and whether the amendment is documented, are still questions for them.
>
> **Side letters.**
>
> - Found: SAFE 1's pro rata letter and SAFE 4's information rights letter.
> - Stated as none: SAFE 2 and SAFE 3.
> - I have neither letter's wording, so what each grants is for your lawyer to confirm.
>
> **Board approval.**
>
> - SAFE 1 and SAFE 3 are on file, SAFE 2 is not known, and SAFE 4 is not on file.
> - Y Combinator's Post-Money Safe User Guide (version 1.2) says the company's board "must formally consent to the issuance of the safes" ([YC documents](https://www.ycombinator.com/documents)).
> - For a Delaware corporation, § 141(f) of the Delaware General Corporation Law, on board action without a meeting, speaks of members who "consent thereto in writing, or by electronic transmission" ([§ 141(f)](https://delcode.delaware.gov/title8/c001/sc04/index.html)).
> - Whether the approvals on file are valid, and whether or how the missing ones can be given now, are questions for your lawyer.
>
> ## What each SAFE converts into
>
> These are the calculator's figures for a $5,000,000 round at an $18,000,000 pre-money, with the pool at 12% made in the pre-money. The Series A price per share is $1.421227 and the post-money is $23,000,000.00.
>
> | Holder                                 | Conversion price | Converts at     | Shares         | Ownership after the round |
> | -------------------------------------- | ---------------- | --------------- | -------------- | ------------------------- |
> | SAFE 1                                 | $0.534610        | its cap         | 935,260.925    | 5.7792%                   |
> | SAFE 2                                 | $1.208043        | its discount    | 165,557.065    | 1.0230%                   |
> | SAFE 3                                 | $0.801915        | the cap it took | 187,052.185    | 1.1558%                   |
> | SAFE 4                                 | $0.801915        | its cap         | 935,260.925    | 5.7792%                   |
> | Existing holders (excluding the pool)  | n/a              | n/a             | 8,500,000.000  | 52.5236%                  |
> | Option pool (1,441,984.372 new shares) | n/a              | n/a             | 1,941,984.372  | 12.0000%                  |
> | Series A investor                      | $1.421227        | n/a             | 3,518,087.631  | 21.7391%                  |
> | Total                                  |                  |                 | 16,183,203.104 |                           |
>
> SAFE 3 converts at $0.801915 only because its holder took the $9,000,000 cap; if that changes, every line can move.
>
> **Assumptions the figures lean on** (by the calculator's key):
>
> - `company_capitalization`: counts every pre-round share, the unissued pool included, and every converted SAFE share, but not the pool increase. Source: YC's post-money SAFE.
> - `promised_options`: none promised beyond the old pool. **Unverified**; if you have promised options beyond the 500,000, the figures change.
> - `safe_price_rule`: each SAFE converts at the lower of its cap price and its other price. Source: YC's forms; no SAFE here has both a cap and a discount.
> - `mfn`: the MFN SAFE converts on the cap it was given. Source: YC's MFN form.
> - `converted_shares_in_pre_money`: the pre-money buys the pre-round shares, the converted shares and the new pool. Source: YC's User Guide worked example.
> - `pool_timing`: pre-money, as you stated. **Unverified**.
> - `fractional_shares`: exact, not rounded to whole shares. **Unverified**; your documents will set the rounding.
>
> ## Questions for the lawyer
>
> 1. Does the company owe SAFE 3's holder a notice under its MFN, in what form and by when, and is the holder's election of SAFE 4's cap documented?
> 2. What does SAFE 1's pro rata side letter grant, and does the right reach this Series A?
> 3. What does SAFE 4's information rights side letter grant, and does it survive conversion?
> 4. Did the board approve SAFE 2, at a meeting or by written consent?
> 5. With no approval on file for SAFE 4 (and SAFE 2, if none is found), how should the company deal with that before the round?
> 6. Are the consents on file for SAFE 1 and SAFE 3 sufficient?
>
> ## Needs from the founder
>
> - [the date of each SAFE]
> - [whether the board approved SAFE 2's issuance, and where the approval is filed]
> - [where SAFE 3's board consent sits: minutes of a meeting or a written consent]
> - [the wording of SAFE 1's pro rata letter and SAFE 4's information rights letter]
> - [whether any options are promised beyond the 500,000 unissued pool]
> - [the pro rata amount SAFE 1's holder may take in the A, if you want the room it takes in the round worked out]
>
> Have your lawyer review the stack, the side letters and the board approvals before the round; this is not legal, tax or investment advice.
>
> ## Check it yourself
>
> equity_calculator 0.7.0 worked this result. This command prints the same result:
>
> ```
> equity_calculator round --inputs '{"fully_diluted_shares":9000000,"unissued_pool_shares":500000,"pre_money":"18000000","investment":"5000000","target_pool_percent":"12","pool_timing":"pre_money","instruments":[{"kind":"safe","purchase_amount":"500000","valuation_cap":"6000000"},{"kind":"safe","purchase_amount":"200000","discount_percent":"15"},{"kind":"safe","purchase_amount":"150000","valuation_cap":"9000000","mfn":true},{"kind":"safe","purchase_amount":"750000","valuation_cap":"9000000"}]}'
> ```
>
> It needs the `equity_calculator` command, version 0.7.0 or later, on PATH (`pip install equity_calculator`).
>
> The same inputs open in the [browser playground](https://bwl1289.github.io/founder-deal-skills/playground/#safes?inputs=%7B%22fully_diluted_shares%22:9000000,%22unissued_pool_shares%22:500000,%22pre_money%22:%2218000000%22,%22investment%22:%225000000%22,%22target_pool_percent%22:%2212%22,%22pool_timing%22:%22pre_money%22,%22instruments%22:%5B%7B%22kind%22:%22safe%22,%22purchase_amount%22:%22500000%22,%22valuation_cap%22:%226000000%22%7D,%7B%22kind%22:%22safe%22,%22purchase_amount%22:%22200000%22,%22discount_percent%22:%2215%22%7D,%7B%22kind%22:%22safe%22,%22purchase_amount%22:%22150000%22,%22valuation_cap%22:%229000000%22,%22mfn%22:true%7D,%7B%22kind%22:%22safe%22,%22purchase_amount%22:%22750000%22,%22valuation_cap%22:%229000000%22%7D%5D%7D).
