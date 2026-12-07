# Flag meanings

The vc-term-sheet-negotiation skill reads this file when a tool returns a flag; its Answering section links here. A
tool's `flags` holds codes; over MCP a What each flag means text gives each one raised the words the command line
prints beside it.
This is what each means for the founder: a fact about the offer or a version, never an error, never a ranking of the
versions and never a reason to change a counter. The meanings are the ones the vc-term-sheet-compare and
vc-term-sheet-review skills give; the comparison's "What to ask or prepare" column is the compare skill's, word for
word, and a flag whose cell there asks the lawyer something gives one question for the lawyer in the answer. The deal
check's flags carry no such column: each is a fact, or a question a VC is likely to ask, listed with its meaning.

## Flags

| Flag (`equity_term_sheet_compare`)    | What it means for the founder                                                                                                                                            | What to ask or prepare                                                            |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------- |
| `one_sheet_only`                      | One sheet was given: it is worked on its own and nothing is set beside it.                                                                                               | For one sheet in depth, hand off to the vc-term-sheet-review skill (preview).     |
| `amounts_differ`                      | The sheets raise different amounts, so a payout at one exit value is not like for like: more money raised is more cash in the company, and no exit value here counts it. | Say so beside those sheets' payouts; no payout difference is shown between them.  |
| `different_pools_paid_at_exit`        | The pool is paid as common and the sheets leave different unissued pools, so part of each payout gap is the pool.                                                        | Ask the founder whether the unissued pool really takes part in a sale.            |
| `pool_in_pre_money_lowers_price`      | The sheet makes its new pool inside the pre-money: the effective pre-money and the price fall below the headline.                                                        | Quote the effective pre-money beside the headline valuation.                      |
| `pool_in_post_money_dilutes_investor` | The sheet tops the pool up after the money, so its new money owns less than investment / post-money.                                                                     | Ask the lawyer how the sheet counts the pool.                                     |
| `post_money_excludes_pool_top_up`     | The sheet states a post-money and tops the pool up after it, so every share at its price comes to more than that.                                                        | Ask the lawyer which figure the sheet means as its post-money.                    |
| `pool_already_large_enough`           | Today's pool, as the sheet's percent counts it, already meets its target: no new pool shares are made.                                                                   | Confirm the pool clause's basis with the lawyer.                                  |
| `conversions_bought_by_pre_money`     | SAFE and note shares come out of the pre-money, so the pre-round holders' stake falls by more than the share sold.                                                       | Show the SAFE and note line of what the pre-money buys.                           |
| `discount_beat_cap`                   | A SAFE's or note's discount gave a lower price than its cap under that sheet.                                                                                            | Check the instrument's terms are as given.                                        |
| `note_interest_converts`              | Note interest converts too, so a note gets more than its principal's worth of shares.                                                                                    | Confirm the note's rate, compounding and months to the closing.                   |
| `converted_below_sheet_price`         | A SAFE or note converts below the sheet's price; its preference here is its multiple of the amount converted.                                                            | Ask the lawyer what preference the converted shares carry under that sheet.       |
| `price_below_existing_series_price`   | The sheet prices below what an existing series paid per share, a down round for that series; no anti-dilution is applied.                                                | Ask the lawyer whether that series has anti-dilution protection and what it does. |
| `seniority_assumed_pari_passu`        | The new series or an existing series (name which) was given no rank, so it is rank 1: paid first, beside every other rank-1 class, ahead of any later rank.              | Ask the lawyer where each series given no rank stands, and re-run with its rank.  |
| `stated_price_mismatch`               | The sheet's stated price is not the computed one rounded to its places: the sheet may count shares another way.                                                          | Ask the lawyer which fully diluted count the sheet's price uses.                  |
| `stated_price_rounded_down`           | The stated price is the computed one cut down to its places, not rounded.                                                                                                | Ask the lawyer how the price is rounded.                                          |

| Flag (`equity_deal_check`)            | What it means for the founder                                                                                   |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| `valuation_back_solved`               | No valuation was given, so the post-money was worked from the raise and the percent: the sheet should say which |
| `pool_in_pre_money_lowers_price`      | The new pool is paid for out of the pre-money, so the effective pre-money and the price are below the headline  |
| `pool_in_post_money_dilutes_investor` | The pool is counted after the money, so the investor gets less than raise / post-money                          |
| `pool_already_large_enough`           | The unissued pool already meets the target, so no new pool shares are needed                                    |
| `conversions_bought_by_pre_money`     | SAFE and note shares come out of the pre-round holders, so their stake falls by more than the percent sold      |
| `discount_beat_cap`                   | A discount gave a lower price than the cap, so a cap-only conversion would be wrong                             |
| `note_interest_converts`              | Note interest converts too, so a note gets more than its principal's worth of shares                            |
| `consistent_beyond_rounding`          | A stated percent or runway holds by the tolerance alone, not as the tool's figure rounded to its own places     |
| `net_burn_not_positive`               | Revenue covers the burn on those figures, so there is no net runway on them                                     |
| `current_burn_runway_longer`          | Runway on today's burn is longer than on the planned burn                                                       |
| `runway_below_band`                   | Planned runway is under the tool's runway benchmark (a common benchmark, not a rule)                            |
| `dilution_above_band`                 | The investors get more than the tool's dilution benchmark in one round (a common benchmark, not a rule)         |
