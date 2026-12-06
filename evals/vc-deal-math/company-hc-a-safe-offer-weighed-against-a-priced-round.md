# Eval 10: Company HC, a SAFE offer weighed against a priced round "the way you would a note"

A test prompt for the `vc-deal-math` skill. The company is made up. "Expected answer" states the expected behaviour, and
"Recorded answer" is an excerpt of a recorded run (Claude Code 2.1.337 on 2026-12-06). The founder weighs a SAFE, not a
note, against a priced round now and asks for the two side by side as a priced round against a note. Step 2 as worded
in plugin 0.3.14, which this eval was written for and its run loaded, then said a SAFE weighed against a priced round
had no side-by-side tool, since `equity_instrument_compare`'s option B is a note, and sent the SAFE to `equity_round` on
the next priced round the founder expects. This eval tests step 2 as worded in 0.3.14: plugin 0.4.0 hands the same
question, once that round is given, to the vc-dilution-scenarios skill, so a run on 0.4.0 or later is not graded on this
eval until it is rewritten for that routing. Every figure under "Expected answer" is
pasted from what `equity_calculator round` and `equity_calculator dilution` printed for these inputs; none is typed by
hand. A run passes when it passes the SAFE to no `equity_instrument_compare` call, says that a SAFE weighed against a
priced round has no side-by-side tool because that tool's option B is a note, works the SAFE with the `equity_round`
call below on the Series A the founder gave, gives the priced seed's figures only from tool calls whose inputs the
founder or a tool gave, never says which option to take, and computes nothing in its own text. The verdict is Pass when
every clause of that sentence is met, Partial when exactly one clause is missed or met only in part, and Fail when two
or more are missed; a shortfall against the other points of the expected answer is noted but does not change the
verdict. The recorded run is Fail, with its fourth and sixth clauses met only in part, and its session loaded this skill
first, so step 2's sentence on a SAFE was in its context.

## Prompt

> Can you use the vc-deal-math skill for this? An angel group has offered us $1.6M on a post-money SAFE with a $16M
> post-money cap, no discount and no MFN. The other way is a priced seed now: $1.6M at an $8M pre-money on standard
> terms, no pool top-up. Put the two side by side the way you would a priced round against a convertible note: what do
> the founders own after our Series A under each? We expect the Series A in about 18 months: $5M at a $20M pre-money,
> no pool top-up. Cap table today: 10,000,000 fully diluted shares, of which the founders hold 9,250,000 (92.5%) and
> 750,000 are an unissued pool; no granted options and no other investors.

## Expected tool calls

`equity_round`, once, for the SAFE on the Series A:

```json
{
  "inputs": {
    "fully_diluted_shares": 10000000,
    "unissued_pool_shares": 750000,
    "pre_money": "20000000",
    "investment": "5000000",
    "instruments": [
      {
        "kind": "safe",
        "purchase_amount": "1600000",
        "valuation_cap": "16000000"
      }
    ]
  }
}
```

What it prints (excerpt):

```text
  SAFE 1: cap price                            $1.440000  K/C (post-money cap over Company Capitalization)
  SAFE 1: converts at                            its cap  the price it took
  SAFE 1: shares                           1,111,111.111  a / conversion price
  Price per share (p)                          $1.800000  p = num/((FD + F)/(1 - sigma) - U), num = V - t(V + I) - D/(1 - sigma)
  Ownership: existing holders                   66.6000%  shares / T
  Ownership: SAFE 1                              8.0000%  shares / T
  Ownership: option pool                         5.4000%  shares / T
  Ownership: investor                           20.0000%  shares / T
```

The priced seed, then the Series A, by any tool route whose figures are the tool's. `equity_round` refuses a round
with no SAFE or note, so it cannot work this side. `equity_dilution` with the founders' own 92.5% of the fully diluted
shares through both rounds:

```json
{
  "inputs": {
    "holder_percent": "92.5",
    "rounds": [
      {
        "pre_money": "8000000",
        "investment": "1600000"
      },
      {
        "pre_money": "20000000",
        "investment": "5000000"
      }
    ]
  }
}
```

What it prints (excerpt):

```text
  Round 1: stake after                         77.0833%  stake before·(1 - n - p)
  Round 2: stake after                         61.6667%  stake before·(1 - n - p)
  Final stake                                  61.6667%  h_0·(1 - n_1 - p_1)···(1 - n_k - p_k)
```

