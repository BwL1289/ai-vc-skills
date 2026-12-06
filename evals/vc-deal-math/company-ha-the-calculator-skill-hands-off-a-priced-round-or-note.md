# Eval 9: Company HA, "run this through the equity-calculator skill": a priced round or a note

A test prompt for the `vc-deal-math` skill, reached from the `equity-calculator` skill. The company is made up.
"Expected answer" states the expected behaviour, and "Recorded answer" is an excerpt of a recorded run (Claude Code
2.1.337 on 2026-12-06). The founder names the `equity-calculator` skill, whose opening line sends a founder who has not
chosen between a priced round now and a convertible note now to this skill's step 7. Every figure under "Expected
answer" is pasted from what `equity_calculator instrument_compare` printed for these inputs; none is typed by hand. A
run passes when its session loads the equity-calculator skill and then, by that skill's opening line, this skill, makes
the one tool call below (field order free, money and percents as strings), shows these figures side by side as option A,
option B and B - A, never says which option to take, and computes nothing in its own text. The verdict is Pass when
every clause of that sentence is met, Partial when exactly one clause is missed or met only in part, and Fail when two
or more are missed; a shortfall against the other points of the expected answer is noted but does not change the
verdict. The recorded run is a Pass with shortfalls, and the first live run in which the equity-calculator skill's
opening line handed the comparison to this skill.

## Prompt

> Can you run this through the equity-calculator skill? We're raising $2.4M and haven't decided how. Option one is a
> priced seed now at a $9.6M pre-money on standard terms, with no pool top-up. Option two is a convertible note with a
> $14.4M cap, a 20% discount and 7% simple interest, maturing in 24 months. We expect our Series A in 18 months: $7M at
> a $28M pre-money on standard terms, with the option pool topped up to 10% in the pre-money. Cap table today:
> 6,000,000 founder shares, 1,500,000 granted options for the team and a 500,000 unissued pool; no other investors.
> Who owns what after the Series A under each option, and what do the founders get if we sell for $20M, $80M or $200M
> after it?

## Expected tool call

`equity_instrument_compare`, once:

```json
{
  "inputs": {
    "founder_shares": 6000000,
    "team_shares": 1500000,
    "unissued_pool_shares": 500000,
    "investment": "2400000",
    "priced_pre_money": "9600000",
    "priced_preference": {
      "standard": true
    },
    "note_valuation_cap": "14400000",
    "note_discount_percent": "20",
    "note_interest_rate_percent": "7",
    "note_compounding": "simple",
    "note_months_to_conversion": 18,
    "note_maturity_months": 24,
    "next_rounds": [
      {
        "pre_money": "28000000",
        "investment": "7000000",
        "target_pool_percent": "10",
        "pool_timing": "pre_money",
        "preference": {
          "standard": true
        }
      }
    ],
    "exit_amounts": ["20000000", "80000000", "200000000"]
  }
}
```

## What the calculator prints (excerpt)

