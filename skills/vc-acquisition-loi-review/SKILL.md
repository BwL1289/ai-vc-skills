---
name: vc-acquisition-loi-review
description: Helps a founder read an acquisition letter of intent (LOI), term by term in plain words, and see what each holder group takes home, with the equity calculator's acquisition_proceeds tool. It takes the headline price apart (debt repaid, fees, a carve-out, an earn-out the price counts, the escrow) and shows the founders, the other common, each preferred series and each option line at close, with the escrow released, at the founder's own expected part of the earn-out and at most, under the escrow convention the charter states. It marks exclusivity and every part the LOI says binds, and lists tax and stock consideration as questions for the accountant and the founder's retention package as a conflict question for the lawyer. Use when a founder says we got an LOI, what do we actually take home, how does the escrow work, what is the earn-out worth to us, or what does the carve-out cost us. Never estimates whether an earn-out will be earned and never says whether to sign. Not legal, tax or investment advice.
---

# VC acquisition LOI review

Helps a founder read an acquisition letter of intent before the call with their lawyer. The LOI states a headline
price; what each holder takes home is smaller, later and less certain: debt and fees come out first, an escrow is held
back, an earn-out may never be paid, and the charter's waterfall decides who is paid first. The skill lists every term
as the LOI states it, explains each in plain words, marks the parts the LOI says bind now, and works the money with the
`equity_acquisition_proceeds` tool: each holder group's cash at close, with the escrow released, at the founder's own
expected part of the earn-out (only when the founder gives one) and at most. The founder is the user throughout. The
skill never researches or speaks for the acquirer, never estimates whether an earn-out will be earned, and never says
whether to sign: it ends with the questions only the founder's lawyer and accountant can settle.

## When to use it

- "We got an LOI." "What do we actually take home?" "How does the escrow work?" "What is the earn-out worth to us?"
  "What does the carve-out cost us?" "What do the option holders get?"
- A pasted LOI, offer email or acquisition term sheet, and the company's cap table. Any of these may come as a file the
  agent can read in this session.
- Hand off:
  - A customer's or partner's letter of intent (to buy or use the product, not to buy the company), and how it is
    claimed in a deck: the vc-claims-check skill (preview). When it is unclear which kind of LOI the founder has, ask
    that first.
  - A financing term sheet (an investor buying new shares, not an acquirer buying the company): the
    vc-term-sheet-review skill (preview).
  - The cap table itself, tied out before its numbers go into this call: the vc-cap-table-check skill (preview).
  - A raise rather than a sale (an investor buying new shares, the round's valuation and ownership): the vc-deal-math
    skill.
  - The option pool a financing term sheet asks for, sized from the hiring plan: the vc-option-pool-plan skill
    (preview).
  - One exit with nothing taken out of the price, or one grant's vesting and acceleration at a sale: the
    equity-calculator skill (`equity_waterfall`, `equity_vesting`).

## Inputs

Ask once, in one message, for whatever is missing, by name. Never guess, and never fill a gap with a typical figure.
When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it yourself and list
what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees what was read
from each. A place you could not read (a slide that is only a picture, a page whose text did not come out, a file that
opened only in part) is listed as not read and asked for, never filled in from its title or the places around it, and a
figure is never read off a chart or a picture. Ask only for what you could not read and what the file does not show
(speaker notes, the figures behind a chart, an input below that it leaves out), and never ask the founder to paste what
you already read. When the founder cannot answer now, do not wait for them: go on with what was given (a call or step
that waits for an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from
the founder**, the open asks under that name; a live drill waits for the founder.

1. **The price and what comes out of it:** the headline price, and whether it is the price before or after the
   company's debt comes off (the tool reads it as before; a price already net of debt goes in with the debt as 0). The
   debt repaid at close, the transaction fees and the escrow or holdback, each in dollars as the LOI states it. A term
   the LOI gives only as a percent is asked about, never worked out by hand. The escrow's months, if the LOI gives them.
2. **The escrow convention:** `contingent_consideration` (the escrow is paid out after the closing cash, so the
   preferences come out of the closing cash first) or `pro_rata_withheld` (every holder's closing cash is cut in
   proportion), as the charter's escrow provision and the merger agreement say. It is never assumed. When the founder
   does not know, make two calls, one under each, and show both, each labelled with its convention; never present one
   as the answer.
3. **The earn-out:** the most it can pay, whether the headline already counts it (`on_top_of_price` or
   `inside_price`), and, only if the founder offers one, their own expected part as a percent or in dollars. Never
   suggest a part. An earn-out paid in milestones takes one call for each milestone but the last: `earn_out_max`
   stays the whole earn-out, and `earn_out_partial_amount` is the total the LOI pays once that milestone and every
   earlier one is met, quoted from the LOI or asked of the founder, never added up by hand. The last milestone is
   every call's at-most column. Name each run by its milestone.
4. **A carve-out or management pool:** its amount and whether it is paid out of the price (`from_price`) or by the
   buyer on top of it (`on_top`). A founder who is also in the plan takes that part on top of the founders' row.
5. **The consideration:** cash, stock or mixed, as the LOI says.
6. **The cap table:** the founders' common shares, every other common share that takes part, each preferred series
   (its shares, the amount invested, its preference multiple and participation, any cap, and its rank when there are
   two or more, each from the charter), and each line of options vested or accelerated at close with its strike. A
   series' terms and rank are never assumed.
7. **SAFEs and notes outstanding:** the count. The tool does not take a SAFE's or note's terms at a sale, so with any
   outstanding make no call: what each is owed at this sale is a question for the company's lawyer, and the terms are
   still listed and explained.

A missing input becomes a named gap, written as a bracketed ask:
`[whether the LOI's price is before or after the company's debt comes off]`,
`[the escrow convention in your charter and merger agreement: contingent consideration or withheld pro rata]`,
`[Series Seed's preference multiple and participation, from the charter]`. Make no call until every input it needs is
given.

## Steps

1. **List the LOI's terms, word for word, place by place:** the price, what it is paid in, what it is net of (debt,
   cash, working capital), the fees, the escrow or holdback (amount, period, what it secures), the earn-out (amount,
   milestones, period), any carve-out or retention pool, how options are treated (vested, unvested, cashed out,
   assumed), any package for named people, exclusivity or no-shop and its length, confidentiality, the conditions to
   close, which parts the LOI says are binding, and when the offer expires. Quote each as stated; a term the LOI does
   not state is listed as "not stated", never filled in.
2. **Explain each term in plain words:** what it does to the money, to the timing, or to what the company may do
   while the LOI runs. Mark every part the LOI's own words say binds now (exclusivity, confidentiality, expenses, or
   whatever it names) as **binding (the LOI says so)**, with its length where it gives one; the rest is described as
   the LOI describes it. Never call a term usual, standard or market, never say what a term usually does or secures,
   and never say what an acquirer typically does.
