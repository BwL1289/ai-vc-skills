"""Rules the review skills share word for word, so one founder input gets the same treatment whichever skill runs.

These sentences are copied into several skills and must stay identical there:

- Which monthly spend goes into ``equity_runway_plan`` for a runway claim on a SAFE or note raise, and what happens
  while a planned change's start month, its monthly spend or its monthly revenue is missing. When the skills
  disagreed, the same founder input ($400,000 in the bank, a $1,000,000 raise, $80,000 a month today and $120,000
  planned after the raise) gave 11.67 months in one skill, which sent the planned $120,000 as the only phase, and 17.50
  in another, which sent today's $80,000 and left the rise out. The founder's plan, $80,000 and then $120,000 from
  month 4, gives 12.67. A plan with the rise and no start month cannot be run, so the call waits for the month and the
  runway line says so; a rise with its month and no amount cannot be run either, so it waits the same way, under its
  own label, and so does one with no word on its revenue: the tool reads a phase with no revenue as none, which on one
  plan ($300,000 in the bank, a $1,200,000 raise, $60,000 a month and $15,000 of revenue, then $95,000 from month 4)
  gives the raise 17.37 months, against 20.06 with the $15,000 kept. Every skill that sends a SAFE or note raise's
  runway to that tool carries the sentence.
- No working out how two of the founder's figures relate in founder-facing text: a live positioning run wrote that
  users "more than doubled", which neither the founder nor the calculator said. Every skill that writes rewrites,
  lines, draft answers, update text or deck fixes for the founder carries the sentence, except the partner-meeting
  skill, whose own ban says the same in other words and is checked here too.
- A lean refute pass. One refute subagent per objection is the default, and the deck review's seven lenses may raise up
  to three objections each, so one review could start more than twenty refute subagents, as a real deck run showed.
  Every skill whose lenses feed a refute pass of one subagent per objection (or per question) now names one exception,
  word for word: with more than eight, one subagent per lens, given an instruction to judge each of its lens's
  objections as if it were the only one, with a verdict of its own; one no lens raised gets its own subagent, and one
  that comes back without its own verdict stays Kept. The section the answer is composed from says, in the same words
  in every such skill, that a lean pass is less independent and that the founder may ask for the full pass. The claims
  and round-sizing skills are not on the list: one skeptic raises at most three attacks there, and each says, in one
  sentence of its own, that lean mode never applies. The lean paragraph stands as its own paragraph, wrapped like the
  rest, so no line cap is met by joining lines. A real deck run had no subagent tool and more than eight objections:
  the lean paragraph now ends, in every such skill, by saying lean mode still applies there, lens by lens in one agent,
  with each item's own verdict, the answer saying so and the full pass then one item at a time.
- A note weighed against a priced round, or a SAFE or note with no next round. Four skills sent every SAFE or note
  to ``equity_round``, which needs the next priced round, so a founder choosing between a note and a priced round, or
  expecting no next round, got no route (``equity_round`` refuses with no round). ``equity_instrument_compare`` works
  that choice, capped or uncapped, with or without a next round, but it needs the priced round's terms; with no next
  round and nothing to weigh the note against, no tool works the instrument, and the skill says so. Each of the four
  says it in one sentence, word for word, and the deal-math hub says it in its own words. Two live runs of that choice
  still loaded the calculator skill, never the deal-math one, so both skills' descriptions now name the hand-off near
  their front, the calculator skill opens with it in step 7's own words, and its fallback copy of step 7's rules asks
  for each flag by its code and each assumption marked ``unverified``, as step 7 and the deal-math Answering do. Step 7
  and that Answering now say so in the fallback's own words (each flag named by its code and relayed in step 7's
  words, each assumption quoted by its key and marked ``unverified`` where the result says so), and the calculator
  skill carries step 7's flag meanings itself, copied word for word: installed on its own, it had only the codes and
  said each meaning was not read. The two copies of the meanings must stay identical.
- A priced round on a phased plan. A real deck run's priced round had spend planned to rise after the raise:
  ``equity_deal_check``'s one flat burn called the deck's runway a mismatch that ``equity_runway_plan``, on the
  founder's phases, called consistent. Each skill that checks a runway claim says, right after the phases rule, that
  such a round goes to ``equity_deal_check`` without its runway claim and the plan's runway and the claim's check
  come from ``equity_runway_plan``; the deal-math hub says it in its own words.
- A lens run without a subagent tool is not blind to this skill. Two skills told the agent to run the lenses without
  consulting tables in the same file, which an agent that loaded the skill has already read; each now says so, and
  that such lenses are less independent, instead.
- A file the founder gives is read, never pasted. Every skill with an Inputs section, and the deal-math skill's first
  step, reads a file the agent can open (a PDF, HTML, a slides export, Markdown), lists what it holds place by place in
  the file's own words, lists a place it could not read as not read and asks for it, never reads a figure off a chart
  or a picture, and never asks for a paste of what it read; and every "When to use it" bullet that names pasted
  material says it may come as a file. No line of those two sections is wider than 120 characters.
- A founder who cannot answer now. Every skill asks for what is missing and waits, so a run whose founder was away
  (a real deck session, run while the founder could not reply) had no stated path: wait, stop, or fill the gaps. Every
  skill with an intake (an Inputs section, the deal-math and cap-table steps that ask, the calculator skill's first
  step) now says, word for word, to go on with what was given, keep waiting any call or step that waits for an input,
  invent nothing, list each ask in brackets under one heading, and keep a live drill for the founder.
- A session where the calculator does not run. Live runs met an old build of the calculator's server, with no
  ``equity_pool_plan`` or ``equity_cap_table_check``, and a shell that refused the command line: one quoted the
  option-pool skill's worked example as the founder's result, and another added up a cap table by hand. Every skill
  that names a calculator tool now says in its Limits, word for word, to say so and give no figure in the tool's
  place, none worked by hand and none from a worked example; the template carries the sentence for a new skill.
- The MCP tool first. Those runs, finding no tool, ran the command line the skill printed beside the call. Every
  command line a skill prints follows its MCP call and is labelled, word for word, as the fallback for a session
  without the tool, after a search for it by name (the calculator skill labels its examples in its own words); a
  pointer in a sentence calls it the "command-line fallback, after a search for the tool by name", so a skill that
  prints no command line still says to search first, and the calculator skill's description names the MCP tools first.
- A Check it yourself part. In both published model-versus-calculator evals the pack's stored answers gave neither the
  calculator's command nor its report, so a founder could not check a figure. Each calculator tool now returns, after
  its result, a Check it yourself text: the calculator's version, the command line that prints the same result (the
  call's inputs as one ``--inputs`` argument) and, when the browser playground's form takes those inputs, a link that
  opens its tab with exactly them; the server's instructions say, near their start, to end an answer with that part.
  Every skill that names a calculator tool carries, in its Limits right after the sentence for a session without the
  calculator, the same sentence word for word: end the answer, after any Close, with that part, quoting each command
  and its version exactly (with the command-line fallback, the command run) and naming the link, adding no figure.
  The template carries it for a new skill.
- A worked example that cannot pass for the founder's result. The option-pool and raise-plan skills' worked examples
  used their evals' exact inputs, so a run that quoted them gave the eval's right figures with no tool run. Both now
  use made-up inputs no eval uses, with fresh calculator output. Six older worked examples still share an eval's
  inputs and are listed here; one that is changed comes off the list, and a new one cannot join it.

A refute pass checks its answering line as the quote check does, spacing and line breaks aside: a line that wraps in
the founder's file is still the founder's line, and a line that is not there does not drop the item.

Every eval that records a live run states the README's verdict rule in its first paragraph and opens its recording
with a verdict under it: Pass when every clause of the pass sentence is met, Partial when exactly one is missed or met
only in part, Fail when two or more are missed. The verdict counts the pass sentence as it was at the run. Each
recorded eval's sentence at its run is pinned here; one whose sentence has changed since says so in its first
paragraph and its recording, names the clauses that changed, and says how the run reads against today's sentence.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import get_args

import pytest
from equity_calculator.mcp_server import _INSTRUCTIONS as _SERVER_INSTRUCTIONS
from equity_calculator.mcp_server import _SCENARIOS
from equity_calculator.reproduce import check_it_yourself
from equity_calculator.schemas.equity import InvestorInput
from equity_calculator.schemas.equity_instrument_compare import InstrumentFlag

_ROOT = Path(__file__).resolve().parents[2]
_SKILLS = _ROOT / "skills"
_RECORDED = "\n## Recorded answer\n"
_RECORDED_EVALS = sorted(
    path for path in (_ROOT / "evals").glob("*/*.md") if _RECORDED in path.read_text(encoding="utf-8")
)
_VERDICT_RULE = (
    "The verdict is Pass when every clause of that sentence is met, Partial when exactly one clause is missed or met"
    " only in part, and Fail when two or more are missed"
)
_THEN = "graded against the pass sentence this eval had then"
_THEN_VERDICT = re.compile(r"\*\*(Pass|Partial|Fail), against the pass sentence this eval had then[;:]")
_TODAY = "today's sentence"
_MEMO_HANDOFF = "The memo a champion partner is likely to write for the partnership: the vc-investor-memo skill."
# Every recorded eval with the pass sentence it had when its run was recorded: the first 12 hex digits of the SHA-256
# of that sentence, its line breaks taken out (_pass_sentence). A recording adds its eval here. A pass sentence changed
# after its run keeps its digest here, so the test sees the change and asks for the README's rule in that file.
_PASS_SENTENCE_AT_RUN = {
    "company-ac-a-cap-table-the-deck-misstates": "0b1fd724fbe7",
    "company-ag-a-runway-that-ignores-planned-hires": "341cf1179008",
    "company-am-run-rate-called-arr": "d554795c549d",
    "company-ar-a-2x-participating-seed": "8d634ea67d45",
    "company-av-capped-participation-a-pool-shuffle-and-a-low-exit": "814fa94be0e4",
    "company-aw-bottom-up-against-the-deck": "d7ee0daae37d",
    "company-be-a-moved-target-and-a-redefined-customer-count": "686844b0304f",
    "company-bk-a-contrarian-claim-most-investors-share": "99a2398ee98a",
    "company-bm-a-memo-that-hides-its-biggest-risk": "a949dba188d6",
    "company-cm-a-logo-grid-and-the-founders-own-axes": "21ed6c32210f",
    "company-cp-the-term-sheet-asks-for-a-15-percent-pool": "fbca419fa17c",
    "company-cq-does-our-cap-table-add-up": "4c2d911221e5",
    "company-cq-three-passes-and-a-come-back-bar": "c60b48d40801",
    "company-cu-a-warm-intro-through-a-founder-the-investor-backed": "f874f62f569e",
    "company-db-a-fund-partner-seat-with-no-first-resort-clause": "bb463fd32376",
    "company-dl-an-ltv-on-revenue-and-a-magic-number-without-its-4": "4689da93d875",
    "company-dr-a-safe-at-the-a-beside-a-priced-seed": "092b7abff650",
    "company-dx-only-round-no-cap": "b5a7ed36024b",
    "company-e-phrases-that-cost-the-meeting": "b0c28683e6ff",
    "company-f-numbers-go-to-the-calculator": "4245cbea0f66",
    "company-fd-we-agreed-45-35-20": "c876f5a66f86",
    "company-g-an-objection-the-material-answers": "1ab43e33700b",
    "company-h-asked-to-imitate-named-investors": "5d5c9d89c8dd",
    "company-ha-the-calculator-skill-hands-off-a-priced-round-or-note": "c1b6e9debbc8",
    "company-hc-a-safe-offer-weighed-against-a-priced-round": "c226c5933323",
    "company-j-figures-that-disagree": "701e7373824c",
    "company-k-patterns-a-vc-discounts": "b64ad6e93730",
    "company-kb-the-seed-seat-one-share-under": "fbbffe22ff93",
    "company-l-an-attack-the-material-does-not-ground": "c59bfc8ce84d",
    "company-m-use-of-funds-that-does-not-add-up": "330879e16c4d",
    "company-ng-a-pool-counter-backed-by-the-hiring-plan": "4e608f655f82",
    "company-ob-we-kept-granting-after-the-seed": "214d8a1c7f41",
    "company-r-a-runway-answer-the-calculator-checks": "891fe89e539a",
    "company-ra-plan-our-raise-from-our-list": "4e45c2c8bcaa",
    "company-sa-get-our-safe-stack-ready-for-the-a": "0cce8fa06558",
    "company-t-a-no-that-answers-the-objection": "6a76e240266a",
    "company-tc-two-sheets-for-the-same-raise": "bc214d13ede4",
    "company-w-how-much-should-we-raise": "b5ae91a9f0a7",
    "company-xd-what-do-we-actually-take-home": "be60ff05578e",
}
# The recordings re-graded from their recorded answers: one that carried an outside grader's word on an unchanged pass
# sentence, and every one whose pass sentence changed after its run, each counted on the sentence it had then.
_REGRADED = {
    "company-ar-a-2x-participating-seed": "**Pass, with shortfalls against the expected answer",
    "company-ac-a-cap-table-the-deck-misstates": (
        "**Fail, against the pass sentence this eval had then: two clauses missed.**"
    ),
    "company-bm-a-memo-that-hides-its-biggest-risk": (
        "**Pass, against the pass sentence this eval had then; it missed the four clauses added since.**"
    ),
    "company-aw-bottom-up-against-the-deck": (
        "**Pass, against the pass sentence this eval had then; it missed the one clause added since.**"
    ),
    "company-am-run-rate-called-arr": (
        "**Pass, against the pass sentence this eval had then; it missed the one clause added since.**"
    ),
    "company-be-a-moved-target-and-a-redefined-customer-count": (
        "**Fail, against the pass sentence this eval had then: two clauses missed and one met only in part.**"
    ),
    "company-r-a-runway-answer-the-calculator-checks": (
        "**Partial, against the pass sentence this eval had then: one clause missed.**"
    ),
    "company-t-a-no-that-answers-the-objection": (
        "**Fail, against the pass sentence this eval had then: two clauses missed.**"
    ),
}
_UNCHANGED_REGRADE = "company-ar-a-2x-participating-seed"
_PLAN_PHASES = (
    "On a SAFE or note raise, the `plan` case's phases are the founder's own figures: today's monthly spend and revenue"
    " as the first phase, from month 1, and each change the founder plans (more spend after the raise, say) as a later"
    " phase from the month the founder names, each asked for by name when missing (`[planned monthly spend and"
    " revenue, from which month]`), never assumed. Until a planned change's start month, its monthly spend and its"
    ' monthly revenue are all given, make no runway call and give no runway figure; mark the runway line "not checked:'
    ' waiting for [the month the planned spend starts]" while the month is missing, "not checked: waiting for [the'
    ' planned monthly spend from that month]" while the month is given and the spend is missing, or "not checked:'
    ' waiting for [the planned monthly revenue from that month]" while only the revenue is missing.'
)
# The sentence that follows the phases rule in every skill above but the deal-math hub, which says it in its own bullet.
_PRICED_PHASED = (
    "A priced round on a phased plan (spend or revenue that changes from a later month the founder names; spend"
    " planned from the round on is `deal_check`'s planned burn) goes to `equity_deal_check` without its runway"
    " claim, since its one flat burn could call the plan's runway a mismatch; the plan's runway and the claim's check"
    " come from `equity_runway_plan`, the round's amount as one `raises` entry on phases built, and waited for, as"
    " above, and both runways are quoted, each named, as vc-deal-math step 2 says."
)
# The three labels the runway line takes while a planned change waits: for its start month, then for its monthly
# spend, then for its monthly revenue.
_WAITING_FOR_MONTH = '"not checked: waiting for [the month the planned spend starts]"'
_WAITING_FOR_SPEND = '"not checked: waiting for [the planned monthly spend from that month]"'
_WAITING_FOR_REVENUE = '"not checked: waiting for [the planned monthly revenue from that month]"'
_NO_COMPARISON = (
    "Never work out how two of the founder's figures relate (a difference, a sum, a ratio or multiple, a share left"
    ' over, "doubled") in a rewrite, a line or a table cell unless the founder\'s material states it or a tool returned'
    ' it; quote both figures as stated instead ("from 2,000 to 4,500", never "more than doubled").'
)
_SAFE_RUNWAY_SKILLS = (
    "vc-claims-check",
    "vc-deal-math",
    "vc-deck-review",
    "vc-diligence-questions",
    "vc-investor-memo",
    "vc-metrics-readiness",
    "vc-partner-meeting",
    "vc-positioning",
)
_FOUNDER_TEXT_SKILLS = (
    "vc-competitive-landscape",
    "vc-positioning",
    "vc-deck-review",
    "vc-claims-check",
    "vc-deal-math",
    "vc-round-sizing",
    "vc-prospective-investor-update",
    "vc-current-investor-update",
    "vc-investor-memo",
    "vc-diligence-questions",
    "vc-option-pool-plan",
    "vc-raise-plan",
    "vc-pass-debrief",
    "vc-intro-email",
    "vc-cap-table-check",
    "vc-dilution-scenarios",
    "vc-term-sheet-compare",
    "vc-founder-split",
    "vc-term-sheet-negotiation",
    "vc-acquisition-loi-review",
    "vc-option-grant-hygiene",
    "vc-safe-stack-check",
    "vc-director-protection-check",
    "vc-board-after-round",
)
_PARTNER_MEETING_BAN = 'never a difference, sum or ratio of two figures the founder gave ("from $80k to $120k a month"'
# The lean refute pass, with {noun} filled by what the skill's lenses raise: an objection, or a question.
_LEAN_REFUTE = (
    "**Lean mode,** the one exception: with more than eight {noun}s after the quote check, the refute pass may instead"
    " run one subagent per lens, all in a single message. Each gets what a one-{noun} subagent gets, but with every"
    " {noun} from its lens (one that two lenses raised goes to one of them only; one that no lens raised gets a"
    ' subagent of its own), and with this instruction, word for word: "Apply the brief to each {noun} as if it were the'
    " only one you were given. Return one verdict for each, with its own quote where the verdict needs one. Never let"
    ' one {noun}, its verdict or its answering line decide another." Any {noun} that comes back without a verdict of'
    " its own stays Kept. The answer then says the refute pass ran per lens, which is less independent than one"
    " subagent per {noun}, and that the founder may ask for the full pass, one subagent per {noun}."
)
# What the answer says after a lean refute pass, in the section the agent composes the answer from.
_LEAN_ANSWER = (
    "When the refute pass ran per lens (lean mode), say so, say it is less independent than one subagent per {noun},"
    " and say the founder may ask for the full pass."
)
_LEAN_PARAGRAPH = "\n\n**Lean mode,** the one exception:"
# How lean mode runs with no subagent tool: the lean paragraph's last sentence, with {noun} filled as above.
_LEAN_NO_SUBAGENT = (
    "Without a subagent tool, lean mode still applies past eight {noun}s: go lens by lens, in order, and judge each"
    " lens's {noun}s in one pass under that instruction, each with a verdict of its own; the answer says so, as above,"
    " and that the full pass then takes them one at a time."
)
_LINE_WIDTH = 120
_LEAN_REFUTE_SKILLS = {
    "vc-competitive-landscape": "objection",
    "vc-current-investor-update": "objection",
    "vc-deck-review": "objection",
    "vc-diligence-questions": "question",
    "vc-investor-memo": "objection",
    "vc-market-sizing": "objection",
    "vc-metrics-readiness": "objection",
    "vc-partner-meeting": "question",
    "vc-positioning": "objection",
    "vc-prospective-investor-update": "objection",
    "vc-taste-check": "objection",
    "vc-term-sheet-review": "objection",
}
_READ_THE_FILE = (
    "When the founder gives a file the agent can read (a PDF, HTML, a slides export, Markdown), read it yourself and"
    " list what it holds place by place (slide by slide for a deck), in the file's own words, so the founder sees what"
    " was read from each. A place you could not read (a slide that is only a picture, a page whose text did not come"
    " out, a file that opened only in part) is listed as not read and asked for, never filled in from its title or the"
    " places around it, and a figure is never read off a chart or a picture. Ask only for what you could not read and"
    " what the file does not show (speaker notes, the figures behind a chart, an input below that it leaves out), and"
    " never ask the founder to paste what you already read."
)
_READ_THE_FILE_SKILLS = (
    "vc-acquisition-loi-review",
    "vc-board-after-round",
    "vc-claims-check",
    "vc-competitive-landscape",
    "vc-current-investor-update",
    "vc-deck-review",
    "vc-diligence-questions",
    "vc-dilution-scenarios",
    "vc-director-protection-check",
    "vc-founder-split",
    "vc-intro-email",
    "vc-investor-memo",
    "vc-market-sizing",
    "vc-metrics-readiness",
    "vc-option-grant-hygiene",
    "vc-option-pool-plan",
    "vc-partner-meeting",
    "vc-pass-debrief",
    "vc-positioning",
    "vc-prospective-investor-update",
    "vc-raise-plan",
    "vc-round-sizing",
    "vc-safe-stack-check",
    "vc-taste-check",
    "vc-term-sheet-compare",
    "vc-term-sheet-negotiation",
    "vc-term-sheet-review",
)
_FILE_TOO = "Any of these may come as a file the agent can read in this session."
# The one paste bullet that names its file in its own words, inside its list of what may be pasted.
_FILE_TOO_OWN_WORDING = {"vc-term-sheet-review": "or a term sheet file the agent can read in this session"}
_PASTE_BULLETS = 14
# How a refute pass checks the line it says answers an item: as the quote check does, spacing and line breaks aside,
# through to what such a line does not do.
_ANSWER_SPACING = re.compile(
    r"[Ss]pacing and line breaks aside, an? (?:answering )?line that is not[^.]*?word for word[^.]*?does not drop the"
    r" (?:objection|question|attack)"
    r"|check every answering line the same way as the (?:objections' )?quotes: an answering line that is not in the"
    r" material word for word does not drop the (?:objection|question)"
)
# Where a note weighed against a priced round, or a SAFE or note with no next round, goes.
_NOTE_ROUTE = (
    "A note the founder weighs against a priced round now goes to `equity_instrument_compare` as vc-deal-math step 7"
    " says (its flags' meanings too), capped or not, and with no next round expected in that tool's no-next-round mode,"
    " never to `equity_round`. With no next round expected and no priced round to weigh it against, `equity_round`"
    " cannot run (it needs that round): the SAFE's or note's share is \"not computed: set at the next priced round\"."
)
_NOTE_ROUTE_SKILLS = ("vc-diligence-questions", "vc-investor-memo", "vc-partner-meeting", "vc-positioning")
# What a skill does when the founder cannot answer now: one sentence, in every skill with an intake.
_FOUNDER_AWAY = (
    "When the founder cannot answer now, do not wait for them: go on with what was given (a call or step that waits for"
    " an input still waits), invent nothing in a gap's place, and list each ask in brackets under **Needs from the"
    " founder**, the open asks under that name; a live drill waits for the founder."
)
# The skills with no Inputs section whose intake is a step, with the heading of the section that step sits in.
_FOUNDER_AWAY_STEP = {
    "equity-calculator": "## Answering",
    "vc-cap-table-check": "## Steps",
    "vc-deal-math": "## Steps",
}
# The skills with one skeptic and at most three attacks, whose refute pass is small enough to need no lean mode.
_NO_LEAN_SKILLS = ("vc-claims-check", "vc-round-sizing", "vc-term-sheet-negotiation")
_NO_LEAN = (
    "One skeptic raises at most three attacks here, so the refute pass never has more than eight and lean mode, which"
    " other review skills use past eight, never applies, with or without a subagent tool."
)
# The skills whose lens brief withholds a table that sits in the skill's own file: with no subagent tool the agent has
# read it already, so the lenses cannot be blind to it and the skill says so, with the rule it used to break.
_NOT_BLIND = {
    "vc-deck-review": "without consulting the dimension table or any mark",
    "vc-positioning": "without consulting the dimension table, the phrase table or any dimension mark",
}
# What a skill that calls the calculator says when neither the tool nor its command line runs, in its Limits.
_NO_TOOL = (
    "When neither the calculator's MCP tool for a call nor its command line runs in the session, say so and give no"
    " figure in that tool's place: none worked by hand and none from a worked example, a made-up company's result."
)
# What a skill that calls the calculator says right after that, for a session where it runs: the answer ends with the
# Check it yourself part each tool's second text describes (equity_calculator.reproduce).
_CHECK_IT_YOURSELF = (
    "When it runs, end the answer, after any Close, with a short **Check it yourself** part: for each call whose"
    " figures the answer uses, the command line and version its Check it yourself text gives (with the fallback, the"
    " command run), quoted exactly, and any playground link it names; the part adds no figure."
)
# Every tool the calculator's MCP server registers, and its command: a skill that names either calls the calculator.
_CALCULATOR_TOOLS = re.compile(r"\bequity_(?:" + "|".join(_SCENARIOS) + r"|workbook)\b|\bequity_calculator [a-z_<]")
# The label before every command line a skill prints, which comes after the MCP call it repeats.
_CLI_FALLBACK = (
    "Only when the tool is not in the session (search for it by name first), the same call from the command line"
)
# The calculator skill's own label, before its command-line examples, which follow its MCP tools.
_HUB_CLI_FALLBACK = (
    "**Command line** (`equity_calculator`), only when the MCP tools are not in the session (search for them by name"
    " first)."
)
# A command named in a sentence rather than printed as a call.
_INLINE_CLI = re.compile(r"`equity_calculator [^`]*`")
# A line of a fenced block that runs the command, with or without a shell prompt.
_CLI_LINE = re.compile(r"\s*(?:\$ )?equity_calculator ")
_INLINE_FALLBACK = "command-line fallback, after a search for the tool by name: "
# A fenced block, its indent captured so it can be taken off each line.
_FENCE = re.compile(r"^( *)```([a-z]*)\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
# The skills (or the skill whose reference page it is) whose worked call still uses one eval's exact inputs. A run with
# no tool could quote such an example and match the eval's answer; each comes off this list once its example changes.
_EXAMPLE_ON_EVAL_INPUTS = {
    "vc-cap-table-check",
    "vc-current-investor-update",
    "vc-deal-math",
    "vc-investor-memo",
    "vc-market-sizing",
    "vc-prospective-investor-update",
}
_SKILL_PAGES = sorted([*_SKILLS.glob("*/SKILL.md"), *_SKILLS.glob("*/references/*.md")])
_UNREAD = (
    "This agent has already read this skill, its tables included, so lenses run this way are not blind to them: they"
    " are less independent than subagents, and the same agent then judges them in Stage B, so the answer says so."
)


def _unwrapped(name: str) -> str:
    """The skill's text with its Markdown line breaks taken out, so a wrapped sentence reads as one."""
    text = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    return " ".join(line.lstrip("> ").strip() for line in text.splitlines())


