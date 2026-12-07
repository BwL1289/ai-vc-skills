"""The labelled assumptions of an acquisition LOI's proceeds, each with its source.

The escrow conventions and the re-applied waterfall come from the NVCA model charter's provision "Allocation of Escrow
and Contingent Consideration" and its footnote; the carve-out rows from Fenwick & West's note on carve-out plans and
Lowenstein Sandler's on acqui-hires; the option cash-out and the deductions from one public merger agreement (RBS
Global, 2006), quoted as one deal's definitions, not a standard. The waterfall's own rows are reused (``exit_is_shared
_amount`` is replaced by ``price_uses``, as ``instrument_compare`` rewords that row). A row with no source read is
marked unverified; pure arithmetic is a definition. Each row appears only when the run uses it; ``price_uses`` and
``headline_basis`` appear in every run.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from equity_calculator.assumptions import UNVERIFIED
from equity_calculator.assumptions_waterfall import waterfall_assumptions
from equity_calculator.schemas.equity_acquisition_proceeds import AcquisitionProceedsInput
from equity_calculator.schemas.equity_common import EquityAssumption
from equity_calculator.schemas.equity_waterfall import PreferredClass

if TYPE_CHECKING:  # acquisition_proceeds imports this module, so its protocol is read for type checks only
    from equity_calculator.waterfall import ExitTerms

__all__ = [
    "FENWICK_SOURCE",
    "LOWENSTEIN_SOURCE",
    "NVCA_CHARTER_SOURCE",
    "RBS_MERGER_SOURCE",
    "acquisition_proceeds_assumptions",
]

NVCA_CHARTER_SOURCE = (
    'National Venture Capital Association, model "Amended and Restated Certificate of Incorporation", '
    "nvca.org/document/certificate-of-incorporation-fall-2026/ (Last Updated November 2026; read 6 December 2026)"
)
FENWICK_SOURCE = (
    'Fenwick & West LLP with Practical Law, "Carving Up the Pie: Using Change in Control Carve-Out Plans to '
    'Incentivize Startup Employees", Thomson Reuters Practical Law (2017), '
    "assets.fenwick.com/legacy/FenwickDocuments/Carving-Up-the-Pie.pdf"
)
LOWENSTEIN_SOURCE = (
    'Lowenstein Sandler, "Acqui-Hires for Growth: Planning for Success", Venture Capital Review Issue 28 (2012), '
    "lowenstein.com/media/4480/ey-venture_capital_review.pdf"
)
RBS_MERGER_SOURCE = (
    'RBS Global, Inc., "Agreement and Plan of Merger" dated as of May 24, 2006, Exhibit 2.1 to a Form 8-K, '
    "sec.gov/Archives/edgar/data/1213336/000110465906049270/a06-16747_2ex2d1.htm"
)
_ESCROW_PROVISION = 'Section 2.3.4, "Allocation of Escrow and Contingent Consideration"'
_NVCA_ESCROW_QUOTE = (
    f"{NVCA_CHARTER_SOURCE}, {_ESCROW_PROVISION}: consideration placed into escrow or retained as a holdback "
    '"shall be deemed to be [Initial Consideration] [Additional Consideration]"; its footnote, for the first: '
    '"treated as “Initial Consideration” and paid with the closing proceeds and withheld on a pro rata basis from all '
    'stockholders"'
)
_NVCA_REAPPLIED_QUOTE = (
    f"{NVCA_CHARTER_SOURCE}, the footnote to {_ESCROW_PROVISION}: the liquidation provisions would be "
    '"re-applied to ensure that the aggregate consideration is allocated as it would have been as if the closing and '
    'post-closing payments were made at a single time"; "the “greater of preference or participation” character of '
    'Preferred Stock survives"'
)
_DEFINITION = "definition"
_METHOD = "method"
_DISPLAY = "display convention"
_NONE_GIVEN = "none given"
# The waterfall's row this scenario replaces with ``price_uses``: here debt, fees, a carve-out, an earn-out inside the
# price and the escrow come out of the price before the holders share what is left.
_EXIT_ROW = "exit_is_shared_amount"


def _assumption(key: str, setting: str, statement: str, source: str) -> EquityAssumption:
    return EquityAssumption(key=key, setting=setting, statement=statement, source=source)


def _dollars(value: Decimal) -> str:
    return f"${value:,f}"


def _part(label: str, value: Decimal | None) -> str:
    """One deduction in the price_uses setting: its amount as given, or "none given"."""
    return f"{label} {_NONE_GIVEN if value is None or value == 0 else _dollars(value)}"


def _uses_rows(inputs: AcquisitionProceedsInput) -> list[EquityAssumption]:
    """What comes out of the price, and how the headline is read; both in every run."""
    carve_out = inputs.carve_out_amount if inputs.carve_out_source == "from_price" else None
    earn_out_in = inputs.earn_out_max if inputs.earn_out_basis == "inside_price" else None
    setting = " - ".join(
        [
            f"headline {_dollars(inputs.headline_price)}",
            _part("debt", inputs.debt_repaid_at_close),
            _part("fees", inputs.transaction_fees),
            _part("carve-out from the price", carve_out),
            _part("earn-out inside the price", earn_out_in),
            _part("escrow", inputs.escrow_amount),
        ]
    )
    return [
        _assumption(
            "price_uses",
            f"{setting} = closing cash",
            "What comes out of the price at close, and nothing else: no working-capital or debt adjustment beyond the "
            "debt given, no cash added, no tax, no interest on escrow. A deduction not given is 0, and the setting "
            "says so, so an omission shows.",
            f"{_DEFINITION}; {RBS_MERGER_SOURCE}, Section 2.1(c), one deal's example: the Merger Consideration "
            '"less (i) the Estimated Closing Date Funded Debt ... less (iii) the amount of Holder Allocable Expenses"; '
            'the agreement also adds "the Estimated Closing Date Cash", which this scenario does not (headline_basis)',
        ),
        _assumption(
            "headline_basis",
            "the price before the debt given comes off",
            "The headline is taken as the price before the debt given here is repaid out of it. If the LOI's price is "
            "already net of debt, the debt is given as 0; given anyway, the holders share the debt's amount less than "
            "they should. Cash the company holds at close is not added: a cash-free, debt-free LOI at $20,000,000 "
            "with $3,000,000 of cash and $1,000,000 of debt leaves the holders $22,000,000, while with the LOI's "
            "$20,000,000 as the headline these inputs reach at most $19,000,000.",
            f"{UNVERIFIED}: the LOI's own definition of its price governs",
        ),
    ]


def _escrow_rows(inputs: AcquisitionProceedsInput) -> list[EquityAssumption]:
    """The escrow convention and its release, only with an escrow."""
    if inputs.escrow_amount == 0 or inputs.escrow_allocation is None:
        return []
    rows = [
        _assumption(
            "escrow_allocation",
            inputs.escrow_allocation,
            "Contingent: the closing cash is split as if it were all there is, and the released escrow on top, so the "
            "preferences come out of the closing cash first. Pro rata: the escrow is split with the closing proceeds "
            "and withheld from each holder in proportion (for an option line, see options_escrow_withheld). The "
            "founder's word from the charter and the merger agreement, never assumed.",
            _NVCA_ESCROW_QUOTE,
        ),
        _assumption(
            "escrow_released_in_full",
            "released in full after close",
            "Every point after close takes the escrow released in full. The at-close column is what each holder keeps "
            "if all of it is lost. A partly released escrow is not shown.",
            f"{UNVERIFIED} (a modelling choice)",
        ),
    ]
    return rows


def _earn_out_rows(inputs: AcquisitionProceedsInput) -> list[EquityAssumption]:
    """The re-applied waterfall (with an escrow or an earn-out) and the earn-out's points and basis."""
    rows = []
    if inputs.escrow_amount > 0 or inputs.earn_out_max is not None:
        rows.append(
            _assumption(
                "earn_out_reapplied",
                "the waterfall re-applied to all paid by then",
                "Each point splits the whole amount paid by then, so a series may take its preference at close and "
                "convert at a later point.",
                _NVCA_REAPPLIED_QUOTE,
            )
        )
    if inputs.earn_out_max is None or inputs.earn_out_basis is None:
        return rows
    if inputs.earn_out_partial_percent is not None:
        part = f", {inputs.earn_out_partial_percent}% (the founder's part)"
    elif inputs.earn_out_partial_amount is not None:
        part = f", {_dollars(inputs.earn_out_partial_amount)} (the founder's part)"
    else:
        part = ""
    rows += [
        _assumption(
            "earn_out_points",
            f"0%{part} and 100%",
            "Only none, the founder's own part (a percent, or a dollar amount worked as its share of the earn-out) and "
            "all of the earn-out are worked; the calculator never picks a part. One part per run: for an earn-out paid "
            "in milestones, earn_out_max stays the whole earn-out and each run's part is the total paid once that "
            "milestone and every earlier one is met, so the last milestone is the at-most column.",
            _METHOD,
        ),
        _assumption(
            "earn_out_basis",
            inputs.earn_out_basis,
            "The founder's word on whether the headline counts the earn-out.",
            _METHOD,
        ),
    ]
    if inputs.escrow_allocation == "pro_rata_withheld":
        rows.append(
            _assumption(
                "earn_out_after_lost_escrow",
                "not modelled",
                "The earn-out points take the escrow as released. Whether an earn-out makes up escrow lost after it "
                "was applied as preference is in the merger agreement.",
                f"{NVCA_CHARTER_SOURCE}, the footnote to {_ESCROW_PROVISION}, which raises this question",
            )
        )
    return rows