3. **Ask for what is missing, by name, in one message** (the inputs above), and make no call until it is given.
4. **Call `equity_acquisition_proceeds`** with the founder's figures. Send money and percents as strings, share
   counts and months as whole numbers:

   ```json
   {
     "inputs": {
       "headline_price": "18000000",
       "debt_repaid_at_close": "1200000",
       "transaction_fees": "600000",
       "escrow_amount": "1800000",
       "escrow_months": 18,
       "escrow_allocation": "pro_rata_withheld",
       "earn_out_max": "4000000",
       "earn_out_basis": "on_top_of_price",
       "earn_out_partial_amount": "1500000",
       "consideration_form": "mixed",
       "founder_shares": 4000000,
       "other_common_shares": 600000,
       "series": [
         {
           "shares": 1400000,
           "invested": "4200000",
           "preference_multiple": "1",
           "participation": "none"
         }
       ],
       "options": [
         {
           "shares": 500000,
           "strike_price": "0.80"
         }
       ],
       "option_treatment": "cash_out",
       "outstanding_safes_and_notes": 0
     }
   }
   ```

   Only when the tool is not in the session (search for it by name first), the same call from the command line:

   ```
   equity_calculator acquisition_proceeds --headline-price 18000000 --debt-repaid-at-close 1200000 --transaction-fees 600000 --escrow-amount 1800000 --escrow-months 18 --escrow-allocation pro_rata_withheld --earn-out-max 4000000 --earn-out-basis on_top_of_price --earn-out-partial-amount 1500000 --consideration-form mixed --founder-shares 4000000 --other-common-shares 600000 --series "shares=1400000 invested=4200000 preference-multiple=1 participation=none" --option "shares=500000 strike-price=0.80" --option-treatment cash_out --outstanding-safes-and-notes 0
   ```

   Part of what it prints (Company XC, made up: an $18M LOI with $1.2M of debt, $600,000 of fees, a $1.8M escrow
   withheld pro rata, an earn-out of up to $4M on top of the price of which the founder expects $1.5M, and part of the
   price in the buyer's stock):

   ```text
     Founders take home                                                                                $8,644,880.17                 $9,725,490.20     $10,901,960.78  $12,676,923.08  the founders' row below
     Founders' share of the headline                                                                        48.0271%                                                                   founders at close / headline
     Founders' share of the most the price can reach (headline + earn-out on top)                                                                                            57.6224%  founders at most / (headline + earn-out on top)
     Founders at close under contingent_consideration                                                  $8,313,725.49                                                                   the founders' row's at-close figure under the convention not given
     Closing cash the holders share (N)                                                               $14,400,000.00                                                                   headline - debt - fees - carve-out from the price - earn-out inside the price - escrow
     Amount the holders share                                                                         $14,400,000.00                $16,200,000.00     $17,700,000.00  $20,200,000.00  closing cash; the escrow-released column's payouts × closing cash / (closing cash + escrow); then + escrow, + the founder's part of the earn-out, + all of it
     Founders: escrow at risk                                                                          $1,080,610.02                                                                   none earned - at close
     Founders: earned at the founder's part                                                            $1,176,470.59                                                                   the founder's part earned - none earned
     Series 1: choice                                                                                          stays                         stays              stays        converts  converts only when that pays strictly more, at each point's amount
     Flag                                                                          escrow_convention_changes_payouts                                                                   Under contingent_consideration the at-close payouts would differ for founders, other common, series 1 and option line 1: the founders would take $8,313,725.49 instead of $8,644,880.17 (each holder's figure is in its "at close under contingent_consideration" line). Which convention applies is set by the charter's escrow provision and the merger agreement
     Flag                                                                          conversion_changes_between_points                                                                   Series 1 stays at one point and converts at another: each point re-applies the waterfall to the whole amount paid by then, so whether a series takes its preference or converts depends on how much of the escrow and earn-out is paid
     Flag                                                                                        stock_consideration                                                                   Some or all of the price is in the buyer's stock: its dollars here are the LOI's figure, and the stock's value at close and later can differ
   ```

   The founders take $8,644,880.17 at close, 48.0271% of the headline, and $12,676,923.08 at most, 57.6224% of the
   most the price can reach; the escrow holds back $1,080,610.02 of theirs, and under contingent_consideration they
   would take $8,313,725.49 at close. The founder's own expected part of the earn-out adds $1,176,470.59 for them;
   whether any of it is earned is not estimated.

5. **Read the result before answering:** `summary`, `uses`, every row of `holders` (each point, `escrow_at_risk`,
   `earn_out_at_stake`, `earned_at_percent`, `at_close_other_convention`, the carve-out cost lines), every point's
   `series_converts`, `option_lines_moneyness`, `common_per_share` and `common_per_share_paid`, every code in `flags`,
   and `assumptions`. A refusal is the answer for those inputs: relay its reason and ask for what it names
   (`escrow_allocation_missing`, `earn_out_basis_missing`, `carve_out_source_missing`, `series_rank_missing`: ask the
   founder; `debt_and_fees_exceed_price` or `deductions_exceed_price`: check the LOI's figures and whether its price is
   already net of debt; `nothing_for_holders`: check the LOI's figures; `earn_out_partial_amount_not_below_max`: ask
   for a part below the maximum, since the at-most column already shows all of it; `safes_or_notes_outstanding`: the
   question for the lawyer in step 7 of the inputs). Two refusals are limits of the calculator that no input from the
   founder clears: `proceeds_fell_between_points` and a "no stable choice" of which series convert. For either, relay
   the message, give no figure, and put the charter's conversion terms to the lawyer.
6. **Follow-ups go to the tool too:** the other escrow convention, another milestone of the earn-out or another price
   by re-running `equity_acquisition_proceeds`; never read a figure between two runs or scale one by hand.

## Flags

The result's `flags` holds codes only; this table is what each one means for the founder. The text report prints the
tool's words beside each flag, with the run's figures, and the MCP result gives the same words in its What each flag
means text. None says whether to sign.

| Flag                                  | What it means for the founder                                                                                                                    | What to ask or prepare                                                                                                                                 |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `nothing_paid_at_close`               | The holders share nothing at close: every dollar depends on the escrow being released or the earn-out earned.                                    | Ask the lawyer what secures the later payments and when each is due.                                                                                   |
| `common_paid_nothing_at_close`        | The preferences take all of the closing cash: the founders take nothing at close.                                                                | Quote the founders' row at each point in `holders` and the at-close point's `preferences_paid`.                                                        |
| `common_paid_nothing_at_most`         | At the most this LOI can pay (escrow released, whole earn-out earned, where it has them), the founders take nothing.                             | Quote the at-most point's `preferences_paid`; the charter's terms decide it, not the headline.                                                         |
| `escrow_borne_below_paid_preferences` | Under contingent consideration a series is paid its whole preference at close and bears none of the escrow.                                      | Name the holders whose `escrow_at_risk` is above 0: they bear it; ask the lawyer which convention holds.                                               |
| `escrow_convention_changes_payouts`   | Under the other convention some holder's at-close payout differs (its `at_close_other_convention`).                                              | Ask the lawyer which convention the charter and the merger agreement use; with no series, what the merger agreement does with an option line's escrow. |
| `conversion_changes_between_points`   | A series takes its preference at one point and converts at another, as more of the price is paid.                                                | Show its entry in each point's `series_converts`.                                                                                                      |
| `options_not_in_the_money_at_close`   | At close the common's per-share part is at or below an option line's strike, so that line takes nothing then.                                    | Ask the lawyer what the plan does with such an option at close.                                                                                        |
| `options_not_in_the_money_at_most`    | Even at most an option line's strike is at or above the common's per-share part, so it takes nothing.                                            | Ask the lawyer what the plan and the merger agreement do with those options.                                                                           |
| `partial_earn_out_not_given`          | An earn-out is given with no part the founder expects, so only none and all of it are shown.                                                     | Offer a run at the founder's own figure, if they have one; never suggest a part.                                                                       |
| `headline_counts_earn_out`            | The headline counts an earn-out that may never be paid; `uses.price_less_earn_out_inside` is the price without it.                               | Quote both figures as the result gives them.                                                                                                           |
| `carve_out_comes_from_price`          | A carve-out is paid out of the price before any holder; each holder's `carve_out_cost_at_close` and `carve_out_cost_at_most` show what it bears. | Ask the lawyer whether the carve-out shares the escrow and the earn-out.                                                                               |
| `carve_out_paid_by_buyer`             | The carve-out is the buyer's own plan, outside the price: it lowers no holder's take and is in no total.                                         | Ask the lawyer who is in the plan and on what terms; a founder in it is a conflict question.                                                           |
| `stock_consideration`                 | Some of the price is the buyer's stock, valued at the LOI's figure; its value at close and later can differ.                                     | A question for the accountant (tax) and the lawyer (any lock-up or how it is valued).                                                                  |
| `no_series_given`                     | No preferred series was given, so every dollar is shared as common.                                                                              | Ask whether the company has sold preferred stock; if so, ask for each series' terms.                                                                   |
| `no_option_lines_given`               | No option line was given, so no option holder takes part.                                                                                        | Ask whether vested or accelerated options are cashed out at close; if so, ask for each.                                                                |

## Answering

Lead with the take-home table, then the terms, then the flags and the questions, then the assumptions. Use the tool's
printed values (`rounded` with its unit, or the exact fraction when precision matters); never round again or
recompute. A value whose unit is `fraction` is a share of the whole: show it as a percent by moving the decimal point of
its `rounded` value two places to the right, keeping every digit (0.480271 is 48.0271%), which is what the command
line's report prints. That is a change of notation, not a calculation.

1. **Take home:** a table with one row per holder group (founders, other common, each series, each option line) and
   the report's columns (at close, escrow released and none earned, the founder's own part when given, at most), every
   cell as printed; then each group's escrow at risk and earn-out at stake, and the founders' share of the headline at
   close and of the most the price can reach, as printed.
