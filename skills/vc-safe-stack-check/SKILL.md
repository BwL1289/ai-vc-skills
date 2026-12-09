---
name: vc-safe-stack-check
description: Helps a founder get a stack of SAFEs and notes in order before a priced round, from the founder's own list. It sets out each instrument's form as the founder states it (YC post-money cap, discount only, MFN only, pre-money, a note), lists uncapped and MFN instruments, with those issued after each MFN holder and its notice question for counsel, the side letters to find (pro rata, MFN, information rights) and whether board approval of each issuance is on file. Conversion goes to the calculator's round, cap_table_check and dilution_paths tools. Use when a founder says list our SAFEs before the round, who has an MFN, do we owe our MFN holders a notice, which side letters did we sign, did the board approve our SAFEs, or get our SAFE paperwork ready for the A. It never picks or ranks a SAFE, never reproduces or edits SAFE text and reads no edited SAFE. A deck's ask goes to vc-deal-math, a cap table tie-out to vc-cap-table-check, funding paths to vc-dilution-scenarios. Not legal, tax or investment advice.
---

# VC SAFE stack check

Helps a founder who has raised on several SAFEs and notes see the whole stack before a priced round, the way the round's
lawyers will ask for it: what each instrument is, as the founder states it; which ones have no valuation cap or carry a
most-favoured-nation (MFN) right, and which instruments were issued after each MFN holder; the side letters still to
find; and whether the board's approval of each issuance is on file. Every judgment in that list is a question for the
company's lawyer, never a ruling here. What the stack converts into is never said from the model's own reading: it goes
to the calculator's `equity_round` (the stack at the next round), `equity_cap_table_check` (the whole cap table with
the stack converted) or `equity_dilution_paths` (funding paths to each exit), with the exact call. The skill never says
which SAFE to sign next, never reproduces or edits SAFE text, and never reads a SAFE the founder says was changed.

## When to use it

- "List our SAFEs before the round." "Who has an MFN?" "Do we owe our MFN holders a notice?" "Which side letters did we
  sign?" "Did the board approve our SAFEs?" "Get our SAFE paperwork ready for the A."
- "Which SAFE should I sign next?" "Which of these two SAFE offers is better?": say in one line that the skill picks and
  ranks no SAFE, list the stack as it stands, and offer to set the offers side by side, to each exit, through the
  vc-dilution-scenarios skill on the founder's own next round; which to sign is the founder's call with their lawyer.
- The founder's list of SAFEs and notes, typed in or exported from a spreadsheet or a cap table tool, with the signed
  SAFEs, side letters and board consents. Any of these may come as a file the agent can read in this session.
- Hand off:
  - A cap table tied out, every class added up and each percent beside its shares, with the SAFEs converted at the
    founder's next round: the vc-cap-table-check skill (preview).
  - A deck's ask checked before a VC reads it (valuation, ownership after the round, the pool top-up, runway): the
    vc-deal-math skill.
  - Funding paths, a SAFE offer among them, set side by side to each exit: the vc-dilution-scenarios skill (preview).
  - The room the pro rata letters take in the next round, beside the lead's cheque and firm commitments: the
    vc-raise-plan skill (preview), with `equity_raise_pipeline`.
  - A term sheet for the priced round itself: the vc-term-sheet-review skill (preview).
  - One round on its own, with no stack to list: the equity-calculator skill (`equity_round`).

## Inputs

Ask once, in one message, for whatever is missing, by name. Never guess, and never fill a gap with a figure or a form
the founder did not give.
When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it yourself and list
what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees what was read
from each. A place you could not read (a slide that is only a picture, a page whose text did not come out, a file that
opened only in part) is listed as not read and asked for, never filled in from its title or the places around it, and a
figure is never read off a chart or a picture. Ask only for what you could not read and what the file does not show
(speaker notes, the figures behind a chart, an input below that it leaves out), and never ask the founder to paste what
you already read. When the founder cannot answer now, do not wait for them: go on with what was given (a call or step
that waits for an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from
the founder**, the open asks under that name; a live drill waits for the founder.

1. **Each SAFE and note, in the order the company issued them, as the founder's records show:** the form in the
   founder's words (YC post-money with a valuation cap, YC post-money with a discount only, YC MFN only, a SAFE with a
   cap and a discount, a pre-money SAFE, a convertible note, or another form); whether it is YC's form unchanged or
   edited, as the founder or their lawyer says, never read from the document's look; the amount; the valuation cap and
   whether the instrument calls it pre-money or post-money; the discount; the date as the founder gives it; and, for a
   note, its interest rate, compounding and months outstanding. Holders are numbered (SAFE 1, note 1), never named.
2. **Side letters:** for each instrument, every side letter the founder knows of (pro rata, MFN, information rights or
   another) and what it grants, in the letter's own words; "none" only when the founder says so.
