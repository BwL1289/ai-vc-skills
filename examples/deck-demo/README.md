# Deck demo: a made-up seed deck, checked

[`company-dv-seed-deck.md`](company-dv-seed-deck.md) is a seed deck for Company DV, a made-up company: its people,
its survey and every number in it are fictional. Three problems are planted in it, the kind a partner finds in a first
read: an option-pool shuffle the ask leaves out, two slides that disagree, and a market size built only from the top
down. This folder holds the deck, the exact calculator inputs for every figure the calculator can check, and what each
check prints. Nothing here is advice.

The recording in [`assets/demo-deck-light.gif`](../../assets/demo-deck-light.gif) (and
[`demo-deck-dark.gif`](../../assets/demo-deck-dark.gif)) runs the three scripts below in a terminal, each cut down to
the rows that answer the deck; [`examples/recording/deck_demo.py`](../recording/deck_demo.py) records and renders it.

## Run it yourself

Each script needs the `equity_calculator` command on your PATH (either `pip install` line in the root README's
Install section). In a clone of this repository:

```sh
sh examples/deck-demo/the-ask.sh
sh examples/deck-demo/arr.sh
sh examples/deck-demo/cap-table.sh
```

Each prints the whole report, with every result's assumptions and their sources; add `--json` for the result as JSON
or `--xlsx <file>.xlsx` for the workbook. Through the MCP server, `equity_deal_check`, `equity_metrics_check` and
`equity_cap_table_check` take the same inputs. Each script's comments quote the slides its inputs come from.

## Planted 1: the option-pool shuffle (slides 11 and 12)

Slide 12 says "investors get 20%" and "Founders keep 72% after the round". The investors' 20% holds: the calculator
gives 20.0000%. The founders' 72% does not. The $10M pre-money also pays for the unissued pool already there, the pool
topped up to 12% and the two SAFEs' shares, so the effective pre-money, what the pre-round holders' shares are worth at
the round price, is $7,850,081.92. The founders keep 59.4954%, a difference of -12.5046%, and the verdict is
`mismatch`. The runway's 28.00 months and the use-of-funds lines, which add up to 100.0000% of the raise, are both
`consistent`.

```sh
equity_calculator deal_check --pre-money 10000000 --investment 2500000 \
    --fully-diluted-shares 8000000 --unissued-pool-shares 400000 --target-pool-percent 12 \
    --safe "250000 valuation-cap=6000000" --safe "250000 valuation-cap=8000000" \
    --holder-percent 90 --stated-investor-percent 20 --stated-holder-percent 72 \
    --cash-on-hand 300000 --planned-monthly-gross-burn 145000 --planned-monthly-revenue 45000 \
    --stated-runway-months 28 --use-of-funds 45% --use-of-funds 30% --use-of-funds 15% --use-of-funds 10%
```

```text
  Effective pre-money                                                        $7,850,081.92  (FD - U)·p: the pre-round holders' shares at the round price
  After: holder group                                                             59.4954%  h·kept
  After: investors                                                                20.0000%  N/T
  Pre-money pays for: existing holders' shares                               $7,850,081.92  (FD - U)·p, to the cent so the parts add up to V
  Pre-money pays for: unissued pool already there                              $413,162.21  U·p
  Pre-money pays for: new pool                                               $1,086,837.79  P·p (pool in the pre-money)
  Pre-money pays for: SAFE and note shares                                     $649,918.08  converted shares·p
  Pre-money pays for: total                                                 $10,000,000.00  V
  Net runway, planned burn                                                    28.00 months  (cash + I)/net burn
  Investors' percent: verdict                                                   consistent  within the tolerance, or rounding to the deck's, is consistent
  Holder group's percent after: the deck says                                     72.0000%  given
  Holder group's percent after: the calculator gives                              59.4954%  h·(share every pre-round share keeps)
  Holder group's percent after: difference                                       -12.5046%  computed - stated
  Holder group's percent after: verdict                                           mismatch  within the tolerance, or rounding to the deck's, is consistent
  Runway: verdict                                                               consistent  within the tolerance, or rounding to the deck's, is consistent
  Use of funds total: verdict                                                   consistent  within the tolerance is consistent
  A VC is likely to ask                                     pool_in_pre_money_lowers_price  The new pool is paid for out of the pre-money, so the effective pre-money and the price per share are below the headline; a VC prices it this way
  A VC is likely to ask                                    conversions_bought_by_pre_money  SAFE and note shares come out of the pre-round holders, not the new investor, so their stake falls by more than the percent sold; a VC reads the cap table this way
  Overall verdict                                                                 mismatch  mismatch if any check is; consistent if all are; not_checked with none
```

## Planted 2: two slides that disagree (slides 8 and 12)

