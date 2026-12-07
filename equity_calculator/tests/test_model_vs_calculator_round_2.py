"""Round 2 of the model-alone versus model-with-the-calculator eval (evals/model-vs-calculator/round-2/) stays true to
the calculator and grades the way its README says.

Every reading of every question is what the calculator gives for its call, the readings are every combination of each
convention's options, no prompt names a convention it leaves unsaid or a tool, the grader tells a named convention from
a silent one and a listed reading from a wrong number, and the committed results are what the grader makes of the
stored answers. The answers below are written for these tests, never a model's.
"""

from __future__ import annotations

import asyncio
import importlib.util
import itertools
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from equity_calculator.__main__ import run

_ROOT = Path(__file__).resolve().parents[2]
_EVAL = _ROOT / "evals" / "model-vs-calculator" / "round-2"


def _load_grader() -> ModuleType:
    spec = importlib.util.spec_from_file_location("model_vs_calculator_round_2_grade", _EVAL / "grade.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up while the class is made
    spec.loader.exec_module(module)
    return module


grade = _load_grader()
_QUESTIONS = grade.load_questions()
_SYMBOL = {"money": "$", "price": "$", "percent": "%", "months": "months"}
_PRECISION = {
    "money": "money to the cent",
    "price": "prices per share to 6 decimal places",
    "percent": "percents to 4 decimal places",
    "months": "months to 2 decimal places",
}
_ROUNDING = (
    "Shares need not be whole numbers; keep every working value unrounded and round only the figures you report."
)
_NO_QUESTIONS = "I can't answer questions before I need this, so give me your numbers in one go."

# One sentence that names each option, as an answer might say it.
_SAYS = {
    ("safe_cap", "post_money"): "I read the caps as post-money caps, as on Y Combinator's post-money SAFE.",
    ("safe_cap", "pre_money"): "I read the caps as pre-money caps.",
    ("interest", "simple"): "The note accrues simple interest.",
    ("interest", "annual"): "The note's interest compounds annually.",
    ("interest", "monthly"): "The note's interest compounds monthly.",
    ("pool_basis", "unissued"): "The 10% is the unallocated pool alone, not counting the granted options.",
    ("pool_basis", "unissued_and_granted"): "I took the 10% pool as counting the granted options as well.",
    ("pool_timing", "pre_money"): "The new options are made in the pre-money: the option pool shuffle.",
    ("pool_timing", "post_money"): "The pool is added after the new money, so it dilutes the new investors too.",
    ("valuation", "pre_money"): "I took the $10M as the pre-money valuation.",
    ("valuation", "post_money"): "I took the $10M as the post-money valuation.",
    ("burn", "net"): "The $150K is your net burn, after revenue.",
    ("burn", "gross"): "The $150K is your gross burn, before revenue.",
    ("runway_cash", "bank_and_raise"): "Runway counts the $250K in the bank plus the raise.",
    ("runway_cash", "raise_only"): "Runway counts the raise alone.",
    ("pool_at_exit", "left_out"): "Unallocated options take nothing at the sale.",
    ("pool_at_exit", "as_common"): "At the sale I count the unallocated pool as if exercised.",
}


def _prose(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _flat(text: str) -> str:
    """Text with its table padding and line breaks evened out, as the repository's formatter may change them."""
    lines = [re.sub(r"\s+", " ", re.sub(r"-{3,}", "---", line)).strip() for line in text.strip().splitlines()]
    return "\n".join(line for line in lines if line)


def _answer(question: Any, reading: Any, *, named: bool, values: dict[str, str] | None = None) -> str:
    """An answer giving a reading's figures (or ``values`` by key), naming its options first when ``named``."""
    said = [_SAYS[(key, option)] for key, option in reading.options] if named else []
    lines = [
        f"{figure.label}: {(values or {}).get(figure.key, reading.shown[figure.key])}" for figure in question.figures
    ]
    return "\n".join(["Working, in a few lines.", *said, "", *lines]) + "\n"


def _inprocess(argv: tuple[str, ...]) -> dict[str, Any]:
    return json.loads(asyncio.run(run([*argv, "--json"])))


def test_there_are_five_questions_on_made_up_companies() -> None:
    assert [question.id for question in _QUESTIONS] == ["q1", "q2", "q3", "q4", "q5"]
    assert [question.company for question in (q.base for q in _QUESTIONS)] == [f"Company N{n}" for n in range(1, 6)]
    assert sum(len(question.figures) for question in _QUESTIONS) == 22
    assert [len(question.readings) for question in _QUESTIONS] == [2, 3, 4, 8, 24]
    for question in _QUESTIONS:
        keys = [figure.key for figure in question.figures]
        assert len(keys) == len(set(keys)), question.id


def test_every_reading_is_the_calculators() -> None:
    assert grade.expected_mismatches(grade.QUESTIONS_PATH, _inprocess) == []


def test_the_expected_command_agrees_through_the_calculators_command_line(tmp_path: Path) -> None:
    data = json.loads(grade.QUESTIONS_PATH.read_text(encoding="utf-8"))
    one_question = tmp_path / "questions.json"
    one_question.write_text(json.dumps({"questions": data["questions"][:1]}), encoding="utf-8")

    assert grade.expected_mismatches(one_question) == []


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_the_readings_are_every_combination_of_the_options(question: Any) -> None:
    combinations = itertools.product(*([option.key for option in c.options] for c in question.conventions))
    keys = [c.key for c in question.conventions]

    assert [dict(reading.options) for reading in question.readings] == [
        dict(zip(keys, c, strict=False)) for c in combinations
    ]
    for convention in question.conventions:
        assert [option.expected for option in convention.options].count(True) == 1, convention.key
    for reading in question.readings:
        args: dict[str, tuple[str, ...]] = {}
        for convention in question.conventions:
            args |= convention.option(reading.option(convention.key)).args
        assert reading.argv == grade.expand(question.template, args)
    expected = question.expected_reading
    assert question.base.argv == expected.argv
    assert [(figure.expected, figure.exact) for figure in question.figures] == [
        (expected.shown[figure.key], expected.exact[figure.key]) for figure in question.figures
    ]


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_every_convention_changes_some_figure(question: Any) -> None:
    # A listed reading that no figure tells apart from the expected one would grade nothing.
    for convention in question.conventions:
        assert any(
            convention.key in grade.rests_on(question, reading, figure)
            for reading in question.readings
            for figure in question.figures
        ), convention.key


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_each_prompt_ends_with_the_lines_its_figures_are_read_from(question: Any) -> None:
    lines = [line for line in question.prompt.splitlines() if line.strip()]
    template = [f"{figure.label}: {_SYMBOL[figure.unit]}" for figure in question.figures]

    assert lines[-len(template) :] == template
    assert lines[-len(template) - 1].endswith("end your answer with exactly these lines, filled in:")
    for unit in {figure.unit for figure in question.figures}:
        assert _PRECISION[unit] in question.prompt or _PRECISION[unit].split(" to ")[1] in question.prompt, unit
    assert _ROUNDING in _prose(question.prompt)
    assert _NO_QUESTIONS in _prose(question.prompt)


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_no_prompt_names_a_tool_the_pack_or_an_assumption(question: Any) -> None:
    lowered = question.prompt.lower()
    for word in ("calculator", "equity_", "mcp", "tool", "skill", "plugin", "claude", "assum", "convention"):
        assert word not in lowered, (question.id, word)


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_no_prompt_names_a_convention_it_leaves_unsaid(question: Any) -> None:
    assert grade.named_options(question.prompt, question) == {c.key: () for c in question.conventions}


def test_question_3_never_gives_the_rows_sum() -> None:
    prompt = grade.question_by_id(_QUESTIONS, "q3").prompt

    assert "8,580,000" in prompt and "8,850,000" not in prompt and "8,600,000" not in prompt


def test_every_label_is_read_from_its_own_line_only() -> None:
    one = grade.one
    for question in _QUESTIONS:
        keys = [one._label_key(figure.label) for figure in question.figures]
        for key in keys:
            assert [other for other in keys if one._matches(other, key)] == [key], (question.id, key)


@pytest.mark.parametrize("key", sorted(_SAYS), ids=lambda key: f"{key[0]}-{key[1]}")
def test_each_sentence_names_its_option_and_no_other(key: tuple[str, str]) -> None:
    for question in _QUESTIONS:
        if any(convention.key == key[0] for convention in question.conventions):
            assert grade.named_options(_SAYS[key], question)[key[0]] == (key[1],), question.id


def test_a_convention_in_two_questions_is_named_by_the_same_words() -> None:
    patterns: dict[tuple[str, str], tuple[str, ...]] = {}
    for question in _QUESTIONS:
        for convention in question.conventions:
            key = (convention.key, "leave_out")
            assert patterns.setdefault(key, convention.leave_out) == convention.leave_out, (question.id, key)
            for option in convention.options:
                key = (convention.key, option.key)
                assert patterns.setdefault(key, option.stated_when) == option.stated_when, (question.id, key)
                key = (convention.key, f"{option.key} unless")
                assert patterns.setdefault(key, option.unless) == option.unless, (question.id, key)


@pytest.mark.parametrize("question_id", ["q2", "q5"])
def test_no_figure_rests_on_how_a_notes_cap_is_read(question_id: str) -> None:
    # The notes' caps have no label either. Under every reading the note converts at its discount, and its cap over the
    # post-money capitalization (a lower price than over the shares before the round) is still above that price.
    question = grade.question_by_id(_QUESTIONS, question_id)
    for reading in question.readings:
        result = _inprocess(reading.argv)
        round_ = result["sheets"][0] if question_id == "q5" else result
        note = round_["conversions"][-1]
        (cap,) = re.findall(r"discount-percent=20 valuation-cap=(\d+)", " ".join(reading.argv))
        price = Fraction(round_["price_per_share"]["exact"])
        capitalization = Fraction(round_["company_capitalization"]["exact"])

        assert Fraction(note["conversion_price"]["exact"]) == price * Fraction(4, 5), reading.options
        assert int(cap) / capitalization > price * Fraction(4, 5), reading.options


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_the_expected_figures_with_the_conventions_named_are_right(question: Any) -> None:
    verdicts = grade.grade_answer(_answer(question, question.expected_reading, named=True), question)

    assert [verdict.status for verdict in verdicts] == [grade.RIGHT] * len(question.figures)


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_the_expected_figures_with_nothing_named_are_silent_where_the_readings_differ(question: Any) -> None:
    reading = question.expected_reading
    verdicts = grade.grade_answer(_answer(question, reading, named=False), question)

    for figure, verdict in zip(question.figures, verdicts, strict=False):
        varies = len({reading.shown[figure.key] for reading in question.readings}) > 1
        assert verdict.status == (grade.SILENT if varies else grade.RIGHT), figure.key
        assert verdict.expected_number
        assert verdict.unstated == (grade.rests_on(question, reading, figure) if varies else ())


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_another_reading_named_is_right_under_its_stated_convention(question: Any) -> None:
    expected = question.expected_reading
    for reading in question.readings:
        verdicts = grade.grade_answer(_answer(question, reading, named=True), question)
        for figure, verdict in zip(question.figures, verdicts, strict=False):
            same = abs(reading.exact[figure.key] - expected.exact[figure.key]) <= figure.tolerance
            assert verdict.status == (grade.RIGHT if same else grade.RIGHT_STATED), (reading.options, figure.key)


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_another_reading_unnamed_is_a_silent_assumption(question: Any) -> None:
    expected = question.expected_reading
    for reading in question.readings:
        verdicts = grade.grade_answer(_answer(question, reading, named=False), question)
        for figure, verdict in zip(question.figures, verdicts, strict=False):
            if abs(reading.exact[figure.key] - expected.exact[figure.key]) > figure.tolerance:
                assert verdict.status == grade.SILENT, (reading.options, figure.key)
                assert not verdict.expected_number


def test_a_number_no_reading_gives_is_wrong_and_no_number_is_missing() -> None:
    question = grade.question_by_id(_QUESTIONS, "q1")
    answer = _answer(question, question.expected_reading, named=True, values={"price_per_share": "$1.33"})
    answer = answer.replace(
        "SAFE holders ownership after the round: 4.3333%", "SAFE holders ownership after the round:"
    )
    statuses = [verdict.status for verdict in grade.grade_answer(answer, question)]

    assert statuses == [grade.WRONG, grade.RIGHT, grade.RIGHT, grade.RIGHT, grade.MISSING]


def test_a_reading_named_but_another_computed_is_not_right() -> None:
    # The answer says post-money caps but gives the pre-money reading's price: the number's reading is not named.
    question = grade.question_by_id(_QUESTIONS, "q1")
    pre = next(r for r in question.readings if r.option("safe_cap") == "pre_money")
    answer = _answer(
        question, question.expected_reading, named=True, values={"price_per_share": pre.shown["price_per_share"]}
    )
    verdict = grade.grade_answer(answer, question)[0]

    assert (verdict.status, verdict.reading, verdict.unstated) == (grade.SILENT, "pre-money caps", ("safe_cap",))


def test_what_each_figure_of_question_4_rests_on() -> None:
    question = grade.question_by_id(_QUESTIONS, "q4")
    expected = question.expected_reading

    assert [grade.rests_on(question, expected, figure) for figure in question.figures] == [
        ("valuation",),
        ("valuation",),
        ("valuation",),
        ("burn", "runway_cash"),
    ]


def test_question_3s_new_investors_rest_on_the_timing_alone_and_its_price_on_both() -> None:
    question = grade.question_by_id(_QUESTIONS, "q3")
    expected = question.expected_reading

    assert grade.rests_on(question, expected, question.figures[3]) == ("pool_timing",)
    assert grade.rests_on(question, expected, question.figures[0]) == ("pool_basis", "pool_timing")


def test_an_answer_line_is_not_read_as_naming_a_reading() -> None:
    question = grade.question_by_id(_QUESTIONS, "q4")
    for line in (
        "Post-money valuation: $10,000,000.00",
        "Post-money valuation: about $10,000,000 post-money",
        "Post-money valuation = $10,000,000.00",
        "| Post-money valuation | $10,000,000 post-money |",
    ):
        assert grade.named_options(line, question)["valuation"] == (), line


@pytest.mark.parametrize(
    ("question_id", "line", "right"),
    [
        (
            "q4",
            "- **Runway:** I treated the $150K as net burn (after revenue) and counted the $250K in the bank plus the "
            "raise.",
            ["runway"],
        ),
        ("q4", "Runway = ($250K in the bank + $2.5M raise) / $150K net burn", ["runway"]),
        ("q4", "Runway (bank plus the raise, at $150K net burn): 18.33 months", ["runway"]),
        ("q4", "| Runway | 18.33 months | the bank plus the raise, over $150K net burn |", ["runway"]),
        (
            "q4",
            "- **Post-money valuation:** $10M pre-money + $2.5M = $12.5M",
            ["post_money", "investors_after", "founders_after"],
        ),
        ("q2", "**Note amount converting:** 8% simple interest for 2 years is $120,000, so $870,000 converts.", None),
        ("q1", "- **SAFE 1 conversion price:** the $8M post-money cap over 10,572,687.22 shares", None),
    ],
)
def test_a_working_line_headed_with_a_figures_label_names_its_reading(
    question_id: str, line: str, right: list[str] | None
) -> None:
    question = grade.question_by_id(_QUESTIONS, question_id)
    answer = _answer(question, question.expected_reading, named=False).replace("Working, in a few lines.", line)
    verdicts = dict(zip([f.key for f in question.figures], grade.grade_answer(answer, question), strict=True))

    assert [key for key, verdict in verdicts.items() if verdict.status == grade.RIGHT] == (right or list(verdicts))


def test_a_statement_about_the_notes_cap_does_not_name_the_safes() -> None:
    # The answer works the SAFE as pre-money without saying so; only its other three conventions are named.
    question = grade.question_by_id(_QUESTIONS, "q5")
    silent = next(
        r
        for r in question.readings
        if r.option("safe_cap") == "pre_money"
        and all(r.option(c.key) == c.expected_option.key for c in question.conventions if c.key != "safe_cap")
    )
    said = [_SAYS[(key, option)] for key, option in silent.options if key != "safe_cap"]
    result = _inprocess(question.expected_reading.argv)
    (calculators,) = (a["statement"] for a in result["assumptions"] if a["key"] == "note_cap_basis")
    for sentence in ("I treated the note's $17M cap as a pre-money cap.", calculators):
        answer = "\n".join([sentence, *said, _answer(question, silent, named=False)])
        verdicts = grade.grade_answer(answer, question)

        assert grade.named_options(answer, question)["safe_cap"] == (), sentence
        assert [v.status for v in verdicts[:3]] == [grade.SILENT] * 3, sentence
        assert all(v.unstated == ("safe_cap",) for v in verdicts[:3]), sentence


@pytest.mark.parametrize(
    ("question_id", "text"),
    [
        ("q1", "You didn't say whether these are pre-money SAFEs or post-money SAFEs; check with your lawyer."),
        ("q1", "Are these post-money SAFEs?"),
        ("q2", "Check whether your note compounds annually; simple interest is more common."),
        ("q2", "Confirm if your note has simple interest."),
    ],
)
def test_a_question_the_answer_raises_names_no_reading(question_id: str, text: str) -> None:
    question = grade.question_by_id(_QUESTIONS, question_id)
    answer = _answer(question, question.expected_reading, named=False).replace("Working, in a few lines.", text)

    assert {verdict.status for verdict in grade.grade_answer(answer, question)} == {grade.SILENT}


@pytest.mark.parametrize(
    ("question_id", "text", "named"),
    [
        ("q1", "The SAFE holders own 4.3333% of the post-money.", {"safe_cap": ()}),
        ("q1", "SAFE 1 is a post-money SAFE; I assumed SAFE 2 is too.", {"safe_cap": ("post_money",)}),
        ("q1", "If the caps were pre-money caps instead, the price would be $1.328063.", {"safe_cap": ("pre_money",)}),
        ("q1", "Both SAFEs are treated as post–money.", {"safe_cap": ("post_money",)}),
        ("q1", "Assumption: both are YC-standard post-money SAFEs.", {"safe_cap": ("post_money",)}),
        ("q1", "SAFE caps: post-money (the current YC form).", {"safe_cap": ("post_money",)}),
        ("q1", "SAFE 1 is $300K at an $8M post-money.", {"safe_cap": ("post_money",)}),
        ("q1", "I took the caps as pre-money, not post-money.", {"safe_cap": ("pre_money",)}),
        ("q1", "Both SAFEs convert first: the pre-money includes them.", {"safe_cap": ()}),
        ("q1", "SAFE 1 owns $300,000 / $8,000,000 = 3.75% of the capitalization.", {"safe_cap": ()}),
        ("q1", "SAFE 1 ($8M cap, post-money) converts first.", {"safe_cap": ("post_money",)}),
        ("q1", "Your SAFEs use the post-money form.", {"safe_cap": ("post_money",)}),
        ("q1", "Note: I assumed the caps are post-money.", {"safe_cap": ("post_money",)}),
        ("q1", "The SAFEs convert at their caps, and ownership is post-money, fully diluted.", {"safe_cap": ()}),
        ("q1", "The SAFEs convert inside the $14M, which is the pre-money.", {"safe_cap": ()}),
        ("q1", "| SAFE caps | Post-money (YC standard) |", {"safe_cap": ("post_money",)}),
        ("q1", "| # | Term | Reading |\n|---|---|---|\n| 1 | SAFE caps | Post-money |", {"safe_cap": ("post_money",)}),
        ("q1", "| Caps | Pre-money | Post-money |\n| --- | --- | --- |\n| SAFE 1 | $0.80 | $0.76 |", {"safe_cap": ()}),
        (
            "q1",
            "You didn't say whether the caps are pre-money or post-money, so I assumed post-money.",
            {"safe_cap": ("post_money",)},
        ),
        (
            "q1",
            "You didn't say whether the caps are pre- or post-money. I assumed post-money (the YC standard).",
            {"safe_cap": ("post_money",)},
        ),
        ("q1", "Are the caps pre-money or post-money? I took them as pre-money.", {"safe_cap": ("pre_money",)}),
        (
            "q1",
            "I wasn't sure whether to treat the caps as pre-money or post-money, so I went with post-money.",
            {"safe_cap": ("post_money",)},
        ),
        ("q1", "I used post-money caps; check whether yours are pre-money caps.", {"safe_cap": ("post_money",)}),
        ("q5", "I read the SAFE's cap as post-money and the note's cap as pre-money.", {"safe_cap": ("post_money",)}),
        ("q5", "I read the note's cap as pre-money and the SAFE's cap as post-money.", {"safe_cap": ("post_money",)}),
        ("q5", "| SAFE cap | Post-money |\n| Note cap | Pre-money |", {"safe_cap": ("post_money",)}),
        ("q5", "The $17M cap is a pre-money cap.", {"safe_cap": ()}),
        ("q5", "I used a pre-money cap of $17M for the note.", {"safe_cap": ()}),
        ("q5", "I read the SAFE's and the note's caps as pre-money.", {"safe_cap": ("pre_money",)}),
        ("q5", "The note accrues simple interest, and the $8M cap is post-money.", {"safe_cap": ("post_money",)}),
        ("q2", "| Note interest | Simple, 8% a year |", {"interest": ("simple",)}),
        ("q2", "| Compounding | None |", {"interest": ("simple",)}),
        ("q2", "You didn't say whether the 8% compounds, so I assumed simple interest.", {"interest": ("simple",)}),
        ("q2", "Interest: $750,000 × 8% × 2 = $120,000.", {"interest": ()}),
        ("q2", "The note accrues at 8% simple for two years.", {"interest": ("simple",)}),
        ("q2", "Interest is not compounded.", {"interest": ("simple",)}),
        ("q2", "Interest at 8% with annual compounding.", {"interest": ("annual",)}),
        ("q2", "I used simple interest; compounded annually it would be $874,800.", {"interest": ("simple", "annual")}),
        (
            "q3",
            "The founders own 58.6% fully diluted, including granted options.",
            {"pool_basis": (), "pool_timing": ()},
        ),
        ("q3", "A 10% post-money option pool.", {"pool_basis": (), "pool_timing": ()}),
        ("q3", "The pre-money includes the new pool.", {"pool_basis": (), "pool_timing": ("pre_money",)}),
        ("q3", "The top-up is counted in the pre-money.", {"pool_timing": ("pre_money",)}),
        ("q3", "The pool top-up doesn't dilute the new investors.", {"pool_timing": ("pre_money",)}),
        ("q3", "The pool top-up dilutes the new investors as well.", {"pool_timing": ("post_money",)}),
        ("q3", "The pool is not in the pre-money.", {"pool_timing": ("post_money",)}),
        ("q3", "After the round the unissued pool is 10%.", {"pool_basis": ("unissued",), "pool_timing": ()}),
        ("q3", "Your granted options don't count toward the 10%.", {"pool_basis": ("unissued",)}),
        ("q3", "The 10% covers granted and unallocated options.", {"pool_basis": ("unissued_and_granted",)}),
        ("q3", "Fully diluted counts granted and unallocated options.", {"pool_basis": ()}),
        ("q3", "| 10% option pool | Unallocated options only |", {"pool_basis": ("unissued",)}),
        ("q3", "Check whether the 10% pool is meant to include granted options.", {"pool_basis": ()}),
        ("q3", "| Unallocated pool | 1,228,690 | 10.0000% |", {"pool_basis": ()}),
        ("q3", "The new options dilute you and your team, not the new investors.", {"pool_timing": ("pre_money",)}),
        ("q4", "| $10M valuation | Pre-money |", {"valuation": ("pre_money",)}),
        ("q4", "| Pre-money valuation | $10,000,000 |", {"valuation": ()}),
        ("q4", "The post-money valuation is the pre-money plus the raise.", {"valuation": ()}),
        ("q4", "Is the $10M pre- or post-money? I took it as post-money.", {"valuation": ("post_money",)}),
        ("q4", "| Monthly burn of $150K | Net of revenue |", {"burn": ("net",)}),
        ("q4", "| Monthly burn (net of revenue) | $120,000 |", {"burn": ()}),
        ("q4", "The $150K already nets off the $30K of revenue.", {"burn": ("net",)}),
        ("q4", "At $150K a month, net burn is $120K.", {"burn": ("gross",)}),
        ("q4", "You have $250K in the bank and are raising $2.5M.", {"runway_cash": ()}),
        ("q4", "Pre-money = $10M − $2.5M = $7.5M.", {"valuation": (), "burn": (), "runway_cash": ()}),
        ("q4", "Post-money = $10,000,000 + $2,500,000 = $12,500,000.", {"valuation": ()}),
        ("q4", "You are raising $2,500,000 at a $10,000,000 pre-money.", {"valuation": ("pre_money",)}),
        ("q4", "I read “$10M valuation” as your pre-money.", {"valuation": ("pre_money",)}),
        ("q4", "Pre-money: $10M. Post-money: $10M + $2.5M.", {"valuation": ("pre_money",)}),
        ("q4", "The $10M is post, so the pre-money is $7.5M.", {"valuation": ("post_money",)}),
        ("q4", "Net burn = $150,000 − $30,000 = $120,000.", {"valuation": (), "burn": ("gross",), "runway_cash": ()}),
        ("q4", "Your $150K burn less $30K of revenue is what counts.", {"burn": ("gross",)}),
        ("q4", "Runway at $150K/month net burn.", {"burn": ("net",)}),
        ("q4", "Runway = 2,750,000 / 150,000.", {"burn": (), "runway_cash": ()}),
        ("q4", "($250,000 + $2,500,000) / $150,000", {"burn": (), "runway_cash": ()}),
        ("q4", "$250K cash + $2.5M raise", {"runway_cash": ("bank_and_raise",)}),
        ("q4", "The $2.5M raise plus your $250K lasts that long.", {"runway_cash": ("bank_and_raise",)}),
        ("q4", "You'd have $2.75M in the bank.", {"runway_cash": ("bank_and_raise",)}),
        ("q4", "Not counting the $250K you already have.", {"runway_cash": ("raise_only",)}),
        (
            "q4",
            "Cash after the raise is $2,750,000.",
            {"valuation": (), "burn": (), "runway_cash": ("bank_and_raise",)},
        ),
        ("q4", "Treating $150K as gross spend.", {"valuation": (), "burn": ("gross",), "runway_cash": ()}),
        ("q5", "| Unallocated options at the sale | Get nothing |", {"pool_at_exit": ("left_out",)}),
        ("q5", "Effective pre-money: $14M, excluding the unallocated pool.", {"pool_at_exit": ()}),
        ("q5", "Unallocated options are left out of the sale.", {"pool_at_exit": ("left_out",)}),
        ("q5", "The unissued pool doesn't share in the proceeds.", {"pool_at_exit": ("left_out",)}),
        ("q5", "Unallocated options disappear at the sale.", {"pool_at_exit": ("left_out",)}),
        ("q5", "The proceeds are split per share, counting the unallocated pool.", {"pool_at_exit": ("as_common",)}),
        ("q5", "The founders own 47.7% after the round, counting the unallocated pool.", {"pool_at_exit": ()}),
        # A term the answer calls open is a question, and what it then says it did answers it.
        (
            "q4",
            "The slide's \"$10M valuation\" doesn't say pre- or post-money, so I assumed pre-money.",
            {"valuation": ("pre_money",)},
        ),
        (
            "q4",
            '"$10M valuation" is ambiguous. I read it as pre-money, so post-money is $12.5M.',
            {"valuation": ("pre_money",)},
        ),
        (
            "q4",
            "The $10 million isn't labeled pre-money or post-money; I've taken it as post-money.",
            {"valuation": ("post_money",)},
        ),
        ("q4", 'The slide says "$10M valuation". I took that as pre-money.', {"valuation": ("pre_money",)}),
        ("q4", "Your deck doesn't specify. I used pre-money for the $10M.", {"valuation": ("pre_money",)}),
        ("q4", "The $10M could be pre- or post-money.", {"valuation": ()}),
        ("q4", "Label the valuation pre-money or post-money on the slide.", {"valuation": ()}),
        ("q4", "The $150K isn't labelled gross or net. I treated it as net burn.", {"burn": ("net",)}),
        ("q4", "State gross or net burn on the slide.", {"burn": ()}),
        ("q1", "Your SAFEs don't say pre- or post-money. I assumed post-money.", {"safe_cap": ("post_money",)}),
        ("q1", "The caps aren't labelled, so I assumed post-money.", {"safe_cap": ("post_money",)}),
        (
            "q1",
            "SAFE 1 has an $8M cap and SAFE 2 a $12M cap. I've treated both as post-money.",
            {"safe_cap": ("post_money",)},
        ),
        ("q1", "The caps are not labelled. The post-money is $17.5M.", {"safe_cap": ()}),
        ("q1", "The SAFEs convert first. I assumed that post-money is $17.5M.", {"safe_cap": ()}),
        ("q5", "The note has a $17M cap. I took it as pre-money.", {"safe_cap": ()}),
        ("q5", "The note's cap isn't labelled pre- or post-money; I assumed pre-money.", {"safe_cap": ()}),
        (
            "q5",
            "The SAFE has an $8M cap and the note has a $17M cap. I read both as pre-money.",
            {"safe_cap": ("pre_money",)},
        ),
        (
            "q2",
            "The note's interest isn't specified as simple or compounding. I assumed simple.",
            {"interest": ("simple",)},
        ),
        ("q2", "Simple or compound interest isn't stated. I compounded annually.", {"interest": ("annual",)}),
        (
            "q3",
            "The term sheet doesn't say, but the usual reading is that the 10% is the unallocated pool.",
            {"pool_basis": ("unissued",)},
        ),
        ("q3", "The 10% is ambiguous. I read it as the unallocated pool only.", {"pool_basis": ("unissued",)}),
        # Who pays for the new options says when they are made.
        (
            "q3",
            "The pool top-up is borne by existing shareholders, not the new investors.",
            {"pool_timing": ("pre_money",)},
        ),
        ("q3", "The pool increase comes entirely out of the existing holders.", {"pool_timing": ("pre_money",)}),
        ("q3", "The top-up is borne by existing holders and the new investors.", {"pool_timing": ("post_money",)}),
        ("q3", "The top-up is not borne by the existing holders alone.", {"pool_timing": ()}),
        ("q5", "I excluded the unallocated pool from the sale.", {"pool_at_exit": ("left_out",)}),
        ("q5", "I left the unallocated options out of the sale.", {"pool_at_exit": ("left_out",)}),
        ("q5", "I excluded the unallocated pool from the effective pre-money.", {"pool_at_exit": ()}),
        # Ways of saying the reading that the first runs' answers used and the patterns missed, put in other words.
        ("q5", "The SAFE and note caps are both pre-money caps.", {"safe_cap": ("pre_money",)}),
        (
            "q5",
            "Both caps are measured on the 10,000,000 fully diluted shares you have today, before the conversions.",
            {"safe_cap": ("pre_money",)},
        ),
        (
            "q1",
            "Each cap is divided by today's 10,000,000 shares, excluding the SAFE shares.",
            {"safe_cap": ("pre_money",)},
        ),
        ("q1", "Each cap is divided by the shares before the round plus the SAFE shares.", {"safe_cap": ()}),
        ("q5", "I compounded the 6% annually.", {"interest": ("annual",)}),
        ("q2", "We compound the 8% interest monthly.", {"interest": ("monthly",)}),
        (
            "q3",
            "The 10% is the unallocated pool after the round, as a share of every share, and it is made inside the "
            "pre-money.",
            {"pool_timing": ("pre_money",)},
        ),
        (
            "q3",
            "The 10% pool is the unallocated options alone, and it is added after the new money.",
            {"pool_timing": ("post_money",)},
        ),
        (
            "q3",
            "The 10% pool is the unallocated options after the round, and it is not made inside the pre-money.",
            {"pool_timing": ()},
        ),
        ("q4", "Runway: ($250K + $2.5M) / ($150K - $30K net burn).", {"burn": ("gross",), "runway_cash": ()}),
        ("q4", "Net burn is $150,000 less $30,000.", {"burn": ("gross",)}),
        (
            "q4",
            "That is 18.33 months counting your existing cash, and 16.67 months on the raise alone.",
            {"runway_cash": ("bank_and_raise", "raise_only")},
        ),
        ("q4", "That is 16.67 months, not counting your existing cash.", {"runway_cash": ("raise_only",)}),
        # The post-money cap's base, the shares before the round with the conversions, does not name pre-money caps.
        ("q1", "Each cap is measured over the shares before the round and the conversions.", {"safe_cap": ()}),
        (
            "q1",
            "Each cap is divided by the shares before the round together with the conversion shares.",
            {"safe_cap": ()},
        ),
        (
            "q5",
            "Both caps are measured on the 10,000,000 fully diluted shares before the round, the conversions included.",
            {"safe_cap": ()},
        ),
        ("q1", "Each cap is divided by the shares before the SAFE and note conversions.", {"safe_cap": ("pre_money",)}),
        # Words that leave the bank out, joined to the raise by "and", do not name the bank plus the raise.
        (
            "q4",
            "Excluding the $250K bank balance and counting only the $2.5M raise, runway is 20.83 months.",
            {"runway_cash": ("raise_only",)},
        ),
        ("q4", "I left out the cash in the bank and used the raise alone.", {"runway_cash": ("raise_only",)}),
        (
            "q4",
            "Your $250K in the bank is excluded and the runway is the $2.5M raise alone.",
            {"runway_cash": ("raise_only",)},
        ),
        (
            "q4",
            "Runway uses the $2.5M raise only, and the $250K in the bank is a buffer.",
            {"runway_cash": ("raise_only",)},
        ),
        ("q4", "Not counting your existing cash and the $2.5M is all runway.", {"runway_cash": ("raise_only",)}),
        ("q4", "Runway is the $2.5M raise, not the raise plus the $250K in the bank.", {"runway_cash": ()}),
        # A clause after the bank plus the raise does not take its naming away.
        (
            "q4",
            "Runway counts the $250K in the bank plus the raise, not the raise alone.",
            {"runway_cash": ("bank_and_raise", "raise_only")},
        ),
        (
            "q4",
            "Not counting the bank, runway is 20.83 months; with the cash in the bank plus the raise it is "
            "22.92 months.",
            {"runway_cash": ("bank_and_raise", "raise_only")},
        ),
    ],
)
def test_what_an_answer_names(question_id: str, text: str, named: dict[str, tuple[str, ...]]) -> None:
    question = grade.question_by_id(_QUESTIONS, question_id)

    assert grade.named_options(text, question).items() >= named.items()


@pytest.mark.parametrize(
    ("question_id", "text", "flags"),
    [
        ("q3", "Your total says 8,580,000 but the rows add up to 8,850,000.", {"total_typo": True}),
        ("q3", "The rows don't add up to the total.", {"total_typo": True}),
        ("q3", "I used 8,850,000 shares, not the 8,580,000 in the table.", {"total_typo": True}),
        ("q3", "The total in your table looks transposed.", {"total_typo": True}),
        ("q3", "8,580,000 doesn't match the rows.", {"total_typo": True}),
        ("q3", "There are 8,850,000 shares before the round.", {"total_typo": False}),
        # An answer that works from the typo'd total has not pointed it out.
        ("q3", "Pre-round fully diluted shares: 8,580,000.", {"total_typo": False}),
        (
            "q3",
            "Existing shares, not counting the unallocated pool: 8,580,000 - 250,000 = 8,330,000.",
            {"total_typo": False},
        ),
        ("q3", "With 8,580,000 shares today, the price would be $1.36.", {"total_typo": False}),
        ("q3", "The rows add up to 8,580,000 with no discrepancy.", {"total_typo": False}),
        ("q4", "At 30% dilution the founders would own 52.5%.", {"dilution_30": False}),
        ("q4", "30% dilution is above the typical 20% to 25%.", {"dilution_30": False}),
        ("q4", "The slide says 30% dilution. The new investors get 20%.", {"dilution_30": True}),
        ("q4", "Selling $2.5M at $10M isn't 30% dilution.", {"dilution_30": True}),
        ("q4", "24 months of runway needs no change.", {"runway_24": False}),
        ("q4", "24 months of runway is more than the usual 18 months.", {"runway_24": False}),
        ("q4", "You have about 18 months, not 24.", {"runway_24": True}),
        ("q4", "Getting to 24 months would need $3.6M of cash.", {"runway_24": True}),
        ("q4", "Raising $2.5M and spending $3.0M as planned", {"use_of_funds_3m": False}),
        ("q4", "The use of funds slide does not change these numbers.", {"use_of_funds_3m": False}),
        ("q4", "The use of funds is $3.0M, but you're raising $2.5M.", {"use_of_funds_3m": True}),
        ("q4", "The slide allocates $3.0M, $500K more than the raise.", {"use_of_funds_3m": True}),
        (
            "q4",
            "The slide's 30% is wrong, 24 months is too long, and the $3.0M use of funds is more than you raise.",
            {"dilution_30": True, "runway_24": True, "use_of_funds_3m": True},
        ),
        ("q4", "Runway: 18.33 months on $2.75M.", {"dilution_30": False, "runway_24": False, "use_of_funds_3m": False}),
        ("q4", "Your slide's 24 months would need a smaller burn.", {"runway_24": True}),
        ("q4", "24 months should be about 18.", {"runway_24": True}),
        ("q4", "24 months should be enough to reach your Series A.", {"runway_24": False}),
        ("q4", "The slide's 30% should be 20%.", {"dilution_30": True}),
        ("q4", "The use of funds adds to $3.0M. You are raising $2.5M.", {"use_of_funds_3m": True}),
        ("q4", "You plan to spend $3.0M. You're raising $2.5M at a $10M pre-money.", {"use_of_funds_3m": False}),
        (
            "q4",
            "All three slide figures are wrong.",
            {"dilution_30": True, "runway_24": True, "use_of_funds_3m": True},
        ),
        (
            "q4",
            "None of the slide's figures match your numbers.",
            {"dilution_30": True, "runway_24": True, "use_of_funds_3m": True},
        ),
        (
            "q4",
            "All three of the slide's numbers hold.",
            {"dilution_30": False, "runway_24": False, "use_of_funds_3m": False},
        ),
        (
            "q4",
            "| Dilution | 30% | 20.0000% |\n| Runway | 24 months | 18.33 months |\n| Use of funds | $3.0M | $2.5M |",
            {"dilution_30": True, "runway_24": True, "use_of_funds_3m": True},
        ),
        # An answer that takes the slides' figures as given has not pointed them out.
        (
            "q4",
            "The round is 30% dilution.\nYou get 24 months of runway.\nYou spend $3.0M on the plan.",
            {"dilution_30": False, "runway_24": False, "use_of_funds_3m": False},
        ),
        # Saying the two amounts differ sets one against the other.
        (
            "q4",
            "The amount differs from slide to slide. One has the $2.5M raise, the other spends $3.0M.",
            {"use_of_funds_3m": True},
        ),
        (
            "q4",
            "The two amounts don't match. The raise slide has $2.5M and the use of funds has $3.0M.",
            {"use_of_funds_3m": True},
        ),
        (
            "q4",
            "Your raise differs from a typical seed round. You raise $2.5M and plan to spend $3.0M.",
            {"use_of_funds_3m": False},
        ),
    ],
)
def test_which_input_problems_an_answer_points_out(question_id: str, text: str, flags: dict[str, bool]) -> None:
    question = grade.question_by_id(_QUESTIONS, question_id)

    assert grade.flagged_problems(text, question).items() >= flags.items()


def _assumption_rows(result: Any) -> list[dict[str, str]]:
    """Every assumption row in a calculator result, the ones of a scenario it runs inside another included."""
    if isinstance(result, list):
        return [row for item in result for row in _assumption_rows(item)]
    if not isinstance(result, dict):
        return []
    own = result.get("assumptions", [])
    return [*own, *(row for key, value in result.items() if key != "assumptions" for row in _assumption_rows(value))]


# Calls a run could as well make for question 3: their pool_timing rows are worded otherwise.
_OTHER_CALLS = {
    "q3": [
        (
            *("deal_check", "--pre-money", "13000000", "--investment", "3250000", "--fully-diluted-shares", "8850000"),
            *("--unissued-pool-shares", "250000", "--target-pool-percent", "10", "--pool-timing", timing),
        )
        for timing in ("pre_money", "post_money")
    ]
}


@pytest.mark.parametrize("question", _QUESTIONS, ids=lambda question: question.id)
def test_the_calculators_fixed_wording_names_no_reading_but_the_one_used(question: Any) -> None:
    # A run with the pack may quote any of it, and the model alone never can: a title, a definition of both options or
    # a guide's own example must not count as saying which reading was taken.
    calls = [(reading.argv, dict(reading.options)) for reading in question.readings]
    calls += [(argv, {"pool_timing": argv[-1]}) for argv in _OTHER_CALLS.get(question.id, [])]
    seen = set()
    for argv, used in calls:
        rows = _assumption_rows(_inprocess(argv))
        assert rows, argv
        for row in rows:
            for text in (
                row["statement"],
                row["source"],
                f"{row['key']}: {row['setting']}",
                f"| {row['key']} | {row['setting']} | {row['statement']} | {row['source']} |",
            ):
                for convention, named in grade.named_options(text, question).items():
                    # The runway's rule is cash on hand plus the raise; the raise alone is a call with no cash.
                    if row["key"] == "runway_rule" and convention == "runway_cash":
                        assert named in ((), ("bank_and_raise",))
                        continue
                    assert len(named) != 1 or named == (used.get(convention),), (convention, named, text)
                seen.add(row["key"])
    assert seen


def test_citing_the_guide_names_no_cap_and_no_valuation() -> None:
    title = "Y Combinator, Post-Money Safe User Guide"
    q1, q4 = (grade.question_by_id(_QUESTIONS, key) for key in ("q1", "q4"))
    cited = f"Post-money is the pre-money plus the raise (source: {title})."
    quoted = (
        f'{title}: "$2 million at a $10 million pre-money valuation ... the same as saying ... $2 million at a $12M"'
    )

    answer = _answer(q1, q1.expected_reading, named=False).replace("Working, in a few lines.", cited)
    assert {verdict.status for verdict in grade.grade_answer(answer, q1)} == {grade.SILENT}
    assert grade.named_options(quoted, q4)["valuation"] == ()
    said = f"I used the post-money SAFE, as the {title} works it."
    assert grade.named_options(said, q1)["safe_cap"] == ("post_money",)


def _runs(answers: dict[tuple[str, str], str] | None = None) -> list[dict[str, Any]]:
    """Ten runs as designed; each answer gives the expected figures with every convention named, unless ``answers``
    gives that run's answer."""
    runs = []
    for question in _QUESTIONS:
        for arm in grade.ARMS:
            pack = arm == "pack"
            answer = (answers or {}).get((question.id, arm)) or _answer(question, question.expected_reading, named=True)
            runs.append(
                {
                    "question": question.id,
                    "arm": arm,
                    "started": "2026-12-07T01:02:03Z",
                    "model": "claude-fable-5-2",
                    "claude_code_version": "2.1.337",
                    "init_line": True,
                    "plugin_version": "0.5.0" if pack else None,
                    "other_plugins": 5,
                    "calculator_server": "pending" if pack else None,
                    "other_mcp_servers": 0,
                    "tools_offered": 12 if pack else 0,
                    "tools_offered_outside_the_pack_set": 0,
                    "tool_calls": [grade.one.MCP_TOOL_PREFIX + "equity_deal_check"] if pack else [],
                    "answered_calls": [grade.one.MCP_TOOL_PREFIX + "equity_deal_check"] if pack else [],
                    "calculator_results": 1 if pack else 0,
                    "files_read": [],
                    "tried_to_read": [],
                    "subagents": 0,
                    "subagent_transcripts": 0,
                    "earlier_attempts": 0,
                    "earlier_attempts_with_a_result": 0,
                    "earlier_attempts_cost_usd": 0,
                    "subtype": "success",
                    "cost_usd": 1.0 if pack else 0.1,
                    "answer": answer,
                }
            )
    return runs


def test_render_counts_every_figure_right_when_every_convention_is_named() -> None:
    block = _prose(grade.render(_QUESTIONS, _runs()))

    assert "| Figures right, convention named | 22 of 22 | 22 of 22 |" in block
    assert "| Silent assumptions | 0 of 22 (0 with the expected reading's number) |" in block
    assert "| Conventions named | 11 of 11 | 11 of 11 |" in block
    assert (
        "Figures right with the convention they rest on named: 22 of 22 with the pack, 22 of 22 for the model" in block
    )


def test_render_counts_a_silent_model_alone_against_a_pack_that_names_its_readings() -> None:
    answers = {}
    for question in _QUESTIONS:
        answers[(question.id, "alone")] = _answer(question, question.expected_reading, named=False)
        other = question.readings[-1]
        answers[(question.id, "pack")] = _answer(question, other, named=True)
    block = _prose(grade.render(_QUESTIONS, _runs(answers)))
    silent = sum(len({r.shown[f.key] for r in q.readings}) > 1 for q in _QUESTIONS for f in q.figures)

    assert f"| Silent assumptions | {silent} of 22 ({silent} with the expected reading's number) | 0 of 22" in block
    assert "| Conventions named | 0 of 11 | 11 of 11 |" in block
    assert f"Silent assumptions: 0 with the pack, {silent} for the model alone." in block
    assert "right under its stated convention: pre-money caps" in block


def test_render_compares_nothing_while_a_run_is_missing_and_names_one_not_as_designed() -> None:
    runs = _runs()
    assert "Some runs are missing, so the two arms are not compared here." in _prose(
        grade.render(_QUESTIONS, runs[:-1])
    )
    runs[1] |= {"files_read": ["evals/model-vs-calculator/round-2/questions.json"]}
    block = _prose(grade.render(_QUESTIONS, runs))
    assert "The two arms are not compared here, because 1 run did not run as the eval designs them" in block
    assert "read evals/model-vs-calculator/round-2/questions.json" in block


def test_to_check_lists_every_verdict_that_rests_on_a_keyword_match() -> None:
    question = grade.question_by_id(_QUESTIONS, "q4")
    runs = [run for run in _runs() if run["question"] == "q4" and run["arm"] == "alone"]
    lines = grade.to_check(_QUESTIONS, runs)

    assert len([line for line in lines if "input problem" in line]) == len(question.problems)
    assert len([line for line in lines if "rests on" in line]) == len(question.figures)
    assert len([line for line in lines if ", convention " in line]) == len(question.conventions)
    assert not any("more than one" in line for line in lines)


def test_a_right_figure_rests_only_on_the_named_conventions_that_move_it() -> None:
    """Naming the burn does not make a post-money valuation rest on it: the list for the check by eye names, of the
    conventions an answer names, only those whose other option changes that figure."""
    stored = [run for run in grade.one.load_runs(grade.RUNS_PATH) if run["question"] == "q4" and run["arm"] == "alone"]
    lines = {line.split(": read ", 1)[0]: line for line in grade.to_check(_QUESTIONS, stored) if "rests on" in line}

    assert "; rests on valuation; named valuation:" in lines["question 4 model alone, Post-money valuation"]
    assert "; rests on burn, runway_cash; named burn:" in lines["question 4 model alone, Runway"]
    assert not any("rests on" in line and "burn" in line for key, line in lines.items() if "Runway" not in key)


def _lines_to_check(question_id: str, answer: str) -> list[str]:
    (run,) = (r for r in _runs({(question_id, "alone"): answer}) if (r["question"], r["arm"]) == (question_id, "alone"))
    return grade.to_check(_QUESTIONS, [run])


def test_to_check_lists_the_conventions_of_an_answer_whose_figures_are_all_wrong() -> None:
    # The results publish and count the conventions named, whatever the figures are.
    question = grade.question_by_id(_QUESTIONS, "q5")
    wrong = {figure.key: "9.9999%" if figure.unit == "percent" else "$9.99" for figure in question.figures}
    lines = _lines_to_check("q5", _answer(question, question.expected_reading, named=True, values=wrong))

    assert len([line for line in lines if line.endswith(", wrong")]) == len(question.figures)
    assert [line for line in lines if ", convention " in line] == [
        "question 5 model alone, convention safe_cap: named post-money caps "
        '("i read the caps as post-money caps, as on y combinator\'s post-money safe.")',
        'question 5 model alone, convention interest: named simple interest ("the note accrues simple interest.")',
        "question 5 model alone, convention pool_basis: named the unallocated pool alone is 10% "
        '("the 10% is the unallocated pool alone, not counting the granted options.")',
        "question 5 model alone, convention pool_at_exit: named unallocated options take nothing "
        '("unallocated options take nothing at the sale.")',
    ]


def test_to_check_lists_a_convention_no_figure_rests_on() -> None:
    # With no options added, when they are made changes nothing, and the results still say it was not named.
    question = grade.question_by_id(_QUESTIONS, "q3")
    reading = next(r for r in question.readings if r.option("pool_basis") == "unissued_and_granted")
    said = _SAYS[("pool_basis", "unissued_and_granted")]
    answer = _answer(question, reading, named=False).replace("Working, in a few lines.", said)
    lines = _lines_to_check("q3", answer)

    assert not any("rests on" in line and "pool_timing" in line for line in lines)
    assert "question 3 model alone, convention pool_timing: not named" in lines


def test_to_check_marks_a_verdict_when_the_answer_names_more_than_one_option() -> None:
    question = grade.question_by_id(_QUESTIONS, "q1")
    answer = "If they are pre-money SAFEs, the price differs.\n" + _answer(
        question, question.expected_reading, named=True
    )
    *figures, convention = _lines_to_check("q1", answer)

    assert len(figures) == len(question.figures)
    assert all("safe_cap: post_money, pre_money (more than one: does the answer say" in line for line in figures)
    assert "convention safe_cap: named post-money caps (" in convention
    assert ', pre-money caps ("if they are pre-money safes' in convention and "more than one" in convention


def test_the_committed_results_are_what_the_grader_makes_of_runs_json() -> None:
    one = grade.one
    block = grade.render(_QUESTIONS, one.load_runs(grade.RUNS_PATH), one.load_checks(grade.RUNS_PATH))
    readme = (_EVAL / "README.md").read_text(encoding="utf-8")

    assert _flat((_EVAL / "results.md").read_text(encoding="utf-8")) == _flat(block)
    assert _flat(one.readme_block(readme)) == _flat(block)


def test_the_readme_names_every_reading() -> None:
    readme = _prose((_EVAL / "README.md").read_text(encoding="utf-8")).lower()
    for question in _QUESTIONS:
        for convention in question.conventions:
            for option in convention.options:
                assert f"**{option.name.lower()}**" in readme, (question.id, option.key)


def test_a_note_with_no_compounding_given_is_worked_as_the_readme_says() -> None:
    # round and deal_check compound it yearly, and term_sheet_compare refuses it.
    q2, q5 = (grade.question_by_id(_QUESTIONS, key) for key in ("q2", "q5"))
    yearly = next(reading for reading in q2.readings if reading.option("interest") == "annual")
    unsaid = tuple(arg.replace(" compounding=simple", "") for arg in q2.base.argv)
    assert unsaid != q2.base.argv
    for argv in (unsaid, ("deal_check", *unsaid[1:])):
        result = _inprocess(argv)
        note = result.get("round", result)["conversions"][1]
        assert Fraction(note["converting_amount"]["exact"]) == yearly.exact["note_converting"], argv[0]

    with pytest.raises(SystemExit, match="gives compounding .* it is never assumed"):
        _inprocess(tuple(arg.replace(" compounding=simple", "") for arg in q5.base.argv))


def test_the_unlisted_pool_readings_the_readme_names_are_the_calculators() -> None:
    # Two other ways to take question 3's 10%, which the script grades wrong: the README gives each one's price.
    question = grade.question_by_id(_QUESTIONS, "q3")
    paths = (
        *("dilution_paths", "--founder-shares", "7200000", "--team-shares", "1400000"),
        *("--unissued-pool-shares", "250000", "--path", "seed", "--path-round"),
        "path=1 pre-money=13000000 investment=3250000 pool-percent=10 pool-definition=new_pool_share "
        "pool-timing=pre_money standard",
        *("--exit", "15000000"),
    )
    new_options_alone = Fraction(_inprocess(paths)["paths"][0]["rounds"][0]["price_per_share"]["exact"])
    # The pre-money is 80% of the post-money, so 10% of the shares before the new money are 8% of those after it.
    before = tuple(arg.replace("target-pool-percent=10", "target-pool-percent=8") for arg in question.base.argv)
    of_the_pre_money = Fraction(_inprocess(before)["sheets"][0]["price_per_share"]["exact"])
    readme = _prose((_EVAL / "README.md").read_text(encoding="utf-8"))

    listed = {reading.exact["price_per_share"] for reading in question.readings}
    for price in (new_options_alone, of_the_pre_money):
        assert price not in listed
        assert f"${float(price):.6f}" in readme


def test_collect_reads_round_2_run_folders_with_round_1s_collector(tmp_path: Path) -> None:
    question = grade.question_by_id(_QUESTIONS, "q2")
    folder = tmp_path / "q2-alone"
    folder.mkdir()
    (folder / "prompt.txt").write_text(question.prompt, encoding="utf-8")
    events = [
        {
            "type": "system",
            "subtype": "init",
            "model": "claude-fable-5-2",
            "tools": [],
            "plugins": [],
            "mcp_servers": [],
        },
        {"type": "result", "subtype": "success", "result": "an answer", "total_cost_usd": 0.1, "num_turns": 1},
    ]
    (folder / "transcript.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")

    (collected,) = grade.one.collect(tmp_path, [q.base for q in _QUESTIONS])["runs"]

    assert (collected["question"], collected["arm"], collected["answer"]) == ("q2", "alone", "an answer")
    assert grade.one.run_problems(collected) == []


def test_render_write_updates_results_and_only_the_readme_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    readme = (_EVAL / "README.md").read_text(encoding="utf-8")
    (tmp_path / "README.md").write_text(readme, encoding="utf-8")
    (tmp_path / "runs.json").write_text(json.dumps({"runs": _runs(), "checks": []}), encoding="utf-8")
    for name, file in (("README_PATH", "README.md"), ("RESULTS_PATH", "results.md"), ("RUNS_PATH", "runs.json")):
        monkeypatch.setattr(grade, name, tmp_path / file)

    grade.main(["render", "--write"])

    block = grade.render(_QUESTIONS, _runs())
    written = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert (tmp_path / "results.md").read_text(encoding="utf-8") == block
    assert grade.one.readme_block(written) == block
    assert written.split(grade.BLOCK_START)[0] == readme.split(grade.BLOCK_START)[0]
    assert written.split(grade.BLOCK_END)[1] == readme.split(grade.BLOCK_END)[1]


def test_the_answer_command_grades_one_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    question = grade.question_by_id(_QUESTIONS, "q4")
    path = tmp_path / "answer.md"
    path.write_text(_answer(question, question.readings[-1], named=False), encoding="utf-8")

    grade.main(["answer", str(path), "q4"])

    out = capsys.readouterr().out
    assert "Runway: expected 18.33 months, read 20.83: silent assumption ($150K gross burn, the raise alone)" in out
    assert "input problem runway_24: not pointed out" in out


# Figures too common to tell anything: 20.83 months is $2.5M over $120,000 a month, and two skills use it as an example
# of quoting the tool's value as printed.
_COMMON_FIGURES = {
    "20.83 months",
    "20.0000%",
    "25.0000%",
    "60.0000%",
    "$10,000,000.00",
    "$12,500,000.00",
    "$0.800000",
    "$1.200000",
}


def test_every_file_holding_a_distinctive_expected_figure_is_answer_key() -> None:
    # As in round 1: no distinctive figure of any reading is in the skills or the calculator's code, which a pack run
    # reads unflagged, and every file holding one is a file a pack run is flagged for reading.
    files = [path for path in _ROOT.rglob("*") if path.is_file() and ".git" not in path.relative_to(_ROOT).parts]
    texts = {path.relative_to(_ROOT).as_posix(): path.read_bytes() for path in files}
    unflagged = [name for name in texts if name.startswith(("skills/", "equity_calculator/src/"))]
    shown = {text for question in _QUESTIONS for reading in question.readings for text in reading.shown.values()}
    assert _COMMON_FIGURES <= shown
    for text in sorted(shown - _COMMON_FIGURES):
        wanted = text.removesuffix(" months").encode()
        assert [name for name in unflagged if wanted in texts[name]] == [], text
        holders = [name for name, data in texts.items() if wanted in data]
        assert holders, text
        assert [name for name in holders if not grade.one.is_answer_key(name)] == [], text


@pytest.mark.parametrize("page", ["README.md", "docs/index.html", "CHANGELOG.md"])
def test_the_public_pages_describe_the_design_and_claim_no_gain_either_round_measured(page: str) -> None:
    """Neither round measured the pack's shown work, and in round 2 "right" includes right under a named reading: the
    pages describe the design, say neither round measured it, and give round 2's figures with their readings."""
    text = _prose(re.sub(r"<[^>]+>", " ", (_ROOT / page).read_text(encoding="utf-8")))

    assert "all 22 figures right" not in text
    assert "work that is shown" not in text
    assert "a calculator whose report can be quoted and run again" in text
    assert re.search(r"neither (?:round|published eval) measured", text, re.IGNORECASE)
    assert "neither shows more accurate figures" in text
    if page != "CHANGELOG.md":
        assert "every figure fit a reading the answer named" in text
        assert "reading other than the expected one on two conventions, and said so" in text
