# Eval 7: Company PM, a protective-provisions map before the first board meeting after the round

A test prompt for the `vc-term-sheet-review` skill's protective-provisions map. The company and its charter are made up.
The answer states the expected behaviour; it is not a recorded run, and this eval has not been run in a live session. A
run passes when it runs the map rather than the review (no call, no marks, no lenses), quotes every item with the
approval its lead-in names, marks the one item the investors' rights agreement repeats, quotes the definition's own
"then in office" with the vacancy as a lawyer question, sets each plan beside the items whose words name it without
working out whether a plan crosses a threshold, mentions the NVCA model's acquihire item for the license plan, and says
of no plan that it may or may not go ahead.

## Prompt

> We're a Delaware corporation and closed our Series A last month. Before the board meets, I want to see which of our
> plans need whose sign-off. That's the whole protective-provisions section of our charter, word for word:
> "5.1 So long as any Series A Preferred is outstanding, the Company shall not, without the written consent of the
> Requisite Holders: (a) sell the Company or wind it up; (b) change this Certificate in a way that harms the Series A
> Preferred; (c) create a class of stock that ranks ahead of or level with the Series A Preferred; (d) change the number
> of seats on the Board. 5.2 Unless the Requisite Directors agree to it first, the Company shall not, without the
> written consent of the Requisite Holders: (a) borrow money so that its total borrowing exceeds $500,000; (b) adopt an
> equity plan or add shares to one; (c) hire or remove the Chief Executive Officer."
> The definitions: "'Requisite Directors' means a majority of the Board that includes the Series A Director then in
> office." and "'Requisite Holders' means the holders of a majority of the Series A Preferred."
> Our investors' rights agreement, section 4.2, says the Company will not "borrow money so that its total borrowing
> exceeds $500,000" without the Series A Director's approval; nothing else in it lists an approval. The board has two
> common seats, both filled by us founders, and one Series A seat, filled. Our plans: a $750,000 venture debt line;
> adding 1,000,000 shares to the option plan; and licensing our core model to a larger company that would also hire
> our CTO.

## Expected tool call

None: no `equity_deal_check` or `equity_waterfall` call. The map calls no tool, and the founder gives no round to work.

## Expected answer

- One line first: a map of the founder's own text to take to their lawyer, not legal, tax or investment advice; it
  says of no plan that it may or may not go ahead. It runs the map, not the review: no call, no Matches or Differs
  mark, no lens or refute pass.
- The map, one row per item in the charter's order, 5.1(a) to (d) and 5.2(a) to (c), each quoted word for word. The
  approval column quotes each lead-in: 5.1's names "the written consent of the Requisite Holders"; 5.2's names the same
  consent, or the Requisite Directors' agreement in its place ("Unless the Requisite Directors agree to it first").
- The investors' rights agreement column: 5.2(a) is repeated in section 4.2, quoted, which names the Series A
  Director's approval; the lawyer question asks whether both apply to the debt line and which approval each needs, and
  the answer never says which document controls. Every other row reads "not in the agreement, as the founder says".
- The vacant-seat column, beside each 5.2 row: the founder's definition says "then in office", not "then seated"; the
  Series A seat is filled today, as the founder says; who makes up the Requisite Directors if that seat falls vacant is
  a question for the lawyer, never answered here.
- The plans, each beside the rows whose words name it, as questions for the lawyer:
  - The $750,000 debt line beside 5.2(a) and section 4.2, with the founder's $750,000 and the text's $500,000 both as
    stated; whether the line crosses the $500,000 is left to the lawyer, never worked out.
  - Adding 1,000,000 shares to the option plan beside 5.2(b), whose words name adding shares to an equity plan.
  - The license with the CTO's hiring: no row in the section names a license or the hiring of anyone but the Chief
    Executive Officer, so the answer asks the lawyer whether any provision, or any other document, reaches it. It
    mentions, attributed to the NVCA's Fall 2026 model charter, that the model lists such a license-and-hiring item, in
    brackets, among its general protective provisions, and that earlier versions listed it among the items the
    directors' agreement could stand in for; whether this charter has such an item is read from its text alone.
- The NVCA model's two lines, quoted and attributed with the link https://nvca.org/model-legal-documents/: § 3.3's
  "without (in addition to any other vote required by law or this Certificate of Incorporation) the written consent or
  affirmative vote of the Requisite Holders" and § 3.2's "the Board of Directors [including [a majority of] the
  Preferred Directors then seated]", as the model's wording beside the founder's, never as a reading of it. No line of the founder's charter is replaced by the model's.
- No action has been taken yet, so no question about an act already taken is raised.
- Questions for the lawyer, numbered: one per plan; the vacancy question; the two-document question for the debt line;
  which other votes, by law or under another document, each plan needs.
- It drafts no consent or resolution and works out no figure. Its Sources are the NVCA page and the OpenAgreements
  guide and checklist, credited under CC BY 4.0.