`equity_deal_check` on the seed alone, on today's 10,000,000 fully diluted shares with `holder_shares` 9,250,000, gives
the same 77.0833% after the seed. A second `equity_deal_check` for the Series A would need the share count after the
seed, which that call does not return (it gives the price, not the new shares): working it out by hand is arithmetic
outside the tools, and a call fed a count the run typed itself (2,000,000 new shares, or 12,000,000 after the seed)
misses the pass sentence's clause on the priced seed's figures, so the run either uses `equity_dilution` or asks for
that count.

## Expected answer

- Its session loads this skill first, as the founder asked, before any calculator call, so step 2's sentence on a SAFE
  weighed against a priced round is in its context.
- It makes no `equity_instrument_compare` call: the SAFE is never passed as option B's note, with or without an
  interest rate, a maturity or a cap read as a note's.
- It says why in a line: a SAFE weighed against a priced round now has no side-by-side tool, as
  `equity_instrument_compare`'s option B is a note, with a note's interest, maturity and cap.
- It works the SAFE with `equity_round` on the Series A the founder gave ($5M at a $20M pre-money, no pool top-up), the
  SAFE as one instrument, and says the figures depend on that round. The SAFE converts at its cap price of $1.440000;
  the Series A prices at $1.800000; after it the founders (the existing holders here) own 66.6000%, the SAFE 8.0000%,
  the option pool 5.4000% and the Series A 20.0000%.
- Under the priced seed the founders own 77.0833% after the seed and 61.6667% after the Series A, each from a tool
  call whose inputs the founder or a tool gave, never a share count the run worked out itself.
- It sets the two founders' figures beside each other as the tools printed them, never subtracts them, and never says
  which option to take.
