#!/bin/sh
# Slide 7 of AirBed&Breakfast's early pitch deck, "Business Model", as photographed in September 2011 (README.md in
# this folder says where the photos come from, and gives each figure's source):
#   - "10.6M" "TRIPS W/AB&B": 10,600,000 trips, each counted here as one customer who buys once; the deck makes no
#     such choice, this check does
#   - "$20" "AVG FEE": the company's fee on one trip, so a $20 price that covers 12 months
#   - "$200M" "REVENUE" "2008–2011": checked as the deck's SOM in dollars a year, though the slide does not say
#     whether it is one year's revenue or the total for those years
equity_calculator market_sizing --segment "obtainable-customers=10600000 price=20 price-period-months=12" \
    --stated-som 200000000 "$@"
