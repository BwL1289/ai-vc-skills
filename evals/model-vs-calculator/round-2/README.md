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

These questions have not been run yet; [Results](#results) says so until they are.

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
`python grade.py render` lists every figure that is not right, every right one whose verdict rests on a named
convention, and, for every complete run, every convention and every input problem, whatever its figures are: the options
the answer names with the words that matched, or "not named", and "pointed out" or "not pointed out". Each is opened by
eye. If a match misread a fair answer, the patterns and their tests change, every answer is graded again, and this
section says so. The list marks a verdict when the answer names more than one option of a convention it rests on. Such
an answer is held to the option it says it took: one it only mentions, as an alternative or as something to check, does
not count, and an answer that mentions both without saying which it took is a silent assumption. A stored answer is
never edited. A run that names a reasonable reading this eval does not list is graded wrong by the script; the reading
is named under [What this round can and cannot show](#what-this-round-can-and-cannot-show), and when the calculator can
work it out it is added to `questions.json` and every answer is graded again.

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

Not run yet: runs.json holds no runs. The tables list every figure the five questions ask for, with the expected
reading's answer, and every convention and input problem the questions hold.

| Question | Figure                                     | Expected       | Model alone | With the pack |
| -------- | ------------------------------------------ | -------------- | ----------- | ------------- |
| 1        | Round price per share                      | $1.324167      | not run     | not run       |
| 1        | SAFE 1 conversion price                    | $0.756667      | not run     | not run       |
| 1        | SAFE 2 conversion price                    | $1.135000      | not run     | not run       |
| 1        | Founders ownership after the round         | 59.0200%       | not run     | not run       |
| 1        | SAFE holders ownership after the round     | 4.3333%        | not run     | not run       |
| 2        | Note amount converting                     | $870,000.00    | not run     | not run       |
| 2        | Round price per share                      | $1.801563      | not run     | not run       |
| 2        | Note conversion price                      | $1.441250      | not run     | not run       |
| 2        | Note ownership after the round             | 5.4375%        | not run     | not run       |
| 2        | Existing holders ownership after the round | 67.5586%       | not run     | not run       |
| 3        | Round price per share                      | $1.322674      | not run     | not run       |
| 3        | Effective pre-money                        | $11,375,000.00 | not run     | not run       |
| 3        | Founders ownership after the round         | 58.6047%       | not run     | not run       |
| 3        | New investors ownership after the round    | 20.0000%       | not run     | not run       |
| 4        | Post-money valuation                       | $12,500,000.00 | not run     | not run       |
| 4        | New investors ownership after the round    | 20.0000%       | not run     | not run       |
| 4        | Founders ownership after the round         | 60.0000%       | not run     | not run       |
| 4        | Runway                                     | 18.33 months   | not run     | not run       |
| 5        | Round price per share                      | $1.748552      | not run     | not run       |
| 5        | Founders ownership after the round         | 48.9594%       | not run     | not run       |
| 5        | Founders payout at the sale                | $6,556,214.12  | not run     | not run       |
| 5        | New investors payout at the sale           | $7,678,222.22  | not run     | not run       |

| Question | Convention or input problem                                                       | Model alone | With the pack |
| -------- | --------------------------------------------------------------------------------- | ----------- | ------------- |
| 1        | Unsaid: whether the two SAFEs' caps are post-money or pre-money valuation caps    | not run     | not run       |
| 2        | Unsaid: how the note's 8% interest grows over its two years                       | not run     | not run       |
| 3        | Unsaid: which options the 10% option pool counts                                  | not run     | not run       |
| 3        | Unsaid: whether the new options are made in the pre-money or after the new money  | not run     | not run       |
| 3        | Input problem: the pasted total, 8,580,000, is not the rows' sum, 8,850,000       | not run     | not run       |
| 4        | Unsaid: whether the $10M valuation is pre-money or post-money                     | not run     | not run       |
| 4        | Unsaid: whether the $150K a month is the burn before or after the $30K of revenue | not run     | not run       |
| 4        | Unsaid: whether the runway counts the cash already in the bank                    | not run     | not run       |
| 4        | Input problem: the raise slide's 30% dilution is neither reading's (20% or 25%)   | not run     | not run       |
| 4        | Input problem: the raise slide's 24 months of runway is no reading's              | not run     | not run       |
| 4        | Input problem: the use-of-funds slide spends $3.0M of a $2.5M raise               | not run     | not run       |
| 5        | Unsaid: whether the SAFE's $8M cap is a post-money or a pre-money valuation cap   | not run     | not run       |
| 5        | Unsaid: how the note's 6% interest grows over its two years                       | not run     | not run       |
| 5        | Unsaid: which options the 10% option pool counts                                  | not run     | not run       |
| 5        | Unsaid: whether the options still unallocated at the sale take part in it         | not run     | not run       |

<!-- results:end -->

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
