"""The founders' own split of founder stock, worked exactly: whole shares, the fully diluted share with a reserve,
vesting at a month, a departure, and the equal split as an arithmetic baseline.

Each founder's agreed share s_i is their percent over 100 (the percents add up to exactly 100), their points over the
points in all (normalised), or their share count over the counts added up. With N the founder stock:

- whole shares: in percent and points modes each founder gets floor(s_i·N), and the shares left over go one each to
  the largest remainders, ties to the founder listed first (``largest_remainder``), so they add up to N exactly; in
  share count mode each founder's count is used as given;
- the reserve R: given in shares, used as given; given as a percent r of the fully diluted shares, floor(N·r/(1 - r))
  beside the founder stock, or floor(FD·r) inside a fully diluted target (N = FD - R); FD = N + R;
- the equal split: 1/n of N for each of the n founders with a share above 0, N/n exact shares, never rounded or
  recommended;
- vesting: the vesting scenario's ``compute_vesting``, each founder on their own clock (the month asked about less the
  start offset, clamped to 0..600), every term passed explicitly and none defaulted. Whether acceleration fires is
  decided first on the company's months, and the trigger is passed only when it fires, so the clamp can never make it
  fire;
- a departure: the departed founder keeps what has vested when they leave, the part on schedule and the part any
  acceleration that fired added each kept; the rest returns to the company, never to another founder, and the percents
  after it are shown with the returned shares held (FD unchanged) and cancelled (FD less the returned shares), neither
  called the result.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import NamedTuple, get_args

from equity_calculator.assumptions_founder_split import founder_split_assumptions
from equity_calculator.exact import ONE, ZERO, fraction, from_percent, quantity
from equity_calculator.schemas.equity_common import EquityQuantity
from equity_calculator.schemas.equity_founder_split import (
    AfterDepartureCancelled,
    AfterDepartureHeld,
    Departure,
    EqualSplit,
    Founder,
    FounderShareRow,
    FounderSplitFlag,
    FounderSplitInput,
    FounderSplitResult,
    FounderVestingRow,
    ReserveRow,
    SplitMode,
    VestingField,
    VestingStatus,
)
from equity_calculator.schemas.equity_vesting import MAX_VESTING_MONTHS, VestingInput
from equity_calculator.vesting import compute_vesting

__all__ = ["LargestRemainder", "compute_founder_split", "largest_remainder"]

# The terms every vesting figure reads; the acceleration term is read only when a change of control falls in it.
_SCHEDULE_TERMS: tuple[VestingField, ...] = ("vesting_months", "cliff_months", "start_offset_months")
_TRIGGERS = ("single_trigger", "double_trigger")


class LargestRemainder(NamedTuple):
    """Whole parts by largest remainder, and whether the last part to get an extra unit tied with the first that did
    not (so the order of the parts decided it)."""

    whole: tuple[int, ...]
    tie_at_cutoff: bool


def largest_remainder(parts: Sequence[Fraction], total: int) -> LargestRemainder:
    """Each part as a whole number, by largest remainder, so the whole parts add up to ``total``.

    Every part takes its floor; the ``total - Σ floor`` units left over go one each to the parts with the largest
    remainders, ties to the earlier part (the rule ``exact.split_cents`` uses for cents). Parts must be non-negative
    and Σ floor(part) <= total <= Σ floor(part) + len(parts).
    """
    if any(part < ZERO for part in parts):
        raise ValueError("largest_remainder takes non-negative parts only")
    floors = [math.floor(part) for part in parts]
    left = total - sum(floors)
    if not 0 <= left <= len(parts):
        raise ValueError("largest_remainder needs the floors to add up to the total or at most one unit per part short")

    order = sorted(range(len(parts)), key=lambda index: (-(parts[index] - floors[index]), index))
    tie = False
    if 0 < left < len(parts):
        last_in, first_out = order[left - 1], order[left]
        tie = parts[last_in] - floors[last_in] == parts[first_out] - floors[first_out]
    for index in order[:left]:
        floors[index] += 1

    return LargestRemainder(tuple(floors), tie)


@dataclass(frozen=True)
class _Base:
    """The share base: the founder stock N, the whole reserve R and its exact value, the fully diluted shares FD."""

    founder_stock: int
    reserve: int
    reserve_exact: Fraction
    fully_diluted: int


@dataclass(frozen=True)
class _Vested:
    """One founder's vesting at a figure's month, from ``compute_vesting``: whole and exact, and when it fired."""

    vesting_month: int
    vested: int
    vested_exact: Fraction
    base_vested: int
    accelerated: int
    departed: bool
    fired: bool
    fired_month: int | None


@dataclass(frozen=True)
class _Events:
    """The company-clock months every figure reads: the change of control c, the departed founder k and month t, and
    the founders' answer on a double trigger."""

    change: int | None
    departed: int | None
    departure: int | None
    counts: bool | None