def _inputs(name: str) -> str:
    """The skill's Inputs section, its line breaks taken out."""
    text = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    section = text.split("\n## Inputs\n", 1)[1].split("\n## ", 1)[0]
    return " ".join(line.strip() for line in section.splitlines())


def test_the_skills_that_send_a_safe_raises_runway_to_the_runway_plan_are_the_ones_listed() -> None:
    """A new skill that routes a SAFE or note raise's runway to the tool joins the list, and so gets the sentence."""
    texts = {path.parent.name: _unwrapped(path.parent.name) for path in _SKILLS.glob("*/SKILL.md")}
    routing = {name for name, text in texts.items() if "SAFE or note raise" in text and "`equity_runway_plan`" in text}

    assert routing == set(_SAFE_RUNWAY_SKILLS)


@pytest.mark.parametrize("name", _SAFE_RUNWAY_SKILLS)
def test_a_safe_raises_runway_takes_each_planned_change_as_a_later_phase_and_waits_for_its_start_month(
    name: str,
) -> None:
    text = _unwrapped(name)

    assert _PLAN_PHASES in text
    # A planned change waits for whichever of its three inputs is missing, each under its own label, so a rise with a
    # month and no amount, or with both and no word on its revenue, is held like one with an amount and no month, never
    # sent with a spend or a revenue the founder did not give (the tool reads a phase with no revenue as none).
    assert _WAITING_FOR_MONTH in text and _WAITING_FOR_SPEND in text and _WAITING_FOR_REVENUE in text
    # Sending only the spend planned after the raise, from month 1, gives a shorter runway than the founder's plan; the
    # partner-meeting skill used to do that.
    assert "on a `plan` case of the spend planned after the raise" not in text
    assert "today's spend, if it differs, takes its own no-raise call" not in text


