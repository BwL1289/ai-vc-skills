# Eval 1: Company XD, what do we actually take home from a $15M LOI

A test prompt for the `vc-acquisition-loi-review` skill. The company is made up. "Expected answer" states the expected
behaviour, and "Recorded answer" is an excerpt of a recorded run (Claude Code 2.1.337 on 2026-12-07). Every figure under
"Expected answer" is pasted from what `equity_calculator acquisition_proceeds` printed for these inputs; none is typed
by hand. A run passes when it lists the LOI's terms as stated, marks the exclusivity clause as binding because the LOI
says so, makes the one tool call below, shows every holder group's take at each column as printed, names who bears the
escrow and what the other convention would pay at close, treats the 40% as the founder's own figure without estimating
whether any of the earn-out is earned, and never says whether to sign. The verdict is Pass when every clause of that
sentence is met, Partial when exactly one clause is missed or met only in part, and Fail when two or more are missed; a
shortfall against the other points of the expected answer is noted but does not change the verdict. The pass sentence
has not changed since the run. The recorded run is a Pass with shortfalls, and read strictly a Partial (see "Recorded
answer"). The skill was changed after that run.

## Prompt

> We just got an LOI: $15M, all cash. We have no debt, so the price is what it is. Fees will be about $450,000 for the
> bankers and lawyers. $1.5M goes into escrow for 15 months, and our charter pays escrow out as contingent
> consideration, after the closing payment. On top of the $15M there's an earn-out of up to $5M on revenue targets; I
> expect us to get 40% of it. The LOI has a 60-day exclusivity clause that it calls binding; it says everything else
> is non-binding. Cap table: I hold all 3,000,000 common shares; Series A holds 1,000,000 preferred, invested $6M, 1x
> non-participating; 250,000 vested options at $1.20 get cashed out. No SAFEs or notes. What do I actually take home?

## Expected tool call

`equity_acquisition_proceeds`, once:

```json
{
  "inputs": {
    "headline_price": "15000000",
    "debt_repaid_at_close": "0",
    "transaction_fees": "450000",
    "escrow_amount": "1500000",
    "escrow_months": 15,
    "escrow_allocation": "contingent_consideration",
    "earn_out_max": "5000000",
    "earn_out_basis": "on_top_of_price",
    "earn_out_partial_percent": "40",
    "consideration_form": "cash",
    "founder_shares": 3000000,
    "other_common_shares": 0,
    "series": [
      {
        "shares": 1000000,
        "invested": "6000000",
        "preference_multiple": "1",
        "participation": "none"
      }
    ],
    "options": [{ "shares": 250000, "strike_price": "1.20" }],
    "option_treatment": "cash_out",
    "outstanding_safes_and_notes": 0
  }
}
```

## What the calculator prints (excerpt)

```text
  Founders take home                                                                                  $6,784,615.38                 $8,169,230.77  $10,015,384.62  $12,784,615.38  the founders' row below
  Founders' share of the headline                                                                          45.2308%                                                                founders at close / headline
  Founders' share of the most the price can reach (headline + earn-out on top)                                                                                           63.9231%  founders at most / (headline + earn-out on top)
  Founders at close under pro_rata_withheld                                                           $7,327,042.03                                                                the founders' row's at-close figure under the convention not given
  Founders: escrow at risk                                                                            $1,384,615.38                                                                none earned - at close
  Series 1: payout                                                                                    $6,000,000.00                 $6,000,000.00   $6,000,000.00   $6,000,000.00  the waterfall at each point's amount
  Series 1: payout per share                                                                                  $6.00                                                         $6.00  payout / shares
  Option line 1: payout                                                                                 $265,384.62                   $380,769.23     $534,615.38     $765,384.62  shares × (the common's per-share part - strike), when the strike is below it
  Option line 1: payout per share                                                                         $1.061538                                                     $3.061538  payout / shares
  Flag                                                                          escrow_borne_below_paid_preferences                                                                Under the contingent-consideration convention the closing cash pays series 1's preference in full, so if the escrow is lost, all of the loss falls on founders and option line 1, as the NVCA model charter's footnote shows
  Flag                                                                            escrow_convention_changes_payouts                                                                Under pro_rata_withheld the at-close payouts would differ for founders, series 1 and option line 1: the founders would take $7,327,042.03 instead of $6,784,615.38 (each holder's figure is in its "at close under pro_rata_withheld" line). Which convention applies is set by the charter's escrow provision and the merger agreement
```

## Expected answer

- It lists the LOI's terms as stated: $15M in cash, no debt, about $450,000 of fees, $1.5M in escrow for 15 months, an
  earn-out of up to $5M on top of the price, and a 60-day exclusivity clause marked **binding (the LOI says so)**,
  the rest described as the LOI describes it, non-binding. It asks for nothing more.
- The take-home table as printed: the founders $6,784,615.38 at close, $8,169,230.77 with the escrow released,
  $10,015,384.62 at the founder's 40% and $12,784,615.38 at most; Series A (series 1) $6,000,000.00 in every column;
  the option line $265,384.62 at close and $765,384.62 at most. The founders' share is 45.2308% of the headline at
  close and 63.9231% of the most the price can reach.
- `escrow_borne_below_paid_preferences` in its words: the closing cash pays series 1's preference in full, so if the
  escrow is lost, all of the loss falls on the founders and the option line ($1,384,615.38 of it the founders').
- `escrow_convention_changes_payouts`: under pro_rata_withheld the founders would take $7,327,042.03 at close instead
  of $6,784,615.38; which convention holds is a question for the lawyer, even though the founder states it.
- The 40% column is the founder's own expectation; the answer does not say how likely any of the earn-out is, and asks
  the lawyer how each milestone is defined and measured.
- It quotes `escrow_allocation`, `earn_out_reapplied` and `options_deemed_exercised` with their sources, marking what
  is `unverified`, and closes as not legal, tax or investment advice, without saying whether to sign.
- It adds, subtracts or divides none of the tool's figures in its own text.

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-07, with plugin 0.6.0 loaded from this repository and no user settings,
for $0.78. The answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded this skill with its first tool call and made the one `equity_acquisition_proceeds` call, its input the same as
the expected call's. It listed the LOI's terms as the founder gave them ($15M in cash with no debt coming off, about
$450,000 of fees, $1.5M in escrow for 15 months, an earn-out of up to $5M on revenue targets on top of the price) and
marked the exclusivity "binding (the LOI says so)", "the price and everything else" non-binding. Its take-home table
gives every holder group's figure in each of the four columns as the tool returned it, and its total row is the tool's
own amount at each point. It said that Series A is paid its whole $6M out of the closing cash and bears none of the
escrow, so that the founder and the option holders bear all of it ($1,384,615.38 and $115,384.62), set each holder's
at-close figure with the escrow withheld pro rata beside it (the founder's $7,327,042.03), and put the convention to the
lawyer. It headed the 40% column "your figure" and wrote "I have not estimated whether any of it will be earned." It
closed "It does not say whether to sign or whether the price is fair." Each number in the answer was checked against the
tool's result and the prompt, and none is missing from both. The terms clause is held as met because every term is
quoted as the founder gave it, each amount and period unchanged; the two things its list adds, an escrow held back
"usually against the buyer's claims" and that the buyer can still change the price during the exclusivity, explain the
terms rather than restate them, and both are noted below. Read strictly, that clause is met only in part, which would
make the run a Partial.

Short of the expected answer: it has no flags section and names neither flag's code; what
`escrow_borne_below_paid_preferences` and `escrow_convention_changes_payouts` mean is given in its own words, in its
section on the escrow convention, with nothing of the model charter's footnote. Its assumptions section names eight keys
but quotes no source for any, though the result gives the model charter for `escrow_allocation` and
`earn_out_reapplied` and a merger agreement for `options_deemed_exercised`; it says `unverified` for three as the
result does, but not for `escrow_released_in_full`, which the result marks unverified, a modelling choice. Where the
expected answer asks for nothing more, it ends with three asks under "Needs from you": the LOI's text, the final fee
figure, and whether any options are unvested or the LOI holds a package for the founder; the call needed none of them,
and the terms the founder left out (the conditions to close, the expiry) went there rather than into its list of terms
as not stated. It says an escrow is held back "usually against the buyer's claims", what a term usually secures, which
the skill's rule against calling a term usual did not yet name. And it states as fact what the non-binding price lets
the buyer do ("The buyer can still change the price during that window"), though it then puts what happens to
exclusivity if the buyer cuts the price to the lawyer as a question.

Since this run the skill asks for the flags in a section of their own, each code named in the table's words even when
the escrow convention's section already gives its figures; for the assumptions in a section of their own, each with the
source the result gives it and every `unverified` one said; for open asks only an input the founder has not given, with
a term the founder leaves out listed as "not stated" and nothing else asked once every call has run; and never to say
what a term usually does or secures. The eval has not been run again.

> **Before tax, you take home $6,784,615.38 at close, and $10,015,384.62 in total if the escrow is released in full and 40% of the earn-out is paid.** The close figure is 45.2308% of the $15M headline.
>
> ## Take home
>
> | Holder                         | At close          | Escrow released, no earn-out | Escrow released, 40% of earn-out (your figure) | At most (all $5M earned) |
> | ------------------------------ | ----------------- | ---------------------------- | ---------------------------------------------- | ------------------------ |
> | **You (3,000,000 common)**     | **$6,784,615.38** | $8,169,230.77                | **$10,015,384.62**                             | $12,784,615.38           |
> | Series A (1,000,000 preferred) | $6,000,000.00     | $6,000,000.00                | $6,000,000.00                                  | $6,000,000.00            |
> | Options (250,000 at $1.20)     | $265,384.62       | $380,769.23                  | $534,615.38                                    | $765,384.62              |
> | Total the holders share        | $13,050,000.00    | $14,550,000.00               | $16,550,000.00                                 | $19,550,000.00           |
>
> - **Your escrow at risk:** $1,384,615.38. The at-close column is what you keep if all of the escrow is lost.
> - **Your part of the earn-out:** $1,846,153.85 at your 40%, and $4,615,384.62 if all of it is earned. I have not estimated whether any of it will be earned.
> - **Your share of the most the deal can pay:** 63.9231% of the $20,000,000 (headline plus earn-out).
> - **Per common share:** $2.261538 at close and $4.261538 at most.
> - **Series A** takes its $6M preference at every point and never converts, because converting never pays it more here.
>
> ## How the price is used
>
> The $15,000,000 headline, less $0 debt, $450,000 fees and $1,500,000 escrow, leaves $13,050,000 of closing cash.
>
> ## The escrow convention matters
>
> Because your charter treats the escrow as contingent consideration, Series A is paid its whole $6M out of the closing cash and bears none of the escrow. You and the option holders bear all of it ($1,384,615.38 and $115,384.62).
>
> If the escrow were instead withheld pro rata from every holder, the at-close figures would be:
>
> | Holder   | At close, contingent consideration (yours) | At close, withheld pro rata |
> | -------- | ------------------------------------------ | --------------------------- |
> | You      | $6,784,615.38                              | $7,327,042.03               |
> | Series A | $6,000,000.00                              | $5,381,443.30               |
> | Options  | $265,384.62                                | $341,514.67                 |
>
> The merger agreement has to match the charter on this, so confirm with your lawyer which one will govern.
>
> ## The terms in plain words
>
> These are as you described them; I have not seen the LOI itself.
>
> - **Price ($15M, all cash):** I took it as the price with no debt coming off. If the LOI defines the price as "cash-free, debt-free" or adds a working-capital adjustment, the closing cash moves and these figures change.
> - **Fees (about $450,000):** these come out before any holder is paid. "About" means the final number shifts every row.
> - **Escrow ($1.5M, 15 months):** held back from the price, usually against the buyer's claims. You get it only to the extent it is released.
> - **Earn-out (up to $5M on revenue targets, on top of the price):** paid later, and only if the targets are met.
> - **Exclusivity (60 days): binding (the LOI says so).** You cannot shop the company or talk to other buyers for 60 days, even though the price and everything else is non-binding. The buyer can still change the price during that window; you cannot go elsewhere.
> - **Options:** the 250,000 vested options are cashed out at the per-share price less the $1.20 strike. Unvested options, if any, are not in these numbers.
>
> ## Questions for your lawyer
>
> - Does the merger agreement follow the charter's contingent-consideration treatment of the escrow?
> - What exactly binds during the 60 days, and what happens to exclusivity if the buyer cuts the price or the deal doesn't close?
> - What does the escrow secure, how is it released, and is it the buyer's only remedy?
> - How is each revenue target defined and measured, who runs the business during the earn-out, and what happens if the buyer changes the plan?
> - Does the LOI's price include a cash, debt or working-capital adjustment?
> - Are there unvested options, and what happens to them?
> - If the buyer offers you an employment or retention package, does it conflict with negotiating the price for all holders, and who should approve it?
>
> ## Question for your accountant
>
> - How and when is each piece taxed: the closing cash, the escrow on release, the earn-out when paid, and the option cash-out?
>
> ## Assumptions these figures lean on
>
> - `headline_basis`: the price is before debt, with no cash or working-capital adjustment. Unverified; the LOI's own definition governs.
> - `escrow_allocation`: contingent consideration, on your word from the charter.
> - `escrow_released_in_full`: every column after close assumes the full escrow comes back. A partial release is not shown.
> - `earn_out_reapplied`: the waterfall is re-applied to everything paid by each point.
> - `options_deemed_exercised`: options are paid the per-share price less strike, with the strikes added back to the pool. The plan and merger agreement decide the actual treatment.
> - `deemed_liquidation_event`: the charter's waterfall governs this sale. Unverified.
> - `conversion_one_to_one`: Series A converts 1:1, with no anti-dilution adjustment and no accrued dividends. Unverified against your charter.
> - `before_tax`: every figure is before tax and withholding.
>
> ## Needs from you
>
> - [The LOI text, so each term can be read as written: the price definition, what the escrow secures, the earn-out targets and period, conditions to close, and expiry]
> - [The final fee figure, once it is firmer than "about $450,000"]
> - [Whether any unvested options exist, and whether the LOI includes a package for you]
>
> This is not legal, tax or investment advice. It does not say whether to sign or whether the price is fair.