def _carve_out_rows(inputs: AcquisitionProceedsInput) -> list[EquityAssumption]:
    """Where a carve-out is paid from and, from the price, when."""
    if inputs.carve_out_amount is None or inputs.carve_out_source is None:
        return []
    rows = [
        _assumption(
            "carve_out",
            inputs.carve_out_source,
            "From the price: paid before any holder, like a company debt; who bears it depends on where the price sits "
            "against the preferences, and the carve-out cost lines show each holder's part (each holder's payout with "
            "the carve-out added back, less its payout as given). On top: the buyer's own plan, not shared by the "
            "holders. The plan's participants are not given, so a founder who is also in the plan takes their part of "
            'it on top of the founders\' row: "founders at close" is then not all a founder takes.',
            f'{FENWICK_SOURCE} (from the price): "This promise of payment is treated as a company debt, which means '
            "that carve-out plan payments are paid to employees before payments to preferred or common "
            f'stockholders."; {LOWENSTEIN_SOURCE} (on top): "Buyer-created management carve-out plans typically take '
            "the form of retention plans or equity grants that vest over time based on continued employment with the "
            'buyer", and "A more aggressive option would be to deem any buyer retention package part of the proceeds '
            "to be split among all parties pursuant to the charter allocation provisions\" (a buyer's own plan is "
            "therefore read as outside the proceeds unless a provision deems it part of them); the carve-out cost is "
            f"a {_DEFINITION}",
        )
    ]
    if inputs.carve_out_source == "from_price":
        rows.append(
            _assumption(
                "carve_out_timing",
                "paid in full at close",
                "The carve-out is taken from the closing cash in full and does not share the escrow or the earn-out.",
                f'{UNVERIFIED}; {FENWICK_SOURCE} says the contrary is sought: "investors and buyers typically seek to '
                "have the carve-out payments subjected to the same escrow and earn-out contingencies as those that "
                'apply to stockholders generally"',
            )
        )
    return rows