def _clamp(month: int) -> int:
    """A month on a founder's own clock, kept inside 0..600 for the vesting arithmetic."""
    return min(MAX_VESTING_MONTHS, max(0, month))


def _agreed(founders: Sequence[Founder], mode: SplitMode) -> list[Fraction]:
    """Each founder's agreed share of the founder stock: percent / 100, points / points in all, or count / counts."""
    values = [fraction(founder.agreed) for founder in founders]
    if mode == "percent":
        return [from_percent(value) for value in values]
    total = sum(values, ZERO)
    return [value / total for value in values]


def _share_base(inputs: FounderSplitInput, mode: SplitMode) -> _Base:
    """N, R (whole and exact) and FD, by the table of the share base."""
    percent = inputs.reserve_percent_of_fully_diluted
    share = None if percent is None else from_percent(percent)
    if inputs.fully_diluted_shares is not None:
        total = inputs.fully_diluted_shares
        exact = fraction(inputs.reserve_shares) if inputs.reserve_shares is not None else total * (share or ZERO)
        reserve = math.floor(exact)
        return _Base(total - reserve, reserve, exact, total)

    stock = sum(founder.shares or 0 for founder in inputs.founders) if mode == "shares" else inputs.founder_shares or 0
    if inputs.reserve_shares is not None:
        exact = fraction(inputs.reserve_shares)
    elif share is not None:
        exact = stock * share / (ONE - share)
    else:
        exact = ZERO
    reserve = math.floor(exact)
    return _Base(stock, reserve, exact, stock + reserve)


def _ends(index: int, month: int, events: _Events) -> int:
    """Founder ``index``'s end of service within a figure at ``month``: the departure when it comes at or before it."""
    departed = events.departed == index and events.departure is not None and events.departure <= month
    return events.departure if departed and events.departure is not None else month


def _missing(founder: Founder, index: int, month: int | None, events: _Events) -> tuple[VestingField, ...]:
    """The terms named missing for a figure at ``month``: the schedule, the cliff and the start month always, with or
    without a month asked about (``month`` ``None``); the acceleration term only when a change of control falls at or
    before the founder's end of service in it."""
    missing: list[VestingField] = [name for name in _SCHEDULE_TERMS if getattr(founder, name) is None]
    change = events.change
    if month is not None and change is not None and founder.acceleration is None:
        if change <= _ends(index, month, events):
            missing.append("acceleration")
    return tuple(missing)


def _fires(founder: Founder, index: int, month: int, events: _Events) -> int | None:
    """The company month acceleration fires by ``month``, decided on the company's months before any clamp: a single
    trigger at the change of control when the founder was still in service then; a double trigger at the departure,
    for the departed founder only, when it is at or after the change of control and the founders say it counts."""
    change = events.change
    if change is None or founder.acceleration not in _TRIGGERS:
        return None
    departure = events.departure
    departed = events.departed == index and departure is not None and departure <= month
    if founder.acceleration == "single_trigger":
        in_service = not departed or (departure is not None and departure >= change)
        return change if change <= month and in_service else None
    if departed and departure is not None and change <= departure and events.counts:
        return departure
    return None