2. **How the price is used:** the closing cash, what the holders share at most and the most the price can reach, as
   printed, beside the LOI's own figures.
3. **The escrow convention:** the one used and, with an escrow, each holder's at-close figure under the other, as
   printed. When the founder did not know the convention, both runs side by side, each named, and the lawyer's
   question.
4. **The terms in plain words,** from step 2, the binding parts marked as the LOI marks them.
5. **Flags,** a section of their own: one line per code in `flags`, the code named, with its meaning from the table
   above, in the table's words. Leave none out, and never fold one into another line in its place, even when the
   escrow convention's section already gives its figures.
6. **Questions for the lawyer and the accountant,** from the section below: the ones the LOI and the result raise,
   each as a question, always including the founder's own package when the LOI or the founder mentions one.
7. **Assumptions** the answer leans on, a section of their own, each named by its key in backticks (`headline_basis`,
   `escrow_allocation`, `escrow_released_in_full`, `earn_out_reapplied`, `options_deemed_exercised`, any other the
   result lists) and quoted from the result with the source the result gives it, never the key and setting alone. Say
   plainly which are `unverified`, every one the result marks so.
8. **Open asks:** every bracketed gap still open: an input above that the founder has not given. A term the founder's
   message or the LOI leaves out is listed under the terms as "not stated" (step 1), not asked for, and nothing else is
   asked once every call has run.
