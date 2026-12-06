#!/bin/sh
# Company DV's revenue, from its made-up seed deck (company-dv-seed-deck.md):
#   - slide 8: "$45,000 in monthly recurring revenue in October", all of it recurring, so no one-time
#     or usage revenue is given
# The deck says, on slide 12: "We have $650k ARR".
equity_calculator metrics_check --period-months 1 --month-total-revenue 45000 --stated-arr 650000 "$@"
