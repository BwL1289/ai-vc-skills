#!/bin/sh
# A made-up seed round, from its term sheet and cap table:
#   - 10,000,000 fully diluted shares; the founders hold 85%, and 500,000 are the unissued pool
#   - two post-money SAFEs from the pre-seed: $200k at an $8M cap, $150k at a $10M cap
#   - the round: $3M at a $12M pre-money, with the option pool topped up to 10% after
#     the round, counted in the pre-money (the option-pool shuffle)
# The deck says: we sell 20%, and the founders keep 68%.
equity_calculator deal_check --pre-money 12000000 --investment 3000000 \
    --fully-diluted-shares 10000000 --unissued-pool-shares 500000 --target-pool-percent 10 \
    --safe "200000 valuation-cap=8000000" --safe "150000 valuation-cap=10000000" \
    --holder-percent 85 --stated-investor-percent 20 --stated-holder-percent 68 "$@"