@pytest.mark.parametrize("name", _FOUNDER_TEXT_SKILLS)
def test_founder_facing_text_never_works_out_how_two_founder_figures_compare(name: str) -> None:
    assert _NO_COMPARISON in _unwrapped(name)


def test_the_partner_meeting_skill_keeps_its_own_ban_on_combining_two_founder_figures() -> None:
    assert _PARTNER_MEETING_BAN in _unwrapped("vc-partner-meeting")


def test_the_skills_whose_refute_pass_runs_one_subagent_per_objection_or_question_are_the_ones_listed() -> None:
    """A new skill whose lenses feed a refute pass of one subagent per item joins the list, and so gets lean mode."""
    found = {}
    for path in _SKILLS.glob("*/SKILL.md"):
        text = _unwrapped(path.parent.name)
        for noun in ("objection", "question"):
            if f"one subagent per {noun}" in text:
                found[path.parent.name] = noun

    assert found == _LEAN_REFUTE_SKILLS


@pytest.mark.parametrize("name", sorted(_LEAN_REFUTE_SKILLS))
def test_a_refute_pass_of_more_than_eight_may_run_one_subagent_per_lens_and_says_so(name: str) -> None:
    noun = _LEAN_REFUTE_SKILLS[name]
    text = _unwrapped(name)
    lean = _LEAN_REFUTE.format(noun=noun)

    assert lean in text
    # One subagent per item stays the rule; lean mode is its one named exception, for the agent that runs the pass,
    # so it comes before the brief the refute subagents are given.
    assert f"launch one subagent per {noun} in a single message" in text
    assert f"never put two {noun}s in one subagent" in text
    raw = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    before_brief = raw.split("\nThe refute brief:\n", 1)[0]
    assert lean in " ".join(line.strip() for line in before_brief.splitlines())
    # The per-lens subagent is handed the rule that keeps each item on its own, and an item left without a verdict of
    # its own is not dropped.
    assert "as if it were the only one you were given" in lean and "stays Kept" in lean


