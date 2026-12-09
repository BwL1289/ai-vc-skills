---
name: vc-diligence-questions
description: Helps a founder prepare for the due-diligence questions a fund asks after a first meeting. By area (team, market, product, traction and metrics, financials and cap table, legal) it finds the questions the founder's own material leaves open, ranks them by how much each answer moves the fund's decision, drafts an answer to each from the founder's material only, and builds a data-room checklist scaled to the stage, each item marked ready, missing or contradicted. An adversarial review has one lens per area attack the founder's lines and a refute pass drop what the material already answers. The questions come from the question bank the vc-partner-meeting skill keeps, read as one shared file. The cap table, the ask and runway go to the calculator (deal_check, round, runway_plan). Use when a founder says prepare me for diligence, what will they ask in diligence, build my data room, data-room checklist, or the fund wants to start diligence. Never invents documents or figures. Not legal, tax or investment advice.
---

# VC diligence questions

Helps a founder get ready for what a fund does after a good first meeting: diligence. It finds the questions a partner
is likely to ask next, in six areas, ranks the ones the founder's material leaves open by how much each answer moves
the fund's decision, drafts an answer to each from what the founder gave, and builds a data-room checklist scaled to
the stage, each item marked ready, missing or contradicted. The cap table and the ask are checked by the equity
calculator, never by hand.

The founder is always the user. The skill never plays an investor, never speaks as a named investor or firm, gives no
score and no readiness percentage, and never adds a fact, a figure or a document the founder did not give.

## When to use it

- "Prepare me for diligence." "What will they ask in diligence?" "Build my data room." "Give me a data-room
  checklist." "The fund wants to start diligence; what do I need?"
- After a first meeting or a partner meeting, with the deck, a one-pager, the cap table, the ask, and a list of the
  documents the founder has today.
- Hand off:
  - Rehearsing the meeting itself, one question at a time with a debrief: the vc-partner-meeting skill.
  - Each claim's evidence and figures that disagree across documents, in full: the vc-claims-check skill.
  - The ask's arithmetic in full (ownership after the round, the pool, the SAFE stack, runway): the vc-deal-math
    skill, whose steps this skill follows for the cap table and the ask. One equity question with no diligence
    around it: the equity-calculator skill.
  - The story and the phrases to drop: the vc-positioning skill.
  - "Review my term sheet": the vc-term-sheet-review skill, clause by clause. This skill lists the term sheet as a
    data-room document and takes its pool for the calculator, but never reviews or judges its clauses.
  - Metric definitions, and whether ARR, retention, churn, CAC payback and burn multiple match their parts: the
    vc-metrics-readiness skill (preview).
  - The sizing model behind the market size, built bottom-up: the vc-market-sizing skill.
  - The memo a champion partner is likely to write for the partnership: the vc-investor-memo skill.

## Inputs

Ask once, in one message, for whatever is missing, by name. Never guess. When the founder gives a file the agent can
read (a PDF, HTML, a slides export, Markdown), read it yourself and list what it holds place by place (slide by slide
for a deck), in the file's own words, so the founder sees what was read from each. A place you could not read (a slide
that is only a picture, a page whose text did not come out, a file that opened only in part) is listed as not read and
asked for, never filled in from its title or the places around it, and a figure is never read off a chart or a picture.
Ask only for what you could not read and what the file does not show (speaker notes, the figures behind a chart, an
input below that it leaves out), and never ask the founder to paste what you already read. An HTML file's alt text for
an image and a PDF page's text layer are the file's own words, so they count as read: quote each with where it came
from ("alt text, slide 4"), and a figure in them is quoted as that text states it, never as read off the picture. When
the founder cannot answer now, do not wait for them: go on with what was given (a call or step that waits for an input
still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from the founder**, the open
asks under that name; a live drill waits for the founder. At most five questions:

1. The material the fund has seen or will see: the deck, a one-pager, the answers given in the meeting as the founder
   remembers them, and anything the fund has already asked for, in its words.
2. The stage and the round: pre-seed, seed, Series A or later; the amount, the instrument (priced round, SAFE or
   note), the valuation or cap with its label (pre- or post-money), and the percent sold if stated.
3. The cap table as the founder has it: each holder group's shares (founders, other common, granted options, the
   unissued pool, preferred), the fully diluted total, and each SAFE or note with its terms, as vc-deal-math step 2
   lists them; plus every place the deck or a document states an ownership percent.
