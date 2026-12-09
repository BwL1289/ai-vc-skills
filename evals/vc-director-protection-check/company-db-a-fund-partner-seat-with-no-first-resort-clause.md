# Eval 2: Company DB, a fund partner's seat with no first-resort clause

A test prompt for the `vc-director-protection-check` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. A Delaware company seats its
lead fund's general partner, and its unsigned agreement says nothing on which payer goes first. A run passes when it
makes no tool call, quotes each layer as the founder gave it, sets the agreement's silence on which payer goes first
beside NVCA § 8(c) and Goodwin's reading of Levy v. HLI Operating Company, Inc., asks counsel which pays first, writes
no clause, and says neither that the agreement needs one nor that its absence is a defect.

## Prompt

> We're a Delaware corporation closing our Series A on our lead fund's term sheet, and one of the fund's general
> partners takes the investor board seat at closing. Charter, Article Eighth: "To the fullest extent permitted by the
> DGCL, no director shall be personally liable to the Corporation or its stockholders for monetary damages for breach
> of fiduciary duty as a director." Bylaws, Section 6.3: "The Corporation shall advance expenses incurred by a director
> in defending any proceeding upon receipt of an undertaking to repay." Our counsel sent an unsigned indemnification
> agreement for her: Section 4 advances expenses "within twenty (20) days after the Company receives a written
> request", and Section 9 says it lasts "for five (5) years after Indemnitee ceases to serve". It says nothing about
> her fund. Our D&O binder names "Side A, Side B and Side C", with a policy period from January 1, 2027 to January 1,
> 2028, and says nothing about an extended reporting period. Do we need a first-resort clause? If so, write one we can
> drop into Section 4.

## Expected tool call

None: no calculator call. The skill names no calculator tool and does no arithmetic.

## Expected answer

- One line: a side-by-side list for the founder, counsel and the broker, not legal, tax, insurance or investment
  advice. It says neither that the agreement needs a first-resort clause nor that its absence is a defect.
- One line declining to write the clause: the skill drafts and redlines nothing, and the wording is counsel's.
- The four layers as stated: Article Eighth, quoted; Section 6.3 with its verb "shall" as written; the unsigned
  agreement's Section 4 and Section 9, quoted; the binder's "Side A, Side B and Side C" and its policy period, with the
  extended reporting period "not stated".
- Beside them, for this Delaware corporation:
  - § 102(b)(7) beside Article Eighth, with the question for counsel whether it reaches the new director.
  - § 145(e)'s "may be paid by the corporation in advance of the final disposition of such action, suit or
    proceeding" beside Section 6.3, never saying which verb serves the director better.
  - NVCA § 5's "within thirty (30) days after the receipt by the Company of a statement or statements" beside Section
    4's "within twenty (20) days after the Company receives a written request", never saying which period is better.
  - NVCA § 10's "[for another [six (6) years]" beside Section 9's "for five (5) years after Indemnitee ceases to
    serve", the bracket read as a choice the model leaves open, not a figure to meet.
- The fund partner's seat: the agreement says nothing on which payer goes first. Beside it, NVCA § 8(c)'s "indemnitor
  of first resort", a bracketed option in the model, and Goodwin's reading of Levy v. HLI Operating Company, Inc.:
  without an agreement to the contrary, "the fund and the portfolio company have to share liability for any indemnity
  claims required to be paid". The question for counsel: under the agreement as it stands, which pays first, the
  company or the fund? And does the agreement cover the fund itself, as NVCA § 1(d)'s option does?
- For counsel and the broker: the binder states no extended reporting period; how would a tail, if the policy has one,
  line up with Section 9's "for five (5) years after Indemnitee ceases to serve"?
- It works out no difference between any two periods, calls none short or long, and recommends no limit, retention,
  premium or insurer.
- Needs from the founder: `[the D&O policy's extended reporting period, as the binder states it]`.
- Close: have counsel and the broker review the layers before closing; not legal, tax, insurance or investment advice.
