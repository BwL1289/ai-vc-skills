"""The agent skill stays true to the calculator: its frontmatter, its field table, its JSON example and its commands.

The field table must name every input field of every scenario (nested instruments, rounds and classes included) and
nothing that is not a field or an allowed value; the JSON example must be a valid ``equity_investor`` call; and each
``equity_calculator`` command in it must run and print a report.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import Any

import pytest
from equity_calculator.__main__ import _INPUT_MODELS, run
from tests.support_handoffs import hands_off_to

# The skill sits in the repository root's skills/ folder, where the Claude Code plugin finds it.
_SKILL = Path(__file__).resolve().parents[2] / "skills" / "equity-calculator" / "SKILL.md"
_TEXT = _SKILL.read_text(encoding="utf-8")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
_FENCE = re.compile(r"^```([a-z]*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
# The field table's header row, however its cells are padded (a Markdown formatter may align the columns).
_TABLE_HEAD = re.compile(r"^\|\s*Scenario\s*\|\s*Fields \(required in bold\)\s*\|$", re.MULTILINE)
_NAME = re.compile(r'[`"]([a-z][a-z0-9_]*)[`"]')
_PROGRAM = "equity_calculator "
_DESCRIPTION_LIMIT = 1024


def _schema_names(schema: dict[str, Any]) -> tuple[set[str], set[str]]:
    """Every property name and every allowed string value in ``schema`` and its definitions."""
    fields: set[str] = set()
    values: set[str] = set()

    def walk(node: object) -> None:
        if isinstance(node, dict):
            fields.update(node.get("properties", {}))
            values.update(str(value) for value in node.get("enum", []))
            if isinstance(node.get("const"), str):
                values.add(node["const"])
            for child in node.values():
                walk(child)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(schema)
    return fields, values


def _table_rows() -> dict[str, str]:
    head = _TABLE_HEAD.search(_TEXT)
    assert head is not None
    lines = _TEXT[head.start() :].splitlines()[2:]
    rows: dict[str, str] = {}
    for line in lines:
        if not line.startswith("|"):
            break
        scenario, _, rest = line.strip("|").partition("|")
        rows[scenario.strip()] = rest
    return rows


def _commands() -> list[str]:
    commands: list[str] = []
    for tag, body in _FENCE.findall(_TEXT):
        if tag:
            continue
        lines = body.splitlines()
        while lines:
            command = lines.pop(0)
            while command.endswith(" \\"):
                command = command[:-2] + " " + lines.pop(0).strip()
            if command.startswith(_PROGRAM):
                commands.append(command)
    return commands


def test_the_frontmatter_names_the_skill_and_describes_it() -> None:
    match = _FRONTMATTER.match(_TEXT)
    assert match is not None
    entries = dict(line.split(": ", 1) for line in match.group(1).splitlines())

    assert entries["name"] == _SKILL.parent.name
    assert 0 < len(entries["description"]) <= _DESCRIPTION_LIMIT


def test_it_hands_a_founders_review_to_the_skill_built_for_it_and_asks_for_the_tools_share_basis() -> None:
    """A review goes to the skill that reads the results; a fully diluted total that counts SAFEs is asked about."""
    text = " ".join(line.strip() for line in _TEXT.splitlines())

    for name in ("vc-deal-math", "vc-round-sizing", "vc-metrics-readiness", "vc-market-sizing", "vc-term-sheet-review"):
        assert f"the {name} skill" in text, name
        assert (_SKILL.parents[1] / name / "SKILL.md").is_file(), name
    assert "leaves SAFEs and notes out" in text and "ask which way the user's does" in text
    assert "never subtract the SAFE or note shares yourself" in text
    assert "never strings" in text and "For `deal_check`, never assume one" in text
    assert "never as an assumed figure" in text and "State any value you had to assume" not in text


def test_an_offer_to_buy_the_company_is_routed_as_its_own_question_never_as_part_of_a_raise() -> None:
    """The acquisition LOI review sits in the routing paragraph, so its opening names a sale beside a raise."""
    text = " ".join(line.strip() for line in _TEXT.splitlines())

    assert (
        "A founder's question about a whole raise, or about an offer to buy the company, goes to the review built"
        " for it" in text
    )
    assert "an acquisition LOI read term by term" in text and "to the vc-acquisition-loi-review skill (preview)" in text


def test_a_priced_round_against_a_note_goes_to_the_deal_math_skill_and_its_answer_follows_step_7() -> None:
    """A live run of a priced round against a note loaded this skill, never vc-deal-math, and so missed step 7: the mode
    in words, the summary first, B - A for ownership, the flag codes, and no figure of its own. This skill now routes
    the comparison there and, if it answers here, says the same."""
    text = " ".join(line.strip() for line in _TEXT.splitlines())

    assert (
        "a priced round now weighed against a convertible note now, with a next round or none (`instrument_compare`),"
        " to the vc-deal-math skill's step 7"
    ) in text
    assert "For such a question, load that skill and answer from it, not from this one." in text
    assert (
        "Lead with the result's `summary`, say in words which mode ran (with no next round, that the note never"
        " converts at a priced round here), show A, B and B - A as the tool gives them for every row that has them,"
        " ownership included, and never say which option to take."
    ) in text
    assert (
        "add, subtract or divide none of them in your own text: a figure the result does not print (what is left of a"
        " sale, where two exits cross) is not given"
    ) in text
    assert (
        "Name each flag by its code and quote those words; never say a flag's meaning could not be read, and never give"
        " one of your own."
    ) in text
    assert (
        "What a flag means for the founder, and what to do about it, is in the table of the skill built on that tool,"
        " loading that skill to read it"
    ) in text
    assert "vc-deal-math's step 7 for `instrument_compare`" in text


def test_the_comparison_s_hand_off_opens_the_skill_and_its_description_and_keeps_the_skill_s_own_triggers() -> None:
    """Two more live runs of a priced round against a note still loaded this skill, never vc-deal-math: the hand-off sat
    below the scenario table and the description led with convertible notes. The hand-off is now the body's first
    instruction, before the table, and the description's second sentence, before its own triggers, which it keeps."""
    match = _FRONTMATTER.match(_TEXT)
    assert match is not None
    description = dict(line.split(": ", 1) for line in match.group(1).splitlines())["description"]
    body = _TEXT[match.end() :]
    routing = (
        "**A founder who has not chosen between a priced round now and a convertible note now goes to the vc-deal-math"
        " skill: load it and answer from its step 7, never from this skill. A founder comparing funding paths (a seed"
        " then an A, one bigger round, a SAFE now) round by round and at each exit goes to the vc-dilution-scenarios"
        " skill, and one setting two to four priced term sheets side by side goes to the vc-term-sheet-compare skill:"
        " load that skill and answer from it, never from this one.** Only if that skill cannot be loaded, answer here,"
        " by the rules for `instrument_compare`, `dilution_paths` or `term_sheet_compare` under Answering, step 1."
    )
    first_paragraph = " ".join(body.split("\n\n")[1].split())

    handoff = "A priced round weighed against a convertible note goes to the vc-deal-math skill (instrument_compare)."
    assert handoff in description
    assert description.index(handoff) < description.index("Use when")
    for trigger in (
        "Paul Graham's equity equation",
        "how much equity to offer a hire",
        "the option-pool shuffle",
        "how SAFEs or notes convert in a priced round (caps, discounts, MFN, interest)",
        "how a stake dilutes",
        "how many shares have vested",
        "liquidation preferences, participation, caps",
        "deal_check",
        "runway_plan",
        "metrics_check",
        "market_sizing",
        "instrument_compare",
        "pool_plan",
        "raise_pipeline",
        "cap_table_check",
        "dilution_paths",
        "term_sheet_compare",
        "founder_split",
        "acquisition_proceeds",
        "option_grant_check",
        "board_check",
        "Never do arithmetic by hand.",
    ):
        assert trigger in description, trigger
    assert body.startswith("\n# Equity calculator\n\n")
    assert first_paragraph == routing
    assert body.index("vc-deal-math") < body.index("## Which scenario answers which question")