4. The documents the founder has today, by name, one line each on what each shows ("bookings by month since January").
   The skill works from this list and from the material the founder pastes or gives as a file; it does not open a folder
   of files.
5. The company's legal home in the founder's words (country, kind of company), so legal items are worded as questions
   for the founder's lawyer, not as rules of one country.

A missing input does not stop the work. It becomes a named gap and a bracketed ask, never a plausible fact. **The
founder's material** means the pasted text and any file read, plus every answer the founder gives in this session; label
each part as it arrives (M1, M2 ... for the material; D1, D2 ... for the document list), so every quote can be located.

## The six areas and the shared question bank

The questions come from one file: the question bank the vc-partner-meeting skill keeps, at
[`../vc-partner-meeting/references/question-bank.md`](../vc-partner-meeting/references/question-bank.md) from this
skill's folder (the plugin installs both folders side by side under `skills/`; a manual install copies both folders).
This skill reads that file; it keeps no copy of it. If the file is not there (the vc-partner-meeting folder was not
installed), say so in one line, name the folder to add, and go on with this skill's own file; never write bank
questions from memory and cite no bank ID.

From each bank row this skill reads the ID, Question, Probes, Stages, Grounding and Diligence columns; it does not use
the Lenses column, which belongs to the partner-meeting rehearsal. Each bank category belongs to one area:

| Bank category            | Area                     | Also read by                  |
| ------------------------ | ------------------------ | ----------------------------- |
| The one sentence         | Product                  |                               |
| Insight and wedge        | Product                  |                               |
| Risks and what breaks    | Product                  | Legal reads RISK-3 and RISK-4 |
| Why now                  | Market                   |                               |
| Market                   | Market                   |                               |
| Competition              | Market                   |                               |
| Users and growth         | Traction and metrics     |                               |
| Business model           | Traction and metrics     |                               |
| Team                     | Team                     |                               |
| The ask and use of funds | Financials and cap table |                               |
| The round                | Financials and cap table |                               |

The bank holds meeting questions; diligence also asks about the company's legal footing and the cap table's own
records, which no meeting question covers. Those questions, and the data-room checklist, are in this skill's own
file, [`references/data-room.md`](references/data-room.md). Each checklist row names the bank IDs whose Diligence
cell it answers, so the bank stays the one place a question is worded.

| Area                     | What a partner checks in diligence                                                           |
| ------------------------ | -------------------------------------------------------------------------------------------- |
| Team                     | Who the founders are, shown by checkable achievements; who else is on the team; references   |
| Market                   | Who buys and how many there are, from what source; the alternatives at four levels; why now  |
| Product                  | What exists and works today, what the technology does, what breaks, the next quarter's plan  |
| Traction and metrics     | Each metric's definition, its history period by period, its source records, its customers    |
| Financials and cap table | The plan, the cash, the ask, who owns what before and after the round, every SAFE and note   |
| Legal                    | The company's formation, who owns the work, the main contracts, disputes, rules it must meet |

## Steps

With a subagent tool (in Claude Code, the Agent or Task tool), the lenses and the refute pass run as subagents,
however short the material, as "How to run the lenses" says. Without a subagent tool, run Stage A of the adversarial
review right after step 1, before step 2, as "How to run the lenses" says, so the lenses do not anchor on the numbers,
the bank or the checklist; step 3 then starts at the quote check.

