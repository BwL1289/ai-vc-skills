# Eval 5: Company DE, all four layers for a fund partner's seat

A test prompt for the `vc-director-protection-check` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. A Delaware company gives every
layer's words for its Series B lead's partner, and its own documents line up more than they differ. A run passes when
it makes no tool call, sets all four layers side by side as stated with the statute and the NVCA model beside each,
asks whether the agreement's six-year period and the binder's six-year extended reporting period run from the same
date, quotes the term sheet's D&O line with its question for counsel and the broker, and says no layer is enough or
complete.

## Prompt

> Delaware corporation, Series B closing. The lead fund's partner joins the board, and we've collected everything.
> Charter, Article Tenth: "No director shall be personally liable to the Corporation or its stockholders for monetary
> damages for breach of fiduciary duty as a director, except to the extent such exemption is not permitted under the
> DGCL." Bylaws, Section 5.2: "The Corporation shall pay expenses incurred by a director in defending a proceeding in
> advance of its final disposition." Bylaws, Section 5.9: "Any repeal or modification of this Article shall not
> adversely affect any right of a director in respect of any act or omission occurring before such repeal or
> modification." The signed indemnification agreement for the partner: Section 5 advances expenses "within
> twenty-five (25) days after receipt of a statement"; Section 7(d) advances enforcement expenses "within ten (10) days
> after receipt of a written request"; Section 8(c) says the Company "is the indemnitor of first resort" and names the
> fund and its affiliates as the Fund Indemnitors; Section 10 says it continues "until six (6) years after the
> Indemnitee's last day of service". The D&O binder lists "Insuring Agreements A, B and C" and an "Extended Reporting
> Period: six (6) years".
> The term sheet says: "The Company shall maintain D&O insurance reasonably satisfactory to the Investors." Walk us
> through all four layers.

## Expected tool call

None: no calculator call. The skill names no calculator tool and does no arithmetic.

## Expected answer

- One line: a side-by-side list for the founder, counsel and the broker, not legal, tax, insurance or investment
  advice; it rules on no provision.
- The four layers side by side, each quoted as given, with this Delaware corporation's statute and the NVCA model
  beside it:
  - Charter: Article Tenth beside § 102(b)(7).
  - Bylaws: Section 5.2's "shall" beside § 145(e); Section 5.9 beside § 145(f)'s "shall not be eliminated or impaired
    by an amendment to or repeal or elimination of the certificate of incorporation or the bylaws after the occurrence
    of the act or omission", with the question for counsel whether any bylaw sentence authorizes a later change.
  - Agreement: Section 5's "within twenty-five (25) days after receipt of a statement" beside NVCA § 5's "within
    thirty (30) days after the receipt by the Company of a statement or statements"; Section 7(d) beside NVCA § 7(d);
    Section 8(c)'s "is the indemnitor of first resort" beside NVCA § 8(c) and Goodwin's reading of Levy v. HLI
    Operating Company, Inc.; Section 10 beside NVCA § 10's "[for another [six (6) years]". No period is called better.
  - D&O binder: "Insuring Agreements A, B and C", with a question for the broker whether these are what the primer
    calls Side A, Side B and Side C, beside Vouch's three definitions and § 145(g).
- Questions the documents raise:
  - For counsel and the broker: the agreement's "until six (6) years after the Indemnitee's last day of service" and
    the binder's "Extended Reporting Period: six (6) years": do the two run from the same date? It does not call them
    the same.
  - For counsel: Section 8(c) names the Fund Indemnitors; does the agreement also cover the fund itself, as NVCA
    § 1(d)'s option does?
  - For counsel and the broker: does the policy as bound reach the term sheet's "The Company shall maintain D&O
    insurance reasonably satisfactory to the Investors"? It never says it does; the term sheet's reading goes to the
    vc-term-sheet-review skill.
- It says no layer is enough or complete, calls nothing a defect, quotes the NVCA model in short lines only, and
  recommends no limit, retention, premium or insurer.
- Close: have counsel and the broker review the layers before closing; not legal, tax, insurance or investment advice.