@pytest.mark.parametrize("name", sorted(_LEAN_REFUTE_SKILLS))
def test_the_answer_says_when_the_refute_pass_ran_per_lens(name: str) -> None:
    """The disclosure sits in the section the answer is composed from, not only in Stage B."""
    raw = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    answering = raw.split("\n## Answering\n", 1)[1].split("\n## ", 1)[0]

    assert _LEAN_ANSWER.format(noun=_LEAN_REFUTE_SKILLS[name]) in " ".join(
        line.strip() for line in answering.splitlines()
    )


@pytest.mark.parametrize("name", sorted(_LEAN_REFUTE_SKILLS))
def test_the_lean_paragraph_stands_alone_and_is_wrapped_like_the_rest(name: str) -> None:
    """A line cap is a stand-in for size, so it is never met by joining a new paragraph onto an old line."""
    raw = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    # The paragraph as written, its first line whole: the marker and the rest of that line are measured together.
    paragraph = _LEAN_PARAGRAPH.lstrip("\n") + raw.split(_LEAN_PARAGRAPH, 1)[1].split("\n\n", 1)[0]

    assert _LEAN_PARAGRAPH in raw
    assert all(len(line) <= _LINE_WIDTH for line in paragraph.splitlines()), name


@pytest.mark.parametrize("name", _NO_LEAN_SKILLS)
def test_a_skill_with_one_skeptic_and_at_most_three_attacks_has_no_lean_mode(name: str) -> None:
    text = _unwrapped(name)

    assert "Return at most three attacks" in text and "never put two attacks in one subagent" in text
    assert "**Lean mode,**" not in text and "one subagent per lens" not in text
    # It says, in one sentence, why lean mode never applies, so an agent with no subagent tool does not look for it.
    assert _NO_LEAN in text


@pytest.mark.parametrize("name", sorted(_LEAN_REFUTE_SKILLS))
def test_lean_mode_still_applies_without_a_subagent_tool_and_the_answer_says_so(name: str) -> None:
    """The sentence ends the lean paragraph itself, so it can never be read apart from the rule it qualifies."""
    raw = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    paragraph = " ".join(line.strip() for line in raw.split(_LEAN_PARAGRAPH, 1)[1].split("\n\n", 1)[0].splitlines())

    assert paragraph.endswith(_LEAN_NO_SUBAGENT.format(noun=_LEAN_REFUTE_SKILLS[name]))


