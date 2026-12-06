"""The labelled assumptions a founder split rests on: the vesting scenario's acceleration base and order rows reused
word for word, the double trigger's window in this scenario's words (only a departure the founders say counts fires
it), and the split's own definitions and conventions with their sources.

The percents, points and share counts are the founders' own; normalisation and the equal split are definitions. No
source read here says how founder stock vests from a start date before the split, what happens to a departed
founder's unvested shares, or which departures count for a double trigger: those are the founders' stock agreements,
questions for the company's lawyer, so their rows are marked unverified.
"""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal

from equity_calculator.assumptions import ALTMAN_FULLY_DILUTED_SOURCE, ALTMAN_SOURCE, UNVERIFIED
from equity_calculator.assumptions_holder import vesting_assumptions
from equity_calculator.schemas.equity_common import EquityAssumption
from equity_calculator.schemas.equity_founder_split import (
    Departure,
    FounderSplitInput,
    FounderVestingRow,
    SplitMode,
    trigger_answer_read,
)
from equity_calculator.schemas.equity_vesting import Acceleration, VestingInput

__all__ = ["founder_split_assumptions"]

# The vesting scenario's acceleration rows this split shares word for word (``assumptions_holder``). Its
# double_trigger_window row says any termination at or after the change of control fires the trigger, which is not so
# here: a departure fires it only when the founders say it counts, so this split words that row itself.
_ACCELERATION_KEYS = ("acceleration_base", "acceleration_order")
_LAWYER = "a question for the company's lawyer"

_SPLIT_ROWS: dict[SplitMode, tuple[str, str, str]] = {
    "percent": (
        "percent",
        "Each founder's share is their percent of the founder stock; the percents add up to exactly 100.",
        "the founders",
    ),
    "weight": (
        "weight",
        "Each founder's share is their points over the points in all (normalised), not a percent anyone typed; "
        "scaling every founder's points by the same factor changes nothing.",
        "definition (normalisation)",
    ),
    "shares": (
        "shares",
        "Each founder's share count is their own; the counts added up are the founder stock.",
        "the founders",
    ),
}


def _assumption(key: str, setting: str, statement: str, source: str) -> EquityAssumption:
    return EquityAssumption(key=key, setting=setting, statement=statement, source=source)


def _acceleration_rows(acceleration: Acceleration) -> list[EquityAssumption]:
    """The vesting scenario's acceleration rows for ``acceleration``, word for word: its base (fixed at the unvested
    shares here) and its order; then, for a double trigger, the window in this scenario's words. The grant and months
    of the probe only reach rows this function leaves out."""
    probe = VestingInput.model_validate(
        {
            "grant_shares": 1,
            "total_months": 1,
            "cliff_months": 0,
            "month": 0,
            "acceleration": acceleration,
            "acceleration_percent": Decimal(100),
            "change_of_control_month": 0,
            "acceleration_base": "unvested",
        }
    )
    rows = [row for row in vesting_assumptions(probe) if row.key in _ACCELERATION_KEYS]
    if acceleration == "double_trigger":
        rows.append(
            _assumption(
                "double_trigger_window",
                "a departure at or after the change of control that the founders say counts",
                "A double trigger fires only at a departure at or after the change of control that the founders say "
                "counts as the termination it needs (departure_trigger): a departure they say does not count, or a "
                "founder who has not left, fires nothing; a window that ends the protection some months after the "
                "deal is not modelled.",
                UNVERIFIED,
            )
        )
    return rows


def _share_total(inputs: FounderSplitInput, mode: SplitMode) -> str:
    if mode == "shares":
        return "the share counts added up"
    return "N given" if inputs.founder_shares is not None else "FD - R"


def _reserve_row(inputs: FounderSplitInput) -> EquityAssumption | None:
    if inputs.reserve_shares is not None:
        return _assumption(
            "reserve_rule",
            "in shares: as given",
            "The reserve given in shares is used as given; its actual share of the fully diluted shares is R/FD.",
            "the founders",
        )
    if inputs.reserve_percent_of_fully_diluted is None:
        return None
    rule = "floor(r·FD)" if inputs.fully_diluted_shares is not None else "floor(N·r/(1 - r))"
    return _assumption(
        "reserve_rule",
        f"as a percent of FD: {rule}",
        "The reserve given as a percent of the fully diluted shares (founder stock plus reserve, never the founder "
        "stock alone) is rounded down to a whole share, and its actual share of the fully diluted shares is shown "
        "next to the target; the total the founders gave is kept exactly.",
        f"{UNVERIFIED} (the pool scenario's post-money top-up with no investor and no existing pool; rounding down is "
        "this calculator's convention, as the pool scenario's whole_shares)",
    )


def _vesting_rows(inputs: FounderSplitInput, worked: bool, figures: bool) -> list[EquityAssumption]:
    rows = []
    if worked:
        rows.append(
            _assumption(
                "vesting_rule",
                "the founder's own terms, none defaulted",
                "Nothing vests before the cliff, then q·min(s, T)/T at s months on the founder's own clock, the "
                "vesting scenario's schedule.",
                f"the vesting scenario's schedule: {ALTMAN_SOURCE}, for the shape only (a cliff, then vesting over "
                f"the schedule), never for a schedule length, a cliff length or a default (monthly vesting after the "
                f"cliff: {UNVERIFIED})",
            )
        )
    rows.append(
        _assumption(
            "no_vesting_default",
            "a missing vesting term is flagged, never filled",
            "A founder who gives some vesting terms has the schedule, the cliff or the start month named missing "
            "whenever one is left out, with or without a month asked about, and the acceleration term only when a "
            "figure reads it; a figure that reads a missing term is not worked.",
            "method",
        )
    )
    if worked:
        rows.append(
            _assumption(
                "vesting_clock",
                "vesting month = month asked about - start offset",
                "A negative offset credits time before the split; months are clamped to 0..600 for the vesting "
                "arithmetic only; whether acceleration fires is decided on the company's months first; an event after "
                "the month asked about is left out of its row.",
                f"{UNVERIFIED} (the stock agreement's vesting start date decides)",
            )
        )
    if figures:
        rows.append(
            _assumption(
                "vested_rounding",
                "rounded down to a whole share",
                "Unvested = shares - vested, or 0 after a departure, with the rest returned; the exact vested count "
                "is kept in the JSON.",
                UNVERIFIED,
            )
        )
    return rows


