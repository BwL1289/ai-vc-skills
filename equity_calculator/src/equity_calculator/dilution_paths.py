"""Up to four funding paths side by side: the cash each raises, the founders' ownership after each round, and what
every holder group takes at each exit.

Every price comes from the round code and every payout from the waterfall code; this module only follows each path's
cap table through them:

- **Today.** The founders, the team, the unissued pool and each existing series, by holder group; today's SAFEs and
  notes hold no shares.
- **Each round, in order.** Any grants from the pool move to the team first; the round is then priced on every share
  after the round before (exact, often fractional, which ``RoundInput`` cannot hold), with today's SAFEs and notes
  converting in a path's first round (a note ``months_after_today`` older) and the round's own after them:
  ``holder_groups.work_round``, the ``round`` scenario's price and conversions. A ``new_pool_share`` pool is the round
  code's target with the unissued pool read as 0 there (so the new pool alone is that share after the round); an
  ``unissued_pool_target`` pool is the round code's target on the real unissued pool.
- **Each exit.** ``waterfall.conversion_profile`` and ``split_exit`` on the path's classes after its last round: the
  existing series as given, each converted SAFE or note on its round's series terms (its preference on the amount
  converted) and each round's investors on theirs. Common is the founders, the team and (``pool_at_exit``
  ``as_common``) the pool.

A path whose final ownership hangs on a SAFE or note no priced round converts shows ``NOT_COMPUTED_TEXT`` there and at
every exit, and no difference from path 1. Ownership is each group's shares over every share; payouts are split to the
cent by largest remainder within each path, so each adds up to the exit. Every difference from path 1 is worked on the
exact values and rounded once.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction
from typing import get_args

from equity_calculator.assumptions_dilution_paths import dilution_paths_assumptions
from equity_calculator.errors import ConversionDidNotSettle, NoConversionEquilibrium, PoolGrantsExceedPool
from equity_calculator.exact import ZERO, fraction, from_percent, money_split, quantity, round_to_places
from equity_calculator.holder_groups import (
    ExitShape,
    RoundShape,
    SeriesClass,
    WorkedRound,
    converted_classes,
    series_class,
    work_round,
)
from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_dilution_paths import (
    NO_SUCH_ROUND_TEXT,
    NOT_COMPUTED_TEXT,
    DilutionPathsFlag,
    DilutionPathsInput,
    DilutionPathsResult,
    FundingPath,
    GroupPayoutRow,
    GroupStakeRow,
    OwnershipPoint,
    PathConversion,
    PathExit,
    PathGroup,
    PathGroupKind,
    PathResult,
    PathRound,
    PathRoundResult,
    PathsSummary,
    PathStatus,
    PayoutPoint,
    SummaryCell,
    UnconvertedRow,
    round_pre_money,
)
from equity_calculator.schemas.equity_round import NoteTerms, SafeTerms
from equity_calculator.waterfall import conversion_profile, default_pass_limit, split_exit

__all__ = ["compute_dilution_paths", "path_label"]

_FIRST = 1
_SHARE_PLACES = 3
# The waterfall's search bound is one pass more than the classes (``waterfall.default_pass_limit``).
_EXTRA_PASSES = 1
_COMPUTED: frozenset[PathStatus] = frozenset({"worked", "no_raise"})
_PARTICIPATING = frozenset({"full", "capped"})
# The holder group a ``SeriesClass`` is tagged with here: ``holder_groups`` keys its classes to instrument_compare's
# groups, so each class is paired with its path group (``_Tagged``) and this tag is never read.
_UNUSED_HOLDER_GROUP = "existing_investors"


Key = tuple[PathGroupKind, int | None]


@dataclass(frozen=True)
class _Tagged:
    """One preferred class and the path group it belongs to."""

    group: Key
    terms: SeriesClass


@dataclass
class _Table:
    """A path's cap table at one point: the common holders' shares and the classes, in display order."""

    founders: Fraction
    team: Fraction
    pool: Fraction
    classes: list[_Tagged] = field(default_factory=list)

    def shares(self) -> dict[Key, Fraction]:
        """Each group holding shares, in display order (founders, team, pool, the classes' groups as they came)."""
        by_group: dict[Key, Fraction] = {("founders", None): self.founders}
        if self.team > ZERO:
            by_group[("team", None)] = self.team
        if self.pool > ZERO:
            by_group[("option_pool", None)] = self.pool
        for item in self.classes:
            by_group[item.group] = by_group.get(item.group, ZERO) + item.terms.shares
        return {group: shares for group, shares in by_group.items() if shares > ZERO}

    def total(self) -> Fraction:
        return self.founders + self.team + self.pool + sum((item.terms.shares for item in self.classes), ZERO)


def path_label(number: int, path: FundingPath) -> str:
    """``path {p}``, then `` ({name})`` when the path has a name: how a refusal names the path."""
    return f"path {number}" if path.name is None else f"path {number} ({path.name})"


def _group(key: Key) -> PathGroup:
    return PathGroup(kind=key[0], number=key[1])


def _stakes(table: _Table) -> tuple[GroupStakeRow, ...]:
    """Each group holding shares: its shares and its ownership, shares over every share."""
    total = table.total()
    return tuple(
        GroupStakeRow(
            group=_group(key), shares=quantity("shares", shares), ownership=quantity("fraction", shares / total)
        )
        for key, shares in table.shares().items()
    )


def _aged(item: SafeTerms | NoteTerms, months: int) -> SafeTerms | NoteTerms:
    """Today's instrument at a path's first round: a note ``months`` older (a SAFE does not change)."""
    if isinstance(item, SafeTerms) or item.months_outstanding is None:
        return item

    return NoteTerms.model_validate({**item.model_dump(), "months_outstanding": item.months_outstanding + months})


def _existing_classes(inputs: DilutionPathsInput) -> list[_Tagged]:
    """The existing preferred series as given, each its own class."""
    return [
        _Tagged(
            ("existing_series", number),
            SeriesClass(
                _UNUSED_HOLDER_GROUP,
                fraction(item.shares),
                fraction(item.invested),
                item.preference_multiple,
                item.rank,
                item.participation,
                item.cap_multiple,
            ),
        )
        for number, item in enumerate(inputs.existing_series, start=_FIRST)
    ]


def _today(inputs: DilutionPathsInput) -> _Table:
    return _Table(
        fraction(inputs.founder_shares),
        fraction(inputs.team_shares),
        fraction(inputs.unissued_pool_shares),
        _existing_classes(inputs),
    )


def _status(inputs: DilutionPathsInput, path: FundingPath) -> PathStatus:
    """``worked`` (rounds, nothing left unconverted), ``not_computed_after_last_round`` (rounds, then a SAFE or note),
    ``not_computed`` (no round; a SAFE or note of its own or today's), else ``no_raise``."""
    if path.rounds:
        return "not_computed_after_last_round" if path.unconverted_instruments else "worked"
    if path.unconverted_instruments or inputs.existing_instruments:
        return "not_computed"
    return "no_raise"


def _cash_raised(path: FundingPath) -> Fraction:
    """Every round's investment, each SAFE's purchase amount and each note's principal the path itself raises;
    today's SAFEs and notes are left out."""
    total = ZERO
    for item in path.rounds:
        total += fraction(item.investment)
        for instrument in item.instruments:
            total += fraction(instrument.purchase_amount if isinstance(instrument, SafeTerms) else instrument.principal)
    return total + sum((fraction(item.amount) for item in path.unconverted_instruments), ZERO)


@dataclass(frozen=True)
class _RoundFacts:
    """What a worked round tells the flags: the round, its terms and whether a carried pool met no grants."""

    terms: PathRound
    worked: WorkedRound
    carried_pool: Fraction


@dataclass
class _PathWork:
    """One path worked to its last round: each round's result and facts, and its cap table after the last."""

    table: _Table
    rounds: list[PathRoundResult] = field(default_factory=list)
    facts: list[_RoundFacts] = field(default_factory=list)


def _conversions(worked: WorkedRound, existing: int) -> tuple[PathConversion, ...]:
    """Each converting instrument's row, with where it came from and its place in its own list."""
    return tuple(
        PathConversion(
            source="existing" if place < existing else "path",
            number=place + _FIRST if place < existing else place - existing + _FIRST,
            conversion=row,
        )
        for place, row in enumerate(worked.rows)
    )


def _work_one_round(
    inputs: DilutionPathsInput, label: str, number: int, terms: PathRound, table: _Table
) -> tuple[PathRoundResult, _RoundFacts]:
    """Round ``number`` of a path on ``table`` (changed in place to the table after it): grants, price, conversions."""
    granted = fraction(terms.pool_granted_before_round or 0)
    carried = table.pool
    if granted > carried:
        raise PoolGrantsExceedPool(
            f"{label}, round {number}: pool_granted_before_round ({terms.pool_granted_before_round} shares) is more "
            f"than the unissued pool before the round ({round_to_places(carried, _SHARE_PLACES)} shares): only the "
            "unissued pool can be granted"
        )
    table.team += granted
    table.pool -= granted
    before = table.total()
    existing = tuple(_aged(item, terms.months_after_today or 0) for item in inputs.existing_instruments)
    if number != _FIRST:
        existing = ()
    instruments = (*existing, *terms.instruments)
    target = terms.pool_definition == "unissued_pool_target"
    valuation = round_pre_money(terms.pre_money, terms.post_money, terms.investment)
    shape = RoundShape(
        before,
        table.pool if target else ZERO,
        valuation,
        terms.investment,
        terms.pool_percent,
        terms.pool_timing_used(),
        instruments,
    )
    round_label = f"{label}, round {number}"
    try:
        worked = work_round(shape, round_label)
    except ConversionDidNotSettle as error:
        raise ConversionDidNotSettle(f"{round_label}: {error}") from None
    priced = worked.priced
    unissued_before = table.pool
    table.classes += [
        _Tagged(("round_conversions", number), item)
        for item in converted_classes(worked, range(len(instruments)), _UNUSED_HOLDER_GROUP, terms.preference)
    ]
    investment = fraction(terms.investment)
    table.classes.append(
        _Tagged(
            ("round_investors", number),
            series_class(_UNUSED_HOLDER_GROUP, priced.investor_shares, investment, terms.preference),
        )
    )
    table.pool += priced.new_pool
    after = table.total()
    founders = table.founders
    result = PathRoundResult(
        index=number,
        months_after_today=terms.months_after_today,
        valuation_basis="pre_money" if terms.pre_money is not None else "post_money",
        pre_money=quantity("money", fraction(valuation)),
        stated_post_money=None if terms.post_money is None else quantity("money", fraction(terms.post_money)),
        investment=quantity("money", investment),
        pool_percent=quantity("fraction", from_percent(terms.pool_percent)),
        pool_definition=terms.pool_definition,
        pool_granted_before_round=(None if terms.pool_granted_before_round is None else quantity("shares", granted)),
        pool_timing=terms.pool_timing_used(),
        pool_timing_given=terms.pool_timing is not None,
        fully_diluted_before=quantity("shares", before),
        unissued_pool_before=quantity("shares", unissued_before),
        price_per_share=quantity("price", priced.price),
        new_pool_shares=quantity("shares", priced.new_pool),
        investor_shares=quantity("shares", priced.investor_shares),
        total_shares=quantity("shares", after),
        post_money_at_round_price=quantity("money", after * priced.price),
        new_pool_share=quantity("fraction", priced.new_pool / after),
        unissued_pool_share=quantity("fraction", table.pool / after),
        investors_share=quantity("fraction", priced.investor_shares / after),
        pool_already_large_enough=priced.pool_already_large_enough if target and terms.pool_percent > 0 else None,
        conversions=_conversions(worked, len(existing)),
        stakes=_stakes(table),
        founders_before=quantity("fraction", founders / before),
        founders_after=quantity("fraction", founders / after),
        founders_kept=quantity("fraction", before / after),
    )
    return result, _RoundFacts(terms, worked, carried)


def _work_path(inputs: DilutionPathsInput, number: int, path: FundingPath) -> _PathWork:
    """Every round of ``path``, in order, from today's cap table."""
    work = _PathWork(_today(inputs))
    label = path_label(number, path)
    for index, terms in enumerate(path.rounds, start=_FIRST):
        result, facts = _work_one_round(inputs, label, index, terms, work.table)
        work.rounds.append(result)
        work.facts.append(facts)
    return work


@dataclass(frozen=True)
class _ExitWork:
    """One exit of one computed path: its result and each group's exact payout."""

    result: PathExit
    founders: Fraction


def _exit(label: str, table: _Table, amount: Decimal, pool_takes_part: bool) -> _ExitWork:
    """``table`` sold for ``amount`` through the waterfall: each group's payout, split to the cent in display order."""
    pool = table.pool if pool_takes_part else ZERO
    classes = tuple(item.terms for item in table.classes)
    shape = ExitShape(amount, table.founders + table.team + pool, classes)
    try:
        converts, _ = conversion_profile(shape, default_pass_limit(shape))
    except NoConversionEquilibrium as error:
        raise NoConversionEquilibrium(f"{label}, exit {amount}: {error}") from None
    split = split_exit(shape, converts)
    paid: dict[Key, Fraction] = {key: ZERO for key in table.shares()}
    paid[("founders", None)] = table.founders * split.price
    if ("team", None) in paid:
        paid[("team", None)] = table.team * split.price
    if ("option_pool", None) in paid:
        paid[("option_pool", None)] = pool * split.price
    for index, item in enumerate(table.classes):
        paid[item.group] += split.payout(index)
    money = money_split(list(paid.values()))
    payouts = tuple(GroupPayoutRow(group=_group(key), payout=value) for key, value in zip(paid, money, strict=True))
    founders = payouts[0].payout
    result = PathExit(
        exit_value=quantity("money", fraction(amount)),
        payouts=payouts,
        preferences_paid=quantity("money", sum(split.paid, ZERO)),
        founders_payout=founders,
    )
    return _ExitWork(result, paid[("founders", None)])


def _unconverted(path: FundingPath) -> tuple[UnconvertedRow, ...]:
    return tuple(
        UnconvertedRow(
            number=number,
            kind=item.kind,
            amount=quantity("money", fraction(item.amount)),
            valuation_cap=None if item.valuation_cap is None else quantity("money", fraction(item.valuation_cap)),
            discount=None
            if item.discount_percent is None
            else quantity("fraction", from_percent(item.discount_percent)),
            status=NOT_COMPUTED_TEXT,
        )
        for number, item in enumerate(path.unconverted_instruments, start=_FIRST)
    )


def _round_flags(inputs: DilutionPathsInput, facts: Sequence[_RoundFacts]) -> dict[DilutionPathsFlag, bool]:
    """The flags a path's worked rounds raise."""
    holds: dict[DilutionPathsFlag, bool] = {}
    previous: Fraction | None = None
    for index, fact in enumerate(facts, start=_FIRST):
        terms, priced = fact.terms, fact.worked.priced
        target = terms.pool_definition == "unissued_pool_target" and terms.pool_percent > 0
        made = priced.new_pool > ZERO
        post_pool = terms.pool_timing_used() == "post_money" and made
        items = fact.worked.items
        rows = fact.worked.rows
        found: dict[DilutionPathsFlag, bool] = {
            "pool_already_large_enough": target and priced.pool_already_large_enough,
            "pool_grants_not_given": target and terms.pool_granted_before_round is None and fact.carried_pool > ZERO,
            "pool_in_post_money_dilutes_investor": post_pool,
            "post_money_read_before_pool": post_pool and terms.post_money is not None,
            "conversions_bought_by_pre_money": bool(items),
            "discount_beat_cap": any(
                item.terms.valuation_cap is not None
                and item.terms.discount_percent is not None
                and row.basis == "discount"
                for item, row in zip(items, rows, strict=True)
            ),
            "note_interest_converts": any(
                item.interest is not None
                and item.interest.accrued > ZERO
                and isinstance(item.terms, NoteTerms)
                and not item.terms.interest_paid_in_cash
                for item in items
            ),
            "note_interest_approximate": any(row.interest_approximate for row in rows),
            "mfn_safe_on_given_terms": any(isinstance(item.terms, SafeTerms) and item.terms.mfn for item in items),
            "down_round": previous is not None and priced.price < previous,
            "below_existing_series_price": index == _FIRST
            and any(priced.price < fraction(item.invested) / fraction(item.shares) for item in inputs.existing_series),
        }
        for flag, value in found.items():
            holds[flag] = holds.get(flag, False) or value
        previous = priced.price
    return holds


def _path_flags(
    inputs: DilutionPathsInput,
    path: FundingPath,
    status: PathStatus,
    work: _PathWork,
    founders_paid: Sequence[tuple[Decimal, Fraction]],
) -> tuple[DilutionPathsFlag, ...]:
    """The flags that hold for one path, in the order ``DilutionPathsFlag`` lists them."""
    holds = _round_flags(inputs, work.facts)
    computed = status in _COMPUTED
    holds.update(
        {
            "safe_only_path": not path.rounds and bool(path.unconverted_instruments),
            "existing_instruments_not_converted": not path.rounds and bool(inputs.existing_instruments),
            "instruments_after_last_round": bool(path.rounds) and bool(path.unconverted_instruments),
            "no_raise_path": status == "no_raise",
            "participating_series": computed
            and any(item.terms.participation in _PARTICIPATING for item in work.table.classes),
            "founders_paid_nothing": computed and any(amount > 0 and paid == ZERO for amount, paid in founders_paid),
        }
    )
    return tuple(flag for flag in get_args(DilutionPathsFlag) if holds.get(flag, False))


@dataclass(frozen=True)
class _PathOutcome:
    """One path's result, and what the summary and the assumptions read of it."""

    result: PathResult
    table: _Table
    founders_exact: tuple[Fraction, ...]
    final_exact: Fraction | None
    cash_exact: Fraction


def _path(inputs: DilutionPathsInput, number: int, path: FundingPath, today: tuple[GroupStakeRow, ...]) -> _PathOutcome:
    status = _status(inputs, path)
    work = _work_path(inputs, number, path) if path.rounds else _PathWork(_today(inputs))
    computed = status in _COMPUTED
    exits: list[_ExitWork] = []
    if computed:
        label = path_label(number, path)
        pool_takes_part = inputs.pool_at_exit == "as_common"
        exits = [_exit(label, work.table, amount, pool_takes_part) for amount in inputs.exit_values]
    founders_paid = [(amount, item.founders) for amount, item in zip(inputs.exit_values, exits, strict=False)]
    if status == "worked":
        final_stakes = work.rounds[-1].stakes
    elif status == "no_raise":
        final_stakes = today
    else:
        final_stakes = ()
    final = work.table.founders / work.table.total() if computed else None
    cash = _cash_raised(path)
    result = PathResult(
        index=number,
        name=path.name,
        status=status,
        not_computed=None if computed else NOT_COMPUTED_TEXT,
        rounds=tuple(work.rounds),
        unconverted_instruments=_unconverted(path),
        cash_raised=quantity("money", cash),
        final_stakes=final_stakes,
        founders_final=None if final is None else quantity("fraction", final),
        preferred_classes=inputs.preferred_classes(path),
        exits=tuple(item.result for item in exits),
        flags=_path_flags(inputs, path, status, work, founders_paid),
    )
    return _PathOutcome(result, work.table, tuple(item.founders for item in exits), final, cash)


def _cell(
    number: int,
    value: EquityQuantity | None,
    note: str | None = None,
    difference: EquityQuantity | None = None,
) -> SummaryCell:
    return SummaryCell(path=number, value=value, note=note, difference_from_first=difference)


def _summary(
    inputs: DilutionPathsInput, outcomes: Sequence[_PathOutcome], today_founders: EquityQuantity
) -> PathsSummary:
    """The cash each path raises, the founders' ownership at each point and their take-home at each exit; every value a
    copy of a full row's, each difference from path 1 worked on the exact values and rounded once; the cash raised
    leaves today's SAFEs and notes out."""
    first = outcomes[0]
    cash = [
        _cell(
            item.result.index,
            item.result.cash_raised,
            difference=None if item is first else quantity("money", item.cash_exact - first.cash_exact),
        )
        for item in outcomes
    ]
    points = [OwnershipPoint(point="today", cells=tuple(_cell(item.result.index, today_founders) for item in outcomes))]
    most = max(len(item.result.rounds) for item in outcomes)
    for round_number in range(_FIRST, most + 1):
        cells = [
            _cell(item.result.index, item.result.rounds[round_number - _FIRST].founders_after)
            if round_number <= len(item.result.rounds)
            else _cell(item.result.index, None, NO_SUCH_ROUND_TEXT)
            for item in outcomes
        ]
        points.append(OwnershipPoint(point="after_round", round=round_number, cells=tuple(cells)))
    final_cells = []
    for item in outcomes:
        if item.final_exact is None:
            final_cells.append(_cell(item.result.index, None, NOT_COMPUTED_TEXT))
            continue
        difference = None
        if item is not first and first.final_exact is not None:
            difference = quantity("fraction", item.final_exact - first.final_exact)
        final_cells.append(_cell(item.result.index, item.result.founders_final, difference=difference))
    points.append(OwnershipPoint(point="final", cells=tuple(final_cells)))
    payouts = []
    for place, amount in enumerate(inputs.exit_values):
        cells = []
        for item in outcomes:
            if not item.result.exits:
                cells.append(_cell(item.result.index, None, NOT_COMPUTED_TEXT))
                continue
            difference = None
            if item is not first and first.result.exits:
                difference = quantity("money", item.founders_exact[place] - first.founders_exact[place])
            cells.append(_cell(item.result.index, item.result.exits[place].founders_payout, difference=difference))
        payouts.append(PayoutPoint(exit_value=quantity("money", fraction(amount)), cells=tuple(cells)))
    return PathsSummary(cash_raised=tuple(cash), founders_ownership=tuple(points), founders_payouts=tuple(payouts))


def compute_dilution_paths(inputs: DilutionPathsInput) -> DilutionPathsResult:
    """Every funding path worked from today's cap table through its rounds and sold at each exit value, side by side.

    Raises ``RoundHasNoPrice`` or ``ConversionDidNotSettle`` (naming the path and round) when a round has no answer,
    ``PoolGrantsExceedPool`` when a later round grants more than the pool carried into it, and
    ``NoConversionEquilibrium`` (naming the path and exit) when an exit's convert-or-stay search does not settle.
    """
    today = _today(inputs)
    stakes_today = _stakes(today)
    fully_diluted = today.total()
    outcomes = [_path(inputs, number, path, stakes_today) for number, path in enumerate(inputs.paths, start=_FIRST)]
    results = tuple(item.result for item in outcomes)
    holding = {flag for item in results for flag in item.flags}
    tables = [outcome.table for outcome in outcomes if outcome.result.status in _COMPUTED]
    classes = tuple(item.terms for table in tables for item in table.classes)
    pass_limit = max((len(table.classes) for table in tables), default=0) + _EXTRA_PASSES
    founders_today = next(item.ownership for item in stakes_today if item.group.kind == "founders")
    return DilutionPathsResult(
        summary=_summary(inputs, outcomes, founders_today),
        inputs=inputs,
        fully_diluted_shares_today=quantity("shares", fully_diluted),
        stakes_today=stakes_today,
        paths=results,
        flags=tuple(flag for flag in get_args(DilutionPathsFlag) if flag in holding),
        assumptions=dilution_paths_assumptions(
            inputs,
            tuple(item.status for item in results),
            ExitShape(Decimal(0), ZERO, classes),
            pass_limit,
        ),
    )