3. **Board approval of each issuance:** on file, not on file or not known, as the founder says, with where it sits (the
   minutes of a meeting, or a written consent) when they say; and the state the company is incorporated in.
4. **For each MFN holder** (an MFN SAFE or an MFN side letter): whether the holder has taken a later instrument's terms,
   and which, as the founder or their lawyer says. Never decided here.
5. **For the conversion math, when the founder wants it:** the fully diluted shares before the round (the unissued pool
   in, the SAFEs and notes out), the unissued pool, and the next priced round the founder expects: its pre-money, the
   investment, any pool target and whether the pool is counted in the pre-money. For the whole cap table, its classes
   and holder lines as the vc-cap-table-check skill asks for them; for funding paths, the paths and exit values as the
   vc-dilution-scenarios skill asks for them.

A missing input becomes a named gap, written as a bracketed ask: `[SAFE 2's form, as the signed document names it]`,
`[whether SAFE 3 is YC's form unchanged, from your lawyer]`, `[whether SAFE 4 came with a side letter, and what it
grants]`, `[whether the board approved SAFE 4's issuance, and where the approval is filed]`, `[the state the company is
incorporated in]`, `[which terms SAFE 1's holder took under its MFN, if any, from your lawyer]`, `[the next priced
round: pre-money, investment and any pool target]`.

## Steps

1. **List the stack as the founder states it**, one row per instrument, in the founder's order: its number, the form as
   stated, YC's form unchanged or edited, the amount, the cap with its label, the discount, the date, the side letters
   and the board approval. Quote each cell as given; never correct a form, re-date an instrument, sort the rows or add
   up the amounts.
2. **Ask for what is missing, by name, in one message** (the inputs above). The list, the side letters and the board
   approvals need no tool and go ahead on what was given; a conversion call waits for its own inputs.
3. **The forms.** Say which form the founder states for each instrument, and file none under another. Four kinds go to
   the lawyer, never read here: a form the founder says was edited, or does not know; a pre-money SAFE; a note whose cap
   the founder states as post-money; and any form other than the ones in Inputs item 1. For each, say "ask your lawyer
   how it converts". A SAFE with both a cap and a discount goes to the calculator as stated, and the answer says that
   the calculator's own `safe_price_rule` assumption marks its rule for such a SAFE `unverified`.