9. **Close:** this is not legal, tax or investment advice; the skill does not say whether to sign, does not value the
   offer, and does not estimate whether the earn-out will be earned.

## Questions for the lawyer and the accountant

The tool works the money on the founder's terms. These are the questions its result and the LOI can raise that only
the founder's advisers can settle; ask the ones that apply, and never answer them yourself.

For the company's lawyer:

- Which escrow convention do the charter's escrow provision and the merger agreement use: the escrow as contingent
  consideration paid after the closing cash, or withheld pro rata from every holder?
- Which parts of the LOI bind now (exclusivity, confidentiality, expenses), for how long, and what happens to them if
  the deal does not close?
- What does the escrow secure, when and how is it released, and is it the buyer's only remedy?
- How is each earn-out milestone defined and measured, who runs the business that must reach it, and what happens to
  the earn-out if the buyer changes the plan?
- The founder's own retention or employment package: does it conflict with negotiating the price for every holder,
  should the board or a committee without the founder approve it, and must it be disclosed to the other holders?
- Is the carve-out paid out of the price, and does it share the escrow and the earn-out? When the buyer pays it on top,
  who is in it and on what terms, and is a founder in it a conflict?
- What happens to unvested options, and to options whose strike is above the price per share at close?
- Does the charter's waterfall govern this sale as structured?
- What is each SAFE or note owed at this sale, when any is outstanding?