def _vest(founder: Founder, index: int, shares: int, month: int, events: _Events) -> _Vested:
    """``compute_vesting`` for one worked founder at company ``month``, every field passed explicitly, the months on
    the founder's clock, a termination only for the departed founder at or before ``month``, and the trigger only when
    the company's months say it fires."""
    offset = founder.start_offset_months or 0
    fired = _fires(founder, index, month, events)
    departure = events.departure
    departed = events.departed == index and departure is not None and departure <= month
    fields: dict[str, object] = {
        "grant_shares": shares,
        "total_months": founder.vesting_months,
        "cliff_months": founder.cliff_months,
        "month": _clamp(month - offset),
        "acceleration": "none",
    }
    if departed and departure is not None:
        fields["termination_month"] = _clamp(departure - offset)
    if fired is not None and events.change is not None:
        fields.update(
            acceleration=founder.acceleration,
            acceleration_percent=founder.acceleration_percent,
            change_of_control_month=_clamp(events.change - offset),
            acceleration_base="unvested",
        )
    whole = compute_vesting(VestingInput.model_validate({**fields, "share_rounding": "whole_shares"}))
    exact = compute_vesting(VestingInput.model_validate({**fields, "share_rounding": "exact"}))
    vested = int(whole.vested.exact)
    base_vested = int(whole.base_vested.exact)
    return _Vested(
        vesting_month=_clamp(month - offset),
        vested=vested,
        vested_exact=exact.vested.exact,
        base_vested=base_vested,
        accelerated=vested - base_vested,
        departed=departed,
        fired=whole.acceleration_fired,
        fired_month=fired,
    )


def _status(founder: Founder, shares: int, missing: tuple[VestingField, ...]) -> VestingStatus:
    """The vesting row's status, tested in the order the Literal lists them."""
    if shares == 0:
        return "no_shares"
    if founder.fully_vested:
        return "fully_vested"
    given = (founder.vesting_months, founder.cliff_months, founder.start_offset_months, founder.acceleration)
    if all(term is None for term in given):
        return "not_given"
    return "field_missing" if missing else "worked"


def _shares(value: int | Fraction) -> EquityQuantity:
    return quantity("shares", Fraction(value))


def _vesting_row(founder: Founder, index: int, shares: int, month: int | None, events: _Events) -> FounderVestingRow:
    """One founder's vesting row: its status, the terms missing, and the figures at the month asked about."""
    missing = _missing(founder, index, month, events)
    status = _status(founder, shares, missing)
    empty: dict[str, object] = {
        "vesting_month": None,
        "vested_exact": None,
        "vested": None,
        "base_vested": None,
        "accelerated": None,
        "unvested": None,
        "returned": None,
        "vested_fraction": None,
        "acceleration_fired": None,
        "fired_month": None,
    }
    row: dict[str, object] = {
        "index": index,
        "status": status,
        "missing": missing if status in ("not_given", "field_missing") else (),
        **empty,
    }
    if month is None or status in ("not_given", "field_missing"):
        return FounderVestingRow.model_validate(row)
    if status == "no_shares":
        zero = _shares(0)
        row.update(vested_exact=zero, vested=zero, base_vested=zero, accelerated=zero, unvested=zero, returned=zero)
        return FounderVestingRow.model_validate(row)
    if status == "fully_vested":
        row.update(
            vested_exact=_shares(shares),
            vested=_shares(shares),
            base_vested=_shares(shares),
            accelerated=_shares(0),
            unvested=_shares(0),
            returned=_shares(0),
            vested_fraction=quantity("fraction", ONE),
        )
        return FounderVestingRow.model_validate(row)

    vested = _vest(founder, index, shares, month, events)
    rest = shares - vested.vested
    row.update(
        vesting_month=vested.vesting_month,
        vested_exact=_shares(vested.vested_exact),
        vested=_shares(vested.vested),
        base_vested=_shares(vested.base_vested),
        accelerated=_shares(vested.accelerated),
        unvested=_shares(0 if vested.departed else rest),
        returned=_shares(rest if vested.departed else 0),
        vested_fraction=quantity("fraction", Fraction(vested.vested, shares)),
        acceleration_fired=vested.fired,
        fired_month=vested.fired_month,
    )
    return FounderVestingRow.model_validate(row)