def _trigger_rows(inputs: FounderSplitInput) -> list[EquityAssumption]:
    change = inputs.change_of_control_month
    if change is None:
        return []
    kinds = {founder.acceleration for founder in inputs.founders}
    rows: list[EquityAssumption] = []
    if kinds & {"single_trigger", "double_trigger"}:
        rows += _acceleration_rows("double_trigger" if "double_trigger" in kinds else "single_trigger")
    rows.append(
        _assumption(
            "change_of_control",
            f"month {change}, one month for every founder",
            "Each founder's trigger is read on their own vesting clock; whether it fires is decided on the company's "
            "months.",
            UNVERIFIED,
        )
    )
    return rows


def _departure_rows(inputs: FounderSplitInput, departure: Departure | None) -> list[EquityAssumption]:
    departed, month = inputs.departed_founder, inputs.departure_month
    if departed is None or month is None:
        return []
    rows = [
        _assumption(
            "departure_rule",
            "the departure month is on the company's clock",
            "Months served = departure month - start offset (nothing vests on schedule before the vesting start, "
            "though acceleration that fires still adds its part); the vested shares stay with the founder; the "
            "unvested return to the company; none goes to another founder; with a term the departure reads missing, "
            "nothing is worked.",
            f"{UNVERIFIED} (the founders' stock agreements decide; {_LAWYER})",
        )
    ]
    read = trigger_answer_read(inputs, departure)
    answer = inputs.departure_counts_as_trigger
    if answer is not None or read:
        words = "not given" if answer is None else ("yes" if answer else "no")
        rows.append(
            _assumption(
                "departure_trigger",
                words if read else f"not read (given: {words})",
                "Whether this departure counts as the termination a double trigger needs is the stock agreement's "
                "definition, never assumed; it is asked for a departed founder with a double trigger and a share "
                "above 0 who leaves at or after the change of control, and read only when that founder holds a whole "
                "share and the departure is worked (every term it reads given).",
                f"the founders (which departures count: the stock agreement's, {_LAWYER})",
            )
        )
    rows.append(
        _assumption(
            "returned_shares",
            "two views, neither the result",
            "Held by the company on the unchanged FD (the founders' percents are the same if the board adds them to "
            "the pool, which is then R + returned), and cancelled, on FD - returned.",
            f"{UNVERIFIED} (the stock agreement and the board decide; {_LAWYER})",
        )
    )
    return rows


def founder_split_assumptions(
    inputs: FounderSplitInput,
    mode: SplitMode,
    vesting: Sequence[FounderVestingRow],
    departure: Departure | None,
) -> tuple[EquityAssumption, ...]:
    """The founder split's assumptions, with this run's split mode, share base, reserve, months and departure."""
    setting, statement, source = _SPLIT_ROWS[mode]
    worked = any(row.status == "worked" for row in vesting) or (departure is not None and departure.status == "worked")
    figures = any(row.vested is not None for row in vesting) or (departure is not None and departure.kept is not None)
    rows = [
        _assumption("split_mode", setting, statement, source),
        _assumption(
            "no_scoring",
            "no factor scoring",
            "The split is the founders' own; no factor (role, time, capital, idea) is scored.",
            "scope of this scenario",
        ),
        _assumption(
            "share_total",
            _share_total(inputs, mode),
            "The total the founders give is kept exactly.",
            "the founders",
        ),
    ]
    reserve = _reserve_row(inputs)
    if reserve is not None:
        rows.append(reserve)
    rows.append(
        _assumption(
            "fully_diluted_basis",
            "founder stock + reserve",
            "FD holds the founder stock and the reserve, nothing else: no SAFE, note or other holder exists at a "
            "split (the cap table check and round scenarios cover those later).",
            ALTMAN_FULLY_DILUTED_SOURCE,
        )
    )
    if mode != "shares":
        rows.append(
            _assumption(
                "whole_shares",
                "largest remainder, ties to the founder listed first",
                "Floors first, then one share each by largest remainder, so the whole shares add up to N.",
                f"{UNVERIFIED} (this calculator's convention; the money split, exact.split_cents, uses the same rule)",
            )
        )
    rows.append(
        _assumption(
            "equal_baseline",
            "1/n each, n the founders with a share above 0; N/n exact shares",
            "An arithmetic baseline, never a recommendation; not rounded to whole shares.",
            "definition, no source needed",
        )
    )
    rows += _vesting_rows(inputs, worked, figures)
    rows += _trigger_rows(inputs)
    rows += _departure_rows(inputs, departure)
    rows.append(
        _assumption(
            "legal_and_tax",
            "not checked",
            "The stock agreements, any repurchase price and any tax election are for the company's lawyer and a tax "
            "adviser.",
            "method",
        )
    )
    return tuple(rows)