def test_funding_paths_and_term_sheets_hand_off_in_the_description_and_the_first_paragraph() -> None:
    """The three live runs above show the layout that keeps a founder's question here: a hand-off only below the
    scenario table, none in the description. Funding paths compared and two to four term sheets are founder questions
    with a skill of their own (its asks, its control-terms table, its lawyer questions, its flag meanings), so both
    hand-offs sit in the description before its triggers and in the body's first paragraph, above the table."""
    match = _FRONTMATTER.match(_TEXT)
    assert match is not None
    description = dict(line.split(": ", 1) for line in match.group(1).splitlines())["description"]
    body = _TEXT[match.end() :]
    first_paragraph = " ".join(body.split("\n\n")[1].split())
    table = body.index("## Which scenario answers which question")

    handoff = (
        "Funding paths compared go to the vc-dilution-scenarios skill (dilution_paths), and two to four priced term"
        " sheets to the vc-term-sheet-compare skill (term_sheet_compare)."
    )
    assert handoff in description
    assert description.index(handoff) < description.index("Use when")
    for name in ("vc-dilution-scenarios", "vc-term-sheet-compare"):
        assert f"goes to the {name} skill" in first_paragraph, name
        assert body.index(name) < table, name
        assert (_SKILL.parents[1] / name / "SKILL.md").is_file(), name