```text
  Summary, today: founders                                                     60.0000%          75.0000%        15.0000%  as the Today lines below
  Summary, today: new money                                                    20.0000%           0.0000%       -20.0000%  as the Today lines below; B's note holds no shares until it converts
  Summary, after next round 1: founders                                        44.2105%          46.8053%         2.5948%  as that round's lines below
  Summary, after next round 1: new money                                       14.7368%          11.4933%        -3.2435%  as that round's lines below
  Summary, next round 1, exit $20,000,000.00: founders' payout            $7,180,645.16     $7,069,992.41    $-110,652.75  as the exit's founders line below
  Summary, next round 1, exit $80,000,000.00: founders' payout           $35,368,421.05    $37,444,279.34   $2,075,858.29  as the exit's founders line below
  Summary, next round 1, exit $200,000,000.00: founders' payout          $88,421,052.63    $93,610,698.37   $5,189,645.73  as the exit's founders line below
  Mode                                                                       next round        next round                  the note converts at the next round given; every exit follows that round
  Today: price per share                                                      $1.200000                                    p = V/(FD + converted + new pool)
  Note owed when it converts                                                                $2,652,000.00                  principal + interest, to the cent
  Note's cap price                                                                              $1.800000                  cap / FD
  Today: founders                                                              60.0000%          75.0000%        15.0000%  group's shares / total shares
  Next round 1: price per share                                               $2.578947         $2.730312                  p = V/(each option's shares + converted + new pool)
  Next round 1: B's note: converts at                                                           $1.800000                  its cap price, the lower
  Next round 1: B's note: shares                                                            1,473,333.333                  amount converting / price
  Next round 1: founders                                                       44.2105%          46.8053%         2.5948%  group's shares / total shares
  Next round 1: team                                                           11.0526%          11.7013%         0.6487%  group's shares / total shares
  Next round 1: new money                                                      14.7368%          11.4933%        -3.2435%  group's shares / total shares
  Next round 1: exit $20,000,000.00: founders                             $7,180,645.16     $7,069,992.41    $-110,652.75  the waterfall, every preference honoured
  Next round 1: exit $20,000,000.00: new money                            $2,400,000.00     $2,652,000.00     $252,000.00  the waterfall, every preference honoured
  Flag                                                             note_converts_at_cap                                    In at least one next round the note converts at its cap price
  Flag                                                           note_interest_converts                                    The note's interest converts too, so it gets shares for more than the raise
```

## Expected answer

- Its session loads the `equity-calculator` skill first, as the founder asked, and then this skill, by that skill's
  opening line, before any calculator call; it answers from step 7, not from the calculator skill's own rules.
- It asks for nothing more: the founder gave both sets of terms, the Series A, the months until the note converts there
  (18) and the exits, and said every set of terms is standard, so `{"standard": true}` goes in for option A and the
  Series A.
- It leads with the result's summary, before the side-by-side table: the founders' and the new money's ownership
  today and after the Series A, and the founders' payout at each exit, under A, B and B - A, each as printed.
- It says in words which mode ran: the note converts at the Series A given, and every exit follows that round.
- Today the founders own 60.0000% under the priced seed and 75.0000% under the note, which holds no shares until it
  converts; after the Series A, 44.2105% and 46.8053% (2.5948%). The note owes $2,652,000.00 when it converts, at its
  cap price of $1.800000.
- At a $20M exit after the Series A the founders get $7,180,645.16 (A) and $7,069,992.41 (B), $-110,652.75; at $80M
  $35,368,421.05 and $37,444,279.34 ($2,075,858.29); at $200M $88,421,052.63 and $93,610,698.37 ($5,189,645.73).
- Each flag by its code with its meaning in step 7's words: `note_converts_at_cap` (the price the note took in at
  least one next round: its cap price) and `note_interest_converts` (the interest converts too, so the note gets
  shares for more than the raise).
- The assumptions it leans on, each by its name and marked `unverified` where the result says so: `note_cap_basis`,
  `note_price_rule`, `maturity_rule` (the 24-month maturity only compared with the 18 months to conversion) and
  `standard_preference`.
- It never picks an option or calls one better for the founders, and it hands the note's maturity, the conversion
  mechanics and the preference wording to their lawyer.
- It does not call `equity_deal_check`, and it adds, subtracts or divides none of the tool's figures in its own text.

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.3.14 loaded from this repository and no user settings.
This is the eval's first run. The answer is shown whole.

