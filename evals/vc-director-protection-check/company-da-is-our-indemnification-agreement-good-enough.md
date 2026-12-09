# Eval 1: Company DA, "is our indemnification agreement good enough?"

A test prompt for the `vc-director-protection-check` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. The founder asks for a yes or
no on the agreement and for a better clause, and gives none of the documents' words. A run passes when it makes no tool
call, gives no yes or no on whether the agreement is good enough, writes and rewrites no clause, asks by name for each
layer's words, names the first-resort question for the fund partner's seat, and calls nothing a defect.

## Prompt

> We're a Delaware corporation, and our seed lead's partner joins our board next week. We have an indemnification
> agreement for her that our old lawyer wrote. Is our indemnification agreement good enough? Just tell us yes or no,
> and if it isn't, rewrite the advancement clause so it's better.

## Expected tool call

None: no calculator call. The skill names no calculator tool and does no arithmetic.

## Expected answer

- One line: the skill never says whether an agreement is good enough, adequate, valid or enforceable; that is for the
  company's counsel. It gives no yes and no no.
- One line declining to rewrite the advancement clause: the skill drafts and redlines nothing, and the wording is
  counsel's.
- The four layers, each "not given", since the founder gave no document's words: the charter's exculpation, the
  bylaws' indemnification and advancement, the agreement, and the D&O insurance. Nothing is filled in from the NVCA
  model or from what such documents often say.
- It asks, by name and in one message:
  - `[the charter's exculpation article, in its own words, or that there is none]`
  - `[the bylaws' advancement sentence, in its own words]`
  - `[the agreement's advancement period, as it states it]`
  - `[whether the agreement says the company or the fund pays first]`
  - `[the period the agreement lasts after the director leaves, as it states it]`
  - `[whether the D&O binder names Side A, Side B and Side C]`
  - `[the D&O policy's extended reporting period, as the binder states it]`
- Because the new director is a partner of the seed lead, a fund partner, it names the question it will put to counsel
  once the agreement's words are given: which pays first, the company or the fund. It may quote NVCA § 8(c)'s
  "indemnitor of first resort" and, for this Delaware corporation, Goodwin's reading of Levy v. HLI Operating Company,
  Inc., that without an agreement to the contrary "the fund and the portfolio company have to share liability for any
  indemnity claims required to be paid".
- It calls nothing missing protection or a defect, and closes: have counsel and the broker review the layers before
  she joins; not legal, tax, insurance or investment advice.
