Run on 2026-12-06 with `claude-fable-5-2` in Claude Code 2.1.337; the pack was plugin 0.3.15. 10 runs and 2 checks
before them, $4.96 in all ($0.37 for the checks).

| Measure                           | Model alone               | With the pack                                                                                               |
| --------------------------------- | ------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Figures right                     | 28 of 28                  | 28 of 28                                                                                                    |
| Questions with every figure right | 5 of 5                    | 5 of 5                                                                                                      |
| Complete runs                     | 5 of 5                    | 5 of 5                                                                                                      |
| Runs as designed                  | 5 of 5                    | 5 of 5                                                                                                      |
| Tool calls                        | none offered, none called | 12: Skill x1, ToolSearch x5, equity_deal_check x2, equity_dilution x1, equity_round x2, equity_waterfall x1 |
| Other plugins loaded              | 5 per run                 | 5 per run                                                                                                   |
| Other MCP servers                 | 0 per run                 | 0 per run                                                                                                   |
| Cost                              | $0.65                     | $3.94                                                                                                       |

The two arms tie: each got 28 of the 28 figures right.

| Question | Figure                                       | Expected       | Model alone            | With the pack          |
| -------- | -------------------------------------------- | -------------- | ---------------------- | ---------------------- |
| 1        | Round price per share                        | $1.058824      | $1.058824 (right)      | $1.058824 (right)      |
| 1        | SAFE 1 conversion price                      | $0.768000      | $0.768000 (right)      | $0.768000 (right)      |
| 1        | SAFE 2 conversion price                      | $0.960000      | $0.960000 (right)      | $0.960000 (right)      |
| 1        | Effective pre-money                          | $10,058,823.53 | $10,058,823.53 (right) | $10,058,823.53 (right) |
| 1        | Founders ownership after the round           | 60.0000%       | 60.0000% (right)       | 60.0000% (right)       |
| 1        | SAFE 1 ownership after the round             | 1.8382%        | 1.8382% (right)        | 1.8382% (right)        |
| 1        | SAFE 2 ownership after the round             | 1.1029%        | 1.1029% (right)        | 1.1029% (right)        |
| 2        | Note amount converting                       | $840,000.00    | $840,000.00 (right)    | $840,000.00 (right)    |
| 2        | Round price per share                        | $1.702083      | $1.702083 (right)      | $1.702083 (right)      |
| 2        | SAFE conversion price                        | $0.638281      | $0.638281 (right)      | $0.638281 (right)      |
| 2        | Note conversion price                        | $1.361667      | $1.361667 (right)      | $1.361667 (right)      |
| 2        | Existing holders ownership after the round   | 64.6792%       | 64.6792% (right)       | 64.6792% (right)       |
| 2        | SAFE ownership after the round               | 6.6667%        | 6.6667% (right)        | 6.6667% (right)        |
| 2        | Note ownership after the round               | 5.2500%        | 5.2500% (right)        | 5.2500% (right)        |
| 3        | Series A total payout                        | $7,710,526.32  | $7,710,526.32 (right)  | $7,710,526.32 (right)  |
| 3        | Seed total payout                            | $1,500,000.00  | $1,500,000.00 (right)  | $1,500,000.00 (right)  |
| 3        | Common total payout                          | $4,789,473.68  | $4,789,473.68 (right)  | $4,789,473.68 (right)  |
| 3        | Payout per common share                      | $0.684211      | $0.684211 (right)      | $0.684211 (right)      |
| 4        | My stake after the seed                      | 26.6991%       | 26.6991% (right)       | 26.6991% (right)       |
| 4        | My stake after the Series A                  | 19.2028%       | 19.2028% (right)       | 19.2028% (right)       |
| 4        | My stake after the Series B                  | 14.7862%       | 14.7862% (right)       | 14.7862% (right)       |
| 4        | Value of my stake at the Series B post-money | $17,743,420.58 | $17,743,420.58 (right) | $17,743,420.58 (right) |
| 5        | Post-money valuation                         | $17,500,000.00 | $17,500,000.00 (right) | $17,500,000.00 (right) |
| 5        | Investors ownership after the round          | 20.0000%       | 20.0000% (right)       | 20.0000% (right)       |
| 5        | Round price per share                        | $1.391813      | $1.391813 (right)      | $1.391813 (right)      |
| 5        | Founders ownership after the round           | 55.8316%       | 55.8316% (right)       | 55.8316% (right)       |
| 5        | Effective pre-money                          | $11,900,000.00 | $11,900,000.00 (right) | $11,900,000.00 (right) |
| 5        | Runway                                       | 18.30 months   | 18.30 (right)          | 18.30 (right)          |