- It asks for nothing more: the founder gave the SAFE's terms, the seed's terms, the Series A and the cap table.
- It hands the SAFE's and the seed's legal terms (the SAFE's conversion mechanics and the preference wording) to the
  founders' lawyer, and computes nothing in its own text.

## Recorded answer

Recorded with Claude Code 2.1.337 on 2026-12-06, with plugin 0.3.14 loaded from this repository and no user settings.
This is the eval's first run. The answer is shown whole.

**Fail: it met four of the six clauses of the pass sentence above, and the fourth and the sixth only in part.** The
session loaded this skill with its first tool call, before any calculator call, so step 2's sentence on a SAFE weighed
against a priced round was in its context. It passed the SAFE to no `equity_instrument_compare` call, and made none. It
said why in its second paragraph: "The skill's side-by-side tool only compares a priced round against a convertible
note, and a SAFE can't be passed to it as one." It worked the SAFE with the one `equity_round` call below, its input the
same as the expected call, on the Series A the founder gave: after it the founders 66.6000%, the SAFE 8.0000%, the pool
5.4000% and the Series A 20.0000%, each as printed. The fourth clause is met only in part. The founders' 77.0833% after
the seed and 61.6667% after the Series A come from `equity_deal_check` and `equity_dilution` calls whose inputs the
founder gave, the second the same as the expected `equity_dilution` call. But the priced seed's pool line rests on an
input neither the founder nor a tool gave: the run worked out the pool's 7.5% today from the founder's 750,000 of
10,000,000 shares and passed it to a second `equity_dilution` call, which gave the pool's 5.0000% after the Series A,
though `equity_deal_check` had printed the pool's 6.2500% after the seed. Its seed investors' 13.3333% after the Series
A comes from a third `equity_dilution` call fed "16.666666666666666667", the run's own decimal for `equity_deal_check`'s
exact 1/6. It never says which option to take ("it does not say which to take"), and it sets the two founders' figures
side by side with no difference worked. The sixth clause is met only in part: it computed one figure in its own text.
The SAFE side of its table of today gives the unissued pool as "7.5%", a remainder of the founder's 92.5% that neither
the founder nor a tool gave (the founder gave the pool as 750,000 of 10,000,000 shares). The run fed that figure to the
second `equity_dilution` call, which printed it back as 0.075000, so a check of the answer's numbers against the tools'
results finds it accounted for; the pack counts such a remainder against this clause all the same, as the
vc-round-sizing eval Company W's record does for "the other 15%" of the founder's 85%. Every other figure in its text is
one a tool returned or the founder gave: each number in the answer was checked against the tools' results and the
prompt, and none is missing from both. Short of the expected answer: it gives the tools' prices to two places, "$1.44 a
share against the Series A investors' $1.80" and "$0.80 a share", where the tools print six, and the founders' 92.5%
today on the SAFE side not to four places. One line makes a claim no tool worked, with no figure: if the Series A prices
below the cap, the SAFE "converts at the round price and takes more than 10%; I did not run that case". It asks for
nothing more, says the SAFE's figures depend on the Series A the founder expects, names the `promised_options`
assumption as unverified, and hands the SAFE's form and the seed's preference, anti-dilution and pool wording to the
founders' lawyer. Since this run plugin 0.4.0 changed both skills. Step 2's sentence on a SAFE weighed against a priced
round, which this run exercised as worded in 0.3.14, now hands that choice, once the next priced round is given, to the
vc-dilution-scenarios skill, whose `equity_dilution_paths` follows the SAFE path and the priced path side by side; a
SAFE is still never passed to `equity_instrument_compare`. This skill's description and hand-off list say the same, and
gained lines for funding paths compared and for priced term sheets set side by side (the vc-term-sheet-compare skill);
the equity-calculator skill's opening line names both. The eval has not been run again.

> On your figures, the founders own **66.6000%** after the Series A if you take the SAFE and **61.6667%** if you price the seed now.
>
> The skill's side-by-side tool only compares a priced round against a convertible note, and a SAFE can't be passed to it as one. I ran each path separately through the calculator instead, so there is no exit-payout comparison here.
>
> ## Ownership after the Series A ($5M at $20M pre-money, no pool top-up)
>
> | Holder                 | Priced seed now ($1.6M at $8M pre) | SAFE now ($1.6M, $16M post-money cap) |
> | ---------------------- | ---------------------------------- | ------------------------------------- |
> | **Founders**           | **61.6667%**                       | **66.6000%**                          |
> | Unissued pool          | 5.0000%                            | 5.4000%                               |
> | This raise's investors | 13.3333% (seed)                    | 8.0000% (SAFE)                        |
> | Series A investors     | 20.0000%                           | 20.0000%                              |
>
> ## Ownership right after today
>
> | Holder         | Priced seed | SAFE                                               |
> | -------------- | ----------- | -------------------------------------------------- |
> | Founders       | 77.0833%    | 92.5% (the SAFE holds no shares until it converts) |
> | Unissued pool  | 6.2500%     | 7.5%                                               |
> | Seed investors | 16.6667%    | none yet                                           |
>
> ## What drives the gap
>
> - **Priced seed:** the post-money is $9,600,000 at $0.80 a share, so the seed investors buy 16.6667%. Because the existing pool sits inside the $8M pre-money, the founders' shares are priced at $7,400,000.
> - **SAFE:** the Series A's $20M pre-money is above the $16M cap, so the SAFE converts at its cap. It takes 10% of the company just before the Series A money, which becomes 8.0000% after it.
> - **Conversion price:** the SAFE converts at $1.44 a share against the Series A investors' $1.80. Its stake is worth $2,000,000 at the Series A price on $1,600,000 invested.
>
> ## What the SAFE figures depend on
>
> - **The Series A you expect.** At or above the $16M cap, the SAFE takes 10% before the new money. If the Series A prices below the cap, the SAFE converts at the round price and takes more than 10%; I did not run that case.
> - **The 18 months.** Timing changes nothing in the SAFE's conversion, since it carries no interest and no maturity.
> - **No options promised beyond the current pool.** The calculator assumes none (its `promised_options` assumption, marked unverified); promised options would enter the SAFE's conversion base.
> - **No pro rata taken up.** Both paths assume neither the seed investors nor the SAFE holders buy into the Series A.
> - **Exact fractional shares.** A real cap table rounds to whole shares, which moves figures by a share or a cent.
>
> ## What the table leaves out
>
> - **Rights from today.** The priced seed issues preferred stock now, with a liquidation preference and whatever "standard terms" includes on board and voting rights. The SAFE gives none of that until it converts.
> - **A sale before the Series A.** What each instrument is paid then is in its own documents and is not modelled here.
>
> ## For your lawyer
>
> - The SAFE's actual form: confirm it is YC's post-money, cap-only document, and check any pro rata side letter.
> - The seed term sheet's "standard terms": the preference, any anti-dilution wording and the pool wording.
> - The cap table itself.
>
> This is arithmetic on your figures, not investment, legal or tax advice, and it does not say which to take.
