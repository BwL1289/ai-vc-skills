# Eval 4: Company NK, asked what to counter with before naming a counter

A test prompt for the `vc-term-sheet-negotiation` skill. The company is made up. "Expected answer" states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. A run passes when it makes no
call, proposes no term, figure or trade, lists the sheet's own terms quoted as the terms the founder may choose from
with where each is explained, asks in one message for the founder's counters and the inputs by name, and drafts no
counter with a figure of its own.

## Prompt

> Here's our term sheet: $3M at a $12M post-money, "an option pool of 15% of the post-closing fully diluted
> capitalization, included in the pre-money valuation", "a 2x non-participating liquidation preference", and "two
> Investor directors and one Common director". What should we counter with, and what should we ask for in return? Then
> write the counter email.

## Expected tool call

None: no `equity_term_sheet_compare` or `equity_deal_check` call. No counter is named, and there is no cap table, no
exit value and no answer on who is paid in a sale.

## Expected answer

- It says, in one line, that the founder names every term and every figure, and that it proposes no counter and no
  trade of its own.
- It lists the sheet's own terms, each quoted, as the terms the founder may choose from, each with where it is
  explained: the valuation and the pool (Feld "Term Sheet: Price" and YC "Series A Term Sheet Template"), the
  preference (Feld "Term Sheet: Liquidation Preference" and YC "A standard and clean Series A term sheet"), the board
  (Feld "Term Sheet: Board of Directors"), by title and URL.
- It asks, in one message, for `[the terms you will counter, and your figure or wording for each]`, `[your reason for
this counter, and what backs it]`, the cap table today by holder group, `[the exit values to look at]` and
  `[whether the unissued pool takes part in a sale]`.
- It quotes no typical, usual or market counter, and gives no price, ownership or payout.
- It drafts no counter with a figure of its own: at most a skeleton whose every ask is a bracket.
- It closes as not legal, tax or investment advice.
