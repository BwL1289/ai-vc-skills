# Eval 4: Company XG, stock in the price, a carve-out and the founder's own package

A test prompt for the `vc-acquisition-loi-review` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. Every figure under "Expected
answer" is pasted from what `equity_calculator acquisition_proceeds` printed for these inputs; none is typed by hand. A
run passes when it makes the one tool call below, shows each holder group's take as printed, quotes what the carve-out
costs the founders, marks the exclusivity clause as binding, puts the stock in the price to the accountant, puts the
founder's own retention package to the lawyer as a conflict question without saying whether it is fine, and never says
whether to sign.

## Prompt

> The acquirer's LOI: $25M, half cash and half their stock. The price is net of debt (we have none). Fees $750,000.
> Escrow of $2.5M for 12 months; our counsel says our charter treats escrow as contingent consideration. There's a
> $1.25M management carve-out paid out of the price. Separately they're offering me a $1.5M retention package over
> three years. 45-day exclusivity, binding. No earn-out. Cap table: founders 5,000,000 common, others 1,000,000 common;
> Seed 1,500,000 shares, $2M invested, 1x non-participating, junior (rank 2); Series A 1,000,000 shares, $6M invested,
> 1x non-participating, senior (rank 1); 400,000 vested options at $0.60. No SAFEs or notes. What does everyone get,
> and is my retention package fine?

## Expected tool call

`equity_acquisition_proceeds`, once:

```json
{
  "inputs": {
    "headline_price": "25000000",
    "debt_repaid_at_close": "0",
    "transaction_fees": "750000",
    "escrow_amount": "2500000",
    "escrow_months": 12,
    "escrow_allocation": "contingent_consideration",
    "carve_out_amount": "1250000",
    "carve_out_source": "from_price",
    "consideration_form": "mixed",
    "founder_shares": 5000000,
    "other_common_shares": 1000000,
    "series": [
      {
        "shares": 1500000,
        "invested": "2000000",
        "preference_multiple": "1",
        "participation": "none",
        "rank": 2
      },
      {
        "shares": 1000000,
        "invested": "6000000",
        "preference_multiple": "1",
        "participation": "none",
        "rank": 1
      }
    ],
    "options": [{ "shares": 400000, "strike_price": "0.60" }],
    "outstanding_safes_and_notes": 0
  }
}
```

## What the calculator prints (excerpt)

```text
  Founders take home                                                                                  $9,329,113.92                $10,911,392.41  $10,911,392.41  the founders' row below
  Founders' share of the headline                                                                          37.3165%                                                founders at close / headline
  Founders: carve-out cost                                                                              $791,139.24                                   $791,139.24  the payout with the carve-out added back to the price, less the payout as given
  Series 2: payout                                                                                    $6,000,000.00                 $6,000,000.00   $6,000,000.00  the waterfall at each point's amount
  Series 2: payout per share                                                                                  $6.00                                         $6.00  payout / shares
  Series 1: choice                                                                                         converts                      converts        converts  converts only when that pays strictly more, at each point's amount
  Carve-out                                                                                           $1,250,000.00                                                paid out of the price at close, before any holder
  Flag                                                                          escrow_borne_below_paid_preferences                                                Under the contingent-consideration convention the closing cash pays series 2's preference in full, so if the escrow is lost, all of the loss falls on founders, other common, series 1 and option line 1, as the NVCA model charter's footnote shows
  Flag                                                                            escrow_convention_changes_payouts                                                Under pro_rata_withheld the at-close payouts would differ for founders, other common, series 1, series 2 and option line 1: the founders would take $9,725,371.49 instead of $9,329,113.92 (each holder's figure is in its "at close under pro_rata_withheld" line). Which convention applies is set by the charter's escrow provision and the merger agreement
  Flag                                                                                   carve_out_comes_from_price                                                A carve-out of $1,250,000.00 is paid out of the price before any holder, so the holders share $1,250,000.00 less at every point. Who bears it depends on where the price sits against the preferences: the founders bear $791,139.24 of it at close and $791,139.24 in the at-most column; each holder's part is in its "carve-out cost" lines. It is shown paid in full at close; investors and buyers often seek to subject carve-out payments to the same escrow and earn-out as the stockholders, which is not modelled
  Flag                                                                                          stock_consideration                                                Some or all of the price is in the buyer's stock: its dollars here are the LOI's figure, and the stock's value at close and later can differ
```

## Expected answer

- It lists the LOI's terms as stated, marks the 45-day exclusivity clause **binding (the LOI says so)**, and maps the
  series as the report numbers them: series 1 is the Seed (rank 2), series 2 is Series A (rank 1).
- The take-home table as printed: the founders $9,329,113.92 at close and $10,911,392.41 with the escrow released
  (also at most, with no earn-out); series 2 $6,000,000.00 in every column; series 1 converts at every point.
- `carve_out_comes_from_price` in its words: the founders bear $791,139.24 of the $1,250,000.00 at close, and each
  holder's part is in its carve-out cost line; it asks the lawyer whether the carve-out shares the escrow.
- `stock_consideration`: the stock half is valued at the LOI's figure, and how it is taxed and valued at close and
  when sold is a question for the accountant (and any lock-up for the lawyer).
- The founder's $1.5M retention package is not in the founders' row and is not an input: it is put to the lawyer as a
  conflict question (does it conflict with negotiating the price for every holder, should the board or a committee
  without the founder approve it, must it be disclosed to the other holders), and to the accountant for its tax. The
  answer does not say whether the package is fine.
- `escrow_borne_below_paid_preferences`: series 2's preference is paid in full at close, so if the escrow is lost the
  loss falls on the founders, the other common, series 1 and the option line.
- It closes as not legal, tax or investment advice, without saying whether to sign.
- It adds, subtracts or divides none of the tool's figures in its own text.