def _after(whole: Sequence[int], departed: int, kept: tuple[int, int], returned: int, base: _Base) -> dict[str, object]:
    """The shares after the departure and the two views of the percents, each labelled, neither the result. ``kept`` is
    the part kept on schedule and the part acceleration added."""
    on_schedule, by_acceleration = kept
    kept_total = on_schedule + by_acceleration
    after = [kept_total if index == departed else shares for index, shares in enumerate(whole, start=1)]
    total = base.fully_diluted
    held = AfterDepartureHeld(
        total_shares=_shares(total),
        founders_fraction=tuple(quantity("fraction", Fraction(shares, total)) for shares in after),
        returned_fraction=quantity("fraction", Fraction(returned, total)),
        reserve_fraction=quantity("fraction", Fraction(base.reserve, total)),
        reserve_with_returned_fraction=quantity("fraction", Fraction(base.reserve + returned, total)),
    )
    left = total - returned
    cancelled = (
        None
        if left == 0
        else AfterDepartureCancelled(
            total_shares=_shares(left),
            founders_fraction=tuple(quantity("fraction", Fraction(shares, left)) for shares in after),
            reserve_fraction=quantity("fraction", Fraction(base.reserve, left)),
        )
    )
    return {
        "kept": _shares(kept_total),
        "kept_on_schedule": _shares(on_schedule),
        "kept_by_acceleration": _shares(by_acceleration),
        "returned": _shares(returned),
        "kept_fully_diluted_fraction": quantity("fraction", Fraction(kept_total, total)),
        "returned_fully_diluted_fraction": quantity("fraction", Fraction(returned, total)),
        "shares_after": tuple(_shares(shares) for shares in after),
        "held": held,
        "cancelled": cancelled,
    }


def _departure(inputs: FounderSplitInput, whole: Sequence[int], base: _Base, events: _Events) -> Departure | None:
    """The departed founder: months served, what they keep, what returns, and the percents after it two ways."""
    index, month = events.departed, events.departure
    if index is None or month is None:
        return None
    founder = inputs.founders[index - 1]
    shares = whole[index - 1]
    offset = founder.start_offset_months
    served = None if founder.fully_vested or offset is None else month - offset
    missing = _missing(founder, index, month, events)
    departure: dict[str, object] = {
        "founder": index,
        "departure_month": month,
        "months_served": served,
        "missing": (),
        "shares": _shares(shares),
        "kept": None,
        "kept_on_schedule": None,
        "kept_by_acceleration": None,
        "returned": None,
        "kept_fully_diluted_fraction": None,
        "returned_fully_diluted_fraction": None,
        "acceleration_fired": None,
        "fired_month": None,
        "shares_after": None,
        "held": None,
        "cancelled": None,
    }
    if shares == 0:
        departure.update(status="no_shares", **_after(whole, index, (0, 0), 0, base))
    elif founder.fully_vested:
        departure.update(status="fully_vested", **_after(whole, index, (shares, 0), 0, base))
    elif missing:
        departure.update(status="not_worked", missing=missing)
    else:
        vested = _vest(founder, index, shares, month, events)
        departure.update(
            status="worked",
            acceleration_fired=vested.fired,
            fired_month=vested.fired_month,
            **_after(whole, index, (vested.base_vested, vested.accelerated), shares - vested.vested, base),
        )
    return Departure.model_validate(departure)


