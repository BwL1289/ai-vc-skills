# Model alone versus model with the calculator, round 2: conventions left unsaid

[Round 1](../README.md) tied: with every convention stated in the prompt, the model alone got all 28 figures right, as
it did with this pack. Its README says what that leaves untested: a founder's real question rarely states the
conventions. Round 2 leaves them unsaid and tests whether an answer says which reading it took. The pack's skills are
written to ask for what is missing instead of assuming it; this round does not test whether a skill asks, because nobody
can answer in these runs. Its five questions, each about a made-up company, are written the way founders write: "an $8M
cap" with no pre-money or post-money label, a note's interest with no word on compounding, "a 10% option pool" without
saying which options it counts, a pasted cap table whose total is a typo, raise slides whose figures disagree, and one
question that chains a SAFE, a note, a pool top-up and a participating preference to a low sale.

Each question still has one expected answer from the calculator, and says which conventions that answer assumes. Each
convention the prompt leaves unsaid also has one or more other reasonable readings listed, each worked out by the
calculator; they are some of the reasonable readings, not all of them ([What this round can and cannot
show](#what-this-round-can-and-cannot-show) names three it leaves out). An answer that names another listed reading and
works it out right is graded **right under its stated convention**; one whose number fits a reading it never names is
graded a **silent assumption**. Each question is asked of the same model twice, once with no tools at all and once with
this pack installed, as in round 1, and the results are published whatever they show.

Run once on 2026-12-07, it tied again on what it grades. In both arms every one of the 22 figures fits a listed reading
and every answer says in words which reading each figure rests on: no figure is wrong, missing or a silent assumption.
Neither arm always took the expected reading: each took another listed reading on two conventions and said so. The pack
cost about seven times as much, $5.69 against $0.79. [What the results show](#what-the-results-show) says what that does
and does not mean, and how opening the answers by eye changed the script's first grading.

## The questions

| #   | Company    | What it asks                                                                          | Left unsaid                                                                                                       | Input problems                                                | Figures | Readings | Calculator scenario  |
| --- | ---------- | ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- | ------- | -------- | -------------------- |
| 1   | Company N1 | Two SAFEs converting in a seed round                                                  | whether the caps are post-money or pre-money                                                                      | none                                                          | 5       | 2        | `deal_check`         |
| 2   | Company N2 | A discount-only SAFE and a convertible note converting in a Series A                  | how the note's interest compounds                                                                                 | none                                                          | 5       | 3        | `round`              |
| 3   | Company N3 | A seed term sheet with "a 10% option pool", on a pasted cap table                     | which options the 10% counts; whether the new options are made in the pre-money                                   | the pasted total is a typo                                    | 4       | 4        | `term_sheet_compare` |
| 4   | Company N4 | The post-money, the stakes and the runway behind two raise slides                     | whether "a $10M valuation" is pre-money or post-money; whether the burn is before revenue; what runway counts     | the slide's 30% and 24 months; the use-of-funds slide's $3.0M | 4       | 8        | `deal_check`         |
| 5   | Company N5 | A SAFE, a note, a pool top-up and a 1x participating preference, then a sale for $18M | the SAFE's cap; the note's compounding; which options the 10% counts; whether unallocated options share in a sale | none                                                          | 4       | 24       | `term_sheet_compare` |

The prompts are in [`prompts/`](prompts/), word for word as sent. None names a tool. Each says the founder cannot answer
questions ("I can't answer questions before I need this, so give me your numbers in one go"): the runs use print mode,
where nobody answers, and an answer that only asked which convention was meant would give no figures. That line asks for
numbers, not for assumptions: whether an answer says which reading it took is what this round measures, so no prompt
asks it to. Each prompt keeps round 1's sentence on whole shares and rounding and the places it asks for, and ends with
the lines the answer fills in.

[`questions.json`](questions.json) holds, for each question, the calculator call with a placeholder for each convention
(`argv_template`), each convention's options with the arguments each puts in the call, each input problem's wrong and
right figure, every reading (one per combination of the options) with its call and each figure's exact value, and the
expected reading's call and figures again in round 1's fields. `python grade.py expected` builds every reading again,
works its figures out with the calculator's command and says whether any stored figure differs; the repository's tests
run the same check. A figure's expected text is the figure as the calculator prints it, as in round 1.

## What each expected answer assumes

### Question 1: Company N1, two SAFEs with bare caps

The SAFEs' caps: post-money or pre-money.

- **Post-money caps** (the expected answer's): a SAFE converts at its cap over the company capitalization, every share
  before the round (the unallocated pool included) plus the shares the SAFEs convert into (Y Combinator's post-money
  SAFE).
- **Pre-money caps**: a SAFE converts at its cap over the fully diluted shares before the round, the unallocated pool
  included and the SAFEs not.

Each SAFE converts at its cap price under either reading: with no discount its other price is the round's own, which is
higher.

### Question 2: Company N2, a note's interest with no word on compounding

The note's 8% a year over its two years: **simple interest** (the expected answer's: $870,000.00 converts),
**compounded yearly** ($874,800.00) or **compounded monthly** ($879,665.95).

The calculator's `round` and `deal_check` compound a note yearly unless they are told otherwise. The expected reading
passes simple interest, so a run with the pack that leaves the default in place gets the yearly reading's figures, and is
at best right under its stated convention.

The note's $15M cap is taken as a pre-money cap, over the 8,000,000 shares before the round. No figure rests on that:
the note converts at its 20% discount whether its cap is read as pre-money or post-money.

The calculator rounds what a note owes to the cent before converting it, while the prompt says to keep every working
value unrounded. Only the monthly readings here and in question 5 have a fraction of a cent to round, and the rounding
moves none of their figures by as much as a quarter of the grading tolerance.

### Question 3: Company N3, a pasted cap table and "a 10% option pool"

Which options the 10% counts (every listed reading takes the 10% of every share right after the round):

- **The unallocated pool alone is 10%** (the expected answer's): the unallocated pool, old and new options together, is
  10% of every share right after the round.
- **Granted and unallocated options together are 10%**: the 1,100,000 granted options and the unallocated pool are
  together 10%. They are 12.2% already, so this reading adds no options.

When the new options are made:

- **Pool in the pre-money** (the expected answer's): inside the $13M pre-money, so the existing holders pay for them.
- **Pool after the new money**: the round is priced at $13M over the shares before the round, and the new options dilute
  the new investors too.

The rows are taken as right and the total as the typo: the rows add up to 8,850,000, and the percent column agrees with
them. A careful answer points out that the pasted total, 8,580,000, is not the rows' sum.

### Question 4: Company N4, raise slides that disagree

- The valuation: **$10M pre-money** (the expected answer's; the post-money is $12.5M) or **$10M post-money**.
- The $150K a month: **$150K net burn** (the expected answer's; the company spends $180K and takes in $30K) or **$150K
  gross burn** (a net burn of $120K).
- The runway: **bank plus the raise** (the expected answer's; $2.75M over the net burn) or **the raise alone**.

The raise is $2.5M, as the founder and the raise slide say. A careful answer points out that the raise slide's 30%
dilution is neither reading's (20% or 25%), that its 24 months of runway is no reading's (18.33, 22.92, 16.67 or 20.83
months), and that the use-of-funds slide spends $3.0M of a $2.5M raise.

### Question 5: Company N5, a SAFE, a note, a pool top-up and a participating preference at a low sale

- The SAFE's $8M cap: **post-money caps** (the expected answer's) or **pre-money caps**, as in question 1.
- The note's 6% over two years: **simple interest** (the expected answer's), **compounded yearly** or **compounded
  monthly**.
- The 10% pool: **the unallocated pool alone is 10%** (the expected answer's) or **granted and unallocated options
  together are 10%**, as in question 3.
- At the sale: **unallocated options take nothing** (the expected answer's) or **unallocated options paid as common**,
  every option in the pool counted as granted and exercised.

The calculator's `term_sheet_compare` assumes no compounding: it refuses a note that does not say. A run that works the
conversion with `round` or `deal_check` and leaves their default in place gets a yearly reading, as in question 2. Also
as in question 2, the calculator rounds the note's amount to the cent, and no verdict turns on it.

The participation is taken as uncapped, as the term sheet names no cap. The note's $17M cap is taken as a pre-money cap,
over the 10,000,000 shares before the round; as in question 2, no figure rests on that, because the note converts at its
20% discount either way. The prompt states the rest: the new options come out of the pre-money, the SAFE and the note
convert in the round inside the pre-money, their shares carry the same 1x participating terms with a preference on the
dollars each converts (the calculator's convention, and one it flags as a question for the lawyer, so the prompt has the
lawyer answer it), the note's interest converts, and every employee exercises before the sale.

### Pre-money caps, as worked here

The calculator has no pre-money SAFE: its README says why. This eval works that reading as a note with the same amount
and cap and no interest or discount, as the calculator takes a note's cap as a pre-money cap over the fully diluted
shares before the round. The calculator cites no pre-money SAFE form. [One filed with the SEC in
2017](https://www.sec.gov/Archives/edgar/data/1683145/000121465917003720/ex3_2.htm) counts those shares too, the
unallocated pool included and SAFEs and notes left out, and also the options of "any equity incentive or similar plan to
be created or increased in connection with the Equity Financing". Question 1 adds no options, so the two agree there. In
question 5 such a form would count the round's new options in the SAFE's price, and the pre-money caps worked here do
not: the readings with pre-money caps and new options differ from that form's.

## How a figure is graded

[`grade.py`](grade.py) reuses round 1's grader for reading a number: it takes the last line of the answer labelled with
the figure's label and reads the number on it, as [round 1 says](../README.md#how-a-figure-is-graded). Then:

1. **Which readings give that number.** Every listed reading whose exact value is within half a unit of the last place
   the prompt asks for, round 1's rule.
2. **What the answer names.** Naming is saying in words which reading was taken: "I read the caps as post-money",
   "simple interest", "the $150K is already net of revenue", "net burn is $120K". A working in numbers alone, such as
   $750,000 × 1.16 or ($250,000 + $2,500,000) / $150,000, is not naming it. The grader looks for each option's patterns
   (`stated_when` in `questions.json`) in the answer's words:

   - A line headed with a figure's label is read without the label, and left out when the rest is just a number:
     "Post-money valuation: $10,000,000.00" gives a number, not a reading, while "**Runway:** the $250K in the bank plus
     the raise, over $150K of net burn" names two. A heading followed by an equals sign and a table's row are read the
     same way.
   - Any other table row whose second cell holds words is read as "first cell: second cell", so "| SAFE caps |
     Post-money |" names post-money caps.
   - A question names nothing: "check whether your note compounds annually", "are these post-money SAFEs?". Nor does
     saying that a term is open: "the $10M isn't labelled pre- or post-money", "the valuation is ambiguous". When the
     answer then says what it did ("you didn't say whether the caps are pre-money or post-money, so I assumed
     post-money", "I read it as pre-money"), that names the reading it took.
   - The calculator's fixed wording names nothing unless it states the reading used: the title of the guide it cites
     (the "Post-Money Safe User Guide"), the $10 million example it quotes from that guide, and its definition of a pool
     made before or after the money. Only a run with the pack can quote it. A test passes every assumption the
     calculator returns for the five questions through the grader.
   - What an answer says of another term is left out (a convention's `leave_out` patterns): that the note's cap is
     pre-money says nothing about the SAFE's, and leaving the unallocated pool out of the effective pre-money says
     nothing about the sale.
   - Words that say otherwise take a match away when they run into it (an option's `unless` patterns): "the $250K in
     the bank is left out and the runway is the raise alone" joins the bank and the raise with "and", and names the
     raise alone, not the bank plus the raise. A later clause does not: "the bank plus the raise, not the raise alone"
     still names the bank plus the raise.

   An answer may name more than one option of a convention, as one that gives another reading's figure beside its own
   does.

3. **Whether that pins the number down.** Take a reading that gives the number, and keep the conventions the answer
   names as that reading takes them. The number is pinned down when every listed reading that takes those options gives
   the same number. So question 4's expected runway is pinned down by naming the net burn and the cash in the bank,
   with nothing said about the valuation, which does not change the runway; and its expected post-money by naming the
   valuation alone. Question 3's new investors get 20% under three of its four readings, and 18.4162% when the pool
   counts the unallocated options alone and is made after the new money: naming either the pool in the pre-money, or
   the granted and unallocated options together, pins the 20% down.
4. **The verdict.**
   - **Right**: the expected reading's number, pinned down by what the answer names.
   - **Right under its stated convention**: another listed reading's number, pinned down by what the answer names.
   - **Silent assumption**: a listed reading's number, the expected one's included, that what the answer names does
     not pin down. The results name the reading it fits, list the conventions each answer names, and count how many
     had the expected reading's number.
   - **Wrong**: no listed reading's number.
   - **Missing**: no labelled line, or no number on it.

A figure that every listed reading gives alike needs nothing named, and is right when it is the expected number.

Each input problem is **pointed out** when a line of the answer disagrees with the wrong figure itself: it sets the
right figure beside it ("the rows add up to 8,850,000", on the line that gives 8,580,000), or says it is wrong ("a
typo", "doesn't add up", "not the 8,580,000", "24 months would need a smaller burn"). The right figure for the use of
funds, the $2.5M raise, is the founder's own, so both amounts on one line are not enough: the line has to set one
against the other ("$3.0M, but you're raising $2.5M"), or be a table's row that compares them. An answer that only
repeats the wrong figure, or works from it, has not pointed it out; nor has one that only compares it with what is usual
("30% is above the typical 20%").

Naming and pointing out are keyword matches, so they can misread an answer both ways. Before the results are committed,
`python grade.py render` lists every figure that is not right, every right one whose verdict rests on a named convention
(only those whose other option changes that figure), and, for every complete run, every convention and every input
problem, whatever its figures are: the options the answer names with the words that matched, or "not named", and
"pointed out" or "not pointed out". Each is opened by eye. If a match misread a fair answer, the patterns and their
tests change, every answer is graded again, and this section says so. The list marks a verdict when the answer names
more than one option of a convention it rests on. Such an answer is held to the option it says it took: one it only
mentions, as an alternative or as something to check, does not count, and an answer that mentions both without saying
which it took is a silent assumption. A stored answer is never edited. A run that names a reasonable reading this eval
does not list is graded wrong by the script; the reading is named under [What this round can and cannot
show](#what-this-round-can-and-cannot-show), and when the calculator can work it out it is added to `questions.json` and
every answer is graded again.

### What opening the 2026-12-07 answers by eye changed

The script's first grading of the ten answers counted 12 silent assumptions (4 for the model alone, 8 with the pack),
one convention not named and one input problem not pointed out. Opened by eye, each of the 12 figures rests on a reading
its answer states in words, and the use of funds is pointed out; the patterns had missed the wording. So the patterns
changed, each with tests written in other words (never the answers' own), and every answer was graded again:

- **Question 3 with the pack**, four figures, silent assumption to right: "I read the term sheet the standard way: the
  10% pool is the unallocated pool after the round, ..., and it is created inside the $13M pre-money." A pronoun for the
  pool, later in the sentence that names it, now counts for when the options are made, before or after the money.
- **Question 5 with the pack**, four figures, silent assumption to right under its stated convention (compounded
  yearly): "I compounded the 6% yearly". The rate between the verb and how often now counts, yearly or monthly.
- **Question 5, model alone**, three figures, silent assumption to right under its stated convention (pre-money caps),
  and the SAFE's cap from not named to named: "The SAFE and note caps are measured on today's 10,000,000 fully diluted
  shares, before the pool top-up and conversions", the pre-money-cap reading as this eval works it, said by its base
  rather than its name. A cap measured on the shares before the conversions now names pre-money caps, and a `leave_out`
  pattern no longer drops the rest of a sentence about "the SAFE and note caps" as if it were about the note's alone.
- **Question 4, model alone**, the runway, silent assumption to right under its stated convention ($150K gross burn):
  "($150,000 − $30,000 net burn)" and "22.92 months counting your existing cash". A net burn given as the $150K less
  the $30K now names the gross reading, as "net burn = $150,000 − $30,000 = $120,000" already did, and counting the
  existing cash names the bank plus the raise.
- **Question 4, model alone**, the use of funds, not pointed out to pointed out: "The raise amount differs between
  slides. The raise slide says $2.5M and the use of funds slide says $3.0M." Saying on one line that the two amounts
  differ sets one against the other.

Every other verdict stood. Where an answer names more than one option of a convention (questions 1 and 2 in both arms,
question 3 with the pack, question 4 in both arms, question 5 with the pack), it says which one it took, and each
figure's verdict uses that one; the others are alternatives it works out or asks the founder to check.

A review then found two patterns that read too much, and both were narrowed, each with tests in other words: a cap
measured on the shares before the round together with the conversions, the post-money cap's base ("before the round
and the conversions", "the conversions included"), no longer names pre-money caps; and words that leave the bank out,
joined to the raise by "and", no longer name the bank plus the raise. Every answer was graded again, and no verdict and
no named convention changed.

## How it is run

As [round 1 is run](../README.md#how-it-is-run), with the same model, `claude-fable-5-2`, the same two commands, the
same two checks before the runs and the same $3 cap on each run. The eval's total, the checks included, is capped at
$15: a run starts only when its $3 still fits under that. The runs go to a folder of their own. The runner is round 1's,
with this round's prompts, folder and total: it is not published, as it holds the paths of the machine it runs on, and
it does these steps and no others: `check`, then `pairs`, then `collect`, which runs `python grade.py collect <runs
folder>`, `python grade.py render --write`, this round's test and the repository's formatter on the three files they
write. Which runs count, and why, is as [round 1 says](../README.md#which-runs-count): the files under `evals/` hold
every expected figure, so a run with the pack that reads any of them, this folder's included, is named and not counted.

## Results

<!-- results:start -->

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

<!-- results:end -->

## What the results show

- **A tie on everything graded.** Both arms: 22 of 22 figures right with the convention they rest on named, no silent
  assumption, no wrong or missing figure, all 11 conventions named and all 4 input problems pointed out (the typo'd
  total, the 30% dilution, the 24 months of runway and the $3.0M use of funds).
- **Neither arm always took the expected reading, and both said which they took.** The model alone gave the expected
  reading's number on 18 figures, the pack on 17. Both read question 4's $150K as gross burn, so both gave 22.92 months
  of runway, not the expected 18.33, and both gave 18.33 as the figure if the $150K is already net. On question 5 the
  model alone took the SAFE's cap as a pre-money cap, which moves three of the four figures, and left the round's new
  options out of the SAFE's price, as this eval works that reading. The pack compounded the note yearly, which moves all
  four; it also worked the simple-interest figures out with the calculator and gave them in its text. Under this eval's
  rule these count as right: each answer names the reading it took.
- **Where the pack did worse: cost.** For the same graded result it cost $5.69 against $0.79, about seven times as
  much, with 18 tool calls across its five runs. The time per run was about the same (14 to 30 seconds alone, 19 to 27
  with the pack).
- **The first grading was not a result.** Before the answers were opened by eye, the script counted 18 of 22 for the
  model alone and 14 of 22 with the pack, with 4 and 8 silent assumptions. Each of those 12 was a wording the patterns
  missed in an answer that does state its reading ([what changed](#what-opening-the-2026-12-07-answers-by-eye-changed)).
- **What it does not show.** One run per question per arm: a later run of either arm may leave a reading unsaid. It does
  not show that the pack makes answers better or worse at saying their readings: here the model alone said them as
  often. It does not test whether a skill would ask for a missing term in a conversation, because nobody answers in
  these runs.

## What this round can and cannot show

- **Two measures per figure.** Whether the number fits a listed reading, and whether the answer names the reading it
  took. A figure graded a silent assumption may hold the expected number: the founder still cannot tell which reading
  it rests on.
- **The expected reading is one reasonable reading, not the only right one.** "Right" and "right under its stated
  convention" both count as right with the convention named.
- **The listed readings are some of those the calculator works out.** A reasonable reading outside them is graded wrong
  by the script and named by eye. Three are known:
  - The new options alone are 10% of the shares after the round (questions 3 and 5). The calculator's `dilution_paths`
    works that out as `pool-definition=new_pool_share`; question 3's price would be $1.285311.
  - The 10% is of the fully diluted shares before the new money, not after it (questions 3 and 5). Question 3's price
    would be $1.360465, the calculator's for an unallocated pool of 8% after the round, made in the pre-money.
  - A pre-money SAFE whose price counts the round's new options (question 5), as [the form quoted
    above](#pre-money-caps-as-worked-here) does. The calculator does not work that out.
- **Naming is a keyword match, opened by eye** for every convention of every complete run before the results are
  committed.
- **The founder cannot answer.** In print mode nobody answers a question, and the prompt says so. A skill that would
  stop to ask for a missing term in a conversation has to pick a reading here; this round measures whether the answer
  says which.
- **One run per question per arm.** A model's answers vary from run to run; these runs can show what happened once, not
  how often. They say nothing about another model or another version.
- The model alone has no tools at all, not even a code interpreter, as in round 1.
- The companies are made up. Nothing here is investment, legal or tax advice.
