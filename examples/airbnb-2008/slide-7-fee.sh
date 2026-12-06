#!/bin/sh
# Slide 7's "$20" "AVG FEE", worked again from the caption under it and the slide's commission:
#   - "$70/night @ 3 nights": a $70 price, and 3 nights to a trip
#   - "We take a 10% commission on each transaction.": a 10% take rate
#   - "10.6M" "TRIPS W/AB&B", each one customer who buys once, as in slide-7-revenue.sh
# No revenue is stated to this check: what it gives is the fee on one trip, to set beside the slide's "$20".
equity_calculator market_sizing \
    --segment "obtainable-customers=10600000 price=70 units-per-customer=3 take-rate-percent=10 price-period-months=12" "$@"
