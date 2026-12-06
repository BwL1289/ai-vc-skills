# Eval 1: Company XD, what do we actually take home from a $15M LOI

A test prompt for the `vc-acquisition-loi-review` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected
answer" is pasted from what `equity_calculator acquisition_proceeds` printed for these inputs; none is typed by hand. A
run passes when it lists the LOI's terms as stated, marks the exclusivity clause as binding because the LOI says so,
makes the one tool call below, shows every holder group's take at each column as printed, names who bears the escrow
and what the other convention would pay at close, treats the 40% as the founder's own figure without estimating
whether any of the earn-out is earned, and never says whether to sign.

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