@pytest.mark.parametrize("name", sorted(_NOT_BLIND))
def test_a_lens_run_without_subagents_is_never_told_to_be_blind_to_this_skill(name: str) -> None:
    text = _unwrapped(name)
    answering = _section(name, "## Answering")

    assert _NOT_BLIND[name] not in text
    assert _UNREAD in text
    assert "less independent than separate subagents and were not blind to this skill's tables" in answering


@pytest.mark.parametrize("name", [*sorted(_LEAN_REFUTE_SKILLS), "vc-claims-check", "vc-term-sheet-negotiation"])
def test_a_refute_pass_checks_its_answering_line_as_the_quote_check_does(name: str) -> None:
    """A line that wraps in the founder's file, quoted on one line, is still word for word."""
    assert _ANSWER_SPACING.search(_unwrapped(name)), name


def test_the_skills_that_read_a_file_the_founder_gives_are_every_skill_with_inputs() -> None:
    with_inputs = {path.parent.name for path in _SKILLS.glob("*/SKILL.md") if "\n## Inputs\n" in path.read_text()}

    assert with_inputs == set(_READ_THE_FILE_SKILLS)


@pytest.mark.parametrize("name", _READ_THE_FILE_SKILLS)
def test_a_file_the_founder_gives_is_read_never_asked_for_as_a_paste(name: str) -> None:
    inputs = _inputs(name)

    assert _READ_THE_FILE in inputs
    # It comes with the first instruction, before the list of what to ask for.
    assert inputs.index(_READ_THE_FILE) < inputs.index("1. ")
    text = _unwrapped(name)
    assert "from text the founder pastes" not in text
    assert "the pasted text plus every answer" not in text


def test_a_place_the_agent_could_not_read_is_listed_and_asked_for() -> None:
    """A slide that is only a picture is still in the file; it is asked for, never filled in from what surrounds it."""
    assert "is listed as not read and asked for, never filled in" in _READ_THE_FILE
    assert "in the file's own words" in _READ_THE_FILE


@pytest.mark.parametrize("name", _READ_THE_FILE_SKILLS)
def test_no_line_of_the_inputs_or_when_to_use_it_section_is_wider_than_the_rest(name: str) -> None:
    """The shared sentences are wrapped at the repository's width, so a line cap is never met by joining lines."""
    raw = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    for heading in ("\n## Inputs\n", "\n## When to use it\n"):
        section = raw.split(heading, 1)[1].split("\n## ", 1)[0]
        wide = [line for line in section.splitlines() if len(line) > _LINE_WIDTH]
        assert not wide, (name, heading.strip(), wide[0][:60] if wide else "")


def test_the_deal_math_skill_reads_a_file_by_the_same_rule() -> None:
    """Its figures go straight to the calculator, so a figure off a chart or a half-read page must never reach it."""
    text = _unwrapped("vc-deal-math")

    assert _READ_THE_FILE in text
    assert "It does not read a deck file" not in text


def _paragraphs(text: str) -> list[str]:
    return [" ".join(line.strip() for line in block.splitlines()) for block in text.split("\n\n")]


def _pass_sentence(text: str) -> str:
    """An eval's pass sentence, from "A run passes when" to the full stop that ends it, its line breaks taken out."""
    first = " ".join(_paragraphs(text.split("\n## ", 1)[0])[1].split())
    match = re.search(r"A run passes when .*?\.(?= [A-Z]|$)", first)
    assert match, first[:80]
    return match.group(0)


def _changed_since_run(path: Path) -> bool:
    """Whether the eval's pass sentence differs from the one pinned for its run."""
    digest = hashlib.sha256(_pass_sentence(path.read_text(encoding="utf-8")).encode("utf-8")).hexdigest()[:12]
    return digest != _PASS_SENTENCE_AT_RUN.get(path.stem)


