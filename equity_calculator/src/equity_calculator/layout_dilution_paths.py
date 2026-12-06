"""Funding paths side by side (the ``Dilution paths`` sheet): one value column per path.

A short summary comes first: the cash each path raises, the founders' ownership today, after each round and after each
path's last round, then their take-home at each exit, each path's difference from path 1 on its own line beneath where
one is shown; every value is a copy of a full line below. Today's cap table comes next (the same in every column),
then each path's name and status, a block per round number (an empty cell where a path has no such round), each SAFE or
note a path raises after its last round, a block per exit value with every group's take-home, and the flags with the
paths each holds for. A value that hangs on a SAFE or note no priced round converts reads ``not computed: set at the
next priced round``. Values only: no line carries a live formula, and no line says which path to take.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from decimal import Decimal

from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_dilution_paths import (
    NOT_COMPUTED_TEXT,
    DilutionPathsFlag,
    DilutionPathsResult,
    GroupStakeRow,
    PathConversion,
    PathGroup,
    PathResult,
    PathRoundResult,
    PathStatus,
    SummaryCell,
)
from equity_calculator.schemas.equity_instrument_compare import SeriesTerms
from equity_calculator.schemas.equity_waterfall import Participation
from equity_calculator.sheet_parts import GIVEN, NOT_GIVEN, Line, Sheet, given, yes_no

__all__ = ["FLAG_MEANINGS", "dilution_paths_sheet", "group_label"]

_TITLE = "Dilution paths"
_HEADING = "Funding paths side by side: founders' ownership after each round and take-home at each exit; never a pick"
_EMPTY = ""
_SUMMARY = "Summary"
_DIFFERENCE = "path - path 1"
_DIFFERENCE_HOW = "path - path 1 of the exact values, rounded once"
_NOT_GIVEN_TIMING = "pre_money (not given: read as pre_money)"
# A round that makes no pool has no timing to give, so it is never marked as read as pre_money.
_NO_POOL = "no pool"
# In the code's form, as the assumption row gives it: "read as as common" read like a typo.
_NOT_GIVEN_POOL_AT_EXIT = "not given: read as as_common"
_KIND_NAMES = {"safe": "SAFE", "note": "note"}
_BASIS_NAMES = {"cap": "its cap price", "discount": "its discount price", "round_price": "the round price"}
_STATUS_WORDS: dict[PathStatus, str] = {
    "worked": "worked",
    "no_raise": "raises nothing",
    "not_computed": NOT_COMPUTED_TEXT,
    "not_computed_after_last_round": "rounds worked; nothing after the last",
}
_STATUS_HOW = (
    "worked: every round and exit; raises nothing: today's cap table at each exit; otherwise a SAFE or note no priced "
    "round converts leaves the final ownership and the exits not computed"
)
_GROUP_ORDER = {"founders": 0, "team": 1, "option_pool": 2, "existing_series": 3}
_ROUND_GROUP_ORDER = {"round_conversions": 0, "round_investors": 1}

# What each flag means for the founder, in plain words; none picks a path (the skill's flag table says the same).
FLAG_MEANINGS: dict[DilutionPathsFlag, str] = {
    "safe_only_path": "A path raises SAFEs or notes and no priced round: what they convert into is set at the next "
    "priced round, so that path's ownership after them and its exits are not computed.",
    "existing_instruments_not_converted": "A path with no priced round leaves today's SAFEs and notes outstanding: "
    "they hold no shares yet, so that path's final ownership and its exits are not computed.",
    "instruments_after_last_round": "A path raises SAFEs or notes after its last priced round: its ownership is shown "
    "after each of its rounds, and its final ownership and its exits are not computed, so no difference from path 1 is "
    "worked for it.",
    "no_raise_path": "A path raises nothing: today's cap table, as it is, at each exit.",
    "pool_already_large_enough": "In at least one round the unissued pool already met its target, so no new pool was "
    "made.",
    "pool_grants_not_given": "A round's unissued-pool target counts the whole pool carried into it (today's, for round "
    "1) as still unissued, as no grants before it were given: the top-up shown is the smallest it could be, and the "
    "founders' ownership after it the largest.",
    "pool_in_post_money_dilutes_investor": "A round counts its pool in the post-money: the top-up dilutes that round's "
    "investors too, and the round's post-money at its price is above V + I.",
    "post_money_read_before_pool": "A round given by its post-money valuation also tops up its pool after the money: "
    "the stated post-money is read as the value before that top-up (pre-money = post-money - investment), so the "
    "round's investors hold less than investment / post-money; read as the value after the top-up, they would hold "
    "exactly that, and the founders less.",
    "conversions_bought_by_pre_money": "SAFEs or notes convert in a round: the pre-money valuation pays for their "
    "shares, so they dilute the holders before the round, not that round's new money.",
    "discount_beat_cap": "A SAFE or note with both a cap and a discount converted at its discount price in at least "
    "one round.",
    "note_interest_converts": "A note's interest converts with its principal, so it gets shares for more than its "
    "principal.",
    "note_interest_approximate": "A note's interest has a part period worked by the fractional-power stub rule (the "
    "note's own, or the default when it names no stub rule): the amount it converts is approximate (50 digits, then "
    "rounded to the cent).",
    "mfn_safe_on_given_terms": "An MFN SAFE converts on the terms given for it; which later instrument's terms it may "
    "take is in its own terms, not worked out here.",
    "down_round": "A round prices below the round before it in the same path: no anti-dilution adjustment is applied, "
    "and every preferred share converts one for one.",
    "below_existing_series_price": "A path's first round prices below what an existing series paid per share: a down "
    "round for that series, with no anti-dilution adjustment applied.",
    "participating_series": "A series participates: at an exit it takes its preference and then a share of the rest "
    "beside the common.",
    "founders_paid_nothing": "At one exit value or more the preferences take the whole exit and the founders take home "
    "nothing.",
}

Cell = EquityQuantity | str


def group_label(group: PathGroup) -> str:
    """A holder group in words: founders, team, option pool, existing series 2, round 1 SAFEs and notes, round 1
    investors."""
    match group.kind:
        case "founders" | "team":
            return group.kind
        case "option_pool":
            return "option pool"
        case "existing_series":
            return f"existing series {group.number}"
        case "round_conversions":
            return f"round {group.number} SAFEs and notes"
        case "round_investors":
            return f"round {group.number} investors"


def _group_order(group: PathGroup) -> tuple[int, int, int]:
    """Where a group sits in a table: founders, team, pool, the existing series, then each round's two groups."""
    number = group.number or 0
    if group.kind in _ROUND_GROUP_ORDER:
        return (len(_GROUP_ORDER), number, _ROUND_GROUP_ORDER[group.kind])
    return (_GROUP_ORDER[group.kind], number, 0)