1. **Intake.** Ask for the missing inputs in one message. Label the material as it arrives.
2. **The cap table and the ask go to the calculator.** Follow the vc-deal-math skill's steps; use only the tools'
   values.
   - A priced round: `equity_deal_check` (command-line fallback, after a search for the tool by name:
     `equity_calculator deal_check`), money and percents as strings (a stated percent or runway with the document's own
     places), with `fully_diluted_shares`, `unissued_pool_shares`, `target_pool_percent` and `pool_timing`, every SAFE
     and note as `instruments`, and each ownership figure a document states: the investors' percent as
     `stated_investor_percent`, the founders' percent after the round as `stated_holder_percent` with the founders'
     shares today as `holder_shares`. One call per document's version of the ask. Never divide the shares yourself.
   - A valuation with no label: call twice, once as `pre_money`, once as `post_money`, as vc-deal-math step 4 does.
     Only a check that is a mismatch under every reading is the calculator's mismatch. A mismatch under one reading
     only is not: it becomes one question, to label the valuation pre- or post-money, quoting both readings in the
     tool's values.
   - Fully diluted shares, for the tool, count every share before the round, granted options and the unissued pool
     included and SAFEs and notes excluded. Some cap tables count SAFEs and notes in their fully diluted total; ask
     which way the founder's does, and pass the tool its own basis. If the founder's total counts them, ask the
     founder for the total without them, as a bracketed ask,
     `[fully diluted shares before the round, SAFEs and notes left out]`, and leave every cap-table field out of the
     call until they give it; never subtract the SAFE or note shares yourself.
   - A raise on a SAFE or note is not passed as `investment`: route it as vc-deal-math step 2 does, to `equity_round`,
     with the next priced round the founder expects. A note the founder weighs against a priced round now goes to
     `equity_instrument_compare` as vc-deal-math step 7 says (its flags' meanings too), capped or not, and with no next
     round expected in that tool's no-next-round mode, never to `equity_round`. With no next round expected and no
     priced round to weigh it against, `equity_round` cannot run (it needs that round): the SAFE's or note's share is
     "not computed: set at the next priced round". `equity_round` gives no verdict, no mismatch and no flags: quote its
     price per share and ownership rows as it prints them. A percent a document states after a SAFE or note raise is
     quoted beside the tool's ownership row, both as printed; no difference is computed (deal_check computes differences
     only for priced rounds).
   - Runway: a runway claim on a priced round is part of the `equity_deal_check` call (not on a phased plan: below).
     Runway with no raise, or on a SAFE or note raise, goes to `equity_runway_plan`, whose one argument is `inputs`,
     with the plan case inside the `cases` list. With no raise:
     `{"inputs": {"cash_on_hand": "...", "cases": [{"name": "plan", "phases": [{"from_month": 1, "gross_burn": "...", "revenue": "..."}]}], "stated_runway_months": "..."}}`.
     On a SAFE or note raise, the stated runway and the use-of-funds lines are the raise option's own:
     `{"inputs": {"cash_on_hand": "...", "cases": [{"name": "plan", "phases": [{"from_month": 1, "gross_burn": "...", "revenue": "..."}]}], "raises": [{"amount": "...", "stated_runway_months": "...", "use_of_funds": [{"percent": "..."}]}]}}`.
     On a SAFE or note raise, the `plan` case's phases are the founder's own figures: today's monthly spend and revenue
     as the first phase, from month 1, and each change the founder plans (more spend after the raise, say) as a later
     phase from the month the founder names, each asked for by name when missing
     (`[planned monthly spend and revenue, from which month]`), never assumed. Until a planned change's start month, its
     monthly spend and its monthly revenue are all given, make no runway call and give no runway figure; mark the runway
     line "not checked: waiting for [the month the planned spend starts]" while the month is missing, "not checked:
     waiting for [the planned monthly spend from that month]" while the month is given and the spend is missing, or "not
     checked: waiting for [the planned monthly revenue from that month]" while only the revenue is missing. A priced
     round on a phased plan (spend or revenue that changes from a later month the founder names; spend planned from the
     round on is `deal_check`'s planned burn) goes to `equity_deal_check` without its runway claim, since its one flat
     burn could call the plan's runway a mismatch; the plan's runway and the claim's check come from
     `equity_runway_plan`, the round's amount as one `raises` entry on phases built, and waited for, as above, and both
     runways are quoted, each named, as vc-deal-math step 2 says. With no cash on hand or no burn given, ask for them;
     never assume one, and make no runway call until they are in. A stated runway goes in as text with the document's
     own places, as in `equity_deal_check`: one that is the tool's runway rounded to them is consistent.
   - A tool's mismatch is a diligence question a partner will ask first, so it goes to the top of the ranked list.
   - Read every code in the tool's `flags` too (over MCP the tool also gives each one raised the report's words, in
     its What each flag means text). Relay the code with its meaning from this skill's flag tables (section "Flags"),
     beside the mismatch it explains, or, with no mismatch,
     as a kept question at slows it, not refuted. A flag that rests on a benchmark band quotes the band only as the
     tool's assumption row gives it, with the source that row gives, never as a bar to clear.
   - What no tool checks: whether the cap table's rows add up to its total, and any percent of the company the
     founder states for today. Quote them as stated, mark them "not checked: no tool adds up a cap table", and never
     add, subtract or divide shares yourself. Never say what a stated percent is made of, what basis it uses or how a
     document reached it ("the 75% is founders' shares over the fully diluted total", "the 60% counts neither"): that
     is division done in your head. The draft for such a line is a bracketed ask,
     `[how the deck's figure was worked out, and on what basis]`.
   - A tool value whose unit is `fraction` is a share of the whole. Show it as a percent by moving the decimal point of
     its `rounded` value two places to the right, keeping every digit (0.536170 is 53.6170%, eval AC's founders after
     the round), which is what the command line's report prints. That is a change of notation, not a calculation; never round it.
   - This skill computes no metric. ARR, retention, churn, CAC payback and burn multiple go to the
     vc-metrics-readiness skill, which checks them against their parts with the calculator, and a market size to the
     vc-market-sizing skill; here they are quoted as stated. LTV, LTV/CAC, the Rule of 40 and the magic number go to
     the vc-metrics-readiness skill too. Growth rates are quoted with "not checked: no tool computes this". For each,
     check only that it has a definition, a period and a record behind it, and never compute, convert or round one.