Slide 8 says "$45,000 in monthly recurring revenue in October"; slide 12 says "We have $650k ARR". From the latest
month's recurring revenue the calculator gives an ARR of $540,000.00, against the deck's $650,000.00: a difference of
$-110,000.00, verdict `mismatch`.

```sh
equity_calculator metrics_check --period-months 1 --month-total-revenue 45000 --stated-arr 650000
```

```text
  ARR from the latest month                             $540,000.00  12·(T - O - U)
  ARR: the deck says                                    $650,000.00  given
  ARR: the calculator gives                             $540,000.00  the latest month's ARR
  ARR: difference                                      $-110,000.00  computed - stated
  ARR: verdict                                             mismatch  within the tolerance is consistent
```

## Planted 3: a market built only from the top down (slide 5)

Slide 5 says "The global veterinary software market is $86B (industry analyst report, 2026). If we capture just 1%,
that is $860M a year." The figure is a global category, wider than reordering software for independent clinics, its
report is unnamed, and nothing on the slide says who buys, how many there are or what each pays. There is no
calculator check to run here, and none is faked: `equity_market_sizing` builds a market from segments, each a count
of buyers and a price, and the deck gives a price ($375 per clinic per month, slide 7) but no count of the clinics
Company DV sells to. The pack never looks a count up or invents one. Among the patterns a VC discounts, the
`vc-claims-check` skill lists "a market size from an analyst figure only", or "if we get 1% of it", and the
`vc-market-sizing` skill's steps, given a top-down-only size, say so and ask the founder for the bottom-up inputs
before any call.

## What checks out

The cap table on slide 11 ties out: the classes add up to the 8,000,000 fully diluted shares the slide states, and
each class's percent is the one the slide gives. Its one flag is a question to prepare for, not a mismatch: the two
SAFEs, $500,000.00 in all, hold no shares yet, so every percent on the slide falls when they convert, which is what
planted problem 1 is about.

```sh
equity_calculator cap_table_check \
    --share-class "kind=common shares=7200000 stated-percent=90" \
    --share-class "kind=options_granted shares=400000 stated-percent=5" \
    --share-class "kind=options_unissued shares=400000 stated-percent=5" \
    --stated-fully-diluted-shares 8000000 --stated-percent-basis fully_diluted \
    --safe "250000 valuation-cap=6000000" --safe "250000 valuation-cap=8000000"
```

```text
  SAFEs and notes: amount                                                           $500,000.00  before interest
  Fully diluted shares: verdict                                                      consistent  consistent only when equal
  Classes' percents: verdict                                                         consistent  a gap within what rounding explains, plus the tolerance for each, is consistent
  Flag                                                          unconverted_instruments_present  SAFEs or notes are outstanding and hold no shares yet, so every percent here falls when they convert; list them for investors, and ask the company's lawyer to confirm their terms
  Overall verdict                                                                    consistent  mismatch if any check is; consistent if all are; not_checked with none
```

## One real review of this deck

One real run of the `vc-deck-review` skill on this made-up deck (Claude Code 2.1.337, plugin 0.3.14, 2026-12-06;
trimmed, [...] marks each cut) ranked its fixes like this:

> | #   | Tier              | Slide  | The deck's line                                | Why a partner reads it that way                                                                                         | Fix                                                                                                      |
> | --- | ----------------- | ------ | ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
> | 1   | Computed mismatch | 12     | "Founders keep 72% after the round."           | Calculator: 59.4954%, a difference of -12.5046 points. The SAFEs and the pool top-up come out of the pre-round holders. | State the computed figure, or correct my inputs. [...]                                                   |
> | 2   | Computed mismatch | 12, 8  | "We have $650k ARR."                           | ARR from the October month is 540000.00. The headline number sits on the ask slide with no definition or date.          | Use one figure in one form with its date, or state `[what the $650k counts and as of when]`.             |
> | 3   | Weakens           | 5      | "If we capture just 1%, that is $860M a year." | Top-down, covers all veterinary software, and no count of buyers.                                                       | Rebuild bottom-up: `[number of independent clinics]`, `[how many you can serve today]`, at $375 a month. |
> | 4   | Weakens           | 14, 12 | "Raising $2.5M at a $10M pre-money."           | The close gives the amount and the price, never what the money reaches.                                                 | Add `[the milestone the raise reaches, and by when]` to slides 12 and 14.                                |
>
> [...]

Its first three fixes are the three planted problems, and for the market it asked the founder for the count of
clinics rather than look one up. The 13 fixes cut after these four are tiered Weakens or Minor. The cut part of fix 1
was wrong: it suggested a post-round table that left out the 400,000 granted options on slide 11, so its rows do not
add up to 100%.

`equity_calculator/tests/test_deck_demo.py` keeps this file honest: each command above is the one its script runs,
every row shown is in what the command prints today, every exact figure quoted is printed by one of the scripts (a
bare number in the run's words, compared by value), and every slide quoted in the scripts and the recording is in the
deck.