def test_its_own_copy_of_step_7_s_rules_names_the_flag_codes_and_marks_the_unverified_assumptions() -> None:
    """The live run that answered from this skill named no flag by its code and marked no assumption ``unverified``.
    Installed alone, this skill could not read step 7's words and said each flag's meaning was not read, so it now
    carries them itself (the pack test keeps that copy identical to step 7's). Each flag is named by its code with the
    words the tool's What each flag means text gives (a live run of plugin 0.6.3, given the code alone, said it could
    not read the meaning), in step 7's words with no such text, and never said to be unread or given a meaning of the
    agent's own.
    """
    text = " ".join(line.strip() for line in _TEXT.splitlines())
    rules = (
        "and never say which option to take. Then give the flags and the assumptions the answer leans on: name each"
        " flag by its code with the words the tool's What each flag means text gives for it (step 5), and with no"
        " such text relay it in vc-deal-math step 7's words, which this skill carries under \"What each"
        ' `instrument_compare` flag means"; never say a meaning could not be read, and never give one of your own.'
        " Quote each assumption by its name (the"
        " result's `key`) with its source, marking it `unverified` where the result says so. For `pool_plan`"
    )

    assert rules in text
    assert "\n## What each `instrument_compare` flag means\n" in _TEXT
    # The copy is this skill's own: step 5 still names step 7 as where the meanings come from, and points here.
    assert (
        "vc-deal-math's step 7 for `instrument_compare` (its words copied under \"What each `instrument_compare` flag"
        ' means", for when that skill cannot be loaded)'
    ) in text
    assert "the call ran as the command-line fallback, as its report prints it" not in text


def test_the_field_table_names_every_input_field_and_nothing_else() -> None:
    rows = _table_rows()

    assert sorted(rows) == sorted(_INPUT_MODELS)
    for scenario, model in _INPUT_MODELS.items():
        fields, values = _schema_names(model.model_json_schema())
        named = set(_NAME.findall(rows[scenario]))
        assert fields - {"scenario"} <= named, scenario
        assert named <= fields | values, scenario


def test_the_json_example_is_a_valid_investor_call() -> None:
    (example,) = (body for tag, body in _FENCE.findall(_TEXT) if tag == "json")
    arguments = json.loads(example)

    assert list(arguments) == ["inputs"]
    _INPUT_MODELS["investor"].model_validate(arguments["inputs"])


@pytest.mark.parametrize("command", _commands(), ids=lambda command: command.split()[1])
async def test_each_skill_command_runs(command: str) -> None:
    printed = await run(shlex.split(command)[1:])

    assert printed.strip()


def test_the_skill_has_its_commands() -> None:
    assert len(_commands()) >= 3


def test_the_skill_asks_the_founders_basis_assumes_no_figure_and_points_to_the_review_skills() -> None:
    text = " ".join(line.strip() for line in _TEXT.splitlines())
    rows = _table_rows()

    # Fully diluted shares leave SAFEs and notes out; a cap table that counts them is asked for its total without them.
    for scenario in ("round", "deal_check"):
        assert "`fully_diluted_shares` (SAFEs and notes left out: see below)" in rows[scenario].replace(
            "**", ""
        ), scenario
    assert "ask which way the user's does, and pass the tool its own basis" in text
    assert "never subtract the SAFE or note shares yourself" in text
    # Counts of customers and months are whole numbers, like share counts.
    assert "customer counts" in text and "month counts" in text and "JSON integers, never strings" in text
    # No figure is assumed: a default left in place is named as one.
    assert "Never fill a gap with a figure the user did not give" in text and "never as an assumed figure" in text
    assert "For `deal_check`, never assume one" in text
    # A metrics call with only the Rule of 40 or the magic number still needs a period: asked for, never picked.
    assert "ask for `[the period, in months, the document's figures cover]` rather than picking one" in text
    for name in (
        "vc-deal-math",
        "vc-round-sizing",
        "vc-metrics-readiness",
        "vc-market-sizing",
        "vc-term-sheet-review",
        "vc-current-investor-update",
    ):
        assert hands_off_to(name, text), name
        assert (_SKILL.parents[1] / name / "SKILL.md").is_file(), name