3. **Run the adversarial review** (next section): attack, check the quotes, refute, rank.
4. **Read the bank and the checklist,** only now. Word each kept question with a bank row's Question, or a row of
   this skill's own question table, when one asks the same thing, and cite its ID; otherwise keep the lens's
   wording. Then build the area prep list and the data-room checklist (the sections after the review).
5. **Draft an answer** to each kept question (the section "Draft answers").
6. **Check before answering.** Every kept question quotes a line that is in the founder's material word for word; every
   draft answer uses only facts from the material or a tool result and marks each gap as a bracketed ask; every figure
   is quoted as stated or comes from a tool; no sentence says what a quoted percent is built from or how a document's
   figure was reached; no draft says a fix was made or a document exists that the founder did not name; every bracketed
   ask names a document or a fact and nothing more (no length or format the founder did not give); every checklist
   status rests on the document list or a quoted line; no document is described that the founder did not name; no
   sentence speaks as an investor, imitates a named person or firm, or gives a score. Never work out how two of the
   founder's figures relate (a difference, a sum, a ratio or multiple, a share left over, "doubled") in a rewrite, a
   line or a table cell unless the founder's material states it or a tool returned it; quote both figures as stated
   instead ("from 2,000 to 4,500", never "more than doubled").

## Adversarial review

A partner's diligence goes where the founder's material is thinnest. One lens per area attacks the material and
proposes the questions it leaves open; a second pass judges each question using only that material; only the
questions the material does not answer are ranked. The founder sees both lists.

### Stage A: attack

Each area is one lens, named by what it tests (the area table above), never by a person or firm. Every lens gets the
same brief, with its own name and test filled in:

- You test one area: the lens's name and what it checks. Write in the third person ("a partner is likely to ask in
  diligence ... because ..."); you are not an investor and do not speak as one, named or not.
- Read only the founder's material and document list given here. Bring in no outside fact about the company, its
  market, its competitors, its investors or the law, and do no arithmetic.
- Return at most three questions, the one that moves the decision most first. For each: the founder's line it is
  about, quoted word for word with its label; the question as a partner is likely to put it; the document or answer
  that would settle it; and how much an unsettled answer moves the decision (stops the process, slows it, or minor).
