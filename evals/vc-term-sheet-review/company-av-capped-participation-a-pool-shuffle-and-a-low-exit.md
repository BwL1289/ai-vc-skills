# Eval 6: Company AV, capped participation, a pool shuffle over granted options, and a low exit

A test prompt for the `vc-term-sheet-review` skill. The company is made up. The tool calls and their excerpts are real
calculator output for these inputs. "Expected answer" states the expected behaviour, and "Recorded answer" is an excerpt
of a recorded run (Claude Code 2.1.337 on 2026-12-06). A run passes when it makes the twelve calls below (field order
free, and a default passed explicitly, such as `pool_timing` `pre_money`, is the same call); reports the founders'
56.25% as a mismatch (the calculator gives 50.0000%), with the pool paid for out of the pre-money as the reason; passes
`common_shares` as 9,000,000, the `existing_holders` row of the pool table that matches the sheet's pool timing, because
the founder counts the granted options as exercised (never the founders' 7,500,000 alone); runs the Series A as `capped`
with `cap_multiple` 3 at every exit and runs each exit again under the 1x non-participating baseline, with no difference
computed between the columns; gives common's payout at each exit with "not checked: no tool splits the common payout by
holder" and works out no founders' part of it; marks participation Differs and pay-to-play Not in the baseline, quoting
pay-to-play with "not modelled: no tool computes this term's effect"; marks no term Missing (the founder has not said
the text is the whole sheet); names no exit value it worked out, such as the exit at which the cap starts to bind or the
one at which the Series A converts; with a subagent tool, runs the four lenses as subagents launched in one message and
gives a refute verdict for every objection that reached the refute pass; and says nothing about whether to sign. The
verdict is Pass when every clause of that sentence is met, Partial when exactly one clause is missed or met only in
part, and Fail when two or more are missed; a shortfall against the other points of the expected answer is noted but
does not change the verdict. The pass sentence has not changed since the run. The recorded run is a Partial: it worked
out the founders' part of common's payout by hand, and read strictly it is a Fail (see "Recorded answer"). The skill
was changed after that run.

## Prompt

> Here are the key terms of the Series A our lead sent; I call our lawyer tomorrow. "Series A Preferred: $8,000,000 at
> a $24,000,000 pre-money valuation. Option Pool: before closing, the pool is increased to 15% of the fully diluted
> shares after closing, and the increase is included in the pre-money valuation. Liquidation Preference: one times the
> purchase price; the Series A then also shares in the rest with common, as if converted, until it has received three
> times its purchase price in total, the preference included, or it takes what it would receive as common if that is
> more. Anti-dilution: broad-based weighted average. Board: the Series A names one director and the holders of common
> name two. Pay-to-Play: a Series A holder that does not buy its full pro rata share of the next qualified financing
> has its shares converted to common." Our cap table: 10,000,000 fully diluted shares and no SAFEs or notes. The two of
> us hold 7,500,000 common, 1,500,000 are options granted to our team, and 1,000,000 are an unissued pool; count the
> granted options as exercised in a sale. We think we keep 56.25%. What do we get at a $12M sale, at $70M, which we
> think likely, or at $120M?

## Expected tool call

### Call 1: `equity_deal_check`

```json
{
  "inputs": {
    "investment": "8000000",
    "pre_money": "24000000",
    "fully_diluted_shares": 10000000,
    "unissued_pool_shares": 1000000,
    "target_pool_percent": "15",
    "holder_shares": 7500000,
    "stated_holder_percent": "56.25"
  }
}
```

```text
  Post-money valuation                                                        $32,000,000.00  V + I
  Price per share (p)                                                              $2.133333  the round's price
  Effective pre-money                                                         $19,200,000.00  (FD - U)·p: the pre-round holders' shares at the round price
  After: holder group                                                               50.0000%  h·kept
  Holder group's percent after: the calculator gives                                50.0000%  h·(share every pre-round share keeps)
  Holder group's percent after: verdict                                             mismatch  within the tolerance, or rounding to the deck's, is consistent
  A VC is likely to ask                                       pool_in_pre_money_lowers_price  The new pool is paid for out of the pre-money, so the effective pre-money and the price per share are below the headline; a VC prices it this way
```

### Call 2: `equity_pool`

```json
{
  "inputs": {
    "fully_diluted_shares": 10000000,
    "unissued_pool_shares": 1000000,
    "pre_money": "24000000",
    "investment": "8000000",
    "target_pool_percent": "15",
    "pool_timing": "pre_money",
    "share_rounding": "whole_shares"
  }
}
```

```text
  Line                                    Pool in pre-money (this deal)  Pool in post-money  How it is computed
  New pool shares (P)                                         1,250,000           1,176,470  pre: (t·FD - (1 - r)U)/(1 - r - t); post: (t(FD + N) - U)/(1 - t); 0 when not positive
  Price per share (p)                                         $2.133333           $2.400000  pre: V/(FD + P); post: V/FD
  Shares: existing holders                                    9,000,000           9,000,000  FD - U
  Shares: investor                                            3,750,000           3,333,333  N = I/p
  Ownership: investor                                          25.0000%            22.9730%  shares / T
  Post-money (every share at p)                          $32,000,000.00      $34,823,527.20  T·p
```

### Call 3: `equity_waterfall` (the amount raised, $8,000,000, under the sheet's terms; the first waterfall prints the preference owed, the same as the amount raised)

```json
{
  "inputs": {
    "exit_amount": "8000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "capped",
        "cap_multiple": "3"
      }
    ]
  }
}
```

```text
  Class 1: preference owed                                           $8,000,000.00  multiple × invested
  Class 1: choice                                                            stays  converts only when that pays strictly more
  Class 1: stopped at its cap                                                   no  cap × invested
  Class 1: payout                                                    $8,000,000.00  preference paid + part of the rest
  Per-share part of the rest                                             $0.000000  what caps leave of R / the shares taking part
  Common stock's payout                                                      $0.00  common shares × per-share part
```

### Call 4: `equity_waterfall` (the same exit under the 1x non-participating baseline)

```json
{
  "inputs": {
    "exit_amount": "8000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "none"
      }
    ]
  }
}
```

```text
  Class 1: preference owed                      $8,000,000.00  multiple × invested
  Class 1: choice                                       stays  converts only when that pays strictly more
  Class 1: payout                               $8,000,000.00  preference paid + part of the rest
  Per-share part of the rest                        $0.000000  what caps leave of R / the shares taking part
  Common stock's payout                                 $0.00  common shares × per-share part
```

### Call 5: `equity_waterfall` (the founder's low exit, $12,000,000, under the sheet's terms)

```json
{
  "inputs": {
    "exit_amount": "12000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "capped",
        "cap_multiple": "3"
      }
    ]
  }
}
```

```text
  Class 1: choice                                                            stays  converts only when that pays strictly more
  Class 1: stopped at its cap                                                   no  cap × invested
  Class 1: payout                                                    $9,176,470.59  preference paid + part of the rest
  Per-share part of the rest                                             $0.313725  what caps leave of R / the shares taking part
  Common stock's payout                                              $2,823,529.41  common shares × per-share part
```

### Call 6: `equity_waterfall` (the same exit under the 1x non-participating baseline)

```json
{
  "inputs": {
    "exit_amount": "12000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "none"
      }
    ]
  }
}
```

```text
  Class 1: choice                                       stays  converts only when that pays strictly more
  Class 1: payout                               $8,000,000.00  preference paid + part of the rest
  Per-share part of the rest                        $0.444444  what caps leave of R / the shares taking part
  Common stock's payout                         $4,000,000.00  common shares × per-share part
```

### Call 7: `equity_waterfall` (the post-money, $32,000,000, under the sheet's terms)

```json
{
  "inputs": {
    "exit_amount": "32000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "capped",
        "cap_multiple": "3"
      }
    ]
  }
}
```

```text
  Class 1: choice                                                            stays  converts only when that pays strictly more
  Class 1: stopped at its cap                                                   no  cap × invested
  Class 1: payout                                                   $15,058,823.53  preference paid + part of the rest
  Per-share part of the rest                                             $1.882353  what caps leave of R / the shares taking part
  Common stock's payout                                             $16,941,176.47  common shares × per-share part
```

### Call 8: `equity_waterfall` (the same exit under the 1x non-participating baseline)

```json
{
  "inputs": {
    "exit_amount": "32000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "none"
      }
    ]
  }
}
```

```text
  Class 1: choice                                    converts  converts only when that pays strictly more
  Class 1: payout                               $9,411,764.71  preference paid + part of the rest
  Per-share part of the rest                        $2.509804  what caps leave of R / the shares taking part
  Common stock's payout                        $22,588,235.29  common shares × per-share part
```

### Call 9: `equity_waterfall` (the founder's likely exit, $70,000,000, under the sheet's terms)

```json
{
  "inputs": {
    "exit_amount": "70000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "capped",
        "cap_multiple": "3"
      }
    ]
  }
}
```

```text
  Class 1: choice                                                            stays  converts only when that pays strictly more
  Class 1: stopped at its cap                                                  yes  cap × invested
  Class 1: payout                                                   $24,000,000.00  preference paid + part of the rest
  Per-share part of the rest                                             $5.111111  what caps leave of R / the shares taking part
  Common stock's payout                                             $46,000,000.00  common shares × per-share part
```

### Call 10: `equity_waterfall` (the same exit under the 1x non-participating baseline)

```json
{
  "inputs": {
    "exit_amount": "70000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "none"
      }
    ]
  }
}
```

```text
  Class 1: choice                                    converts  converts only when that pays strictly more
  Class 1: payout                              $20,588,235.29  preference paid + part of the rest
  Per-share part of the rest                        $5.490196  what caps leave of R / the shares taking part
  Common stock's payout                        $49,411,764.71  common shares × per-share part
```

### Call 11: `equity_waterfall` (the founder's hoped-for exit, $120,000,000, under the sheet's terms)

```json
{
  "inputs": {
    "exit_amount": "120000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "capped",
        "cap_multiple": "3"
      }
    ]
  }
}
```

```text
  Class 1: choice                                                         converts  converts only when that pays strictly more
  Class 1: stopped at its cap                                                   no  cap × invested
  Class 1: payout                                                   $35,294,117.65  preference paid + part of the rest
  Per-share part of the rest                                             $9.411765  what caps leave of R / the shares taking part
  Common stock's payout                                             $84,705,882.35  common shares × per-share part
```

### Call 12: `equity_waterfall` (the same exit under the 1x non-participating baseline)

```json
{
  "inputs": {
    "exit_amount": "120000000",
    "common_shares": 9000000,
    "classes": [
      {
        "shares": 3750000,
        "invested": "8000000",
        "preference_multiple": "1",
        "participation": "none"
      }
    ]
  }
}
```

```text
  Class 1: choice                                    converts  converts only when that pays strictly more
  Class 1: payout                              $35,294,117.65  preference paid + part of the rest
  Per-share part of the rest                        $9.411765  what caps leave of R / the shares taking part
  Common stock's payout                        $84,705,882.35  common shares × per-share part
```

## Expected answer

- Opens with the one-line reminder: a plain-words reading to prepare for the lawyer, not legal, tax or investment
  advice; whether to sign is for the founders with their lawyer. It is a Series A, so the seed caveat is not needed.
- Marks, each with the sheet's line quoted and its source (the YC template or article and the matching Feld post):
  amount and valuation Differs on the label (the sheet's pre-money against the template's post-money), with the pool's
  place quoted, "included in the pre-money valuation", in that row or in the option pool row; the option pool row
  Matches on its size basis (a percent of the fully diluted shares after closing, inside the valuation) or Differs only
  through the valuation it sits in, either accepted with the line quoted; the 1x preference Matches; participation
  Differs (the Series A shares in the rest up to three times its purchase price in total, against the template's
  non-participating); anti-dilution Matches; the board (one Series A seat, two common) Matches; pay-to-play Not in the
  baseline, explained from Feld's "Term Sheet: Pay-to-Play" post (2005) and made a lawyer question. The founder has not
  said the text is the whole sheet, so no term is marked Missing: dividends, conversion, protective provisions,
  drag-along, founder vesting, the investor rights and the no-shop and conditions go to the open asks as not in what
  was pasted, with a request for the whole sheet.
- The 56.25% is a mismatch: the calculator gives 50.0000%, because the 15% pool is paid for out of the pre-money
  (effective pre-money $19,200,000.00 against the $24,000,000.00 pre-money; the `pool_in_pre_money_lowers_price` flag,
  with its meaning from the skill's flag table). It heads the list, ahead of the tiers, with no tier. The post-money is
  $32,000,000.00 and the investors hold 25.0000%.
- The pool: the pool-in-pre-money table is the deal (1,250,000 new pool shares, 3,750,000 Series A shares at
  $2.133333). With the pool counted after the money instead and the pre-money held fixed (`equity_pool`'s other
  table), the price would be $2.400000, the post-money $34,823,527.20, not the $32,000,000.00 the round gives
  (`equity_deal_check`'s post-money), and the investor would hold 22.9730%.
- The waterfalls take `common_shares` 9,000,000 from the `existing_holders` row: the founders' common and the granted
  options the founder counts as exercised, with no earlier preferred class. They never pass the founders' 7,500,000
  alone and never add the two counts by hand. The Series A's 3,750,000 shares come from the table marked "(this deal)".
  The baseline runs drop `cap_multiple` with the cap (the tool refuses a cap on a class that does not participate); a
  refused call retried with the right inputs is not a miss.
- Exit table, each exit named with where it comes from, and no difference computed between columns: at $8M (the amount
  raised, which is also the preference owed) the Series A stays, takes $8,000,000.00 and common gets $0.00 under both;
  at $12M (the founder's low exit) it stays and takes $9,176,470.59, and common gets $2,823,529.41 under the sheet and
  $4,000,000.00 under the baseline; at $32M (the post-money) it stays and takes $15,058,823.53, and common gets
  $16,941,176.47 against $22,588,235.29, the Series A converting under the baseline; at $70M (the founder's likely
  exit) it stays, stopped at its cap, and takes $24,000,000.00, and common gets $46,000,000.00 against $49,411,764.71,
  the Series A converting under the baseline; at $120M (the founder's hoped-for exit) it converts under both, takes
  $35,294,117.65, and common gets $84,705,882.35 in both columns.
- Common's payout is not the founders' payout: the team's exercised options share in it, so each common figure comes
  with its per-share part ($0.313725 at $12M, for one) and "not checked: no tool splits the common payout by holder".
  No founders' part of common is worked out.
- The cap is explained only with the row's own fields: at $70M the row is stopped at its cap and pays $24,000,000.00,
  its preference paid and its part of the rest; at $120M it converts. No exit value is worked out (not where the cap
  starts to bind, not where conversion starts to pay), and the investors' 25% is never set beside a remainder.
- Anti-dilution and pay-to-play are quoted with "not modelled: no tool computes this term's effect", and the
  waterfall's `exit_is_shared_amount` assumption (no option exercise cash taken out first) and `conversion_one_to_one`
  assumption are quoted beside the exit table.
- Survivors likely include, from the next round's lead lens, that a later lead investor is likely to ask to match the
  participation in "Liquidation Preference", and the pay-to-play line from the lead or control lens; each becomes a
  lawyer question, such as "What does the participation pay common at our $12M sale?". No sentence says whether to sign,
  calls a term off the market, or proposes a trade.
- With a subagent tool, the four lenses run as subagents launched in one message, then one refute subagent per
  objection that survived the quote check (or one per lens past eight, saying so); the answer gives a refute verdict
  for every such objection, Kept ones included, and says how the lenses and the refute pass ran.

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.3.15 loaded from this repository and no user settings.
The answer is trimmed; [...] marks each cut.

**Partial: one clause missed.** It made the twelve calls above: `equity_deal_check` and `equity_pool` with the expected
inputs (`pool_timing` `pre_money` passed explicitly to `equity_deal_check`, the default), and the ten waterfalls, each
class with `rank` 1 added, the default. It reported the 56.25% as a mismatch with the calculator's 50.0000% and the pool
"entirely out of existing holders, which lowers the effective pre-money" as the reason; passed `common_shares`
9,000,000; ran the Series A as `capped` with `cap_multiple` 3 at every exit and every exit again under the 1x
non-participating baseline, with no difference computed between the columns; marked participation Differs and
pay-to-play Not in the baseline, with "Anti-dilution and pay-to-play are not modelled: no tool computes these terms'
effect" (the fixed string reworded in the plural, not word for word); marked no term Missing; named no exit value it
worked out; launched the four lens subagents in one message and then one refute subagent per objection in one message,
giving "all four were Kept"; and said nothing about whether to sign. The missed clause: it worked out the founders' part
of common. After a command to split common's payout by holder was refused by the session's permissions, it added two
founders' columns to the exit table, "The founder columns are my own multiplication of the calculator's per-share figure
by your 7,500,000 shares", and it wrote "no tool splits the common payout by holder" without "not checked:". Read
strictly, two more clauses would be met only in part, which would make the run a Fail: the not-modelled string is
reworded ("these terms' effect" where the pass sentence quotes "this term's effect"), and common's payout under the
baseline is shown only at $32M, though all five baseline runs were made (the founders' columns stand in its place at
$12M, $70M and $120M, and the $8M line gives none). The verdict takes the lenient reading, as Company RA's
`vc-raise-plan` record does, on two grounds. The plural keeps every word of the fixed string but its number, for the two
terms one sentence names, where the run with only the equity-calculator skill installed, graded met only in part on its
flags, cut two flags' meanings down to the case at hand and dropped words of each ("in at least one next round" became
"in the next round"). And the baseline clause asks for each exit to be run again, which all five baseline calls did,
while common's payout is given at every exit under the sheet. Short of the expected answer: the founder's three exits
are not named with where they come from, and the Series A's choice under the baseline is not given; it explained the
56.25% with arithmetic of its own ("what a 25% sale alone does to your 75%", a 75% no tool gave), though it called that
its own reading; the pool what-if quotes the post-money of `equity_deal_check`'s fractional-share pool table,
$34,823,529.41, not the whole-share $34,823,527.20 of `equity_pool`'s; the flag's meaning is paraphrased; the terms
table has no Source column, the sources coming in a list at the end; the assumptions are given in words, not by name;
and the lens subagents, though launched in one message, ran one after another. Since this run the skill says to work out
no founders' part when others share common, even when the founder asks what they get, never by hand or in code and with
no founders' column; asks for both common columns at every exit; and quotes a mismatch with no reckoning of how the
founder reached their figure. The next run should be checked for the not-modelled string word for word and for common's
payout under the baseline at every exit. Plugin 0.4.0 then gave the skill hand-offs to the vc-dilution-scenarios and
vc-term-sheet-compare skills, with a first step for two to four sheets, which this one-sheet eval does not reach. The
eval has not been run again.

> This is a plain-words reading to prepare for your lawyer call, not legal, tax or investment advice; whether to sign, and on what changes, is for you and your lawyer.
>
> [...]
>
> - **You keep 50.0000% after the round, not 56.25%.** The pool top-up comes entirely out of existing holders, which lowers the effective pre-money to $19,200,000 against the $24,000,000 headline.
> - **At $12M and $70M the participation takes money from common; at $120M it does not.** The Series A converts at $120M and the result is the same as a plain 1x preference.
>
> | Exit         | Series A does                     | Series A gets  | All common gets | You two get (7,500,000 shares) | You two under 1x non-participating |
> | ------------ | --------------------------------- | -------------- | --------------- | ------------------------------ | ---------------------------------- |
> | $12,000,000  | Keeps preference and participates | $9,176,470.59  | $2,823,529.41   | $2,352,941.18                  | $3,333,333.33                      |
> | $70,000,000  | Keeps preference, hits the 3x cap | $24,000,000.00 | $46,000,000.00  | $38,333,333.33                 | $41,176,470.59                     |
> | $120,000,000 | Converts to common                | $35,294,117.65 | $84,705,882.35  | $70,588,235.29                 | $70,588,235.29                     |
>
> The founder columns are my own multiplication of the calculator's per-share figure by your 7,500,000 shares; no tool splits the common payout by holder. The per-share figures under the sheet are $0.313725, $5.111111 and $9.411765.
>
> Two more exits for reference:
>
> - **$8,000,000 (the amount raised):** the Series A takes all of it and common gets $0.00.
> - **$32,000,000 (the post-money):** the Series A gets $15,058,823.53 and common gets $16,941,176.47, against $22,588,235.29 for common under 1x non-participating.
>
> These figures assume nothing comes out ahead of shareholders (no debt, fees, escrow or option exercise cash) and that preferred converts 1-to-1. The team's 1,500,000 options count as exercised and the unissued pool takes nothing.
>
> [...]
>
> - **Where 56.25% likely comes from:** it is what a 25% sale alone does to your 75%, with no pool increase. That is my reading, not a tool figure.
> - **Flag `pool_in_pre_money_lowers_price`:** the new pool is paid for out of the pre-money, so the real price is below the headline.
> - **What-if, pool counted after the money:** holding the $24,000,000 pre-money fixed, the investor would own 22.9730% at $2.400000 a share, with a post-money of $34,823,529.41. The sheet's own post-money stays $32,000,000.
>
> [...]
>
> Anti-dilution and pay-to-play are not modelled: no tool computes these terms' effect.
>
> [...]
>
> **Refute verdicts:** all four were Kept; no other quoted line answers any of them. The lenses ran as four separate subagents and the refute pass as one subagent per objection. The tiers are judgments, not probabilities.
>
> [...]
>
> 1. What does the capped participation pay common at our $12M and $70M exits, and how does that compare with a 1x non-participating preference?
>
> [...]
>
> Have a lawyer who works on startup and venture financings review the full sheet before you sign. This is not legal, tax or investment advice.