def _consideration_row(inputs: AcquisitionProceedsInput) -> EquityAssumption:
    return _assumption(
        "consideration_form",
        "not given" if inputs.consideration_form is None else inputs.consideration_form,
        "A label. Stock is valued at the LOI's figure. Not given: the dollars are the LOI's figures, whatever form the "
        "price is paid in.",
        f'{NVCA_CHARTER_SOURCE}, Section 2.3.3, "Amount Deemed Paid or Distributed": "the cash or the value of the '
        'property, rights or securities to be paid or distributed to such holders"',
    )


def _option_rows(inputs: AcquisitionProceedsInput) -> list[EquityAssumption]:
    """How the option lines take part, only with option lines (the last row, in every run)."""
    rows = []
    if inputs.options:
        rows.append(
            _assumption(
                "options_deemed_exercised",
                "aggregate strike added back; lines at the money or underwater take nothing",
                "The common's per-share part is (what is left for the common + every in-the-money line's strike) over "
                "the shares taking part with those lines. Each line takes its shares × (per-share - strike). A line "
                "whose strike is at or above the per-share part takes nothing. Across the calculator, unexercised "
                "options at a sale are treated three ways: the waterfall scenario pays them nothing (its exit row: "
                '"unexercised options take nothing"); instrument_compare counts the team\'s options as common with no '
                "strike (and the unissued pool too, with pool_at_exit as_common); this scenario pays each in-the-money "
                "line its spread. The same cap table can therefore show a different common per-share figure in each.",
                f"{RBS_MERGER_SOURCE}, Section 2.1(d), one deal's definition: \"the “Cash Per Fully-Diluted Common "
                "Share” shall mean (1) the sum of (A) the Merger Consideration, plus (B) the Aggregate Option Exercise "
                'Price (defined below), divided by (2) the Aggregate Fully-Diluted Common Shares", and each vested '
                'option is paid that figure times its shares "minus (ii) the aggregate cash exercise price". Sharing '
                "the add-back with converted or participating series, and leaving lines at the money or underwater "
                f"out: {UNVERIFIED}",
            )
        )
        if inputs.escrow_allocation == "pro_rata_withheld":
            rows.append(
                _assumption(
                    "options_escrow_withheld",
                    "each line scaled on its payout net of the strike",
                    "Under pro_rata_withheld each option line's at-close payout is its escrow-released payout × "
                    "closing cash / (closing cash + escrow), as every holder's is: its part of the escrow is in "
                    "proportion to what it takes after its strike. Whether a line is in the money is decided before "
                    "the escrow is withheld, so a line can be paid at close while the per-share part paid at close is "
                    "below its strike.",
                    f"{UNVERIFIED}: the NVCA footnote speaks only of stockholders. A merger agreement may instead "
                    "withhold the escrow per option share before netting the strike, which pays a cashed-out line less "
                    "at close",
                )
            )
        rows.append(
            _assumption(
                "option_treatment",
                "not given" if inputs.option_treatment is None else inputs.option_treatment,
                "Net exercise gives up shares worth the strike, so it pays the same dollars as a cash-out in every "
                "waterfall run, and, on this calculator's reading of pro rata (options_escrow_withheld), at close too. "
                "The label records which the founder stated.",
                f"{_DEFINITION}; the pro-rata close on that reading is {UNVERIFIED}",
            )
        )
    rows.append(
        _assumption(
            "options_taking_part",
            "the lines given",
            "Only the option lines given take part (vested or accelerated at close). Unvested options the buyer "
            "assumes or cancels, and the unissued pool, take nothing from the price. A line underwater at close but "
            "in the money once the escrow is released or the earn-out is paid is shown paid at that later point; the "
            "plan may instead cancel an underwater option at close, and then it takes nothing later either.",
            f"{UNVERIFIED} (the plan and the merger agreement decide)",
        )
    )
    return rows