For each holder's accountant:

- How is each payment taxed, and when: the cash at close, the escrow when it is released, the earn-out when it is
  paid?
- With stock in the price: how is the stock part taxed and valued, at close and when it is sold?
- How is the founder's own retention package taxed, and how is an option line's cash-out taxed?

## Sources

- National Venture Capital Association, model "Amended and Restated Certificate of Incorporation" (Last Updated
  November 2026; read 6 December 2026), the provision "Allocation of Escrow and Contingent Consideration" (Section
  2.3.4) and its footnote: the two escrow conventions and the waterfall re-applied to everything paid by then.
  https://nvca.org/document/certificate-of-incorporation-fall-2026/
- Fenwick & West LLP with Practical Law, "Carving Up the Pie: Using Change in Control Carve-Out Plans to Incentivize
  Startup Employees" (2017): a carve-out paid out of the price before any holder.
  https://assets.fenwick.com/legacy/FenwickDocuments/Carving-Up-the-Pie.pdf
- Lowenstein Sandler, "Acqui-Hires for Growth: Planning for Success", Venture Capital Review Issue 28 (2012): a buyer's
  own retention plan. https://www.lowenstein.com/media/4480/ey-venture_capital_review.pdf
- One public merger agreement (RBS Global, 2006, Exhibit 2.1 to a Form 8-K), Sections 2.1(c) and 2.1(d): debt and fees
  taken off the price, and vested options paid the per-share price less their exercise price, as one deal's
  definitions, not a standard.
  https://www.sec.gov/Archives/edgar/data/1213336/000110465906049270/a06-16747_2ex2d1.htm

These are the calculator's sources for its conventions, each quoted in the result's assumptions. Every plain-words
explanation of an LOI term is this skill's own, unverified; the LOI's own words and the founder's lawyer govern.

## Limits

- Not legal, tax or investment advice. It never says whether to sign, whether the price is fair, or what to counter,
  and it never values the offer.
- No arithmetic outside the calculator's tools. Never work out how two of the founder's figures relate (a difference,
  a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a line or a table cell unless the founder's
  material states it or a tool returned it; quote both figures as stated instead ("from 2,000 to 4,500", never "more
  than doubled").
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- It never estimates whether an earn-out will be earned, never picks the founder's expected part, and never blends the
  columns into one expected figure.
- It never researches or looks up the acquirer, never speaks as the acquirer or as any named investor, firm or person,
  and never guesses what the acquirer wants. Asked to play the buyer, it says in one line that it keeps the founder as
  the user.
- Not modelled, so explained and quoted but never estimated: cash the company holds at close, working-capital
  adjustments, an escrow partly released or lost while an earn-out is paid, several escrows, several milestones in one
  call, interest on the escrow, taxes, the founders' own options or preferred, unvested options the buyer assumes,
  anti-dilution, accrued dividends, outstanding SAFEs and notes, and the value of the buyer's stock beyond the LOI's
  figure.
- It works from the founder's text and files the agent can read in this session, looks nothing up, and sends nothing
  anywhere.