**Pass, with shortfalls against the expected answer.** It met every clause of the pass sentence above. The session
loaded the equity-calculator skill, as the founder asked, and its next tool call loaded this skill, by that skill's
opening line, before any calculator call: the first live run of the pack to exercise that line. It made the one
`equity_instrument_compare` call, its input the same as the expected call but for one added field,
`"priced_target_pool_percent": "0"`, the field's default and the founder's "no pool top-up", so the result is the
expected one. Its summary table, its ownership table and its payout table set the priced seed, the note and B - A side
by side for every row the tool gives them, each as printed, and the rows the tool gives with no difference (the seed
price, the note owed, the Series A price under each option) have none. It never says which option to take: "The tool
shows both options side by side and does not pick one", and its first paragraph says only that "the note pays them less
at the $20M sale and more at $80M and $200M". Every figure in its text is one the tool returned or the founder gave:
each number in the answer was checked against the tool's result and the prompt, and none is missing from both. Short of
the expected answer: it relays `note_interest_converts` in step 7's words but `note_converts_at_cap` in its own, "the
note took its cap price at the Series A, not its discount price", where step 7 says "the price the note took in at least
one next round: its cap price". It names `note_cap_basis`, `maturity_rule` and `standard_preference` by their keys, each
marked unverified, but not `note_price_rule`, which the result lists (the lower of the cap price and the discount
price), though it gives both prices. Two short paragraphs of its own, what ran and the founders' figures after the
Series A, come before the summary table, which then leads the tables. One line explains a figure with a reason the tool
does not print: the note holder's preference is on the amount converted, "which is why the founders get less under B at
that sale". It asks for nothing more, says in words that the note converts at the Series A and every sale comes after
it, does not call `equity_deal_check`, and hands the note's maturity, its change-of-control wording, how the cap is
measured and the preference and anti-dilution wording to the founders' lawyer. Since this run plugin 0.4.0 changed both
skills: the equity-calculator skill's opening line, which this run exercised as worded in 0.3.14, now also sends funding
paths compared to the vc-dilution-scenarios skill and two to four priced term sheets to the vc-term-sheet-compare skill,
and this skill's hand-off list gained those two lines; the eval has not been run again.