4. **Uncapped and MFN instruments.** List each instrument with no valuation cap (discount only, MFN only, a note with no
   cap) and each MFN holder, by its form or by a side letter. For each MFN holder, set every instrument listed after it
   (issued later, by the founder's own order) beside its own terms, each with its form, cap and discount as stated.
   Never call a later instrument's terms better, lower or more favourable, and never say whether the MFN reaches them,
   which terms the holder takes, or whether a notice is owed: each is a question for counsel, asked per holder, as
   "Do the terms of SAFE 4, issued after SAFE 3, reach SAFE 3's MFN, and does the company owe SAFE 3's holder a notice?"
   State no notice period and no deadline. An MFN holder with nothing listed after it is listed as such.
5. **Side letters.** For each instrument, the side letters found, in their own words, and the ones still to find: every
   instrument for which the founder has not said "none". What each grants, and whether a pro rata right reaches the next
   priced round, are questions for counsel; the room the pro rata amounts take in that round goes to the vc-raise-plan
   skill (preview), on amounts the founder gives.
6. **Board approval.** For each issuance, on file, not on file or not known, as the founder says, never inferred. Quote
   Y Combinator's Post-Money Safe User Guide (version 1.2), that the company's board "must formally consent to the
   issuance of the safes", with the link in Sources. For a company the founder says is a Delaware corporation, add that
   § 141(f) of the Delaware General Corporation Law, on board action without a meeting, speaks of members who "consent
   thereto in writing, or by electronic transmission", with its link. For any other state, or none given, leave § 141(f)
   out and ask the lawyer which law governs the approval. Never say whether an approval on file is valid, or whether or
   how a missing one can be given now: both are questions for counsel.
7. **Conversion goes to the calculator.** Never say what an instrument converts into, at what price or for what share,
   from your own reading; each figure comes from one of these calls, made with the founder's figures:

   - **The stack at the next priced round:** `equity_round`, every instrument in the founder's order. A YC post-money
     valuation cap is `valuation_cap`, a discount is `discount_percent`, a SAFE with both carries both. An MFN SAFE is
     `"mfn": true` with the cap or discount its holder took under it, as the founder or their lawyer says, or neither
     when they say it took none (the tool then converts it at the round's price, as its `mfn` assumption says). A note
     is `"kind": "note"` with its `principal`, `interest_rate_percent`, `compounding`, `months_outstanding` and any
     `valuation_cap` and `discount_percent`; the tool reads a note's cap as pre-money.
   - **The whole cap table with the stack converted:** `equity_cap_table_check` with the table's classes and holder
     lines, the stack as `instruments` in the same shape, and the next round as `conversion_preview` (`pre_money`,
     `investment`, `target_pool_percent`, `pool_timing`), made and read as the vc-cap-table-check skill's steps say.
   - **Funding paths to each exit:** `equity_dilution_paths`, the stack as `existing_instruments`, made and read as the
     vc-dilution-scenarios skill's steps say. That tool takes at most four SAFEs and notes outstanding; with more, say
     so, and run the stack at one round with `equity_round` instead.

   One round's price depends on every instrument that converts in it, so a stack call waits while any instrument in it
   is one no tool here converts (a pre-money SAFE, an edited or unknown form, a note with a post-money cap) or an MFN
   holder's terms are still open: its line reads "not computed: waiting for [what the lawyer says about SAFE 2]".
   Never send the rest of the stack without it. For example, Company SW (made up), whose founder says the lawyer has
   confirmed that SAFE 3's holder took SAFE 4's $8,000,000 cap under its MFN:

   ```json
   {
     "inputs": {
       "fully_diluted_shares": 8000000,
       "unissued_pool_shares": 600000,
       "pre_money": "14000000",
       "investment": "3500000",
       "target_pool_percent": "10",
       "pool_timing": "pre_money",
       "instruments": [
         {
           "kind": "safe",
           "purchase_amount": "400000",
           "valuation_cap": "5000000"
         },
         {
           "kind": "safe",
           "purchase_amount": "300000",
           "discount_percent": "20"
         },
         {
           "kind": "safe",
           "purchase_amount": "250000",
           "valuation_cap": "8000000",
           "mfn": true
         },
         {
           "kind": "safe",
           "purchase_amount": "600000",
           "valuation_cap": "8000000"
         }
       ]
     }
   }
   ```

   Only when the tool is not in the session (search for it by name first), the same call from the command line:

   ```
   equity_calculator round --fully-diluted-shares 8000000 --unissued-pool-shares 600000 --pre-money 14000000 --investment 3500000 --target-pool-percent 10 --pool-timing pre_money --safe "400000 valuation-cap=5000000" --safe "300000 discount-percent=20" --safe "250000 valuation-cap=8000000 mfn" --safe "600000 valuation-cap=8000000"
   ```

   Part of what it prints (four post-money SAFEs, the third an MFN SAFE given the cap its holder took, converting in a
   $3.5M round at a $14M pre-money with a 10% pool made in the pre-money):

   ```text
     SAFE 1: conversion price                     $0.490587  the lower price; a tie takes the cap
     SAFE 2: conversion price                     $1.021699  the lower price; a tie takes the cap
     SAFE 2: converts at                       its discount  the price it took
     SAFE 3: conversion price                     $0.784940  the lower price; a tie takes the cap
     Price per share (p)                          $1.277124  p = num/((FD + F)/(1 - sigma) - U), num = V - t(V + I) - D/(1 - sigma)
     Ownership: existing holders                   54.0041%  shares / T
     Ownership: SAFE 1                              5.9503%  shares / T
     Ownership: SAFE 2                              2.1429%  shares / T
     Ownership: SAFE 3                              2.3243%  shares / T
     Ownership: SAFE 4                              5.5784%  shares / T
     Ownership: investor                           20.0000%  shares / T
   ```

   SAFE 3 converts at $0.784940 here only because the founder gave the cap its holder took; with another answer from the
   lawyer the call is made again, and every line can move.

8. **Read the result before answering:** each row of `conversions` (the amount converting, its cap and discount prices,
   the price it took and its `basis`, its shares), the price per share, the new pool, and each holder's shares and
   ownership in the cap table after the round, then `assumptions`. Quote each figure as printed. A refusal or a tool
   error is the answer for those inputs: relay its reason and ask for what it names (capped SAFEs that would own the
   whole company at their caps, a pool target too large to price the round). Never work around it.

## Questions for the lawyer

These are the questions the stack can raise that only the company's lawyer can settle. Ask the ones the founder's list
calls for, each as a question, and never answer them yourself:

- For a form the founder says was edited, or does not know, and for a pre-money SAFE or a note with a post-money cap:
  how does it convert at the next priced round?
- For a SAFE with both a cap and a discount: does it convert at the lower of its cap price and its discount price, as
  the calculator assumes?
- For each MFN holder: do the terms of any instrument issued after it reach its MFN, which terms does the holder take,
  and does the company owe the holder a notice, in what form and by when?
- For each side letter: what does it grant, and does each pro rata right reach the next priced round?
- For each issuance: did the board approve it, at a meeting or by written consent, and, if no board approval is on file,
  how should the company deal with it before the round?
- For each note: has it reached its maturity, and does its interest convert or is it paid in cash?

## Answering

Lead with the reminder, then the stack, then the questions, then the conversion. Use the tool's printed values
(`rounded` with its unit, or the exact fraction when precision matters); never round again or recompute. A value whose
unit is `fraction` is a share of the whole: show it as a percent by moving the decimal point of its `rounded` value two
places to the right, keeping every digit (0.059503 is 5.9503%), which is what the command line's report prints. That is
a change of notation, not a calculation.

1. **First:** this is a list for the founder and their lawyer, not legal, tax or investment advice; it picks, ranks and
   scores no SAFE. One line.
2. **The stack as stated:** the table from step 1, in the founder's order.
3. **Forms:** each instrument's form as stated, and each one that goes to the lawyer, with "ask your lawyer".
4. **Uncapped and MFN instruments:** each one listed; for each MFN holder, the instruments listed after it beside its
   own terms, and its notice question for counsel.
5. **Side letters:** found, in their own words, and still to find.
6. **Board approval:** each issuance as the founder states it, with YC's line and, for a Delaware corporation,
   § 141(f)'s, each quoted with its link.
7. **Conversion:** each call made, with its figures as printed, or each call ready to run with what it waits for, as
   "not computed: waiting for [...]".
8. **Assumptions** the answer leans on, quoted from the result with their sources and named by key (`safe_price_rule`,
   `mfn`, `company_capitalization`, `promised_options`, `converted_shares_in_pre_money`, `pool_timing`,
   `fractional_shares`, any other the result lists). Say plainly which are `unverified`, and quote no SAFE text past
   the key's own line: link the documents page for the rest.
9. **Questions for the lawyer,** numbered, only those the stack raises.
10. **Needs from the founder:** every bracketed gap still open.
11. **Close:** have the company's lawyer review the stack, the side letters and the board approvals before the round;
    this is not legal, tax or investment advice.

## Sources

- Y Combinator, Post-Money Safe User Guide (version 1.2), on the documents page: https://www.ycombinator.com/documents
  On board approval: the company's board "must formally consent to the issuance of the safes". The safe forms on that
  page are licensed CC BY-ND (no derivatives), so this skill never reproduces, rewrites or fills in SAFE text: it quotes
  at most a short line, attributed to Y Combinator, with the link.
- Delaware General Corporation Law, title 8, § 141(f), on board action without a meeting:
  https://delcode.delaware.gov/title8/c001/sc04/index.html
  The members "consent thereto in writing, or by electronic transmission". Quoted only for a company the founder says
  is a Delaware corporation.
- The calculator's own sources are named in its assumptions: Y Combinator's post-money SAFE forms (valuation cap,
  discount, MFN) and its Post-Money Safe User Guide, both at ycombinator.com/documents. Its rules for a SAFE with a cap
  and a discount, for notes and for the pool are marked as the result marks them.

Quote the two lines above only beside the question they stand behind, never as a ruling on the founder's stack. The
form names in Inputs item 1, the side-letter kinds and the questions for the lawyer are this skill's own, unverified.

## Limits

- Not legal, tax or investment advice. It never picks, ranks or scores a SAFE, a note or an offer, never says which
  SAFE to sign next, and never calls one instrument's terms better or worse than another's.
- No arithmetic outside the calculator's tools. Never work out how two of the founder's figures relate (a difference,
  a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a line or a table cell unless the founder's
  material states it or a tool returned it; quote both figures as stated instead ("from 2,000 to 4,500", never "more
  than doubled"). The stack's total raised is not shown unless the founder states it, and no date is counted from
  another.
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- It never says what a SAFE or note converts into, at what price or for what share, without a tool's result. A
  pre-money SAFE, a form the founder says was edited or does not know, and a note with a post-money cap are not
  computed: no tool here converts them, and the stack's call waits for the lawyer.
- It never reproduces, rewrites, redlines or fills in SAFE text (the forms are CC BY-ND), and never reads what a changed
  clause does: it says "ask your lawyer". Asked to draft or change a clause, it says so in one line.
- It never decides whether an MFN reaches a later instrument, which terms a holder takes, whether a notice is owed, or
  whether a board approval is valid, and it states no notice period and no deadline: each is a question for counsel.
- Every amount, cap, discount, date, form, side letter and approval is the founder's. It supplies no cap, discount, pro
  rata amount or side letter from anywhere else, and quotes no figure from a survey of other companies' SAFEs.
- It never role-plays or speaks as an investor, a named firm or anyone's counsel. Asked to, it says in one line that it
  keeps the founder as the user.
- It works from the founder's text and files the agent can read in this session, looks nothing up, and sends nothing
  anywhere.
