"""The acquisition proceeds scenario's worked examples and builders, for its tests.

Values are strings so every number reaches the model as an exact ``Decimal``. Company XA is the NVCA model charter
footnote's own example (100 preferred shares owed $1.00 each, 100 common, a $150 price with $15 in escrow); Company XB
has debt, fees, a carve-out from the price, an escrow, an earn-out on top with the founder's 50%, an option line and a
series that converts only at most. Both companies are made up. ``XA_COMMAND`` and ``XB_COMMAND`` are the same two
LOIs as the command the package README prints.
"""

from __future__ import annotations

from equity_calculator.acquisition_proceeds import compute_acquisition_proceeds
from equity_calculator.schemas.equity_acquisition_proceeds import AcquisitionProceedsInput, AcquisitionProceedsResult

ACQUISITION_XA: dict[str, object] = {
    "headline_price": "150",
    "debt_repaid_at_close": "0",
    "transaction_fees": "0",
    "escrow_amount": "15",
    "escrow_months": 12,
    "escrow_allocation": "contingent_consideration",
    "consideration_form": "cash",
    "founder_shares": 100,
    "other_common_shares": 0,
    "series": [{"shares": 100, "invested": "100", "preference_multiple": "1", "participation": "none"}],
    "outstanding_safes_and_notes": 0,
}
ACQUISITION_XA_PRO_RATA: dict[str, object] = {**ACQUISITION_XA, "escrow_allocation": "pro_rata_withheld"}
ACQUISITION_XB: dict[str, object] = {
    "headline_price": "40000000",
    "debt_repaid_at_close": "2000000",
    "transaction_fees": "1000000",
    "escrow_amount": "4000000",
    "escrow_months": 12,
    "escrow_allocation": "contingent_consideration",
    "earn_out_max": "15000000",
    "earn_out_basis": "on_top_of_price",
    "earn_out_partial_percent": "50",
    "carve_out_amount": "1000000",
    "carve_out_source": "from_price",
    "consideration_form": "cash",
    "founder_shares": 6_000_000,
    "other_common_shares": 1_000_000,
    "series": [{"shares": 2_000_000, "invested": "10000000", "preference_multiple": "1", "participation": "none"}],
    "options": [{"shares": 1_000_000, "strike_price": "1.00"}],
    "option_treatment": "cash_out",
    "outstanding_safes_and_notes": 0,
}
# The worked examples as commands, as the package README prints them.
XA_COMMAND = (
    "equity_calculator acquisition_proceeds --headline-price 150 --debt-repaid-at-close 0 --transaction-fees 0 "
    "--escrow-amount 15 --escrow-months 12 --escrow-allocation contingent_consideration --consideration-form cash "
    "--founder-shares 100 --other-common-shares 0 "
    '--series "shares=100 invested=100 preference-multiple=1 participation=none" --outstanding-safes-and-notes 0'
)
XB_COMMAND = (
    "equity_calculator acquisition_proceeds --headline-price 40000000 --debt-repaid-at-close 2000000 "
    "--transaction-fees 1000000 --escrow-amount 4000000 --escrow-months 12 "
    "--escrow-allocation contingent_consideration --earn-out-max 15000000 --earn-out-basis on_top_of_price "
    "--earn-out-partial-percent 50 --carve-out-amount 1000000 --carve-out-source from_price "
    "--consideration-form cash --founder-shares 6000000 --other-common-shares 1000000 "
    '--series "shares=2000000 invested=10000000 preference-multiple=1 participation=none" '
    '--option "shares=1000000 strike-price=1.00" --option-treatment cash_out --outstanding-safes-and-notes 0'
)
# The fewest fields an LOI needs: a price, nothing taken out of it, and common shares only.
ACQUISITION_BARE: dict[str, object] = {
    "headline_price": "1000",
    "debt_repaid_at_close": "0",
    "transaction_fees": "0",
    "escrow_amount": "0",
    "founder_shares": 100,
    "other_common_shares": 0,
    "outstanding_safes_and_notes": 0,
}


def acquisition_input(**fields: object) -> AcquisitionProceedsInput:
    """An ``AcquisitionProceedsInput`` of ``fields``."""
    return AcquisitionProceedsInput.model_validate(fields)


def acquisition_proceeds(**fields: object) -> AcquisitionProceedsResult:
    """The acquisition proceeds of ``fields`` (an ``AcquisitionProceedsInput``'s fields)."""
    return compute_acquisition_proceeds(acquisition_input(**fields))


def series(shares: int, invested: str, rank: int | None = None, **terms: object) -> dict[str, object]:
    """A preferred series stating its own terms: 1x non-participating unless ``terms`` say otherwise."""
    item: dict[str, object] = {
        "shares": shares,
        "invested": invested,
        "preference_multiple": "1",
        "participation": "none",
        **terms,
    }
    if rank is not None:
        item["rank"] = rank
    return item


def option(shares: int, strike: str) -> dict[str, object]:
    """One option line."""
    return {"shares": shares, "strike_price": strike}