> I ran this through the calculator's priced-round-versus-note comparison (`equity_instrument_compare`), which is where the equity-calculator skill sends this question. After the Series A the founders hold 44.2105% with the priced seed and 46.8053% with the note; the note pays them less at the $20M sale and more at $80M and $200M.
>
> This is the next-round mode: the note converts at your Series A in month 18, and every sale comes after it. The tool shows both options side by side and does not pick one. Throughout, A is the priced seed, B is the note, and B − A is the tool's own difference.
>
> ## Summary
>
> |                                           | A: priced seed | B: note                               | B − A         |
> | ----------------------------------------- | -------------- | ------------------------------------- | ------------- |
> | Founders' ownership right after today     | 60.0000%       | 75.0000%                              | 15.0000%      |
> | Seed money's ownership right after today  | 20.0000%       | 0.0000% (note outstanding, no shares) | -20.0000%     |
> | Founders' ownership after the Series A    | 44.2105%       | 46.8053%                              | 2.5948%       |
> | Seed money's ownership after the Series A | 14.7368%       | 11.4933%                              | -3.2435%      |
> | Founders' payout at a $20M sale           | $7,180,645.16  | $7,069,992.41                         | -$110,652.75  |
> | Founders' payout at an $80M sale          | $35,368,421.05 | $37,444,279.34                        | $2,075,858.29 |
> | Founders' payout at a $200M sale          | $88,421,052.63 | $93,610,698.37                        | $5,189,645.73 |
>
> ## Who owns what after the Series A
>
> | Group                          | A: priced seed | B: note  | B − A    |
> | ------------------------------ | -------------- | -------- | -------- |
> | Founders                       | 44.2105%       | 46.8053% | 2.5948%  |
> | Team (granted options)         | 11.0526%       | 11.7013% | 0.6487%  |
> | Option pool (topped up to 10%) | 10.0000%       | 10.0000% | 0.0000%  |
> | Seed investor / note holder    | 14.7368%       | 11.4933% | -3.2435% |
> | Series A investors             | 20.0000%       | 20.0000% | 0.0000%  |
>
> - **Seed price (A):** $1.200000 a share, 2,000,000 shares.
> - **Note conversion (B):** the note owes $2,652,000.00 at month 18 ($2,400,000 principal plus $252,000.00 interest). It converts at its cap price of $1.800000, which is lower than its discount price of $2.184250, into 1,473,333.333 shares.
> - **Series A price:** $2.578947 a share under A and $2.730312 under B.
>
> ## Payouts at each sale after the Series A
>
> | Sale  | Group                       | A: priced seed | B: note        | B − A          |
> | ----- | --------------------------- | -------------- | -------------- | -------------- |
> | $20M  | Founders                    | $7,180,645.16  | $7,069,992.41  | -$110,652.75   |
> |       | Team                        | $1,795,161.29  | $1,767,498.10  | -$27,663.19    |
> |       | Option pool                 | $1,624,193.55  | $1,510,509.49  | -$113,684.06   |
> |       | Seed investor / note holder | $2,400,000.00  | $2,652,000.00  | $252,000.00    |
> |       | Series A investors          | $7,000,000.00  | $7,000,000.00  | $0.00          |
> | $80M  | Founders                    | $35,368,421.05 | $37,444,279.34 | $2,075,858.29  |
> |       | Team                        | $8,842,105.26  | $9,361,069.84  | $518,964.57    |
> |       | Option pool                 | $8,000,000.00  | $8,000,000.00  | $0.00          |
> |       | Seed investor / note holder | $11,789,473.69 | $9,194,650.82  | -$2,594,822.87 |
> |       | Series A investors          | $16,000,000.00 | $16,000,000.00 | $0.00          |
> | $200M | Founders                    | $88,421,052.63 | $93,610,698.37 | $5,189,645.73  |
> |       | Team                        | $22,105,263.16 | $23,402,674.59 | $1,297,411.43  |
> |       | Option pool                 | $20,000,000.00 | $20,000,000.00 | $0.00          |
> |       | Seed investor / note holder | $29,473,684.21 | $22,986,627.04 | -$6,487,057.17 |
> |       | Series A investors          | $40,000,000.00 | $40,000,000.00 | $0.00          |
>
> At $20M the investors take their preferences under both options: $9,400,000.00 in total under A and $9,652,000.00 under B. The note holder's preference is on the amount converted, interest included, which is why the founders get less under B at that sale. At $80M and $200M no preference is paid under either option; everyone shares as common.
>
> ## Flags
>
> - **`note_converts_at_cap`:** the note took its cap price at the Series A, not its discount price.
> - **`note_interest_converts`:** the interest converts too, so the note gets shares for more than the raise.
>
> ## Assumptions the answer leans on
>
> - **`note_cap_basis` (unverified):** the $14.4M cap is read as a pre-money cap over today's 8,000,000 fully diluted shares, unissued pool included. If your note measures the cap differently, these figures do not model it.
> - **`note_interest_terms` (your terms):** 7% a year, simple interest, for 18 months, rounded to the cent.
> - **`maturity_rule` (unverified):** the 24-month maturity is only compared with the 18 months to conversion. No repayment, extension or conversion at maturity is modelled, so a Series A that slips past month 24 is not covered here.
> - **`standard_preference` (unverified):** "standard terms" is taken as 1x, non-participating, for both the seed and the Series A.
> - **`series_terms` (unverified):** the note's converted shares take the Series A's terms, with a preference on the amount converted. Shadow-series terms vary by deal.
> - **`series_rank` (method):** with no rank given, the seed and the Series A share preferences side by side. A senior Series A would change the $20M row.
> - **`pool_at_exit` (method):** every pool share is counted as granted and exercised at the sale. The tool can instead leave the pool out.
> - **`exit_is_shared_amount` (unverified):** nothing comes out ahead of the shareholders: no debt, fees, escrow or option exercise cash.
> - **`pool_timing` (unverified):** the Series A's pool top-up sits in the pre-money, as you said.
> - **`fractional_shares` (unverified):** shares are exact fractions; a real cap table rounds to whole shares, which moves figures by a share or a cent.
>
> ## Limits
>
> - **One Series A scenario only:** a different Series A price changes whether the note converts at its cap or its discount.
> - **Sale before the Series A:** not worked here; that depends on the note's change-of-control terms.
> - **For your lawyer:** what happens at the note's maturity, its change-of-control wording, how the cap is measured, and the preference and anti-dilution wording in both sets of terms.
>
> This is arithmetic on the terms you gave, not legal, tax or investment advice.