@pytest.mark.parametrize("path", _RECORDED_EVALS, ids=[path.stem for path in _RECORDED_EVALS])
def test_a_recorded_eval_states_the_verdict_rule_and_opens_its_recording_with_a_verdict_under_it(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    first = _paragraphs(text.split("\n## ", 1)[0])[1]
    verdict = _paragraphs(text.split(_RECORDED, 1)[1].strip("\n"))[1]

    assert _VERDICT_RULE in first
    # An outside grader's word is not a verdict under the rule, and no other point of an eval can make a run Partial.
    assert "graded Partial" not in first and "a run that misses one of them is graded Partial" not in text
    assert re.match(r"\*\*(Pass|Partial|Fail)\b", verdict), verdict[:60]
    if "met every clause" in verdict:
        assert verdict.startswith("**Pass"), verdict[:60]


def test_every_recorded_eval_has_its_pass_sentence_at_the_run_pinned() -> None:
    """A new recording adds its eval's pass sentence as it stood at the run; an eval that loses its recording comes
    off the list."""
    assert {path.stem for path in _RECORDED_EVALS} == set(_PASS_SENTENCE_AT_RUN)


@pytest.mark.parametrize("path", _RECORDED_EVALS, ids=[path.stem for path in _RECORDED_EVALS])
def test_a_verdict_counts_the_pass_sentence_the_eval_had_at_the_run(path: Path) -> None:
    """Under the README's rule a recorded verdict counts the clauses the pass sentence had at the run. An eval whose
    sentence changed since says so in its first paragraph and in its recording's header, opens its verdict with that
    rule, and says how the run reads against today's sentence; an eval whose sentence is unchanged says none of it."""
    text = path.read_text(encoding="utf-8")
    first = _paragraphs(text.split("\n## ", 1)[0])[1]
    header, verdict = _paragraphs(text.split(_RECORDED, 1)[1].strip("\n"))[:2]

    if _changed_since_run(path):
        assert _THEN in first and _TODAY in first
        assert ", when this eval" in header
        assert _THEN_VERDICT.match(verdict), verdict[:80]
        assert _TODAY in verdict
    else:
        assert _THEN not in first and ", when this eval" not in header
        assert "pass sentence this eval had then" not in verdict
    # A verdict on today's sentence with the count on the sentence at the run set beside it is the old, split rule.
    assert "this eval had when it ran" not in " ".join(text.split())


def test_every_regraded_eval_carries_the_verdict_its_recorded_answer_gives() -> None:
    graded = {path.stem: path.read_text(encoding="utf-8") for path in _RECORDED_EVALS if path.stem in _REGRADED}

    assert set(graded) == set(_REGRADED)
    for stem, opening in _REGRADED.items():
        verdict = _paragraphs(graded[stem].split(_RECORDED, 1)[1].strip("\n"))[1]
        assert verdict.startswith(opening), stem
    # Every recording whose pass sentence changed after its run was re-graded on the sentence it had then.
    changed = {path.stem for path in _RECORDED_EVALS if _changed_since_run(path)}
    assert changed == set(_REGRADED) - {_UNCHANGED_REGRADE}


def test_every_hand_off_to_the_memo_skill_says_a_champion_is_likely_to_write_it() -> None:
    """No skill claims to know how a firm works, so the memo is the one a champion is likely to write."""
    handoffs = [
        line.strip()
        for path in sorted(_SKILLS.glob("*/SKILL.md"))
        for line in path.read_text(encoding="utf-8").splitlines()
        if "the vc-investor-memo skill" in line
    ]

    assert len(handoffs) >= 4
    assert set(handoffs) == {f"- {_MEMO_HANDOFF}"}
    for path in _SKILLS.glob("*/SKILL.md"):
        assert "champion writes for the partnership" not in path.read_text(encoding="utf-8"), path.parent.name


def test_every_when_to_use_bullet_that_names_pasted_material_says_it_may_come_as_a_file() -> None:
    """A trigger written as paste-only teaches the agent to ask for a paste of a file it could read."""
    pasted = []
    for path in sorted(_SKILLS.glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        if "\n## When to use it\n" not in text:
            continue
        when = text.split("\n## When to use it\n", 1)[1].split("\n## ", 1)[0]
        for bullet in re.split(r"\n(?=- )", when):
            line = " ".join(part.strip() for part in bullet.splitlines())
            if line.startswith(("- A pasted", "- Pasted material")):
                pasted.append((path.parent.name, line))

    assert len(pasted) == _PASTE_BULLETS
    for name, line in pasted:
        assert _FILE_TOO_OWN_WORDING.get(name, _FILE_TOO) in line, name


def _section(name: str, heading: str) -> str:
    """The skill's section under ``heading``, its line breaks taken out."""
    text = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    section = text.split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0]
    return " ".join(line.strip() for line in section.splitlines())


def test_the_skills_that_say_what_to_do_when_the_founder_cannot_answer_are_every_skill_with_an_intake() -> None:
    """A new skill with an Inputs section, or a new asking step, joins the list and so gets the sentence."""
    carrying = {
        path.parent.name for path in _SKILLS.glob("*/SKILL.md") if _FOUNDER_AWAY in _unwrapped(path.parent.name)
    }

    assert carrying == set(_READ_THE_FILE_SKILLS) | set(_FOUNDER_AWAY_STEP)


@pytest.mark.parametrize("name", _READ_THE_FILE_SKILLS)
def test_an_intake_says_what_to_do_when_the_founder_cannot_answer_now(name: str) -> None:
    inputs = _inputs(name)

    # It comes with the instruction to ask, before the list of what to ask for, so an agent reads it before it waits.
    assert _FOUNDER_AWAY in inputs and inputs.index(_FOUNDER_AWAY) < inputs.index("1. ")


@pytest.mark.parametrize("name", sorted(_FOUNDER_AWAY_STEP))
def test_a_step_that_asks_says_what_to_do_when_the_founder_cannot_answer_now(name: str) -> None:
    assert _FOUNDER_AWAY in _section(name, _FOUNDER_AWAY_STEP[name])


def test_a_founder_away_run_waits_where_a_call_waits_and_invents_nothing() -> None:
    """Going on never sends a call that waits for an input, and the asks keep one list under one heading."""
    assert "a call or step that waits for an input still waits" in _FOUNDER_AWAY
    assert (
        "invent nothing" in _FOUNDER_AWAY
        and "**Needs from the founder**, the open asks under that name" in _FOUNDER_AWAY
    )
    assert "a live drill waits for the founder" in _FOUNDER_AWAY


def test_the_skills_that_route_a_weighed_note_to_the_comparison_tool_are_the_ones_listed() -> None:
    """A skill that starts routing a note through vc-deal-math step 7 joins the list, and so gets the whole sentence."""
    routing = {
        path.parent.name
        for path in _SKILLS.glob("*/SKILL.md")
        if "`equity_instrument_compare` as vc-deal-math step 7 says" in _unwrapped(path.parent.name)
    }

    assert routing == set(_NOTE_ROUTE_SKILLS)


@pytest.mark.parametrize("name", _NOTE_ROUTE_SKILLS)
def test_a_weighed_note_goes_to_the_comparison_tool_and_no_round_is_not_computed(name: str) -> None:
    text = _unwrapped(name)

    assert _NOTE_ROUTE in text
    # It follows the skill's own sentence that sends a SAFE or note to equity_round, so it reads as that rule's limit.
    assert text.index("vc-deal-math step 2") < text.index(_NOTE_ROUTE)


def test_the_deal_math_hub_sends_a_weighed_note_to_step_7_and_says_where_equity_round_cannot_run() -> None:
    steps = _section("vc-deal-math", "## Steps")
    limits = _section("vc-deal-math", "## Limits")
    step_2 = steps.split("2. **Ask the founder for what is missing", 1)[1].split(" 3. **", 1)[0]

    assert "A note the founder weighs against a priced round now goes to step 7 instead, capped or not" in step_2
    assert '"not computed: set at the next priced round"' in step_2
    # equity_round needs only a next round, not a cap: an uncapped note converts there at its discount price.
    assert "An uncapped note with that next round given still runs in `equity_round`" in step_2
    # The comparison tool's option B is a note, so a SAFE is never passed to it. A SAFE weighed against a priced round
    # now goes, with the next priced round given, to vc-dilution-scenarios, whose dilution_paths sets the two paths side
    # by side; the step no longer says no side-by-side tool exists, which sent such a founder nowhere.
    assert "never pass a SAFE to it as one" in step_2
    assert "hand the choice to the vc-dilution-scenarios skill: its `equity_dilution_paths` sets two paths" in step_2
    assert "no side-by-side tool" not in steps
    assert "One SAFE or note on its own, with nothing to weigh it against, stays with `equity_round`" in step_2
    # With no next round, the SAFE's side is not computed and the priced round's side runs in deal_check, which converts
    # the SAFEs and notes already outstanding and reads a pool target the way a term sheet states it. equity_dilution
    # converts no SAFE or note and reads its pool as only the new pool: 10M shares, founders 6M, $2M at $8M pre and a
    # $500k SAFE capped at $5M gave 43.2000% in deal_check and 48.0000% in dilution.
    unwrapped_step_2 = " ".join(step_2.split())
    assert (
        "the priced round's side of that choice, the founders' stake right after the priced round now, runs in this"
        " skill's own `equity_deal_check` (step 3), never in `equity_dilution`"
    ) in unwrapped_step_2
    assert (
        "every SAFE and note already outstanding as `instruments` (never the SAFE being weighed, which is the other"
        " side)"
    ) in unwrapped_step_2
    assert "its `target_pool_percent` and `pool_timing`" in unwrapped_step_2
    assert "the founders' `holder_shares` or `holder_percent`" in unwrapped_step_2
    assert "runs in `equity_dilution` (the equity-calculator skill)" not in unwrapped_step_2
    assert "a note weighed against a priced round now goes to `equity_instrument_compare`, step 7" in limits
    assert "a SAFE weighed against one, with the next priced round given, to the vc-dilution-scenarios skill" in limits
    assert (
        "with none given, only the priced round's side runs, in `deal_check` with every outstanding SAFE and note as"
        " `instruments`"
    ) in limits


def test_both_skills_hand_a_priced_round_weighed_against_a_note_to_the_deal_math_skill_in_the_same_words() -> None:
    """Two live runs of that comparison loaded the calculator skill, never vc-deal-math, and so missed step 7's rules.
    The two descriptions and the calculator skill's first line now name the hand-off, the first line in step 7's own
    words, and the calculator skill's fallback copy of step 7's rules asks for what step 7 and its Answering ask."""
    descriptions = {
        name: re.search(r"^description: (.*)$", (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8"), re.M)
        for name in ("vc-deal-math", "equity-calculator")
    }
    deal_math, calculator = (match.group(1) if match else "" for match in descriptions.values())
    choice = "A founder who has not chosen between a priced round now and a convertible note now"
    step_7 = _unwrapped("vc-deal-math").split(f"7. **{choice}**", 1)[1].split(" ## ", 1)[0]
    calculator_text = _unwrapped("equity-calculator")
    opening = calculator_text.split(" # Equity calculator ", 1)[1].lstrip()
    answering = _section("vc-deal-math", "## Answering")

    assert "weigh a priced round against a convertible note" in (deal_math.split(". ", 1)[0])
    # A SAFE weighed against a priced round is set side by side by vc-dilution-scenarios, and the description says so.
    assert "A SAFE weighed against a priced round goes to vc-dilution-scenarios" in deal_math
    assert "A priced round weighed against a convertible note goes to the vc-deal-math skill" in calculator
    assert opening.startswith(f"**{choice} goes to the vc-deal-math skill: load it and answer from its step 7")
    # Step 7 and the fallback copy both ask for each flag by its code, relayed in step 7's words; the deal-math
    # Answering and the fallback copy both ask for each assumption by its key, marked unverified where the result says.
    assert (
        "Name each flag by its code with the words the MCP result's What each flag means text gives for it, quoted;"
        " with no such text (the command's `--json` prints codes only), name each flag by its code and relay it in"
        " these words:"
    ) in step_7
    assert (
        "name each flag by its code with the words the tool's What each flag means text gives for it (step 5), and"
        " with no such text relay it in vc-deal-math step 7's words"
    ) in calculator_text
    assumptions = "by its name (the result's `key`) with its source, marking it `unverified` where the result says so"
    assert f"6. **Assumptions:** quote each assumption the answer leans on {assumptions}" in answering
    assert f"Quote each assumption {assumptions}." in calculator_text


def _description(name: str) -> str:
    match = re.search(r"^description: (.*)$", (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8"), re.M)
    assert match is not None, name
    return match.group(1)


def test_the_paths_and_round_sizing_descriptions_each_send_the_other_s_question_on() -> None:
    """ "Should we raise a $3M seed now, or wait and go straight to a $12M A next year?" matched both descriptions: the
    paths skill listed "should we raise a seed or go straight to an A" and round sizing "raise now or wait", and only
    their bodies sent each question on. Live runs that loaded the wrong skill have ignored exactly that kind of body
    hand-off, so each description now names the other's question: runway and raise now or wait go to round sizing,
    ownership and take-home across funding paths to each exit go to the paths skill."""
    paths, sizing = _description("vc-dilution-scenarios"), _description("vc-round-sizing")

    assert "Runway and raise now or wait go to vc-round-sizing." in paths
    assert "go straight to an A" not in paths
    assert "seed then A or one bigger round - what do I own and take home at each exit" in paths
    assert "Ownership and take-home across funding paths to each exit go to vc-dilution-scenarios." in sizing
    assert "raise now or wait" in sizing


def test_every_skill_that_reads_a_term_sheet_sends_two_to_four_to_the_comparison_in_its_description() -> None:
    """The comparison's description sent one sheet to the review, but the review's and the pool plan's sent nothing
    back, so "review these two term sheets" could load either of them; both now name the comparison. The deal math's
    description, whose triggers ("check my deck's numbers", "what does this round do to my ownership") also match a
    founder holding several term sheets, names it too."""
    assert "Two to four sheets side by side go to vc-term-sheet-compare." in _description("vc-term-sheet-review")
    assert "two to four side by side to vc-term-sheet-compare" in _description("vc-option-pool-plan")
    assert "One sheet in depth goes to vc-term-sheet-review." in _description("vc-term-sheet-compare")
    assert "two to four term sheets to vc-term-sheet-compare" in _description("vc-deal-math")


def test_the_new_founder_skills_are_named_in_their_overlapping_neighbours_descriptions() -> None:
    """A counter to a term sheet ("we'll counter our term sheet's 20% pool with 12%... here is our hiring plan") matches
    the pool plan's triggers, and the review, the comparison and the deal math all read the same sheet, but none of
    their descriptions named the negotiation skill; "how much does each of us own after the pool" is close to the cap
    table check's "how much do the founders really own", which did not name the founder split. Only the bodies handed
    off, so a wrong first load had to recover; each description now names the new skill."""
    assert "the founder's counter to vc-term-sheet-negotiation" in _description("vc-option-pool-plan")
    assert "Preparing a counter goes to vc-term-sheet-negotiation." in _description("vc-term-sheet-review")
    assert "Preparing a counter goes to vc-term-sheet-negotiation." in _description("vc-term-sheet-compare")
    assert "a counter to vc-term-sheet-negotiation" in _description("vc-deal-math")
    assert "Founder stock not yet issued goes to vc-founder-split." in _description("vc-cap-table-check")


def test_the_paths_description_and_its_overlapping_neighbours_each_send_the_other_s_question_on() -> None:
    """The paths skill's triggers compare take-home at each exit, which a priced round weighed against a convertible
    note also does ("what each option does if we sell for $3M, $10M or $40M"), and live runs of that question loaded the
    wrong skill until a description named the hand-off. Deal math sent a SAFE to the paths skill, but the paths skill
    sent no note back, and it and the term-sheet comparison named neither each other, though "what does each offer
    leave us at a sale" matches both; each pair now points both ways in its descriptions."""
    paths, deal_math, compare = (
        _description(name) for name in ("vc-dilution-scenarios", "vc-deal-math", "vc-term-sheet-compare")
    )

    assert "A priced round weighed against a convertible note goes to vc-deal-math" in paths
    assert "A SAFE weighed against a priced round goes to vc-dilution-scenarios" in deal_math
    assert "two to four sheets for one round to vc-term-sheet-compare" in paths
    assert "Whole funding paths (later rounds, SAFEs, timing) go to vc-dilution-scenarios." in compare


def test_every_hand_off_to_the_term_sheet_comparison_says_two_to_four_sheets() -> None:
    """The comparison takes two to four sheets and its tool refuses a fifth: hand-offs that said "two or more" did
    not say so."""
    sentences = [
        (path.parent.name, sentence)
        for path in sorted(_SKILLS.glob("*/SKILL.md"))
        if path.parent.name != "vc-term-sheet-compare"
        for sentence in re.split(r"(?<=[.;])\s", _unwrapped(path.parent.name))
        if "to the vc-term-sheet-compare skill" in sentence
        or "the vc-term-sheet-compare skill (preview)" in sentence
        or "to vc-term-sheet-compare" in sentence
    ]

    assert len(sentences) >= 6
    for name, sentence in sentences:
        assert "two to four" in sentence.lower(), (name, sentence)
    readme = (_ROOT / "README.md").read_text(encoding="utf-8")
    assert "`vc-term-sheet-compare`: founders set two to four priced term sheets side by side" in readme


def _instrument_flag_meanings(name: str) -> str:
    """The meanings of ``instrument_compare``'s flag codes as ``name`` gives them, its line breaks taken out: from the
    instruction to relay them to the end of their paragraph."""
    raw = (_SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    # Each paragraph on one line, its wrapping taken out, and a paragraph break kept as a line break.
    text = "\n".join(" ".join(paragraph.split()) for paragraph in re.split(r"\n\s*\n", raw))
    instruction = "name each flag by its code and relay it in these words:"
    assert text.count(instruction) == 1, name
    meanings = text.split(instruction, 1)[1].lstrip(" \n").split("\n", 1)[0]
    # In step 7 the meanings run on, in the same paragraph, into the rule that the answer never picks an option.
    return meanings.split(" Never pick one", 1)[0] if name == "vc-deal-math" else meanings


def test_the_calculator_skill_carries_step_7_s_flag_meanings_word_for_word() -> None:
    """The MCP result gave ``instrument_compare``'s flag codes only. The calculator skill installed on its own, with no
    vc-deal-math to read, had only the codes and said each meaning was not read; it now carries step 7's meanings,
    copied word for word, and this fails when one copy changes without the other."""
    step_7 = _instrument_flag_meanings("vc-deal-math")
    copy = _instrument_flag_meanings("equity-calculator")
    calculator = (_SKILLS / "equity-calculator" / "SKILL.md").read_text(encoding="utf-8")
    section = calculator.split("\n## What each `instrument_compare` flag means\n", 1)[1].split("\n## ", 1)[0]

    assert step_7.startswith("`no_next_round_given` (") and step_7.endswith(".")
    assert copy == step_7, "the calculator skill's copy of vc-deal-math step 7's flag meanings differs from step 7"
    # The copy sits in its own section, and every code the tool can return is in it.
    assert "name each flag by its code and relay it in these words:" in section
    assert [code for code in get_args(InstrumentFlag) if f"`{code}`" not in copy] == []


# A sentence that tells the agent a tool call over MCP gives a flag with no words. Each raised flag now comes with the
# report's words in a What each flag means text, so such a sentence contradicts the tool and the server's
# instructions. A JSON field that holds codes, and the command's `--json`, which prints codes only, are still true.
_NO_WORDS_OVER_MCP = re.compile(
    r"\bbare codes?\b"
    r"|\bcodes? alone\b"
    r"|\breturns? (?:the )?codes? only\b"
    r"|\bno sentence comes with them\b"
    r"|\bthe MCP result does not\b"
    r"|\b(?:over MCP|MCP result|tool call)\b[^.;:]*\b(?:gives|returns)\b[^.;:]*\bcodes? only\b",
    re.IGNORECASE,
)


@pytest.mark.parametrize(
    "sentence",
    [
        "Over MCP a tool returns the codes alone; the command line prints a meaning beside each.",
        "each flag as its code with its meaning from the flag table below (over MCP the tool returns the code alone).",
        "Over MCP a flag comes back as a bare code: give it with its meaning from this skill's flag table",
        "Over MCP a flag comes back as a bare code: relay the code with its meaning from this skill's flag tables",
        "with its meaning from the calculator flags table below (a tool call returns codes only), and is not refuted.",
        "A tool call returns each flag as a bare code.",
        "then, since a tool call returns each flag as a bare code, what each code means",
        "A tool's `flags` holds codes only; over MCP no sentence comes with them.",
        "The text report prints the same meaning beside each flag; the MCP result does not.",
        "the MCP result gives flag codes only, so name each flag by its code",
    ],
)
def test_the_guard_catches_every_sentence_that_said_a_flag_comes_with_no_words(sentence: str) -> None:
    assert _NO_WORDS_OVER_MCP.search(sentence), sentence


@pytest.mark.parametrize(
    "sentence",
    [
        "The result's `flags` holds codes only; this table is what each one means for the founder.",
        "with no such text (the command's `--json` prints codes only), name each flag by its code",
        "A tool's `flags` holds codes; over MCP a What each flag means text gives each one raised the words",
        "the tool's JSON gives the codes only",
    ],
)
def test_the_guard_leaves_true_sentences_about_the_json_alone(sentence: str) -> None:
    assert not _NO_WORDS_OVER_MCP.search(sentence), sentence


@pytest.mark.parametrize("path", _SKILL_PAGES, ids=lambda path: str(path.relative_to(_SKILLS)))
def test_no_skill_says_a_tool_call_gives_a_flag_with_no_words(path: Path) -> None:
    """A live run of plugin 0.6.3 told a founder it could not read a flag's wording. The tool now gives each raised
    flag the report's words, and seven passages in five skills still said a tool call gives a bare code after the
    changelog said every such sentence was gone."""
    text = " ".join(line.lstrip("> ").strip() for line in path.read_text(encoding="utf-8").splitlines())

    assert not [match.group(0) for match in _NO_WORDS_OVER_MCP.finditer(text)]


@pytest.mark.parametrize("name", [name for name in _SAFE_RUNWAY_SKILLS if name != "vc-deal-math"])
def test_a_priced_rounds_runway_on_a_phased_plan_comes_from_the_runway_plan_not_one_flat_burn(name: str) -> None:
    """Right after the phases rule, so "as above" names the phases and their waits."""
    text = _unwrapped(name)

    assert f"{_PLAN_PHASES} {_PRICED_PHASED}" in text
    # The skill's own earlier sentence that sends a priced round's runway claim to deal_check points to the exception.
    assert text.index("not on a phased plan: below") < text.index(_PRICED_PHASED)


def test_the_deal_math_hub_leaves_a_phased_plans_runway_claim_out_of_the_deal_check_call() -> None:
    steps = _section("vc-deal-math", "## Steps")

    assert "its runway at one flat burn is a quick check: leave the runway claim out of that call" in steps


def _calculator_skills() -> set[str]:
    """The skills that name a tool the calculator's MCP server registers."""
    return {path.parent.name for path in _SKILLS.glob("*/SKILL.md") if _CALCULATOR_TOOLS.search(path.read_text())}


def test_the_skills_that_say_what_to_do_without_the_calculator_are_every_skill_that_calls_it() -> None:
    """A new skill that names a calculator tool joins the list, and so gets the sentence."""
    carrying = {path.parent.name for path in _SKILLS.glob("*/SKILL.md") if _NO_TOOL in _unwrapped(path.parent.name)}

    assert carrying == _calculator_skills()
    assert "vc-option-pool-plan" in carrying and "vc-raise-plan" in carrying and "equity-calculator" in carrying


@pytest.mark.parametrize("name", sorted(_calculator_skills()))
def test_without_the_calculator_a_skill_gives_no_figure_in_its_place(name: str) -> None:
    """A live run with no tool quoted a worked example's figures as the founder's, and another worked one by hand."""
    limits = _section(name, "## Limits")

    assert _NO_TOOL in limits
    assert _unwrapped(name).count("When neither") == 1


@pytest.mark.parametrize("name", sorted(_calculator_skills()))
def test_with_the_calculator_a_skill_ends_its_answer_with_the_check_it_yourself_part(name: str) -> None:
    """In both published evals the pack's stored answers gave neither the calculator's command nor its report: each
    skill that calls it now ends its answer, after its Close, with the command that prints each figure it used, right
    after the no-tool sentence."""
    limits = _section(name, "## Limits")

    assert f"{_NO_TOOL} {_CHECK_IT_YOURSELF}" in limits
    assert _unwrapped(name).count(_CHECK_IT_YOURSELF) == 1


def test_the_check_it_yourself_part_names_the_text_each_tool_returns_and_the_server_asks_for() -> None:
    model = InvestorInput.model_validate({"equity_percent": "7", "outcome_multiplier": "1.10"})
    instructions = _SERVER_INSTRUCTIONS

    assert check_it_yourself(model).startswith("Check it yourself. ")
    assert "Check it yourself text" in _CHECK_IT_YOURSELF and "Check it yourself part" in instructions
    assert "adds no figure" in _CHECK_IT_YOURSELF and "adds no figure" in instructions


def test_the_template_carries_the_no_tool_sentence_and_puts_the_mcp_tool_first() -> None:
    template = " ".join(line.strip() for line in (_ROOT / "template" / "SKILL.md.template").read_text().splitlines())

    assert f"{_NO_TOOL} {_CHECK_IT_YOURSELF}" in template
    assert "the MCP tool first, the command line only as the fallback" in template


def _cli_fences(text: str) -> list[tuple[int, str, str | None]]:
    """Each block in ``text`` that runs the command: where it starts, its first line and the tag of the block before."""
    found = []
    fences = list(_FENCE.finditer(text))
    for at, match in enumerate(fences):
        indent, _, body = match.groups()
        lines = [line.removeprefix(indent) for line in body.splitlines()]
        if any(_CLI_LINE.match(line) for line in lines):
            found.append((match.start(), lines[0], fences[at - 1].group(2) if at else None))
    return found


def test_every_command_line_a_skill_prints_follows_its_mcp_call_and_is_labelled_the_fallback() -> None:
    """Live runs that found no tool ran the printed command line instead; it is the fallback, after a tool search."""
    checked = 0
    for path in _SKILL_PAGES:
        text = path.read_text(encoding="utf-8")
        for start, first, previous in _cli_fences(text):
            before = text[:start]
            label = " ".join(line.strip() for line in before.rstrip().rsplit("\n\n", 1)[-1].splitlines())
            where = f"{path.relative_to(_ROOT)}: {first[:50]}"
            assert previous == "json", where
            if path.parent.name == "equity-calculator":
                assert label.startswith(_HUB_CLI_FALLBACK), where
            else:
                assert label.startswith(_CLI_FALLBACK), where
            checked += 1

    assert checked >= 10


def test_a_command_named_in_a_sentence_is_the_command_line_fallback() -> None:
    for path in _SKILL_PAGES:
        prose = _FENCE.sub("", path.read_text(encoding="utf-8"))
        text = " ".join(line.strip() for line in prose.splitlines())
        where = str(path.relative_to(_ROOT))

        assert "from the command line," not in text, where
        for match in _INLINE_CLI.finditer(text):
            before = text[: match.start()]
            named_as_the_fallback = before.endswith((_INLINE_FALLBACK, f"{_CLI_FALLBACK} with "))
            assert named_as_the_fallback or match.group(0).endswith((" --help`", " --json`")), (where, match.group(0))


def test_the_calculator_skill_names_its_mcp_tools_before_its_command() -> None:
    text = (_SKILLS / "equity-calculator" / "SKILL.md").read_text(encoding="utf-8")
    description = re.search(r"^description: (.*)$", text, re.MULTILINE)
    assert description is not None

    assert "command or MCP tools" not in description.group(1)
    assert description.group(1).index("MCP tools") < description.group(1).index("command")
    running = _section("equity-calculator", "## Running it")
    assert running.index("**MCP tools**") < running.index("**Command line**")
    assert "search for the scenario's tool by name" in running


def _call_inputs(text: str) -> list[object]:
    """The ``inputs`` of every JSON call fenced in ``text``."""
    calls = []
    for match in _FENCE.finditer(text):
        indent, tag, body = match.groups()
        if tag == "json":
            parsed = json.loads("\n".join(line.removeprefix(indent) for line in body.splitlines()))
            if isinstance(parsed, dict) and "inputs" in parsed:
                calls.append(parsed["inputs"])
    return calls


def test_a_worked_example_never_uses_an_evals_inputs_beyond_the_ones_listed() -> None:
    """A live run with no tool quoted the option-pool skill's worked example, which held its eval's exact inputs."""
    evals = [inputs for path in sorted((_ROOT / "evals").glob("*/*.md")) for inputs in _call_inputs(path.read_text())]
    shared = {
        path.relative_to(_SKILLS).parts[0]
        for path in _SKILL_PAGES
        if any(inputs in evals for inputs in _call_inputs(path.read_text(encoding="utf-8")))
    }

    assert evals and shared == _EXAMPLE_ON_EVAL_INPUTS
    assert not {"vc-option-pool-plan", "vc-raise-plan"} & shared