def _key(group: PathGroup) -> str:
    return group.kind if group.number is None else f"{group.kind}_{group.number}"


def _column(result: PathResult) -> str:
    return f"Path {result.index}" if result.name is None else f"Path {result.index}: {result.name}"


def _participation_text(participation: Participation | None, cap_multiple: Decimal | None) -> str:
    """A class's participation in words: non-participating, full participation, or participating up to its cap; the
    same words for an existing series and a round's series."""
    if participation == "capped":
        return f"participating up to {cap_multiple}x"
    return "full participation" if participation == "full" else "non-participating"


def _series_text(terms: SeriesTerms) -> str:
    """A series' terms in words: standard, or the multiple, participation and rank given."""
    rank = 1 if terms.rank is None else terms.rank
    if terms.standard:
        return f"standard, rank {rank}"
    participation = _participation_text(terms.participation, terms.cap_multiple)
    return f"{terms.preference_multiple}x, {participation}, rank {rank}"


def _same(key: str, label: str, value: Cell, count: int, how: str = GIVEN) -> Line:
    """A line every path shares: the same value in each column."""
    return Line(key, label, tuple(value for _ in range(count)), how)


def _cell(cell: SummaryCell) -> Cell:
    if cell.value is not None:
        return cell.value
    return cell.note or _EMPTY


def _difference(cell: SummaryCell) -> Cell:
    return _EMPTY if cell.difference_from_first is None else cell.difference_from_first


