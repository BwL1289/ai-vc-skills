#!/bin/sh
# Company DV's cap table, from its made-up seed deck (company-dv-seed-deck.md), slide 11:
#   - "Founders 7,200,000 (90%)", "Options granted 400,000 (5%)", "Unissued pool 400,000"
#   - "Fully diluted today: 8,000,000 shares"
#   - two post-money SAFEs not yet converted, "$250,000 at a $6M valuation cap" and "$250,000 at an $8M valuation cap"
equity_calculator cap_table_check \
    --share-class "kind=common shares=7200000 stated-percent=90" \
    --share-class "kind=options_granted shares=400000 stated-percent=5" \
    --share-class "kind=options_unissued shares=400000 stated-percent=5" \
    --stated-fully-diluted-shares 8000000 --stated-percent-basis fully_diluted \
    --safe "250000 valuation-cap=6000000" --safe "250000 valuation-cap=8000000" "$@"