@dataclass(frozen=True)
class _SeriesOnly:
    """The cap table's series as the waterfall's assumption rows read them (they look only at the classes)."""

    exit_amount: Decimal
    common_shares: int
    classes: tuple[PreferredClass, ...]


def acquisition_proceeds_assumptions(inputs: AcquisitionProceedsInput, pass_limit: int) -> tuple[EquityAssumption, ...]:
    """The rows this run uses: the price's uses and basis, the escrow, the earn-out, the carve-out, the consideration,
    the waterfall's rows (with a series; ``pass_limit`` the search's bound), the options, and the closing rows."""
    rows = [
        *_uses_rows(inputs),
        *_escrow_rows(inputs),
        *_earn_out_rows(inputs),
        *_carve_out_rows(inputs),
        _consideration_row(inputs),
    ]
    if inputs.series:
        shape: ExitTerms = _SeriesOnly(
            inputs.headline_price, inputs.founder_shares + inputs.other_common_shares, inputs.series
        )
        rows += [row for row in waterfall_assumptions(shape, pass_limit) if row.key != _EXIT_ROW]
    rows += _option_rows(inputs)
    rows += [
        _assumption(
            "deemed_liquidation_event",
            "the charter's waterfall governs the sale",
            "The sale is one the charter's liquidation provisions govern. A deal structured as a licence and hiring "
            "may fall outside them.",
            UNVERIFIED,
        ),
        _assumption(
            "before_tax",
            "before tax and withholding",
            "Every payout is before tax and withholding; what each holder keeps after tax is a question for their "
            "accountant.",
            _DEFINITION,
        ),
        _assumption(
            "money_split",
            "largest remainder per point; differences rounded once",
            "Each point's payouts are rounded to the cent so they add up to that point's amount exactly; every other "
            "money figure (escrow at risk, earn-out at stake, a carve-out cost, the uses) is its exact value rounded "
            "once, so it can differ by a cent or two from the difference of two rounded payouts.",
            _DISPLAY,
        ),
        _assumption(
            "no_safes_or_notes",
            "0 outstanding, as the founder says",
            "No SAFE or note is outstanding; one that is would be paid at a sale on its own terms, which this "
            "scenario does not take.",
            _METHOD,
        ),
    ]
    return tuple(rows)
