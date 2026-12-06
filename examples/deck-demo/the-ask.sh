#!/bin/sh
# Company DV's ask, from its made-up seed deck (company-dv-seed-deck.md):
#   - slide 11: "Fully diluted today: 8,000,000 shares", "Founders 7,200,000 (90%)", "Unissued pool 400,000"
#   - slide 11: two post-money SAFEs converting in this round, "$250,000 at a $6M valuation cap" and
#     "$250,000 at an $8M valuation cap"
#   - slide 12: "a $2.5M priced seed at a $10M pre-money valuation", the option pool "topped up to 12% after the
#     round, created before the round and counted in the pre-money"
#   - slide 13: "Cash on hand today: $300,000", "$145,000 a month", "today's $45,000 of monthly revenue",
#     use of funds "45% engineering, 30% sales and marketing, 15% operations, 10% reserve"
# The deck says: "investors get 20%", "Founders keep 72% after the round", "28 months of runway".
equity_calculator deal_check --pre-money 10000000 --investment 2500000 \
    --fully-diluted-shares 8000000 --unissued-pool-shares 400000 --target-pool-percent 12 \
    --safe "250000 valuation-cap=6000000" --safe "250000 valuation-cap=8000000" \
    --holder-percent 90 --stated-investor-percent 20 --stated-holder-percent 72 \
    --cash-on-hand 300000 --planned-monthly-gross-burn 145000 --planned-monthly-revenue 45000 \
    --stated-runway-months 28 --use-of-funds 45% --use-of-funds 30% --use-of-funds 15% --use-of-funds 10% "$@"