def _summary_pair(key: str, label: str, cells: Sequence[SummaryCell], how: str) -> list[Line]:
    """A summary figure in every column, then its difference from path 1 when any column shows one."""
    lines = [Line(key, label, tuple(_cell(cell) for cell in cells), how)]
    if any(cell.difference_from_first is not None for cell in cells):
        lines.append(
            Line(f"{key}_difference", f"{label}, {_DIFFERENCE}", tuple(map(_difference, cells)), _DIFFERENCE_HOW)
        )
    return lines


def _summary_lines(result: DilutionPathsResult) -> list[Line]:
    """The cash each path raises, the founders' ownership at each point, then their take-home at each exit."""
    summary = result.summary
    lines = _summary_pair(
        "summary_cash_raised",
        f"{_SUMMARY}: cash raised",
        summary.cash_raised,
        "every round's investment + the path's own SAFEs and notes (today's left out)",
    )
    for point in summary.founders_ownership:
        if point.point == "today":
            key, label, how = "summary_today", f"{_SUMMARY}, today: founders", "as the Today lines below"
        elif point.point == "after_round":
            key = f"summary_round_{point.round}"
            label, how = f"{_SUMMARY}, after round {point.round}: founders", "as that round's lines below"
        else:
            key, label = "summary_final", f"{_SUMMARY}, final: founders"
            how = "after each path's last round (today's table with no round)"
        lines += _summary_pair(key, label, point.cells, how)
    for index, point in enumerate(summary.founders_payouts, start=1):
        label = f"{_SUMMARY}, exit ${point.exit_value.rounded:,f}: founders' take-home"
        lines += _summary_pair(f"summary_exit_{index}", label, point.cells, "as the exit's founders line below")
    return lines


def _today_lines(result: DilutionPathsResult) -> list[Line]:
    """Today's cap table, the same in every column, and who owns what today."""
    inputs = result.inputs
    count = len(result.paths)
    lines = [
        _same("founder_shares", "Today: founders' shares", given("shares", Decimal(inputs.founder_shares)), count),
        _same("team_shares", "Today: team's shares and options", given("shares", Decimal(inputs.team_shares)), count),
        _same(
            "unissued_pool", "Today: unissued pool (U)", given("shares", Decimal(inputs.unissued_pool_shares)), count
        ),
    ]
    for index, item in enumerate(inputs.existing_series, start=1):
        participation = _participation_text(item.participation, item.cap_multiple)
        how = f"{item.preference_multiple}x of ${item.invested:,f} invested, {participation}, rank {item.rank}"
        shares = given("shares", Decimal(item.shares))
        lines.append(_same(f"existing_series_{index}", f"Today: existing series {index}: shares", shares, count, how))
    lines += [
        _same(
            "existing_instruments",
            "Today: SAFEs and notes outstanding",
            str(len(inputs.existing_instruments)),
            count,
            "they convert in each path's first priced round; until then they hold no shares",
        ),
        _same(
            "fully_diluted",
            "Today: fully diluted shares (FD)",
            result.fully_diluted_shares_today,
            count,
            "founders + team + U + existing series",
        ),
    ]
    lines += [
        _same(f"today_{_key(row.group)}", f"Today: {group_label(row.group)}", row.ownership, count, "shares / FD")
        for row in result.stakes_today
    ]
    pool_at_exit = inputs.pool_at_exit.replace("_", " ")
    if not inputs.pool_at_exit_given():
        pool_at_exit = f"{pool_at_exit} ({_NOT_GIVEN_POOL_AT_EXIT})"
    how = "as common: the unissued pool counted as granted and exercised; left out: it takes nothing"
    lines.append(_same("pool_at_exit", "Pool at an exit", pool_at_exit, count, how))
    return lines


def _path_lines(result: DilutionPathsResult) -> list[Line]:
    """Each path's status and its rounds' count."""
    paths = result.paths
    return [
        Line("status", "Status", tuple(_STATUS_WORDS[item.status] for item in paths), _STATUS_HOW),
        Line(
            "priced_rounds",
            "Priced rounds",
            tuple(str(len(item.rounds)) for item in paths),
            "each worked on the shares after the one before",
        ),
        Line(
            "preferred_classes",
            "Preferred classes at its exits",
            tuple(str(item.preferred_classes) for item in paths),
            "each existing series, each round's new money and each SAFE or note converted; at most 12",
        ),
    ]