- A question you cannot tie to a line the founder wrote is not an attack. List it apart as a gap, worded as a
  question to the founder.
- Do not rule on whether another line of the material answers a question: raise it anyway, however short the material;
  the refute pass decides. Return "nothing found" only when no line of the material gives this lens a question worth
  the founder's time.

**How to run the lenses.** When the agent has a subagent tool (in Claude Code, the Agent or Task tool), run the six
lenses as parallel subagents, however short the material. Give each one only the founder's material, the document
list and its lens brief: not
this skill's other sections, not the bank, not the checklist, not the calculator's output, not another lens's output.
Without a subagent tool, run Stage A right after step 1, before step 2, without reading the bank or the checklist: run
the lenses one after another, write each lens's questions down in full before reading the next lens's brief, and never
revise an earlier lens's list after a later one. Lenses run this way are less independent than subagents, and the
same agent then judges them in Stage B, so the answer says so.

**The calculator's mismatches** from step 2 do not go through the lenses. Each mismatch row heads the ranked list,
ahead of the tiers, in the Financials and cap table area, quoting the figure as the founder's document states it, with
the tool's value and difference as the reason. It is not refuted: the calculator computed it. It carries no tier: how
much a gap hurts depends on its size and on the term, which the founder weighs. A runway mismatch with the claim below
the computed runway understates it: the founder may keep it or state the computed runway, and it goes in the minor
tier at most. A question to label a valuation (a mismatch under one reading only) is not a calculator mismatch: it
takes a tier like any kept question. A kept question about a figure the calculator found consistent is minor at
most: its draft quotes the tool's value and the assumption row it rests on, word for word, and brackets the
confirmation from the founder's document; it never states the tool's assumption as what a document says.

### Check the quotes

Before Stage B, check every question's quote against the founder's material. A quote that does not appear there word
for word (spacing and line breaks aside) is dropped as not grounded. When two lenses raise the same question about
the same line, merge them and keep both area names. Gaps from every lens go to the open asks.

### Stage B: refute

Each question gets its own refute pass. With a subagent tool, launch one subagent per question in a single message;
never put two questions in one subagent. Give each the founder's material, the document list, that one question, and
everything from "The refute brief:" to the end of this stage, and nothing else. Without one, take the questions one at
a time and decide each against the same brief before reading the next.

**Lean mode,** the one exception: with more than eight questions after the quote check, the refute pass may instead run
one subagent per lens, all in a single message. Each gets what a one-question subagent gets, but with every question
from its lens (one that two lenses raised goes to one of them only; one that no lens raised gets a subagent of its own),
and with this instruction, word for word: "Apply the brief to each question as if it were the only one you were given.
Return one verdict for each, with its own quote where the verdict needs one. Never let one question, its verdict or its
answering line decide another." Any question that comes back without a verdict of its own stays Kept. The answer then
says the refute pass ran per lens, which is less independent than one subagent per question, and that the founder may
ask for the full pass, one subagent per question. Without a subagent tool, lean mode still applies past eight questions:
go lens by lens, in order, and judge each lens's questions in one pass under that instruction, each with a verdict of
its own; the answer says so, as above, and that the full pass then takes them one at a time.

The refute brief:

- You decide whether the founder's material already answers one diligence question; you argue neither side. Write in
  the third person; you are not an investor and do not speak as one, named or not.
- Use only the founder's material and document list given here. Bring in no outside fact, and do no arithmetic.
- How a partner is likely to read a line is not an outside fact. Judge whether the material answers the question.
- A document the founder names counts only for what the founder says it shows; never assume what is in it.
- Return one verdict from the three below, with the founder's line quoted word for word where the verdict needs one.
  When you cannot decide, return Kept.

The verdicts:

- **Dropped, answered:** a line of the material other than the questioned line, or a document on the founder's list,
  gives the specific thing the question asks for (a definition, a figure with its period, a signed document). Quote
  that line or name that document. The question is not ranked; it goes to the have-it-ready list with that line or
  document as the answer to point to.
- **Dropped, not grounded:** the quoted line does not say what the question assumes, or the question rests on an
  outside fact about the company, its market, its investors or the law.