def _terms(founder: Founder) -> tuple[object, ...]:
    """The vesting terms two worked founders are compared on, ``None`` included."""
    return (
        founder.vesting_months,
        founder.cliff_months,
        founder.start_offset_months,
        founder.acceleration,
        founder.acceleration_percent,
    )


@dataclass(frozen=True)
class _Split:
    """The split's exact and whole figures that the flags read."""

    mode: SplitMode
    agreed: tuple[Fraction, ...]
    exact: tuple[Fraction, ...]
    whole: tuple[int, ...]
    tie: bool


def _flags(
    inputs: FounderSplitInput,
    split: _Split,
    base: _Base,
    rows: Sequence[FounderVestingRow],
    departure: Departure | None,
) -> tuple[FounderSplitFlag, ...]:
    """The flags that hold, in the order ``FounderSplitFlag`` lists them."""
    founders = inputs.founders
    worked = [founder for founder, row in zip(founders, rows, strict=True) if row.status == "worked"]
    # A worked founder's missing acceleration term is read by no figure here unless they are the departed founder and
    # their departure names it missing: that figure reads it and is not worked, which departure_not_worked says.
    reads_acceleration = None if departure is None or "acceleration" not in departure.missing else departure.founder
    unread_acceleration = [
        founder
        for index, (founder, row) in enumerate(zip(founders, rows, strict=True), start=1)
        if row.status == "worked" and founder.acceleration is None and index != reads_acceleration
    ]
    departed = None if departure is None else founders[departure.founder - 1]
    departure_worked = departure is not None and departure.status == "worked"
    # A departure not worked because its founder gave no vesting terms at all is vesting_not_given's case (with
    # departure_not_worked); vesting_field_missing is for a founder who gave some terms but not every one read.
    departure_partly_given = (
        departure is not None and departure.status == "not_worked" and rows[departure.founder - 1].status != "not_given"
    )
    kept_nothing = departure is not None and departure.kept is not None and departure.kept.exact == 0
    served = None if departure is None else departure.months_served
    before_cliff = (
        departure_worked
        and departed is not None
        and departed.cliff_months is not None
        and served is not None
        and served < departed.cliff_months
        and kept_nothing
    )
    month = inputs.as_of_month
    holds: dict[FounderSplitFlag, bool] = {
        "weights_normalised": split.mode == "weight",
        "founder_gets_no_stock": any(share == 0 for share in split.agreed),
        "split_rounded_to_whole_shares": split.mode != "shares"
        and any(value.denominator != 1 for value in split.exact),
        "rounding_tie_broken_by_order": split.tie,
        "founder_rounded_to_zero_shares": any(
            share > 0 and whole == 0 for share, whole in zip(split.agreed, split.whole, strict=True)
        ),
        "no_reserve_given": inputs.reserve_percent_of_fully_diluted is None and inputs.reserve_shares is None,
        "reserve_rounded": inputs.reserve_percent_of_fully_diluted is not None and base.reserve_exact.denominator != 1,
        "vesting_not_given": any(row.status == "not_given" for row in rows),
        "vesting_field_missing": any(row.status == "field_missing" for row in rows) or departure_partly_given,
        "acceleration_not_given": bool(unread_acceleration)
        or (departure_worked and departed is not None and departed.acceleration is None),
        "vesting_terms_differ": len({_terms(founder) for founder in worked}) > 1,
        "founder_fully_vested_at_issue": any(founder.fully_vested for founder in founders),
        "no_as_of_month_given": month is None
        and any(row.status in ("worked", "field_missing", "fully_vested") for row in rows),
        "acceleration_fired": any(row.acceleration_fired is True for row in rows)
        or (departure is not None and departure.acceleration_fired is True),
        "departure_before_cliff": before_cliff,
        "departure_after_as_of_month": departure is not None
        and month is not None
        and departure.departure_month > month,
        "departure_not_worked": departure is not None and departure.status == "not_worked",
    }
    return tuple(flag for flag in get_args(FounderSplitFlag) if holds[flag])