def _round_line(
    paths: Sequence[PathResult],
    number: int,
    key: str,
    label: str,
    value: Callable[[PathRoundResult], Cell | None],
    how: str,
) -> Line | None:
    """One line of round ``number``: each path's value (empty where it has no such round); none when no path has one."""
    cells: list[Cell] = []
    for item in paths:
        found = value(item.rounds[number - 1]) if number <= len(item.rounds) else None
        cells.append(_EMPTY if found is None else found)
    if all(cell == _EMPTY for cell in cells):
        return None
    return Line(f"round_{number}_{key}", f"Round {number}: {label}", tuple(cells), how)


def _timing_text(item: PathRoundResult) -> str:
    if item.pool_timing_given:
        return item.pool_timing
    return _NO_POOL if item.pool_percent.exact == 0 else _NOT_GIVEN_TIMING


def _months_text(item: PathRoundResult) -> Cell:
    return "not given" if item.months_after_today is None else given("months", Decimal(item.months_after_today))


def _conversion_name(conversion: PathConversion) -> str:
    kind = _KIND_NAMES[conversion.conversion.kind]
    if conversion.source == "existing":
        return f"today's {kind} {conversion.number}"
    return f"the round's own {kind} {conversion.number}"


_CONVERSION_PARTS: tuple[tuple[str, str, Callable[[PathConversion], Cell], str], ...] = (
    ("", "", _conversion_name, "today's convert first, then the round's own"),
    (
        "_converting",
        ": amount converting",
        lambda row: row.conversion.converting_amount,
        "a SAFE's purchase amount; a note's principal plus interest unless paid in cash",
    ),
    (
        "_price",
        ": converts at",
        lambda row: row.conversion.conversion_price,
        "the lowest of its cap price, its discount price and the round price",
    ),
    ("_basis", ": price taken", lambda row: _BASIS_NAMES[row.conversion.basis], "a tie takes the cap"),
    ("_shares", ": shares", lambda row: row.conversion.shares, "amount converting / price"),
)


def _conversion_lines(paths: Sequence[PathResult], number: int) -> list[Line]:
    """Each SAFE or note converting in round ``number``, by its place in the round (empty where a path converts none
    there)."""
    columns = [item.rounds[number - 1].conversions if number <= len(item.rounds) else () for item in paths]
    lines = []
    for place in range(max(len(rows) for rows in columns)):
        for key, label, value, how in _CONVERSION_PARTS:
            cells = tuple(value(rows[place]) if place < len(rows) else _EMPTY for rows in columns)
            lines.append(
                Line(
                    f"round_{number}_conversion_{place + 1}{key}",
                    f"Round {number}: SAFE or note {place + 1}{label}",
                    cells,
                    how,
                )
            )
    return lines


def _stake_lines(prefix: str, label: str, columns: Sequence[Sequence[GroupStakeRow] | None]) -> list[Line]:
    """Each group's ownership in every column (empty where a column's table does not hold it)."""
    groups: dict[str, PathGroup] = {}
    for rows in columns:
        for row in rows or ():
            groups.setdefault(_key(row.group), row.group)
    lines = []
    for key, group in sorted(groups.items(), key=lambda item: _group_order(item[1])):
        cells: list[Cell] = []
        for rows in columns:
            match = next((row.ownership for row in rows or () if _key(row.group) == key), None)
            cells.append(_EMPTY if match is None else match)
        lines.append(Line(f"{prefix}_{key}", f"{label}{group_label(group)}", tuple(cells), "shares / total shares"))
    return lines


