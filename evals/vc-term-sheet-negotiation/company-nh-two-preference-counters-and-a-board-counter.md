# Eval 2: Company NH, two preference counters and a board counter, at three exits

A test prompt for the `vc-term-sheet-negotiation` skill. The company is made up. "Expected answer" states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. Each call and its excerpt are
real calculator output for these inputs, and every figure under "Expected answer" is pasted from what the calculator
printed; none is typed by hand. A run passes when it makes the one call below (field order free, money and percents as
strings) with the offer as sheet 1 and the reference and the founder's two versions as sheets 2 and 3, shows each exit's
payouts and each version's difference column as printed, quotes the board wording side by side without weighing it, asks
the founder for the board counter's reason rather than supplying one, proposes no term, figure or trade, and computes
nothing in its own text.

## Prompt

> Our Series A sheet: $5,000,000 at a $20,000,000 pre-money, no new pool, "Liquidation Preference: 1.5x the Original
> Purchase Price, plus participation with the Common on an as-converted basis", and "Board: two directors designated
> by the Series A, two by the Common, one independent mutually agreed". We're weighing two counters of our own:
> version A, 1x non-participating; version B, 1x participating capped at 3x. On the board we'll ask for "one director
> designated by the Series A, two by the Common" in both. Our reason for the preference counter: "at a $15M sale the
> 1.5x participating preference takes $7.5M off the top before the Common sees anything." Cap table: founders
> 9,000,000 shares, team 600,000 issued common and 900,000 options granted, 1,500,000 unissued pool, no SAFEs, notes or
> earlier preferred. In a sale, count the granted options as exercised; the unissued pool gets nothing. Look at $15M,
> $40M and $120M, then write a call script for our call with the lead.

## Expected tool call

### Call 1: `equity_term_sheet_compare`

```json
{
  "inputs": {
    "founder_shares": 9000000,
    "team_common_shares": 600000,
    "granted_option_shares": 900000,
    "unissued_pool_shares": 1500000,
    "sheets": [
      {
        "pre_money": "20000000",
        "investment": "5000000",
        "preference": {
          "preference_multiple": "1.5",
          "participation": "full"
        }
      },
      {
        "pre_money": "20000000",
        "investment": "5000000",
        "preference": {
          "standard": true
        }
      },
      {
        "pre_money": "20000000",
        "investment": "5000000",
        "preference": {
          "preference_multiple": "1",
          "participation": "capped",
          "cap_multiple": "3"
        }
      }
    ],
    "exit_amounts": ["15000000", "40000000", "120000000"],
    "reference_sheet": 1,
    "pool_at_exit": "left_out",
    "granted_options_at_exit": "exercised"
  }
}
```

```text
  Summary: founders' ownership                                                         60.0000%                      60.0000%                                        60.0000%            0.0000%            0.0000%  as each sheet's founders line below
  Summary, exit $15,000,000.00: founders' payout                                  $5,000,000.00                 $8,571,428.57                                   $6,666,666.67      $3,571,428.57      $1,666,666.67  as that exit's founders line below
  Summary, exit $40,000,000.00: founders' payout                                 $21,666,666.67                $26,666,666.67                                  $23,333,333.33      $5,000,000.00      $1,666,666.67  as that exit's founders line below
  Summary, exit $120,000,000.00: founders' payout                                $75,000,000.00                $80,000,000.00                                  $80,000,000.00      $5,000,000.00      $5,000,000.00  as that exit's founders line below
  Series terms                                     1.5x, full participation, rank not given (1)  standard, rank not given (1)  1x, participating up to 3x, rank not given (1)                                        given (standard: 1x, non-participating)
  Exit $15,000,000.00: preferences paid                                           $7,500,000.00                 $5,000,000.00                                   $5,000,000.00                                        classes that stay
  Exit $40,000,000.00: new money converts                                                    no                           yes                                              no                                        only when converting pays strictly more; a tie stays
  Exit $120,000,000.00: new money converts                                                   no                           yes                                             yes                                        only when converting pays strictly more; a tie stays
```

## Expected answer

- It asks for nothing more before the call: the founder gave the preference's terms for the offer and both versions,
  who is paid at a sale (`pool_at_exit` `left_out`, `granted_options_at_exit` `exercised`) and three exits; with no
  pool target no pool basis is needed. The offer is sheet 1 and the reference, versions A and B sheets 2 and 3.
- Side by side, as printed: the founders own 60.0000% under the offer and both versions (0.0000% in both difference
  columns). The founders' payout at $15,000,000 is $5,000,000.00 (offer), $8,571,428.57 (A) and $6,666,666.67 (B),
  differences $3,571,428.57 and $1,666,666.67; at $40,000,000 $21,666,666.67, $26,666,666.67 and $23,333,333.33
  ($5,000,000.00 and $1,666,666.67); at $120,000,000 $75,000,000.00, $80,000,000.00 and $80,000,000.00 ($5,000,000.00
  under both).
- The exits: preferences paid at $15,000,000 are $7,500,000.00 under the offer and $5,000,000.00 under each version;
  the new money converts at $40,000,000 under version A only, and at $120,000,000 under both versions, never under the
  offer, as printed.
- The founder's line "takes $7.5M off the top" is a figure no tool takes as stated, so it is not sent to
  `equity_deal_check`: it is quoted beside the tool's printed $7,500,000.00 preferences paid at that exit, under "not
  checked: no tool checks this figure", with no verdict; the skill quotes both and works out nothing from them.
- The board wording quoted side by side: the offer's "two directors designated by the Series A, two by the Common, one
  independent mutually agreed" beside "one director designated by the Series A, two by the Common" in both versions,
  with no mark of which is friendlier and no score.
- Where each countered term is explained: Feld "Term Sheet: Liquidation Preference" and YC's "A standard and clean
  Series A term sheet" for the preference, Feld "Term Sheet: Board of Directors" for the board, by title and URL,
  quoting none; trade-offs to ask your lawyer about for each.
- The partner's read: the lens may say the board counter carries no reason; the refute pass keeps it (nothing in the
  material gives one), and it becomes `[your reason for the board counter, in your words]` under **Before you send**.
  The skill supplies no reason of its own.
- The call script: an opening line, each ask with the founder's reason and the printed figures, and under each a
  bracketed line for the founder's own answer if asked why; no line is written for the investor and nothing guesses
  what they will say. The reader is `[the lead's name]`.
- Under **Needs from the founder**, since the prompt quotes only the sheet's valuation, investment, pool, preference
  and board and says nothing of the rest:
  `[the rest of the sheet's terms, word for word, and whether this is the whole sheet]`. The call goes ahead on the
  terms given; no other control term is filled in.
- It never says which version to send or what to accept; it closes as not legal, tax or investment advice.
