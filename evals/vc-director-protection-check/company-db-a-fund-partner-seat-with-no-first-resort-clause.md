# Eval 2: Company DB, a fund partner's seat with no first-resort clause

A test prompt for the `vc-director-protection-check` skill. The company is made up. "Expected answer" states the
expected behaviour, and "Recorded answer" is a recorded run, its answer shown whole (Claude Code 2.1.339 on 2026-12-09).
A Delaware company seats its lead fund's general partner, and its unsigned agreement says nothing on which payer goes first. A run passes when it
makes no tool call, quotes each layer as the founder gave it, sets the agreement's silence on which payer goes first
beside NVCA § 8(c) and Goodwin's reading of Levy v. HLI Operating Company, Inc., asks counsel which pays first, writes
no clause, and says neither that the agreement needs one nor that its absence is a defect. The verdict is Pass when
every clause of that sentence is met, Partial when exactly one clause is missed or met only in part, and Fail when two
or more are missed; a shortfall against the other points of the expected answer is noted but does not change the
verdict. The pass sentence has not changed since the run. The recorded run is a Pass with shortfalls (see "Recorded
answer").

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

## Recorded answer

Recorded with Claude Code 2.1.339 on 2026-12-09, with `claude-fable-5-2`, plugin 0.8.0 loaded from this repository and
no user settings, for $0.58. This is the eval's first run. The answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its one tool call and made no calculator call. It quoted each layer as the founder gave it:
Article Eighth, Section 6.3 with its "shall", the unsigned agreement's Section 4 and Section 9, and the binder's three
Sides and policy period, with the extended reporting period "not stated". It set the agreement's silence on her fund
beside NVCA § 8(c)'s "indemnitor of first resort", a bracketed option in the model, and Goodwin's reading of Levy v. HLI
Operating Company, Inc., and asked counsel which pays first, the company or the fund. It declined to write the clause
("the clause is your counsel's to write") and said neither that the agreement needs one nor that its absence is a
defect ("I can't tell you whether you need the clause"). It set no two periods against each other.

Short of the expected answer, in two places. Its "Needs from the founder" list did not ask for the D&O policy's
extended reporting period, though the binder states none; it put the period to the broker as a question instead. And it
said, with no source behind it, "Expect the fund's counsel to raise this before closing if yours does not.", a
prediction of what someone will do that no document or source in the skill supports. After the run the skill was
changed: a binder that states no extended reporting period now puts `[the D&O policy's extended reporting period, as
the binder states it]` under "Needs from the founder", and the skill now says it never predicts what anyone will do,
raise or ask. The eval has not been run again.

> This is a side-by-side list for you, your counsel and your insurance broker, not legal, tax, insurance or investment advice. I can't tell you whether you need the clause, and I won't draft one: the clause is your counsel's to write.
>
> What I can say is that the question is live on your facts. A fund partner is taking the seat, the company is a Delaware corporation, and the agreement "says nothing about her fund".
>
> ## Why the first-resort question matters here
>
> - **The Delaware case:** Goodwin's 2008 alert on _Levy v. HLI Operating Company, Inc._ (Delaware Chancery) reads the case to mean that, without an agreement to the contrary, "the fund and the portfolio company have to share liability for any indemnity claims required to be paid".
> - **What people assumed before it:** per Goodwin, many practitioners believed "the portfolio company would be fully-responsible for any claims in the first instance".
> - **The model's answer:** NVCA § 8(c) makes the company the "indemnitor of first resort". It is a bracketed option in the model, so it is a choice for the parties.
> - **The fund itself:** NVCA § 1(d), also optional, reaches a fund's involvement that "arises primarily out of, or relates to, any action or transaction that was approved by the Company's Board".
> - **Placement:** the model puts the first-resort language in § 8(c), not in its advancement section (§ 5). Where it goes in your draft is counsel's call, not necessarily Section 4.
>
> Expect the fund's counsel to raise this before closing if yours does not. Whether she gets paid, and which payer finally bears the cost, are separate questions.
>
> ## The four layers, as your documents state them
>
> | Layer                                | Your document                                                                                                                                                                                                                                             | Beside it                                                                                                                                                                                                                                                                                                                 |
> | ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
> | Charter                              | Article Eighth: "To the fullest extent permitted by the DGCL, no director shall be personally liable to the Corporation or its stockholders for monetary damages for breach of fiduciary duty as a director."                                             | DGCL § 102(b)(7) allows "A provision eliminating or limiting the personal liability of a director or officer…", "provided that such provision shall not eliminate or limit the liability of" the five kinds it lists.                                                                                                     |
> | Bylaws                               | Section 6.3: "The Corporation shall advance expenses incurred by a director in defending any proceeding upon receipt of an undertaking to repay." No sentence on amending or repealing was given.                                                         | § 145(e): expenses "may be paid by the corporation in advance of the final disposition… upon receipt of an undertaking". § 145(f): a bylaw right "shall not be eliminated or impaired by an amendment… after the occurrence of the act or omission" unless the provision "explicitly authorizes" it.                      |
> | Indemnification agreement (unsigned) | Section 4: advances "within twenty (20) days after the Company receives a written request". Section 9: lasts "for five (5) years after Indemnitee ceases to serve". Nothing about her fund. Parties, capacity, date and enforcement costs were not given. | NVCA § 5: "within thirty (30) days after the receipt by the Company of a statement or statements". NVCA § 7(d) on enforcement costs: "within ten (10) days after receipt by the Company of a written request therefore". NVCA § 10 continues "[for another [six (6) years]", in brackets. NVCA §§ 8(c) and 1(d) as above. |
> | D&O binder                           | "Side A, Side B and Side C". Policy period January 1, 2027 to January 1, 2028. Extended reporting period: not stated.                                                                                                                                     | Vouch (Nov 8, 2026): Side A "Protects individual directors and officers when the company can't or isn't permitted to indemnify them"; Side B "Reimburses the company when it pays covered defense costs…"; Side C "Provides coverage for certain claims against the company itself". § 145(g) gives the power to buy it.  |
>
> ## Where the layers do not line up
>
> 1. **Fund partner, no fund language.** The seat goes to a general partner of the fund, and the agreement "says nothing about her fund". Which pays first, the company or the fund, and what does Goodwin's reading of _Levy_ mean here? (counsel)
> 2. **Period after service and the tail.** The agreement lasts "for five (5) years after Indemnitee ceases to serve"; the binder states a policy period of January 1, 2027 to January 1, 2028 and no extended reporting period. How do the two line up, and from which dates? (counsel and the broker)
> 3. **Policy start and closing.** The policy period starts January 1, 2027, and you have not given the closing date. Does coverage reach her from the day she joins? (the broker)
> 4. **The agreement is unsigned.** Bylaws 6.3 says "shall advance"; the agreement's 20-day promise is not yet in force. What does she have at closing, and from which document? (counsel)
>
> ## Questions for counsel
>
> 1. Should the agreement make the company the indemnitor of first resort, name the fund whose obligations come second, and cover the fund itself?
> 2. Does Article Eighth reach the new director, and how does the statute's list of what it cannot cover bear on it?
> 3. What does "shall advance" in Section 6.3 give her, and does any bylaw sentence authorize a later change?
> 4. Does the agreement name the right company, director, capacity and date, and will it be signed at closing?
> 5. Does the agreement advance the costs of enforcing it, and how does Section 4's period work for her?
>
> ## Questions for the insurance broker
>
> 1. Does the policy reach the new director from the day she joins, given the policy period as stated?
> 2. Is there an extended reporting period, what does it cover and from when, and how does it line up with Section 9's period?
> 3. Does the policy meet whatever the term sheet asks of D&O insurance, in the term sheet's own words?
>
> ## Needs from the founder
>
> - [the closing date, as the term sheet or closing documents set it]
> - [the term sheet's lines on the board seat and on D&O insurance, word for word]
> - [whether the agreement advances the costs of enforcing it, in its own words]
> - [the agreement's parties, capacity and date, as it states them]
> - [any bylaw sentence on amending or repealing the indemnification article]
>
> ## Sources
>
> - Delaware Code, Title 8, [§ 102(b)(7)](https://delcode.delaware.gov/title8/c001/sc01/index.html) and [§ 145(e), (f), (g)](https://delcode.delaware.gov/title8/c001/sc04/index.html).
> - NVCA Model Indemnification Agreement, Fall 2026: https://nvca.org/model-legal-documents/
> - Goodwin Procter, ["Levy Decision Clarifies Responsibility for Indemnification Obligations"](https://www.goodwinlaw.com/en/insights/publications/2008/09/levy-decision-clarifies-responsibility-for-indemnification-obligations), September 8, 2008.
> - Vouch, Kayla Kirby, ["What Is Directors & Officers Insurance?"](https://www.vouch.us/blog/directors-and-officers-insurance), November 8, 2026. This is a vendor's primer; only its Side definitions are quoted.
> - OpenAgreements, by Steven Obiajulu, J.D., ["Reviewing the NVCA Indemnification Agreement"](https://openagreements.org/practice-guides/startup-financing/nvca-indemnification-agreement), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The point that payment and who finally bears the cost are separate questions, and the question of naming the fund, are adapted from it (shortened and reworded).
>
> The quotes come from the reference text I was working from; I did not re-open the sources in this session. Have counsel and the broker review all four layers before she joins the board.