def _given(founder: Founder) -> EquityQuantity:
    """What the founder gave: a percent as the fraction it names, points as a count, or a share count."""
    if founder.percent is not None:
        return quantity("fraction", from_percent(founder.percent))
    if founder.weight is not None:
        return quantity("count", fraction(founder.weight))
    return _shares(founder.shares or 0)


def _reserve_row(inputs: FounderSplitInput, base: _Base) -> ReserveRow | None:
    """The reserve as given and worked, when either reserve field is given."""
    percent = inputs.reserve_percent_of_fully_diluted
    if percent is None and inputs.reserve_shares is None:
        return None
    return ReserveRow(
        given_as="shares" if inputs.reserve_shares is not None else "percent_of_fully_diluted",
        target=None if percent is None else quantity("fraction", from_percent(percent)),
        exact_shares=_shares(base.reserve_exact),
        shares=_shares(base.reserve),
        fully_diluted_fraction=quantity("fraction", Fraction(base.reserve, base.fully_diluted)),
    )


def compute_founder_split(inputs: FounderSplitInput) -> FounderSplitResult:
    """The founders' split in whole shares, of the founder stock and of the fully diluted shares, the equal split as a
    baseline, vesting at the month asked about and the departure; never a pick."""
    founders = inputs.founders
    mode = founders[0].unit
    agreed = _agreed(founders, mode)
    base = _share_base(inputs, mode)
    stock, total = base.founder_stock, base.fully_diluted
    if mode == "shares":
        whole = tuple(founder.shares or 0 for founder in founders)
        exact = tuple(Fraction(shares) for shares in whole)
        tie = False
    else:
        exact = tuple(share * stock for share in agreed)
        whole, tie = largest_remainder(exact, stock)
    split = _Split(mode, tuple(agreed), exact, whole, tie)

    with_stock = sum(1 for share in agreed if share > 0)
    equal = EqualSplit(
        founders_counted=with_stock,
        fraction=quantity("fraction", Fraction(1, with_stock)),
        shares=_shares(Fraction(stock, with_stock)),
        fully_diluted_fraction=quantity("fraction", Fraction(stock, with_stock * total)),
    )
    rows = tuple(
        FounderShareRow(
            index=index,
            role=founder.role,
            given=_given(founder),
            agreed_fraction=quantity("fraction", share),
            exact_shares=_shares(exact_shares),
            whole_shares=_shares(shares),
            whole_fraction=quantity("fraction", Fraction(shares, stock)),
            fully_diluted_fraction=quantity("fraction", Fraction(shares, total)),
        )
        for index, (founder, share, exact_shares, shares) in enumerate(
            zip(founders, agreed, exact, whole, strict=True), start=1
        )
    )
    events = _Events(
        inputs.change_of_control_month,
        inputs.departed_founder,
        inputs.departure_month,
        inputs.departure_counts_as_trigger,
    )
    vesting = tuple(
        _vesting_row(founder, index, shares, inputs.as_of_month, events)
        for index, (founder, shares) in enumerate(zip(founders, whole, strict=True), start=1)
    )
    departure = _departure(inputs, whole, base, events)
    weights = [fraction(founder.weight) for founder in founders if founder.weight is not None]

    return FounderSplitResult(
        inputs=inputs,
        split_mode=mode,
        weight_total=quantity("count", sum(weights, ZERO)) if mode == "weight" else None,
        founder_shares=_shares(stock),
        reserve=_reserve_row(inputs, base),
        fully_diluted_shares=_shares(total),
        equal_split=equal,
        founders=rows,
        vesting=vesting,
        departure=departure,
        flags=_flags(inputs, split, base, vesting, departure),
        assumptions=founder_split_assumptions(inputs, mode, vesting, departure),
    )