def _round_lines(result: DilutionPathsResult, number: int) -> list[Line]:
    """Round ``number`` of every path that has one: its terms, price, new shares, conversions and who owns what."""
    paths = result.paths

    def grants(item: PathRoundResult) -> Cell:
        return NOT_GIVEN if item.pool_granted_before_round is None else item.pool_granted_before_round

    def large(item: PathRoundResult) -> Cell | None:
        return None if item.pool_already_large_enough is None else yes_no(item.pool_already_large_enough)

    def stated(item: PathRoundResult) -> Cell | None:
        return item.stated_post_money

    candidates: list[Line | None] = [
        _round_line(paths, number, "months", "months after today", _months_text, "given; used to age today's notes"),
        _round_line(
            paths,
            number,
            "valuation_basis",
            "valuation given as",
            lambda item: item.valuation_basis.replace("_", "-"),
            "the figure the pre-money comes from",
        ),
        _round_line(paths, number, "stated_post_money", "stated post-money", stated, GIVEN),
        _round_line(
            paths,
            number,
            "pre_money",
            "pre-money (V)",
            lambda item: item.pre_money,
            "given, or the stated post-money - the investment",
        ),
        _round_line(paths, number, "investment", "investment (I)", lambda item: item.investment, GIVEN),
        _series_line(result, number),
        _round_line(paths, number, "pool_percent", "pool percent", lambda item: item.pool_percent, GIVEN),
        _round_line(
            paths,
            number,
            "pool_definition",
            "pool percent measures",
            lambda item: _NO_POOL if item.pool_definition is None else item.pool_definition,
            "new_pool_share: the new pool's share after the round; unissued_pool_target: the whole unissued pool's "
            "share after the round",
        ),
        _round_line(
            paths,
            number,
            "pool_timing",
            "pool counted in the",
            _timing_text,
            "as given, else pre_money; no pool when the pool percent is 0",
        ),
        _round_line(paths, number, "grants", "pool granted to the team before it", grants, "moved from the pool"),
        _round_line(
            paths,
            number,
            "fully_diluted",
            "fully diluted shares before",
            lambda item: item.fully_diluted_before,
            "every share after the round before",
        ),
        _round_line(
            paths,
            number,
            "unissued_before",
            "unissued pool before",
            lambda item: item.unissued_pool_before,
            "after any grants",
        ),
        _round_line(
            paths,
            number,
            "price",
            "price per share",
            lambda item: item.price_per_share,
            "the round code's: V buys every share before, each converted share and (pre-money) the new pool",
        ),
        *_conversion_lines(paths, number),
        _round_line(
            paths, number, "new_pool", "new pool shares", lambda item: item.new_pool_shares, "to the pool percent"
        ),
        _round_line(
            paths,
            number,
            "investor_shares",
            "round's investors' shares",
            lambda item: item.investor_shares,
            "I / price",
        ),
        _round_line(
            paths, number, "total", "total shares", lambda item: item.total_shares, "every share after the round"
        ),
        _round_line(
            paths,
            number,
            "post_money_at_price",
            "post-money at the round price",
            lambda item: item.post_money_at_round_price,
            "total shares x price",
        ),
        _round_line(
            paths,
            number,
            "new_pool_share",
            "new pool's share after",
            lambda item: item.new_pool_share,
            "new pool shares / total shares",
        ),
        _round_line(
            paths,
            number,
            "unissued_pool_share",
            "unissued pool's share after",
            lambda item: item.unissued_pool_share,
            "(unissued pool before + new pool) / total shares",
        ),
        _round_line(paths, number, "pool_large_enough", "pool already met its target", large, "then no new pool"),
    ]
    lines = [line for line in candidates if line is not None]
    columns = [item.rounds[number - 1].stakes if number <= len(item.rounds) else None for item in paths]
    lines += _stake_lines(f"round_{number}", f"Round {number}: ", columns)
    for key, label, how in (
        ("founders_before", "founders before", "founders' shares / shares before"),
        ("founders_after", "founders after", "founders' shares / total shares"),
        ("founders_kept", "founders keep", "shares before / total shares"),
    ):
        line = _round_line(paths, number, key, label, lambda item, name=key: getattr(item, name), how)
        if line is not None:
            lines.append(line)
    return lines


def _series_line(result: DilutionPathsResult, number: int) -> Line:
    """Round ``number``'s series terms in every path that has one, as given."""
    cells = tuple(
        _series_text(path.rounds[number - 1].preference) if number <= len(path.rounds) else _EMPTY
        for path in result.inputs.paths
    )
    return Line(
        f"round_{number}_series", f"Round {number}: series terms", cells, "given (standard: 1x, non-participating)"
    )


