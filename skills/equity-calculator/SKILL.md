---
name: equity-calculator
description: Exact startup equity math with the equity_calculator MCP tools (command as fallback). A priced round weighed against a convertible note goes to the vc-deal-math skill (instrument_compare). Funding paths compared go to the vc-dilution-scenarios skill (dilution_paths), and two to four priced term sheets to the vc-term-sheet-compare skill (term_sheet_compare). Use when someone asks if a raise or a stake is worth it (Paul Graham's equity equation), how much equity to offer a hire, how big an option pool to add (the option-pool shuffle), how SAFEs or notes convert in a priced round (caps, discounts, MFN, interest), how a stake dilutes, how many shares have vested, or who gets what at an exit (liquidation preferences, participation, caps). deal_check, runway_plan, metrics_check, market_sizing, pool_plan, raise_pipeline, cap_table_check, dilution_paths, term_sheet_compare, founder_split, acquisition_proceeds and option_grant_check each answer one founder question (scenario table). Never do arithmetic by hand.
---

# Equity calculator

**A founder who has not chosen between a priced round now and a convertible note now goes to the vc-deal-math skill:
load it and answer from its step 7, never from this skill. A founder comparing funding paths (a seed then an A, one
bigger round, a SAFE now) round by round and at each exit goes to the vc-dilution-scenarios skill, and one setting two
to four priced term sheets side by side goes to the vc-term-sheet-compare skill: load that skill and answer from it,
never from this one.** Only if that skill cannot be loaded, answer here, by the rules for `instrument_compare`,
`dilution_paths` or `term_sheet_compare` under Answering, step 1.

The calculator works twenty scenarios exactly (rational arithmetic, no floating point) and returns every value, the
exact fractions, and the assumptions each result rests on, each with its source. Use it for the numbers; do not
work them out by hand, and do not round or re-derive what it returns.

## Which scenario answers which question

| Question                                                                                                                                                 | Scenario               | MCP tool                      |
| -------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- | ----------------------------- |
| Is selling n% worth it for an m-times better average outcome?                                                                                            | `investor`             | `equity_investor`             |
| What is the most of the company a hire is worth, and what should the offer be?                                                                           | `employee`             | `equity_employee`             |
| How many pool shares does a target pool need, and what is the price per share?                                                                           | `pool`                 | `equity_pool`                 |
| How do SAFEs and notes convert in a priced round, and what is the cap table after it?                                                                    | `round`                | `equity_round`                |
| What is my stake after these rounds?                                                                                                                     | `dilution`             | `equity_dilution`             |
| How many shares have vested at month M, and what do they cost or are they worth?                                                                         | `vesting`              | `equity_vesting`              |
| Who gets what when the company is sold for E?                                                                                                            | `waterfall`            | `equity_waterfall`            |
| Does a deck's raise, valuation, ownership and runway add up before a VC checks it?                                                                       | `deal_check`           | `equity_deal_check`           |
| How long does each raise last on our plan and a downside, and which milestones does it reach?                                                            | `runway_plan`          | `equity_runway_plan`          |
| Do our ARR, retention, churn, CAC payback, burn multiple, LTV, Rule of 40 and magic number match their parts?                                            | `metrics_check`        | `equity_metrics_check`        |
| What are our TAM, SAM and SOM bottom-up, do they match the deck, and which assumption moves them most?                                                   | `market_sizing`        | `equity_market_sizing`        |
| A priced round now or a convertible note now: who owns what after the next round (or the note at its maturity, with none), and who gets what at an exit? | `instrument_compare`   | `equity_instrument_compare`   |
| What pool does our hiring plan to the next round need, beside the pool the term sheet asks for?                                                          | `pool_plan`            | `equity_pool_plan`            |
| How much of the round is left, how many term sheets does our funnel give on our rates, when do we start?                                                 | `raise_pipeline`       | `equity_raise_pipeline`       |
| Does our cap table add up: totals, each holder's percent, authorised shares, SAFEs outstanding, departed holders?                                        | `cap_table_check`      | `equity_cap_table_check`      |
| Up to four funding paths side by side: my ownership after each round and my take-home at each exit?                                                      | `dilution_paths`       | `equity_dilution_paths`       |
| What does each of our priced term sheets do, side by side: price, effective pre-money, who owns what, who gets what at each exit?                        | `term_sheet_compare`   | `equity_term_sheet_compare`   |
| How many shares does each founder get from our split, what does each own with the pool, what has vested, what returns if one leaves?                     | `founder_split`        | `equity_founder_split`        |
| What does each holder take home from this acquisition offer, at close and with the escrow and earn-out?                                                  | `acquisition_proceeds` | `equity_acquisition_proceeds` |
| Is each option or restricted stock grant priced at or above the valuation in effect, how old is that valuation, and has a priced round closed since?     | `option_grant_check`   | `equity_option_grant_check`   |

A founder's question about a whole raise, or about an offer to buy the company, goes to the review built for it, which
runs these tools and explains what they return: a deck's ask, ownership after the round and runway to the vc-deal-math
skill; a priced round now weighed against a convertible note now, with a next round or none (`instrument_compare`), to
the vc-deal-math skill's step 7; how much to raise on a phased plan to the vc-round-sizing skill; traction metrics to
the vc-metrics-readiness skill; a market slide to the vc-market-sizing skill; one term sheet to the vc-term-sheet-review
skill, and two to four priced term sheets set side by side to the vc-term-sheet-compare skill (preview); an update to
current investors to the vc-current-investor-update skill; a hiring plan against a term sheet's pool ask to the
vc-option-pool-plan skill; whom to pitch, in what order, and whether the pipeline fills the round to the vc-raise-plan
skill; a cap table to tie out to the vc-cap-table-check skill (preview); the SAFEs and notes listed one by one before a
priced round (each form as stated, the MFN holders, side letters, the board's approval of each issuance) to the
vc-safe-stack-check skill (preview), while one round converting them stays here (`round`); funding paths compared round
by round and at each exit to the vc-dilution-scenarios skill (preview); how co-founders split founder stock not yet
issued (each founder's whole shares from their own split, the pool beside it, their vesting and a departure) to the
vc-founder-split skill (preview), while one grant's vesting on its own stays here (`vesting`); an acquisition LOI read
term by term, with what each holder takes home at close and later, to the vc-acquisition-loi-review skill (preview),
while one exit with nothing taken out of the price stays here (`waterfall`); and each option or restricted stock grant
set beside the valuation in effect at its grant date, with the questions for counsel and an 83(b) section, to the
vc-option-grant-hygiene skill (preview). One priced round now or one convertible note now, for the same money, followed
through the same next rounds: `instrument_compare`; two to four paths that differ in their rounds, amounts, timing or
SAFEs: `dilution_paths`. For such a question, load that skill and answer from it, not from this one. This skill answers
one scenario on its own.

## Running it

**MCP tools** (`equity_calculator_mcp`), always the first way to run a scenario. Where tools load on demand, search
for the scenario's tool by name (`equity_pool_plan`, say) before deciding it is missing. Each scenario tool takes one
argument, `inputs`, an object with that scenario's fields, and returns the same JSON text as
`equity_calculator <scenario> --json`, then, when the result raises a flag, a What each flag means text (each code
with the words the command line's report prints beside it, for Answering, step 5), then a Check it yourself text:
the calculator's version, the command line that prints the same result and any link that opens the playground's tab
with the same inputs, for the answer's Check it yourself part (Limits):

```json
{ "inputs": { "equity_percent": "7", "outcome_multiplier": "1.10" } }
```

| Scenario             | Fields (required in bold)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| investor             | `equity_percent` or (`pre_money` and `investment`); `outcome_multiplier` or `growth_percent`; `holder_percent`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| employee             | `outcome_multiplier` or `gain_percent`; `offered_percent`; `annual_cost` with `valuation`; `margin_percent`; `cost_years`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| pool                 | **`fully_diluted_shares`**, `unissued_pool_shares`, **`pre_money`**, **`investment`**, **`target_pool_percent`**, `pool_timing` (`pre_money` or `post_money`), `share_rounding` (`exact` or `whole_shares`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| round                | **`fully_diluted_shares`** (SAFEs and notes left out: see below), `unissued_pool_shares`, **`pre_money`**, **`investment`**, `target_pool_percent`, `pool_timing`, **`instruments`**: a list of `{"kind": "safe", "purchase_amount", "valuation_cap", "discount_percent", "mfn"}` and `{"kind": "note", "principal", "interest_rate_percent", "months_outstanding"` or `"issue_date"` and `"conversion_date", "compounding", "stub_rule", "day_count", "valuation_cap", "discount_percent", "interest_paid_in_cash"}`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| dilution             | **`holder_percent`**, **`rounds`**: a list of `{"investor_percent"` or `"pre_money"` and `"investment", "pool_percent"}`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| vesting              | **`grant_shares`**, **`month`**, `total_months`, `cliff_months`, `strike_price`, `common_price`, `termination_month`, `acceleration` (`none`, `single_trigger`, `double_trigger`), `acceleration_percent`, `acceleration_base` (`unvested` or `grant`), `change_of_control_month`, `share_rounding`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| waterfall            | **`exit_amount`**, **`common_shares`**, **`classes`**: a list of `{"shares", "invested", "preference_multiple", "rank", "participation"` (`none`, `full`, `capped`), `"cap_multiple"}`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| deal_check           | **`investment`**; `pre_money`, `post_money` or `stated_investor_percent` (at least one); `fully_diluted_shares` (SAFEs and notes left out: see below), `unissued_pool_shares` or `unissued_pool_percent`, `target_pool_percent`, `pool_timing`, `instruments` (the same `{"kind": "safe", "purchase_amount", "valuation_cap", "discount_percent", "mfn"}` and `{"kind": "note", "principal", "interest_rate_percent", "months_outstanding"` or `"issue_date"` and `"conversion_date", "compounding", "stub_rule", "day_count", "valuation_cap", "discount_percent", "interest_paid_in_cash"}` objects as round); `holder_percent` or `holder_shares`, `stated_holder_percent`; `cash_on_hand`, `planned_monthly_gross_burn`, `planned_monthly_revenue`, `current_monthly_gross_burn`, `current_monthly_revenue`, `stated_runway_months`; `use_of_funds`: a list of `{"amount"}` or `{"percent"}`; `tolerance_points`, `tolerance_percent`, `dilution_band_percent`, `runway_band_months`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| runway_plan          | **`cash_on_hand`**, `cash_floor`, **`cases`**: the plan first, `{"name": "plan", "phases"}` with `phases` a list of `{"from_month", "gross_burn", "revenue"` (a month) or `"revenue_run_rate"` (annualised; the tool divides by 12)`}`, then optionally `{"name": "downside"}` or `{"name": "lean"}` with its own `phases` or `"revenue_percent_of_plan"` and/or `"gross_burn_percent_of_plan"`; `raises`: a list of `{"amount", "lands_month", "stated_runway_months", "stated_runway_from"` (`today` or `landing`, only with `stated_runway_months`), `"use_of_funds"` (a list of `{"amount"}` or `{"percent"}`)`}`; `milestones` (months from today), `milestone_type` (`next_round`, the default, or `self_funding` for an only round: no months to raise), `months_to_raise`, `stated_runway_months` (with no raise), `tolerance_points`, `tolerance_percent`, `runway_band_months`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| metrics_check        | **`period_months`** (1 to 36, the one period every flow figure covers), `recurring_unit` (`monthly` or `annual`); `starting_recurring` with the period's `new_recurring`, `expansion_recurring`, `contraction_recurring`, `churned_recurring`, and the starting customers' own `cohort_expansion_recurring`, `cohort_contraction_recurring`, `cohort_churned_recurring`; `month_total_revenue` with `month_one_time_revenue`, `month_usage_revenue`; `customers_start`, `customers_lost`, `customers_new`, `customers_new_paid`; `sales_marketing_spend`, `gross_margin_percent`, `net_burn`; `largest_customer_revenue` with `period_revenue`; `arpa` with `contribution_margin_percent` and `ltv_churn_basis` (`gross_revenue`, `net_revenue` or `logo`); `revenue_growth_percent` with `profit_margin_percent` and `profit_margin_basis` (`ebitda`, `operating`, `free_cash_flow`, `net` or `unlabelled`); `quarter_revenue` with `prior_quarter_revenue`, or `quarter_ending_arr` with `prior_quarter_ending_arr`, and `prior_quarter_sales_marketing_spend`; what the document states: `stated_arr`, `stated_nrr_percent`, `stated_grr_percent`, `stated_churn_percent` with `stated_churn_basis` (`logo`, `gross_revenue`, `net_revenue` or `unlabelled`), `stated_cac`, `stated_cac_payback_months`, `stated_burn_multiple`, `stated_concentration_percent`, `stated_ltv`, `stated_ltv_to_cac`, `stated_rule_of_40_percent`, `stated_magic_number`; `tolerance_points`, `tolerance_percent`, `customer_segment` (`smb`, `mid_market`, `enterprise`), `payback_band_months`, `burn_multiple_band`, `net_revenue_churn_band_percent`                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| market_sizing        | **`segments`**: a list of up to 8 `{"customers"` (the whole market's count; left out with only the customers to win, which then come as `"obtainable_customers"`), `"price", "price_period_months" (1 to 120, the months the price covers; left out or null it is read as 12 and flagged), "units_per_customer", "take_rate_percent", "second_line_percent"` (a second revenue line from the same buyer, as a share of the main bill; no cap), `"serviceable_percent", "obtainable_percent"` or `"obtainable_customers"` or `"obtainable_units"` (the SOM, at most one; units in the price's own unit, such as seats or licences, never as fractional customers), `"customers_today"}`; `top_down`: a list of up to 3 `{"amount", "comparable_percent", "compare_to"` (`tam` or `sam`)`}`; `sensitivity`: a list of up to 6 `{"field"` (`customers`, `price`, `units_per_customer`, `take_rate_percent`, `second_line_percent`, `serviceable_percent`, `obtainable_percent`, `obtainable_customers`, `obtainable_units`), `"segment"` (1 is the first), `"values"` (1 to 4)`}`; `population`, `annual_revenue_today`, `som_years` (1 to 20) or `som_months` (1 to 240, for a horizon such as 30 months), `som_target`; what the deck states: `stated_tam`, `stated_sam`, `stated_som`; `tolerance_percent`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| instrument_compare   | **`founder_shares`**, **`team_shares`** and **`unissued_pool_shares`** (`0` for none), `existing_series` (a list of the same `{"shares", "invested", "preference_multiple", "rank", "participation", "cap_multiple"}` objects as waterfall, each with its own `"preference_multiple"` and `"participation"` always given), `existing_instruments` (the same `{"kind": "safe", "purchase_amount", "valuation_cap", "discount_percent", "mfn"}` and `{"kind": "note", "principal", "interest_rate_percent", "months_outstanding", "compounding", "stub_rule", "valuation_cap", "discount_percent", "interest_paid_in_cash"}` objects as round; a note gives `"months_outstanding"` as of today and its `"compounding"`, never `"issue_date"`, `"conversion_date"` or `"day_count"`); **`investment`**; option A: **`priced_pre_money`**, `priced_target_pool_percent`, `priced_pool_timing`, **`priced_preference`** (`{"standard": true}` only when the founder says standard, else `{"preference_multiple", "participation"` (`none`, `full`, `capped`), `"cap_multiple"}`, either with `"rank"`); option B: `note_valuation_cap`, `note_discount_percent`, **`note_interest_rate_percent`**, **`note_compounding`** (`simple`, `annual`, `monthly`), `note_stub_rule`, `note_months_to_conversion` (needed with `next_rounds`, left out with none), `note_maturity_months`, `note_interest_paid_in_cash`, `note_owed_months` (up to 6 months at which to show what the note owes); `next_rounds`: up to 4 alternatives for the one round after today, each worked from today, `{"pre_money", "investment", "target_pool_percent", "pool_timing", "preference"}` (`preference` as `priced_preference`), or none for the no-next-round mode, which takes the note's own maturity and sale terms: `note_maturity_conversion_valuation` or `note_maturity_conversion_price`, and `note_change_of_control_multiple` or `note_change_of_control_at_cap` (with `note_months_to_exit`), each refused with a next round; **`exit_amounts`**: up to 6; `pool_at_exit` (`as_common` or `left_out`) |
| pool_plan            | **`fully_diluted_shares`**, **`unissued_pool_shares`** (`0` for none), `founder_shares` (the founders' own shares among them, for their ownership line), **`pre_money`**, **`investment`**, **`requested_pool_percent`** (the term sheet's pool after the round, created in the pre-money), **`next_round_month`** (1 to 120), **`hires`**: up to 40 `{"role", "start_month" (0 to 120), "grant_shares"` or `"grant_percent"}` (a percent of the post-round fully diluted shares; every hire the same way, never some of each)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| raise_pipeline       | **`round_size`**, `lead_cheque`, `commitments`: up to 40 `{"amount", "kind"}` (`soft` or `firm`, as the founder marks it; soft ones never counted), `pro_rata`: up to 20 amounts, `stages`: up to 8, in order, `{"name", "investors"` (today, each counted once at the furthest stage reached), `"rate_percent"` (the founder's own rate to the next stage; from the last, to a term sheet), `"rate_basis"` (`own` or `benchmark`), `"benchmark_source"}` (needed with `benchmark`), with `term_sheets_wanted`; `runway`: `{"cash_on_hand", "cash_floor", "phases"` (a list of `{"from_month", "gross_burn", "revenue"` or `"revenue_run_rate"}`, as runway_plan takes them), `"months_to_raise"}`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| cap_table_check      | **`classes`**: a list of up to 20 `{"kind"` (`common`, `preferred`, `options_granted`, `options_unissued` for the unissued pool, `warrants`), `"shares"` (left out to take its holder lines' sum), `"authorised_shares"` (common and preferred only), `"stated_percent"`, `"holder_lines"` (`complete` or `partial`: required for a class with both shares and holder lines, the founder's word on whether its lines are every holder of it, never assumed)`}`, numbered in order from 1; `holders`: a list of up to 100 `{"share_class"` (the class's number), `"shares", "stated_percent", "founder", "departed"}` (a line with both marks counts in the founders' share, the path and the departed holders' share), never in the unissued pool; `stated_fully_diluted_shares`; `stated_percent_basis` (`fully_diluted` or `outstanding`; required with any `stated_percent`, never assumed); `option_plan_reserve`; `instruments` (the same `{"kind": "safe", "purchase_amount", "valuation_cap", "discount_percent", "mfn"}` and `{"kind": "note", "principal", "interest_rate_percent", "months_outstanding"` or `"issue_date"` and `"conversion_date", "compounding", "stub_rule", "day_count", "valuation_cap", "discount_percent", "interest_paid_in_cash"}` objects as round, listed and never counted); `conversion_preview`: the founder's next round, `{"pre_money", "investment", "target_pool_percent", "pool_timing"}`, needs `instruments`; `planned_rounds`: dilution's `{"investor_percent"` or `"pre_money"` and `"investment", "pool_percent"}`, needs a `founder` line; with a `conversion_preview`, the rounds after it (never repeat it); `tolerance_points`                                                                                                                                                                                                                                                                                                                                                                                                      |
| dilution_paths       | **`founder_shares`**, **`team_shares`** and **`unissued_pool_shares`** (`0` for none), `existing_series` and `existing_instruments` (the same `{"shares", "invested", "preference_multiple", "rank", "participation", "cap_multiple"}` objects as waterfall, each with its own `"preference_multiple"` and `"participation"`, and the same `{"kind": "safe", "purchase_amount", "valuation_cap", "discount_percent", "mfn"}` and `{"kind": "note", "principal", "interest_rate_percent", "months_outstanding", "compounding", "stub_rule", "valuation_cap", "discount_percent", "interest_paid_in_cash"}` objects as round; today's note gives `"months_outstanding"` as of today and its `"compounding"`, never `"issue_date"`, `"conversion_date"` or `"day_count"`), converting in each path's first round; **`paths`**: up to 4 `{"name", "rounds", "unconverted_instruments"}`, each round `{"pre_money"` or `"post_money"`, `"investment"`, `"pool_percent"` with `"pool_definition"` (`new_pool_share` or `unissued_pool_target`, never assumed), `"pool_timing"` (`pre_money`, `post_money`; left out: read as pre_money), `"preference"` (`{"standard": true}` only when the founder says standard, else `{"preference_multiple", "participation", "cap_multiple"}`, either with `"rank"`), `"instruments"` (the round's own SAFEs and notes, each note with `"compounding"`), `"months_after_today"`, `"pool_granted_before_round"}`, each unconverted one `{"kind": "safe"` or `"note"`, `"amount"`, `"valuation_cap"`, `"discount_percent"}`; **`exit_values`** (1 to 6, the founder's own); `pool_at_exit` (`as_common`, `left_out`)                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| term_sheet_compare   | **`founder_shares`**, **`team_common_shares`**, **`granted_option_shares`** and **`unissued_pool_shares`** (each `0` for none), `existing_series` (the same `{"shares", "invested", "preference_multiple", "rank", "participation", "cap_multiple"}` objects as waterfall, each with its own `"preference_multiple"` and `"participation"`), `existing_instruments` (the same `{"kind": "safe", "purchase_amount", "valuation_cap", "discount_percent", "mfn"}` and `{"kind": "note", "principal", "interest_rate_percent", "months_outstanding"` or `"issue_date"` and `"conversion_date", "compounding", "stub_rule", "day_count", "valuation_cap", "discount_percent", "interest_paid_in_cash"}` objects as round; a note gives `"compounding"`), converting in every sheet's round; **`sheets`**: 1 to 4 `{"pre_money"` or `"post_money"`, `"investment"`, `"preference"` (`{"standard": true}` only when the sheet says 1x non-participating, else `{"preference_multiple", "participation", "cap_multiple"}`, either with `"rank"`), `"target_pool_percent"` with `"pool_timing"` (`pre_money` or `post_money`, never assumed) and, with granted options, `"target_pool_basis"` (`unissued` or `unissued_and_granted`), `"stated_price_per_share"` (text, as the sheet types it)`}`; **`exit_amounts`** (1 to 6); **`pool_at_exit`** (`as_common` or `left_out`, never assumed); `granted_options_at_exit` (`exercised` or `left_out`, needed with granted options); `reference_sheet`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| founder_split        | **`founders`**: up to 10 `{"role"` (a label, never a name), `"percent"`, `"weight"` or `"shares"` (every founder the same way; percents of the founder stock add up to exactly 100, points are normalised, share counts add up to the founder stock), `"vesting_months", "cliff_months", "start_offset_months"` (negative = vesting began before the split), `"acceleration"` (`none`, `single_trigger` or `double_trigger`), `"acceleration_percent"` (of the unvested shares when it fires), `"fully_vested"}`, numbered in order from 1, no vesting term ever assumed; `founder_shares` or `fully_diluted_shares` (with percents or points; never with share counts); `reserve_percent_of_fully_diluted` or `reserve_shares` (one is required with `fully_diluted_shares`); `as_of_month`; `change_of_control_month`; `departed_founder` with `departure_month` (months from the split, like the other months); `departure_counts_as_trigger` (true or false, the founders' answer; required when the departed founder's double trigger is at or after the change of control, never assumed)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| acquisition_proceeds | **`headline_price`** (the LOI's price, escrow included, read as before the debt comes off: ask whether it is), **`debt_repaid_at_close`**, **`transaction_fees`**, **`escrow_amount`** (each `0` for none), `escrow_months` (a label, 1 to 120), `escrow_allocation` (required with an escrow, never assumed: `contingent_consideration` or `pro_rata_withheld`), `earn_out_max` with `earn_out_basis` (never assumed: `on_top_of_price` or `inside_price`) and the founder's own part as `earn_out_partial_percent` or `earn_out_partial_amount` (never picked), `carve_out_amount` with `carve_out_source` (never assumed: `from_price` or `on_top`), `consideration_form` (`cash`, `stock`, `mixed`), **`founder_shares`**, **`other_common_shares`** (`0` for none), `series`: up to 12 preferred classes, the same `{"shares", "invested", "preference_multiple", "rank", "participation", "cap_multiple"}` objects as waterfall, each stating its own `"preference_multiple"` and `"participation"` (and `"rank"` when two or more), `options`: up to 10 `{"shares", "strike_price"}` lines vested or accelerated at close, `option_treatment` (a label), **`outstanding_safes_and_notes`** (`0`; above 0 is refused)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| option_grant_check   | `valuations`: up to 50 `{"effective_date"` (`YYYY-MM-DD`), `"value_per_share"` (per common share, as the valuation states it, never estimated), `"label"}` (none at all: every grant is flagged); `priced_rounds`: up to 50 `{"closing_date", "label"}`; **`grants`**: up to 200 `{"grant_date", "holder_label"` (a label, never a name), `"shares", "exercise_price"` (for restricted stock, the price paid per share), `"kind"` (`option`, `restricted_stock`, `early_exercised_option`), `"vesting_start"}` (shown, in no figure). Two valuations on one date are refused.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |

Send money, percents and multipliers as JSON strings (`"7"`, `"1.10"`, `"8000000"`): a JSON number with a decimal
point arrives as a binary float and keeps only about 15 digits. Percents are percents (`"7"` is 7%). Share counts,
customer counts (`customers_start`, `customers_lost`, `customers_new`, `customers_new_paid`) and month counts
(`period_months`, `price_period_months`, `from_month`, `lands_month`, `months_to_raise`, `milestones`, `som_years`,
`som_months`, `note_months_to_conversion`, `note_maturity_months`, a hire's `start_month`, `next_round_month`, a
sensitivity row's `segment`, and a cap table holder line's `share_class`) and the counts of a funnel (a stage's
`investors`, `term_sheets_wanted`) are whole numbers, sent as JSON integers, never strings; a string is refused. A cap
table's `founder` and `departed` marks are JSON `true` or `false`.

`fully_diluted_shares` (in `round` and `deal_check`) counts every share before the round, granted options and the
unissued pool included, and leaves SAFEs and notes out: the tool converts them itself. Some cap tables count SAFEs
and notes in their fully diluted total; ask which way the user's does, and pass the tool its own basis. If the
user's total counts them, ask for the total without them, as a bracketed ask,
`[fully diluted shares before the round, SAFEs and notes left out]`; never subtract the SAFE or note shares yourself.

`equity_workbook` exists only when the server was started with `--output-dir DIR`: it takes
`inputs` with its `scenario` tag (`{"scenario": "round", ...}`) and a bare `file_name` ending in `.xlsx` with no control,
format or surrogate character, and writes a new file in DIR; it never overwrites a file. An answer too large for a
workbook cell (a value of 1e300 or more) is refused and no file is made. While saving, the Excel library also writes
and deletes a short-lived file in the system's temporary folder (`TMPDIR` if set), so that folder must be writable.

**Command line** (`equity_calculator`), only when the MCP tools are not in the session (search for them by name first).
The same scenarios as subcommands with flags, for example:

```
equity_calculator investor --equity-percent 7 --outcome-multiplier 1.10
equity_calculator round --fully-diluted-shares 10000000 --pre-money 8000000 --investment 2000000 \
    --target-pool-percent 10 --safe "500000 valuation-cap=5000000" --note "250000 interest-rate-percent=6 months-outstanding=18 discount-percent=20"
equity_calculator vesting --grant-shares 48000 --month 30 --strike-price 0.50 --common-price 2
```

`equity_calculator <scenario> --help` lists every flag. `--json` prints the whole result instead of the report, and
`--xlsx PATH` also writes a formatted Excel workbook. Exit code 1 means the inputs were refused or have no answer
(the message says why); exit code 2 means an argument could not be read.

## Answering

1. Pick the scenario, ask for every required input that is missing, by name, and run it. Never fill a gap with a
   figure the user did not give. When the founder cannot answer now, do not wait for them: go on with what was given
   (a call or step that waits for an input still waits), invent nothing in a gap's place, and list each ask in
   brackets under **Needs from the founder**, the open asks under that name; a live drill waits for the founder.
   A value the tool fills in itself (a 48-month vesting schedule, the pool in the
   pre-money) is named in the answer as the tool's default, with how to change it, never as an assumed figure. For `deal_check`, never assume
   one: the raise, the valuation and its label, the share counts, cash, burn and revenue are the founder's own
   figures, so ask for them. For `runway_plan`, never assume one: the phases, the downside or lean percents, the
   milestones, the months to raise, the landing months and the cash floor are the founder's own figures, so ask for
   them. With no months to raise, run without it and quote the `no_time_to_raise_given` flag (each milestone was
   checked at its own month, with no time to raise after it). For `metrics_check`, every part is the founder's
   own figure for one period: never convert MRR to ARR, a quarter to a year or a percent to a count yourself (the tool
   annualises by `recurring_unit`). Each stated retention or churn figure is checked over `period_months`, so set it
   to the period the document's figure covers (1 for a monthly churn, 12 for an annual NRR), run one call per period
   when the document mixes them, and ask when the period is not stated rather than report a mismatch. When the period
   is longer than a month, ask for the starting customers' own expansion, contraction and churn
   (`cohort_expansion_recurring`, `cohort_contraction_recurring`, `cohort_churned_recurring`), or quote the
   `cohort_rule` row. For the payback benchmark, ask who the company sells to (`customer_segment`: `smb`,
   `mid_market` or `enterprise`); never assume it. A stated CAC is checked as blended CAC. LTV needs `arpa` in
   `recurring_unit`, a margin (the contribution margin when the founder has one, else the gross margin) and a churn
   above zero, each asked for, never assumed; the Rule of 40 takes the founder's own growth and margin percents and
   the margin's basis; the magic number takes two consecutive quarters' revenue (or ending ARR) and the earlier
   quarter's sales and marketing spend. The Rule of 40's and the magic number's parts do not depend on
   `period_months`: send them once, in the call with the document's other figures; when they are the only figures,
   ask for `[the period, in months, the document's figures cover]` rather than picking one. No benchmark is set for
   any of the three. For `market_sizing`,
   never assume a customer count, a price, a take rate or a share: each is the founder's own figure with the founder's
   source, so ask for it; a price is sent with the months it covers, never turned into a year by hand. A SOM is best a
   count of customers the founder plans to win; a SOM given only as a percent runs, with the `som_as_percent_only`
   flag (the SOM rests on a share, not a count of customers to win). A top-down figure is a cross-check: it never
   sets the market size. For `instrument_compare`, never assume a term: today's shares by holder group, the raise,
   option A's pre-money and series terms, option B's cap, discount, interest and months until it converts, every next
   round and every exit are the founder's own figures, so ask for them. Each next round is an alternative for the one
   round after today, worked from today, never after the one before. `{"standard": true}` goes in only when the
   founder says the terms are standard. With no next round (the founder hopes this raise is the only one) the tool runs
   its no-next-round mode (flag `no_next_round_given`, with `note_months_to_conversion` left out): ownership today, the
   note at its maturity and each exit as a sale before any priced round, on the note's own maturity and
   change-of-control terms, which are asked for, never assumed (vc-deal-math's step 7). Lead with the result's
   `summary`, say in words which mode ran (with no next round, that the note never converts at a priced round here),
   show A, B and B - A as the tool gives them for every row that has them, ownership included, and never say which
   option to take. Then give the flags and the assumptions the answer leans on: name each flag by its code with the
   words the tool's What each flag means text gives for it (step 5), and with no such text relay it in vc-deal-math
   step 7's words, which this skill carries under "What each `instrument_compare` flag means"; never say a meaning
   could not be read, and never give one of your own. Quote each assumption by its name (the result's `key`) with its
   source, marking it `unverified` where the result says so. For `pool_plan`, never assume one: the share counts, the
   round, the requested pool, the next round's month and every hire's start month and grant are the founder's own
   figures, so ask for them; with no hire the tool refuses (`no_hiring_plan_given`). Show the plan, the requested pool
   and requested - plan as the tool gives them and never say which pool to accept. For `raise_pipeline`, never assume
   one: the round, the lead's cheque, each commitment and whether it is soft or firm, the pro rata amounts, each stage's
   investors and rate, the term sheets wanted, and the cash, burn and months to raise are the founder's own figures, so
   ask for them; a stage with no rate or a commitment with no kind is refused (`stage_rate_missing`,
   `commitment_kind_missing`), and a benchmark rate goes in only with the founder's source. The expected term sheets are
   an expectation from the founder's rates, never a forecast.
   For `cap_table_check`, never assume a figure: each class's kind and shares, each holder line, the authorised shares,
   the plan's reserve and every SAFE and note are the founder's own, and so is the basis the table's percents are on
   (`stated_percent_basis`): ask which it is rather than guess, as the tool refuses a stated percent without it. A
   conversion preview takes the next round the founder gives (its pre-money and raise), never an assumed price, and the
   founders' path takes the rounds the founder plans: with a preview it starts after it, so pass only the rounds after
   the preview. Never say whether a share was validly issued: the tool flags the questions for the company's lawyer.
   For `dilution_paths`, never assume a term: each round's valuation, pool and pool definition, series terms and
   seniority, each note's compounding, every exit value and `pool_at_exit` (whether the unissued pool left at a sale
   counts as granted and exercised, or is left out) are the founder's own; ask for each pool's timing and for
   `pool_at_exit`, and when the founder does not give one, say the result read it as pre_money or as_common (not
   given). Show every path side by side as the
   tool gives it, with its difference from path 1, and never say which path to take or weight an exit by a chance.
   For `term_sheet_compare`, never rank or sort the sheets: keep the founder's order, show a difference only where the
   tool printed one (against a reference sheet the founder named), and say `amounts_differ` beside the payouts of
   sheets that raise different amounts. Each sheet's valuation and its label, its pool target and timing, its series
   terms, `pool_at_exit` and, with granted options, `granted_options_at_exit` come from the founder, never assumed.
   Never say which sheet to sign.
   For `founder_split`, never assume a figure: each founder's percent, points or share count, the founder stock or
   fully diluted total, the reserve and every vesting term are the founders' own, so ask for them; ask which base a
   reserve percent is on (the field takes a percent of the fully diluted shares only), ask what an acceleration percent
   below 100 is of (the field is read as a percent of the shares still unvested when it fires, never of the whole
   grant), and ask whether a departure counts for a double trigger when the tool refuses for it
   (`departure_trigger_missing`). Show the founders' split and the equal split as the tool gives them and never call
   the equal split a recommendation or say which split is fair.
   For `acquisition_proceeds`, never assume one: the escrow convention, whether the headline counts the earn-out, a
   carve-out's source, each series' terms and rank, and whether the price is before or after the debt are the
   founder's own; never pick or estimate the founder's part of the earn-out, and never say whether to sign.
   For `option_grant_check`, never assume a date or a value: each valuation's date and value per share and each
   grant's date, price and kind come from the founder; never estimate a fair market value, and never say a grant is
   compliant or a round is a material event.
2. Give the headline numbers as the tool prints them (the `rounded` value with its unit, or the exact fraction when
   precision matters). Do not round them again or recompute them, and add, subtract or divide none of them in your own
   text: a figure the result does not print (what is left of a sale, where two exits cross) is not given. A value
   whose unit is `fraction` is a share of the whole: show it as a percent by moving the decimal point of its `rounded`
   value two places to the right, keeping every digit (0.166667 is 16.6667%), as the command line's report does; that
   is notation, not a calculation.
3. Quote the assumptions the result lists. Each has a source; say plainly when it is `unverified` (standard
   arithmetic no cited source fixes, such as every option-pool, note and waterfall convention), and say how to change
   a default when the user's terms differ.
4. A refusal or a tool error is the answer for those inputs: relay the reason and what to change. Never guess a
   number the calculator refused to give.
5. A result's `flags` are codes. An MCP result that raises one is followed by a What each flag means text: each code
   with the words the command line's report prints beside it. Name each flag by its code and quote those words;
   never say a flag's meaning could not be read, and never give one of your own. With the command line, the report
   (run without `--json`) prints the same words beside each code. What a flag means for the founder, and what to do
   about it, is in the table of the skill built on that tool, loading that skill to read it: vc-deal-math for
   `deal_check`, vc-round-sizing for `runway_plan`, vc-metrics-readiness for `metrics_check`, vc-market-sizing for
   `market_sizing`, vc-deal-math's step 7 for `instrument_compare` (its words copied under "What each
   `instrument_compare` flag means", for when that skill cannot be loaded), vc-option-pool-plan for `pool_plan`,
   vc-raise-plan for `raise_pipeline`, vc-cap-table-check for `cap_table_check`, vc-dilution-scenarios for
   `dilution_paths`, vc-term-sheet-compare for `term_sheet_compare`, vc-founder-split for `founder_split`,
   vc-acquisition-loi-review for `acquisition_proceeds`, and vc-option-grant-hygiene for `option_grant_check`. A flag is a question to be ready for, never an error.
6. The calculator works the arithmetic of the terms given. It does not read a term sheet or a cap table file, and it
   is not legal, tax or investment advice: say so when the question needs either.

## What each `instrument_compare` flag means

Read only when the vc-deal-math skill cannot be loaded (the opening line, and Answering, step 1), for a flag the
result gave no words for: an MCP result that raises a flag gives each one's words in its What each flag means text,
and those are quoted first (Answering, step 5). These meanings are vc-deal-math step 7's, copied word for word, so a
copy of this skill installed on its own still has them: name each flag by its code and relay it in these words:

`no_next_round_given` (no next round was given, so the note never converts at a priced round here: the table shows
ownership today, the note at its maturity on its own terms, and each exit as a sale before any priced round);
`cap_below_round_price_now` (the note's cap price is below option A's price today, so at its cap the note buys shares
for less than A's investors pay); `note_converts_at_cap`, `note_converts_at_discount` and `note_converts_at_round_price`
(the price the note took in at least one next round: its cap price, its discount price, or the round price when neither
gave a lower one); `note_interest_converts` (the interest converts too, so the note gets shares for more than the
raise); `note_interest_paid_in_cash` (option B pays the note's interest in cash when it converts, so that cash is in no
payout line, and option A pays none); `maturity_not_given` (no maturity was given: with a next round, what happens if it
comes late is in the note's own terms, not modelled; with none, what the note owes at maturity and whether it is then
repaid or converts are in its own terms, not shown); `converts_after_maturity` (the note matures before it converts, and
what happens at maturity is in the note's own terms, not modelled); `next_round_below_priced_round_price` (a next round
prices below option A's price today, a down round for A's investors, and any anti-dilution in their terms is not
modelled); `priced_round_below_existing_series_price` (option A's price today is below what an existing series paid per
share, a down round for that series, and any anti-dilution in its terms is not modelled; option B prices no round
today); `existing_mfn_safe_beside_note` (with a next round, an existing MFN SAFE converts on the terms given for it
under both options, and whether it may take option B's note's cap or discount is in the SAFE's own terms, not modelled);
`discount_unused_without_round` (the note's discount comes off a priced round's price, so with no next round it changes
no figure); `cap_unused_without_round` (the note's cap sets a price only where the note converts at it, a priced round
or a sale on a converts-at-its-cap term, so with no next round and no such sale worked it changes no figure);
`maturity_conversion_not_given` (a maturity but no conversion term: only what the note owes then is shown, and whether
it converts is in its own terms); `change_of_control_not_given` (no term for a sale before any priced round, so option B
is not worked at the sales); `existing_instruments_outstanding` (with no priced round the existing SAFEs and notes never
convert under option B: they hold no shares there, and option B is not worked at a sale); `exit_after_maturity` (the
sales come after the note matures: what happened at maturity is in its own terms, and option B's sale lines take the
note as still outstanding); `note_paid_below_owed_at_sale` (at one sale or more the note, converted at its cap, is paid
less than it owes then, any interest paid in cash counted, and whether the holder may be repaid instead is in the note's
own terms, not modelled).

## The formulas and their sources

Sources: **PG** is Paul Graham, "The Equity Equation", <https://paulgraham.com/equity.html> (July 2007).
**Altman** is Sam Altman, "Employee Equity", <https://blog.samaltman.com/employee-equity> (April 2014). **YC** is
Y Combinator's post-money SAFE forms (valuation cap, discount, MFN) and their user guide,
<https://www.ycombinator.com/documents>. The **YC seed guide** is Y Combinator, "A guide to seed fundraising",
<https://www.ycombinator.com/library/4A-a-guide-to-seed-fundraising> (no date on the page). **a16z** is "16 Startup
Metrics", <https://a16z.com/16-startup-metrics/> (21 Aug 2015), and "16 More Startup Metrics",
<https://a16z.com/16-more-startup-metrics/> (23 Sep 2015). **Bessemer** is "Scaling to $100 Million",
<https://www.bvp.com/atlas/scaling-to-100-million> (21 Sep 2021). **Sacks** is David Sacks, "The Burn Multiple",
<https://sacks.substack.com/p/the-burn-multiple-51a7e43cb200> (23 Apr 2020). **Skok** is David Skok, "SaaS Metrics
2.0", <https://www.forentrepreneurs.com/saas-metrics-2/> (no date on the page). The **YC pitch guide** is Y Combinator,
"How to Pitch Your Company", <https://www.ycombinator.com/library/4b-how-to-pitch-your-company> (no date on the
page). Everything else is standard arithmetic, labelled `unverified` in the results.

- **Investor (PG).** With n the stake sold and m the outcome multiplier, the holders keep R = (1 - n)·m of the whole
  company before. Accept when R > 1, break even at R = 1, reject below. Break-even multiplier m\* = 1/(1 - n), growth
  g\* = n/(1 - n). From amounts, n = I/(V + I) (unverified).
- **Employee (PG).** A hire who multiplies the outcome by i is worth at most n = (i - 1)/i; i < 1 grants nothing.
  Rule of thumb (PG): the salary's stock cost is annual cost × 1.5 years, its stake is that over the valuation, the
  retail stake is n/(1 + margin), and the offer is retail stake minus the salary's stake, floored at 0 (the floor
  unverified).
- **Option pool (unverified).** With FD every pre-round share, U the unissued pool, V the pre-money, I the investment,
  t the target and r = I/(V + I): with the pool in the pre-money, P = (t·FD - (1 - r)·U)/(1 - r - t) new shares and
  price p = (V - t(V + I))/(FD - U); with it in the post-money, p = V/FD and P = max(0, (t(FD + N) - U)/(1 - t)). The
  investor gets N = I/p shares.
- **SAFEs and notes in a round.** Each converts at the lower of its cap price and its discount price, the greater
  number of shares (YC: "convert into the greater of"). A SAFE's cap price is cap / Company Capitalization, which counts
  every pre-round share and every converting share but not the new pool (YC). The discount price is the round price
  × (1 - discount) (YC). A note's cap is taken over the pre-round shares (unverified). The pre-money buys every
  pre-round and converted share and, with the pool in the pre-money, the new pool (YC user guide example; notes
  unverified). A SAFE with both a cap and a discount takes the lower price (unverified: no current YC form has both).
- **Note interest (unverified).** Yearly compounding by default: P(1 + r/n)^(periods), a part period raised as a
  fractional power (computed to 50 digits and marked approximate); `stub_rule: simple`, `compounding: monthly` or
  `simple` change it. Rounded to the cent, half-even, before it converts.
- **Dilution (PG; the pool term unverified).** After each round, `h_k = h_(k-1)·(1 - n_k - p_k)`, with `n_k` the
  stake the round sells and `p_k` its new pool's share.
- **Vesting (Altman for the schedule).** 48 months with a 12-month cliff by default ("4 years with a 1-year cliff").
  Vested = 0 before the cliff, else G·min(months served, T)/T (monthly steps unverified). Termination forfeits the
  unvested shares; acceleration, exercise cost and intrinsic value = vested × max(0, common - strike) are unverified.
- **Exit waterfall (unverified).** Preferences (multiple × invested) are paid by rank, pro rata within a rank short
  of money; the rest is shared per share among common, converted and participating classes, a capped class stopping
  at its cap; a class converts only when that pays it strictly more. Cents are split by largest remainder, so the
  payouts add up to the exit amount.
- **Deal check (unverified, except post = pre + raise from the YC user guide).** Post-money = V + I; the investor's
  stake is its cap-table row (I/(V + I) with the pool in the pre-money); a holder group keeps its pre-round share ×
  FD/T; effective pre-money = (FD - U) × price; runway = (cash + I) / (gross burn - revenue). A stated figure within
  the tolerance (0.5 points for a percent, 2% for money or months, both inputs) is consistent, and so is a stated
  percent or runway that is the computed figure rounded half away from zero to the places it is written with, past
  the tolerance or not (people write figures rounded to the places they show: a 12-month runway against 12.40 holds,
  "12.0" does not), so send `stated_investor_percent`, `stated_holder_percent` and `stated_runway_months` as text
  with the deck's places; its row says whether it is that rounding, and the post-money and the use-of-funds total
  keep the tolerance alone. `consistent_beyond_rounding` names a figure that holds by the tolerance alone. The
  dilution (25%) and runway (18 months) bands are common benchmarks, not rules: they raise a question, never an error.
- **Runway plan (the YC seed guide for the milestone idea and the runway band; the rest unverified).** Cash above the
  floor runs down by each phase's net burn (gross burn - revenue, flat within a phase); a raise lands whole after
  `lands_month` months. Runway is when that cash first goes below zero (none when revenue covers the burn first); a
  no-raise row is always worked. A milestone is covered when the runway reaches its month plus `months_to_raise`;
  the smallest raise for it is the peak cumulative net burn from the landing month to that target less the cash above
  the floor (never below zero), none when the cash runs out before the money lands. A downside or lean case is its
  own phases or percents of the plan's. Stated runways and use-of-funds totals use deal_check's tolerances, and a
  stated runway that is the computed one rounded half away from zero to the places it is written with also holds, as
  in deal_check ("12" against 12.40 holds, "12.0" does not), so send each `stated_runway_months` as text with the
  founder's places; its row says whether it is that rounding, the use-of-funds total keeps the tolerance alone, and
  `consistent_beyond_rounding` names a runway that holds by the tolerance alone. A runway stated from landing is not
  checked when the cash runs out before the money lands. The 18-month band is the top of the guide's "raising for N months (usually 12-18)": a raise inside
  12 to 18 is within that range, so the flag is a question, never a shortfall or an error. Cash only: valuation and
  ownership stay with deal_check, round and dilution.
- **Metrics check (a16z, Bessemer, Sacks and Skok for the definitions and the three benchmarks; the rest
  unverified).** All flows are for one period. With k = 12 for monthly recurring revenue (1 for annual): ARR at the
  end = k·(S + N + E - C - X), net new ARR = k·(N + E - C - X); the latest month's ARR = 12·(T - one-time - usage),
  its run-rate 12·T (a16z: ARR excludes one-time, services and usage fees). Gross revenue retention (S - C - X)/S, net
  (S + E - C - X)/S, on the starting customers' movements when given, over the period and never annualised (Bessemer
  for the definitions; leaving new customers out is unverified). Gross revenue churn (C + X)/S, net (C + X - E)/S,
  logo churn = customers lost / at the start (a16z). Blended CAC = spend / new customers, paid = spend / paid-channel
  customers (a16z). CAC payback = spend / (new monthly recurring revenue × gross margin) (Bessemer measures it on
  gross margin; the formula is unverified), and on revenue only. Burn multiple = net burn / net new ARR (Sacks, who
  gives no ratio before revenue and says it approaches 0 as burn reaches 0); none is worked at or below zero
  (unverified), and a stated multiple then comes back `not_checked`, which keeps the overall verdict off
  consistent. Concentration = largest customer / period revenue (a16z). LTV = ARPA × the period's units × the
  contribution margin (else the gross margin, flagged) / the churn `ltv_churn_basis` names, with no discounting
  (a16z works LTV on contribution margin; the formula is unverified), and LTV/CAC on blended CAC. The Rule of 40 =
  the founder's revenue growth + profit margin, its basis named; the magic number = 4 × the quarter's revenue
  change / the prior quarter's sales and marketing spend, or the ARR change with no 4 (both common definitions,
  unverified); no benchmark for any of them. Each stated figure uses deal_check's
  tolerances, and a stated percent, months or multiple is also consistent when it is the computed figure rounded half
  away from zero to the places it is written with, past the tolerance or not (people write figures rounded to the
  places they show: 12 months against 12.40 holds, a 2% churn against 2.4% holds and against 2.6% does not), so send
  each as text with the document's places ("12", "12.0", "0.0"); its row says whether it is that rounding, and money
  keeps the tolerance alone. A stated ARR holds within the tolerance of either the movement's ending ARR or the latest
  month's, and `arr_basis` says which it was checked against. A churn with no basis is checked on every basis and
  holds when any does, and a churn below zero only as net revenue churn. Flags name the likely cause of a mismatch, a figure consistent by the
  tolerance alone (`consistent_beyond_rounding`), a movement and latest month that disagree, an LTV on gross margin
  and a Rule of 40 margin with no basis; the payback target by customer segment (Bessemer, set against the revenue-only
  payback as a floor when no margin is given), a burn multiple of 3x or more (Sacks) and one month's net revenue
  churn above 2% (Skok) raise a question, never an error.
- **Market sizing (the YC pitch guide for building the market bottom-up from customers and price and for preferring
  it to top-down; the YC seed guide for TAM as revenue; the rest unverified).** Per segment, annual revenue from one
  customer = price × units × 12 / the months the price covers × take rate; TAM = customers × that, summed; SAM =
  TAM × serviceable percent; SOM = the customers to win (or the serviceable customers × the share to win) × the
  annual revenue from one. The gross spend (before the take rate) is shown apart. A top-down figure's comparable part
  is set beside the bottom-up TAM or SAM, never in its place. With a horizon, the new customers a year are a straight
  line from today's. Stated TAM, SAM and SOM use deal_check's 2% tolerance. A sensitivity row works one field of one
  segment at each value, the rest at base; every total is linear in one field, so the value at which SOM reaches
  the target, and TAM or SAM the first top-down figure, is exact (or met without it, does not move, or out of range).
  Flags (a price period left out, read as yearly; double counting past the population, a bottom-up above the top-down, SAM equal to TAM, no SOM or one given only as
  a percent, a SOM grown from no customers today or below today's customers, no horizon, a SOM below or out of
  reach of the target) raise a question, never an error.

- **Priced round vs a note (the round's and the waterfall's rules above; the comparison's own conventions
  unverified).** Option A prices the raise now with the round code (existing SAFEs and notes converting in it), then
  each next round on A's exact shares. Option B issues no shares now; at each next round its note converts what it
  owes (principal plus interest, to the cent, unless paid in cash) at the lower of its cap price (cap / today's fully
  diluted shares) and discount price, beside the existing SAFEs and notes. Each exit after the next round goes
  through the waterfall on each option's classes, converted shares on their round's series terms with a preference on
  the amount converted. Ownership is shares over the total; payouts are split to the cent within each option; B - A is
  the exact difference rounded once. With a next round the note's maturity is only compared, never modelled; no
  anti-dilution applies. With no next round, the note is worked on its own terms instead: what it owes at the months
  named, at its maturity the repayment (and a conversion only at the founder's valuation or price), and at each sale
  before any priced round its multiple of principal paid first or its conversion at the cap; with no such term, or
  with existing SAFEs or notes outstanding, option B is not worked at that sale and the row says why.
- **Cap table check (Altman for the fully diluted measure; the rest unverified, or a question for the company's
  lawyer).** A class's shares are its stated shares, else its holder lines' sum (with both, complete lines are checked
  against it and partial ones leave the rest in no line); FD is every class added up (preferred one share per share, warrants as exercised, the unissued pool
  included, SAFEs and notes left out until they convert) and O is common plus preferred. Each class and holder line
  holds shares/FD, and stock shares/O. A stated percent is consistent when it is the computed share rounded half away
  from zero to the places it is written with, or within `tolerance_points` (0 by default), so send each as text with
  the table's places; a column of stated percents (the classes', or the table line by line: each class's holder lines
  unless they are a partial list, else its own percent) is consistent when its gap from 100% is at most half a unit in the last place of each percent
  added, plus the tolerance for each. A share count is consistent only when equal. Issued shares are set against
  each class's authorised shares, the options against the plan's reserve and authorised common against FD. The
  departed holders' share is their lines over FD. The conversion preview is the round scenario on FD, the unissued
  pool and the instruments at the founder's next round; the founders' path is their share times each planned round's
  1 - n - p (the dilution scenario), from their share after the preview when one is given (its SAFEs and notes
  converted), else from their share of FD today, converting no SAFE or note. Flags raise questions, some for the
  company's lawyer, never a ruling on legal validity.
- **Dilution paths (the round's and the waterfall's rules above; the paths' own conventions unverified).** Each path
  follows today's cap table through its priced rounds in order, each priced by the round code on every share after
  the round before (today's SAFEs and notes converting in the path's first round), and sells the result at each exit
  value through the waterfall. A SAFE or note no priced round converts is not computed, set at the next priced round.
  Every difference from path 1 is worked on the exact values and rounded once. The package README's "Dilution paths"
  section gives every rule and its source.
- **Priced term sheets compared (the round's and the waterfall's rules above; the comparison's own conventions
  unverified).** Each sheet is the round code on the same cap table (V = post-money - I when the sheet states a
  post-money, as in the YC user guide), with the target pool counting the unissued pool, or the unissued pool and the
  granted options when the founder says so; the effective pre-money is (FD - U) × price, and each exit goes through
  the waterfall with each converted SAFE or note owed its multiple of the amount converted. A stated price is
  consistent when it is the computed price rounded half away from zero to its own places (at least two). Differences are worked only against a reference sheet, on
  the exact values, rounded once, and payouts only between sheets that raise the same amount. The package README's
  "Priced term sheets compared" section gives every rule and its source.
- **Founder split (definitions; the vesting scenario's schedule; the rest unverified).** Each founder's share of the
  founder stock N is their percent over 100, their points over the points in all, or their share count over the counts'
  sum; whole shares come by largest remainder (each founder floor(share × N), the shares left over one each to the
  largest remainders, ties to the founder listed first), so they add up to N. A reserve given as a percent r of the
  fully diluted shares FD is floor(N·r/(1 - r)) beside the founder stock, or floor(FD·r) inside a fully diluted
  target; FD = N + R, and each founder holds whole shares/FD (Altman's fully diluted measure). The equal split is 1/n
  of N for the n founders with a share above 0, exact, an arithmetic baseline. Vesting is the vesting scenario's
  schedule on each founder's own clock; a departed founder keeps what has vested and the rest returns to the company,
  shown held and cancelled. The package README's "Founder split" section gives every rule and its source.

## Limits

A decimal input has at most 28 significant digits and, when nonzero, a size from 1e-15 up to (not including) 1e16. A round
takes at most 50 SAFEs and notes, a dilution at most 20 rounds, a waterfall at most 12 classes, a deal check at
most 50 SAFEs and notes and 20 use-of-funds lines, and a runway plan at most 3 cases of 12 phases, 6 raises (20
use-of-funds lines each), 10 milestones, months up to 600 and 60 months to raise; a metrics check covers one
period of 1 to 36 months; a market size takes at most 8 segments, 3 top-down figures and 6 sensitivity rows of
up to 4 values each; a comparison takes at most 6 existing series, 4 existing SAFEs and notes, 4 next rounds and 6
exits; a pool plan at most 40 hires, each starting within 120 months; a raise pipeline at most 40 commitments, 20 pro
rata amounts and 8 stages of up to 10,000 investors each, and 100 term sheets wanted; a cap table check takes at most 20
classes, 100 holder lines, 50 SAFEs and notes and 20 planned rounds; dilution paths take at most 6 existing series,
4 existing SAFEs and notes, 4 paths of up to 6 rounds (4 SAFEs and notes in each round and 4 unconverted after the
last) and 6 exit values; a term sheet comparison at most 4 sheets, 6 existing series, 4 existing SAFEs and notes and 6
exits; a founder split at most 10 founders, a start offset within 120 months either side and one departure. Anything
past a limit is refused with a message
naming the field.

When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure in
that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs, end the
answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses, the
command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly, and any
playground link it names; the part adds no figure.