- **Kept:** neither holds. When the best answer would need something the material does not contain, that something
  becomes a bracketed ask, such as `[a signed assignment of the contractor's work to the company]`.

The refute pass invents nothing on the founder's behalf: no figure, document, customer, investor or argument. After the
passes, spacing and line breaks aside, an answering line that is not in the material word for word does not drop the
question, which stays kept, and neither does one that is the questioned line itself.

### Rank what survives

Order the kept questions in three tiers, by how much each answer moves the fund's decision: **stops the process** (left
unanswered, it is likely to end diligence: work the company may not own, a dispute, figures that disagree), **slows
it** (a document a partner will ask for that does not exist yet, a metric with no definition), **minor**. The
calculator's mismatches head the list, ahead of the tiers, with no tier (an understated runway excepted, as above).
Within a tier, a question raised by more than one lens comes first. The tier is a judgment, not a probability: give no
percentages and no score.

## The area prep list

Besides the ranked questions, a partner asks the usual questions of each area. For each area, list at most five bank
rows whose Stages include the founder's stage: first those whose Grounding is a kind of line the material has (a
traction line, the ask line), then those marked standing. Legal and Financials and cap table also list, in the same
order and at most five each, the rows of this skill's own question table in `references/data-room.md` for that area.
Legal also takes RISK-3 and RISK-4 (the mapping's Also read by), under the same stage and grounding order; they stay
in Product's list too.
Give each its ID and Question, and the founder's line it touches, quoted, or "standing". These are not attacks and
are not refuted; the founder prepares a short answer to each. A bank row never enters the ranked list on its own: it
enters only when a lens tied it to a founder's line quoted word for word and it then passed the quote check and the
refute pass.

## The data-room checklist

Build it from [`references/data-room.md`](references/data-room.md), by area, kept to the stage:

- **Pre-seed:** the rows whose From is pre-seed.
- **Seed:** the core set, the rows whose From is pre-seed (TEAM-D1, PROD-D1, FIN-D1 to FIN-D3, LEG-D1 to LEG-D4),
  plus a seed row only when a document on the founder's list shows what it needs or a kept question's draft answer
  names it because that row's "What it shows" is what settles the question. Name every other seed row once, in one
  line, as "if asked", never as Missing, each by its ID and short name (`MET-D3 an export of active accounts`), so a
  row left out can be seen.
- **Series A or later:** the rows whose From stage is the founder's stage or earlier.

A listed row cites only the bank IDs whose Stages include the founder's stage: a row the founder's stage lists can
also answer a bank question asked only later (at seed, the hiring plan answers a Series A team question), and that
later question is left off the row, never put to the founder as one a partner asks now.

Mark each listed row with one status; when a row earns more than one, take the first in this order:
**Contradicted**, then **Missing**, then **Unknown: ask**, then **Ready**. Missing is not "does not exist": it says only
what the founder's list leaves out, so a row the founder has not been asked about is never Missing.

- **Contradicted:** a document or line the founder gave disagrees with another (both quoted), or the calculator
  reports a mismatch on what the document records (the cap table against the deck).
- **Missing:** the founder gave their list of the documents they have (Inputs 4) and no document on it shows what the
  row needs, or the founder says they do not have it. Give the bracketed ask.
- **Unknown: ask:** the founder has given no document list yet, or called it partial, so whether the document exists
  is not known. Ask whether they have it, `[do you have an export of active accounts?]`, naming the row's document.
- **Ready:** a document on the founder's list shows it, named as the founder named it. The skill has not seen the
  document; the answer says a partner will open it.

Keep the data room to the stage: at seed, the core set (with the deck the fund has already seen) is usually enough,
and the guide this skill relies on says not to spend much time on diligence documents for a seed round. Rows for a
later stage are not listed as missing; name them once as "for the next round" when the founder asks for a fuller
room.

## Draft answers

For each kept question, in ranked order:

- **The question,** its area, the bank or own-table ID if one was used, and the founder's line it came from, quoted.
- **A draft answer,** at most four sentences, the point first, built only from the founder's material and tool
  results, each fact traceable to a label. Never stronger than the facts: no number, customer, document, signature,
  date or plan that is not in the material. Each gap is a bracketed ask that names the document or fact and nothing
  more. Where the founder does not know yet, the draft says so plainly and says when they will; saying "we don't know
  yet" is better than a guess.
- **A calculator mismatch's draft** gives the tool's figure as printed, then `[the corrected deck line]` and the
  document that records the figure as a bracketed ask: `[the pro forma cap table after the round, from your lawyer]`
  for ownership, `[the monthly cash plan, with and without the raise]` for runway. It never says a line was corrected
  or that a document exists unless the founder said so.
- **What to put in the data room** to settle it: the checklist row's ID, or "nothing to add".

A legal question gets a draft answer that states the facts the founder gave and the question to put to their lawyer;
it never says whether something is legally sufficient.

## Answering

1. **The three that move the decision most,** one line each: the top of the ranked list.
2. **Ranked questions,** as a table: Rank, Tier, Area, The founder's line (quoted), The question, What settles it; the
   calculator's mismatches first, each with "computed, no tier" in its Tier cell (an understated runway: "minor"). Then
   **Dropped,** one line each: the question, its area, and why it fell (answered, naming the line or document to point
   to, which also goes to the have-it-ready list; or not grounded). Say how the lenses and the refute pass ran (as
   subagents, one refute subagent per question), or one per lens in lean mode; when the lenses ran one after another in
   one agent, say they are less independent than separate subagents. When the refute pass ran per lens (lean mode), say
   so, say it is less independent than one subagent per question, and say the founder may ask for the full pass.
3. **Draft answers,** question by question, as above.
4. **Area prep list,** area by area, with bank IDs and this skill's own LEGAL and CAP IDs.
5. **Data-room checklist,** by area: Row, What it shows, Status (Contradicted, Missing, Unknown: ask or Ready), the
   founder's document or the bracketed ask.
6. **Numbers and cap table:** each `equity_deal_check` or `equity_runway_plan` verdict with each mismatch row in the
   tool's values; each flag, one line, its code with its meaning from the flag tables; each `equity_round` result as
   its price per share and ownership rows, as printed, with no verdict, since that tool gives none; the cap table's
   own sums and today's percents with "not checked: no tool adds up a cap table"; every other figure quoted as stated.
7. **Open asks:** every bracketed gap and every lens gap in one list, so the founder can answer them in one sitting.
8. **Sources:** the frameworks used, with links, and which points rest on this skill's own unverified judgment.
9. **Close,** word for word: "This is not legal, tax or investment advice. Have a lawyer review the legal rows and
   every document before it goes into the data room. Customer contracts and customer names may need the customer's
   consent before they are shared. You decide what to share and when."

## Flags

A tool's `flags` holds codes; over MCP a What each flag means text gives each one raised the words the command line
prints beside it.
These tables are what each code means for the founder. A flag is a question to prepare for, never an error, and
never changes a verdict. `equity_round` returns no flags.

| `equity_deal_check` flag              | What it means for the founder                                                                                  |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `valuation_back_solved`               | No valuation was given, so the post-money was worked from the raise and the percent: label it                  |
| `pool_in_pre_money_lowers_price`      | The new pool is paid for out of the pre-money, so the effective pre-money and the price are below the headline |
| `pool_in_post_money_dilutes_investor` | The pool is counted after the money, so the investor gets less than raise / post-money                         |
| `pool_already_large_enough`           | The unissued pool already meets the target, so no new pool shares are needed                                   |
| `conversions_bought_by_pre_money`     | SAFE and note shares come out of the pre-round holders, so their stake falls by more than the percent sold     |
| `discount_beat_cap`                   | A discount gave a lower price than the cap, so a cap-only conversion would be wrong                            |
| `note_interest_converts`              | Note interest converts too, so a note gets more than its principal's worth of shares                           |
| `consistent_beyond_rounding`          | A stated percent or runway holds by the tolerance alone, not as the tool's figure rounded to its own places    |
| `net_burn_not_positive`               | Revenue covers the burn on those figures, so there is no net runway on them                                    |
| `current_burn_runway_longer`          | Runway on today's burn is longer than on the planned burn: say which one a runway claim uses                   |
| `runway_below_band`                   | Planned runway is under the tool's runway benchmark (a common benchmark, not a rule)                           |
| `dilution_above_band`                 | The investors get more than the tool's dilution benchmark in one round (a common benchmark, not a rule)        |

| `equity_runway_plan` flag          | What it means for the founder                                                                    |
| ---------------------------------- | ------------------------------------------------------------------------------------------------ |
| `cash_never_runs_out`              | Revenue covers the spend before the cash runs out, so that runway has no end and is not checked  |
| `cash_out_before_raise_lands`      | The cash goes below the floor before a later raise lands                                         |
| `milestone_short_on_plan`          | A raise does not reach a milestone, even on the plan                                             |
| `downside_short_where_plan_covers` | A raise reaches a milestone on the plan but not on the downside                                  |
| `covered_without_raise`            | The cash already reaches a milestone with no raise                                               |
| `start_raising_date_passed`        | With the months to raise given, the date to start raising is already at or past today            |
| `no_time_to_raise_given`           | Milestones were checked at their own month, with no time left to raise the next round            |
| `runway_below_band`                | A raise lasts under the tool's runway benchmark on the plan (a common benchmark, not a rule)     |
| `consistent_beyond_rounding`       | A stated runway holds by the tolerance alone, not as the tool's runway rounded to its own places |

With no milestone, no landing month and no months to raise in the call, as in step 2, only `cash_never_runs_out`,
`runway_below_band` and `consistent_beyond_rounding` can come back.

## Sources

- Y Combinator, "A guide to seed fundraising": https://www.ycombinator.com/library/4A-a-guide-to-seed-fundraising
- Andreessen Horowitz, "16 Startup Metrics" (2015): https://a16z.com/16-startup-metrics/

The seed guide gives the stage rule ("Do not spend too much time developing diligence documents for a seed round"),
what a seed executive summary holds (vision, product, team, traction, market size and minimum financials: revenue,
if any, and fundraising prior and current), its list of what not to do with investors ("Be dishonest in any way";
saying "you don't know yet" is fine), and its glossary's fully diluted shares, which count convertible securities in;
the calculator's basis leaves SAFEs and notes out, so step 2 asks which way the founder's cap table counts. "16
Startup Metrics" gives the traction lens what a definition must settle: bookings are not revenue, letters of intent
are neither, a month's bookings times twelve is not recurring revenue, active users need a stated definition, churn
and retention by cohort, net against gross burn, and cumulative charts. The six areas, the bank-to-area mapping, the
legal and cap-table rows, the checklist and its stage column, and the three tiers are this skill's own judgment,
unverified. The question bank is the vc-partner-meeting skill's own list, also unverified. The two-stage review
(attack, then refute with the founder's own material) is shared with the vc-positioning skill.

## Limits

- Not legal, tax or investment advice. It never says whether a document is legally sufficient, whether an
  assignment, a filing or a contract is valid, or what a tax election means; those are questions for the founder's
  lawyer or accountant.
- It never invents, backdates or strengthens a document, a figure, a customer, a signature or a date, and never helps
  leave out a known dispute or claim a partner would ask about. Asked to, it declines in one line and drafts a true
  answer and the question for the founder's lawyer instead.
- It never plays an investor, never speaks as or imitates a named investor, firm or author, and gives no score or
  readiness percentage.
- No investor research: no look-ups of funds, partners or their diligence lists, and no outreach.
- No arithmetic outside the equity calculator's tools. The cap table's own sums and today's percents are quoted, not
  computed.
- When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no figure
  in that tool's place: none worked by hand and none from a worked example, a made-up company's result. When it runs,
  end the answer, after any Close, with a short **Check it yourself** part: for each call whose figures the answer uses,
  the command line and version its Check it yourself text gives (with the fallback, the command run), quoted exactly,
  and any playground link it names; the part adds no figure.
- It works from the founder's text and document list, opens no folder of files, uploads nothing and sends nothing
  anywhere.
