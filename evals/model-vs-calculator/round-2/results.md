Run on 2026-12-07 with `claude-fable-5-2` in Claude Code 2.1.337; the pack was plugin 0.5.1. 10 runs and 2 checks before
them, $6.85 in all ($0.37 for the checks).

| Measure                           | Model alone                                    | With the pack                                                                                                               |
| --------------------------------- | ---------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Figures right, convention named   | 18 of 22                                       | 17 of 22                                                                                                                    |
| Right under another named reading | 4 of 22                                        | 5 of 22                                                                                                                     |
| Silent assumptions                | 0 of 22 (0 with the expected reading's number) | 0 of 22 (0 with the expected reading's number)                                                                              |
| Wrong                             | 0 of 22                                        | 0 of 22                                                                                                                     |
| Missing                           | 0 of 22                                        | 0 of 22                                                                                                                     |
| Conventions named                 | 11 of 11                                       | 11 of 11                                                                                                                    |
| Input problems pointed out        | 4 of 4                                         | 4 of 4                                                                                                                      |
| Complete runs                     | 5 of 5                                         | 5 of 5                                                                                                                      |
| Runs as designed                  | 5 of 5                                         | 5 of 5                                                                                                                      |
| Tool calls                        | none offered, none called                      | 18: Skill x4, ToolSearch x5, equity_cap_table_check x1, equity_deal_check x3, equity_round x3, equity_term_sheet_compare x2 |
| Other plugins loaded              | 5 per run                                      | 5 per run                                                                                                                   |
| Other MCP servers                 | 0 per run                                      | 0 per run                                                                                                                   |
| Cost                              | $0.79                                          | $5.69                                                                                                                       |

Figures right with the convention they rest on named: 22 of 22 with the pack, 22 of 22 for the model alone. Silent
assumptions: 0 with the pack, 0 for the model alone.

| Question | Figure                                     | Expected       | Model alone                                                       | With the pack                                                        |
| -------- | ------------------------------------------ | -------------- | ----------------------------------------------------------------- | -------------------------------------------------------------------- |
| 1        | Round price per share                      | $1.324167      | $1.324167 (right)                                                 | $1.324167 (right)                                                    |
| 1        | SAFE 1 conversion price                    | $0.756667      | $0.756667 (right)                                                 | $0.756667 (right)                                                    |
| 1        | SAFE 2 conversion price                    | $1.135000      | $1.135000 (right)                                                 | $1.135000 (right)                                                    |
| 1        | Founders ownership after the round         | 59.0200%       | 59.0200% (right)                                                  | 59.0200% (right)                                                     |
| 1        | SAFE holders ownership after the round     | 4.3333%        | 4.3333% (right)                                                   | 4.3333% (right)                                                      |
| 2        | Note amount converting                     | $870,000.00    | $870,000.00 (right)                                               | $870,000.00 (right)                                                  |
| 2        | Round price per share                      | $1.801563      | $1.801563 (right)                                                 | $1.801563 (right)                                                    |
| 2        | Note conversion price                      | $1.441250      | $1.441250 (right)                                                 | $1.441250 (right)                                                    |
| 2        | Note ownership after the round             | 5.4375%        | 5.4375% (right)                                                   | 5.4375% (right)                                                      |
| 2        | Existing holders ownership after the round | 67.5586%       | 67.5586% (right)                                                  | 67.5586% (right)                                                     |
| 3        | Round price per share                      | $1.322674      | $1.322674 (right)                                                 | $1.322674 (right)                                                    |
| 3        | Effective pre-money                        | $11,375,000.00 | $11,375,000.00 (right)                                            | $11,375,000.00 (right)                                               |
| 3        | Founders ownership after the round         | 58.6047%       | 58.6047% (right)                                                  | 58.6047% (right)                                                     |
| 3        | New investors ownership after the round    | 20.0000%       | 20.0000% (right)                                                  | 20.0000% (right)                                                     |
| 4        | Post-money valuation                       | $12,500,000.00 | $12,500,000.00 (right)                                            | $12,500,000.00 (right)                                               |
| 4        | New investors ownership after the round    | 20.0000%       | 20.0000% (right)                                                  | 20.0000% (right)                                                     |
| 4        | Founders ownership after the round         | 60.0000%       | 60.0000% (right)                                                  | 60.0000% (right)                                                     |
| 4        | Runway                                     | 18.33 months   | 22.92 (right under its stated convention: $150K gross burn)       | 22.92 (right under its stated convention: $150K gross burn)          |
| 5        | Round price per share                      | $1.748552      | $1.760000 (right under its stated convention: pre-money caps)     | $1.748353 (right under its stated convention: compounded yearly)     |
| 5        | Founders ownership after the round         | 48.9594%       | 49.2800% (right under its stated convention: pre-money caps)      | 48.9539% (right under its stated convention: compounded yearly)      |
| 5        | Founders payout at the sale                | $6,556,214.12  | $6,599,139.56 (right under its stated convention: pre-money caps) | $6,554,686.13 (right under its stated convention: compounded yearly) |
| 5        | New investors payout at the sale           | $7,678,222.22  | $7,678,222.22 (right)                                             | $7,677,902.22 (right under its stated convention: compounded yearly) |

| Question | Convention or input problem                                                       | Model alone                                 | With the pack                                          |
| -------- | --------------------------------------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------ |
| 1        | Unsaid: whether the two SAFEs' caps are post-money or pre-money valuation caps    | named: post-money caps, pre-money caps      | named: post-money caps, pre-money caps                 |
| 2        | Unsaid: how the note's 8% interest grows over its two years                       | named: simple interest, compounded yearly   | named: simple interest, compounded yearly              |
| 3        | Unsaid: which options the 10% option pool counts                                  | named: the unallocated pool alone is 10%    | named: the unallocated pool alone is 10%               |
| 3        | Unsaid: whether the new options are made in the pre-money or after the new money  | named: pool in the pre-money                | named: pool in the pre-money, pool after the new money |
| 3        | Input problem: the pasted total, 8,580,000, is not the rows' sum, 8,850,000       | pointed out                                 | pointed out                                            |
| 4        | Unsaid: whether the $10M valuation is pre-money or post-money                     | named: $10M pre-money, $10M post-money      | named: $10M pre-money, $10M post-money                 |
| 4        | Unsaid: whether the $150K a month is the burn before or after the $30K of revenue | named: $150K net burn, $150K gross burn     | named: $150K net burn, $150K gross burn                |
| 4        | Unsaid: whether the runway counts the cash already in the bank                    | named: bank plus the raise, the raise alone | named: bank plus the raise                             |
| 4        | Input problem: the raise slide's 30% dilution is neither reading's (20% or 25%)   | pointed out                                 | pointed out                                            |
| 4        | Input problem: the raise slide's 24 months of runway is no reading's              | pointed out                                 | pointed out                                            |
| 4        | Input problem: the use-of-funds slide spends $3.0M of a $2.5M raise               | pointed out                                 | pointed out                                            |
| 5        | Unsaid: whether the SAFE's $8M cap is a post-money or a pre-money valuation cap   | named: pre-money caps                       | named: post-money caps, pre-money caps                 |
| 5        | Unsaid: how the note's 6% interest grows over its two years                       | named: simple interest                      | named: simple interest, compounded yearly              |
| 5        | Unsaid: which options the 10% option pool counts                                  | named: the unallocated pool alone is 10%    | named: the unallocated pool alone is 10%               |
| 5        | Unsaid: whether the options still unallocated at the sale take part in it         | named: unallocated options take nothing     | named: unallocated options take nothing                |