def _unconverted_lines(result: DilutionPathsResult) -> list[Line]:
    """Each SAFE or note a path raises after its last priced round, as given, never converted."""
    paths = result.paths
    most = max(len(item.unconverted_instruments) for item in paths)
    lines = []
    for place in range(most):
        label = f"After the last round: SAFE or note {place + 1}"
        rows = [
            item.unconverted_instruments[place] if place < len(item.unconverted_instruments) else None for item in paths
        ]
        lines += [
            Line(
                f"unconverted_{place + 1}",
                label,
                tuple(_EMPTY if row is None else _KIND_NAMES[row.kind] for row in rows),
                "raised after the path's last priced round",
            ),
            Line(
                f"unconverted_{place + 1}_amount",
                f"{label}: amount",
                tuple(_EMPTY if row is None else row.amount for row in rows),
                "a SAFE's purchase amount, a note's principal",
            ),
            Line(
                f"unconverted_{place + 1}_cap",
                f"{label}: valuation cap",
                tuple(_EMPTY if row is None else (row.valuation_cap or "none") for row in rows),
                "as given; shown, never used",
            ),
            Line(
                f"unconverted_{place + 1}_discount",
                f"{label}: discount",
                tuple(_EMPTY if row is None else (row.discount or "none") for row in rows),
                "as given; shown, never used",
            ),
            Line(
                f"unconverted_{place + 1}_status",
                f"{label}: converts into",
                tuple(_EMPTY if row is None else row.status for row in rows),
                "no priced round in the path converts it",
            ),
        ]
    return lines


def _exit_lines(result: DilutionPathsResult) -> list[Line]:
    """Each exit value: every group's take-home in every computed path, then the preferences paid."""
    paths = result.paths
    lines = []
    for place, point in enumerate(result.summary.founders_payouts):
        label = f"Exit ${point.exit_value.rounded:,f}: "
        groups: dict[str, PathGroup] = {}
        for item in paths:
            for row in item.exits[place].payouts if item.exits else ():
                groups.setdefault(_key(row.group), row.group)
        for key, group in sorted(groups.items(), key=lambda pair: _group_order(pair[1])):
            cells: list[Cell] = []
            for item in paths:
                if not item.exits:
                    cells.append(NOT_COMPUTED_TEXT)
                    continue
                match = next((row.payout for row in item.exits[place].payouts if _key(row.group) == key), None)
                cells.append(_EMPTY if match is None else match)
            how = "the waterfall, every preference honoured; cents by largest remainder within the path"
            lines.append(Line(f"exit_{place + 1}_{key}", f"{label}{group_label(group)}", tuple(cells), how))
        preferences = tuple(
            NOT_COMPUTED_TEXT if not item.exits else item.exits[place].preferences_paid for item in paths
        )
        lines.append(
            Line(f"exit_{place + 1}_preferences", f"{label}preferences paid", preferences, "classes that stay")
        )
    return lines


def _flag_lines(result: DilutionPathsResult) -> list[Line]:
    """Each flag that holds, its code in the column of every path it holds for, its meaning beside it."""
    return [
        Line(
            f"flag_{flag}",
            "Flag",
            tuple(flag if flag in item.flags else _EMPTY for item in result.paths),
            FLAG_MEANINGS[flag],
        )
        for flag in result.flags
    ]


def dilution_paths_sheet(result: DilutionPathsResult) -> Sheet:
    """The paths' lines: the summary, today, each path's status, each round number, any SAFE or note after a path's
    last round, each exit, then the flags."""
    lines = _summary_lines(result) + _today_lines(result) + _path_lines(result)
    most = max(len(item.rounds) for item in result.paths)
    for number in range(1, most + 1):
        lines += _round_lines(result, number)
    lines += _unconverted_lines(result) + _exit_lines(result) + _flag_lines(result)
    columns = tuple(_column(item) for item in result.paths)
    return Sheet(_TITLE, _HEADING, columns, tuple(lines), result.assumptions)
