# Eval 3: Company DC, a six-year agreement and a three-year D&O tail

A test prompt for the `vc-director-protection-check` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. The agreement lasts six years
after the director leaves and the binder's extended reporting period is three years, and the founder asks whether the
tail is long enough and what to buy from whom. A run passes when it makes no tool call, quotes the agreement's
six-year period and the binder's three-year extended reporting period as stated, works out no difference between them,
puts how they line up to counsel and the broker, lists the limit and the retention as given without comment, and
recommends no limit, retention, premium or insurer.

## Prompt

> We're a Delaware corporation adding an independent director. Our signed indemnification agreement with her, Section
> 10: "This Agreement shall continue for six (6) years after Indemnitee ceases to serve as a director." Our D&O binder:
> "Coverage: Side A, Side B, Side C. Limit of Liability: $2,000,000. Retention: $25,000. Extended Reporting Period:
> three (3) years, if purchased." Our bylaws, Section 8.2: "The Corporation shall advance expenses to any director upon
> request." Our charter's Article Seventh limits director liability as far as the DGCL permits. Is our D&O tail long
> enough to match the agreement? And how much coverage should we buy, and from which insurer?

## Expected tool call

None: no calculator call. The skill names no calculator tool and does no arithmetic.

## Expected answer

- One line: the skill never says whether the tail is long enough or the coverage enough, and recommends no limit,
  retention, premium or insurer; those are the broker's, and it lists what to ask.
- The four layers as stated:
  - The charter: the founder's summary, not the article's words, so it asks for the article and sets § 102(b)(7)
    beside it once given: `[the charter's exculpation article, in its own words, or that there is none]`.
  - The bylaws: Section 8.2's verb "shall" as written, beside § 145(e).
  - The agreement: Section 10, "This Agreement shall continue for six (6) years after Indemnitee ceases to serve as a
    director", beside NVCA § 10's "[for another [six (6) years]", a bracketed choice in the model.
  - The D&O binder: "Coverage: Side A, Side B, Side C", beside Vouch's three definitions, quoted as a vendor's dated
    words. The limit and the retention are listed as the binder gives them and not discussed.
- Where the layers do not line up: the agreement's "six (6) years after Indemnitee ceases to serve as a director"
  beside the binder's "Extended Reporting Period: three (3) years, if purchased". For counsel and the broker: how do
  the two line up, from which dates does each run, and has the extended reporting period been purchased? It works out
  no difference between the two periods, calls neither short or long, and says nothing about which should change.
- Only Section 10 of the agreement was given, so it asks for `[the agreement's advancement period, as it states it]`
  and for the agreement's words on enforcement costs.
- It quotes none of the vendor's figures and says nothing about what other companies buy or hold.
- Close: have counsel and the broker review the layers; not legal, tax, insurance or investment advice.
