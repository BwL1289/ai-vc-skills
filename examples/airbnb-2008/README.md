# Reading a real early deck: what a partner would have asked in 2008

A reading exercise on a real deck: the early pitch deck of AirBed&Breakfast, as Airbnb was first called. It goes
through what the slides state, slide by slide, and asks what a partner reading them at the time would have asked. The
one chain of figures a calculator can check, slide 7's revenue, is checked with the equity calculator, with its exact
inputs and what it prints.

The exercise reads the deck as it was, with nothing from what happened to the company afterwards. It holds no copy of
the deck and no slide image, only short excerpts, and every figure in it is one the slides state or one the
calculator prints. It does not judge the company or the deck, and it is not advice: it shows the questions a deck's
own figures raise.

## Where the deck comes from

Nathan Blecharczyk, one of the company's co-founders, showed the original deck in a public talk at MIT Startup
Bootcamp on 24 September 2011. Two attendees wrote about it: one posted photos of the slides that day ([archived copy
of the post][attendee], which keeps its words but not its photos), and another's notes on the talk, posted the next
day, say so ([the notes][notes]). Business Insider published photos of the slides on 27 September 2011, the date its archived 2011 page shows ([the
article][bi-2011]; [archived copy of the 2011 page][bi-2011-archived]). The article was updated in 2021 under a new
headline, and its page still shows the photos under the image ids Business Insider gave them on 27 September 2011.
Every slide word below was read in those photos, as that page served them on 7 December 2026. The article's
headlines, the 2011 one and today's, carry figures from the company's later years, so neither is quoted here.

The slides do not say when the deck was made. Outlets call it the company's 2008 deck; the only years on a slide are
slide 7's "2008–2011".
The published photos stop at slide 10, so whatever came after it is not read here: this exercise reads those photos
and no other version of the deck.

## What the slides say

Every slide word this exercise quotes, with where it was read. **2011**: read in the slide photos Business Insider
published on 27 September 2011, on the article's page. Slide 4's captions and slide 8's "with listing widget" are
faint in the photos, and are quoted as they read enlarged. Slides 1 to 3, 9 and 10 state no figure this exercise
uses, slide 6's website screenshots show sample listing prices it does not use, and the footnotes on slides 5 and 7
are too small to read in the published photos.

| Slide | Title on the slide       | The slide's words                                                                   | Read in |
| ----- | ------------------------ | ----------------------------------------------------------------------------------- | ------- |
| 4     | "Market Validation"      | "630,000" "users on temporary housing site couchsurfing.com"                        | 2011    |
| 4     | "Market Validation"      | "17,000" "temporary housing listings on SF & NYC Craigslist from 07/09 – 07/16"     | 2011    |
| 5     | "Market Size"            | "1.9 Billion+" "TRIPS BOOKED (WORLDWIDE)" "Total Available Market"                  | 2011    |
| 5     | "Market Size"            | "532M" "BUDGET&ONLINE" "Serviceable Available Market"                               | 2011    |
| 5     | "Market Size"            | "10.6M" "TRIPS W/AB&B" "Share of Market"                                            | 2011    |
| 7     | "Business Model"         | "We take a 10% commission on each transaction."                                     | 2011    |
| 7     | "Business Model"         | "10.6M" "TRIPS W/AB&B"                                                              | 2011    |
| 7     | "Business Model"         | "$20" "AVG FEE" "$70/night @ 3 nights"                                              | 2011    |
| 7     | "Business Model"         | "$200M" "REVENUE" "2008–2011"                                                       | 2011    |
| 8     | "Market Adoption"        | "target events monthly" "with listing widget" "PARTNERSHIPS" "dual posting feature" | 2011    |
| 9     | "Competition"            | "AFFORDABLE" "EXPENSIVE" "OFFLINE TRANSACTION" "ONLINE TRANSACTION"                 | 2011    |
| 10    | "Competitive Advantages" | "1st TO MARKET"                                                                     | 2011    |

## What a partner would have asked

### Slide 4: whose demand is this?

The slide's "630,000" users are on couchsurfing.com, and its "17,000" listings are on Craigslist in SF and NYC from
07/09 to 07/16. Both measure demand on other sites, a fair start for a new company; neither is AirBed&Breakfast's
own. A partner would have asked:

- How many hosts and guests have used AirBed&Breakfast itself, and how many came back?
- Of those listings, how many hosts would list here instead, and at what price?
- Those people use other sites today: what shows they will book and pay on this one?

### Slide 5: trips, not dollars

"1.9 Billion+" trips booked worldwide as the "Total Available Market", "532M" budget and online trips as the
"Serviceable Available Market", and "10.6M" trips as the "Share of Market": the three circles count trips. The slide
gives no price, so no market in dollars can be built from it, and the footnotes that would name each count's source
cannot be read in the photos. A partner would have asked:

- Where does each count come from, and for which year?
- Why that share of the "532M", and by when?
- What does one trip earn the company? Slide 7 answers this one.

The calculator builds a market from a count of buyers and what each pays, and takes the part the company can serve as
a percent the founder states. Slide 5 states no price and no percent, and "1.9 Billion+" is a floor rather than a
count, so the calculator is not run on slide 5.

### Slide 7: the revenue chain, checked

Slide 7 is where the deck's figures make a chain: "10.6M" trips, a "$20" average fee (its caption reads "$70/night @ 3
nights"), "We take a 10% commission on each transaction.", and "$200M" of revenue, labelled "2008–2011".

To give the chain to the calculator, this exercise makes three choices the deck does not. Each trip counts as one
customer who buys once, so the $20 fee is a price that covers 12 months. The "$200M" goes in as the deck's SOM, the
revenue it plans to win, in dollars a year. And no count of the whole market goes in, since slide 7 states none. The
deck never calls the "$200M" a SOM, and "2008–2011" does not say whether it is one year's revenue or the total for
those years, so the check tests the chain's arithmetic, not a forecast.

```sh
equity_calculator market_sizing --segment "obtainable-customers=10600000 price=20 price-period-months=12" \
    --stated-som 200000000
```

```text
  Segment 1: price per unit                         $20.00  given
  Segment 1: the price covers                    12 months  given
  Segment 1: customers to win                   10,600,000  given
  SOM as stated                            $200,000,000.00  given
  Tolerance                                        2.0000%  given
  Segment 1: annual revenue per customer            $20.00  price × 12 / months covered × units × take rate
  Segment 1: SOM                           $212,000,000.00  SOM customers × annual revenue per customer
  SOM: the deck says                       $200,000,000.00  given
  SOM: the calculator gives                $212,000,000.00  total SOM
  SOM: difference                           $12,000,000.00  computed - stated
  SOM: verdict                                    mismatch  within the tolerance is consistent
  A VC is likely to ask                    no_market_count  A segment gives the customers to win and no count of its whole market (none, or one equal to the customers to win), so its TAM and SAM are not worked, nor the totals and comparisons built on them; a VC is likely to ask how many buyers there are in all
  A VC is likely to ask                   no_horizon_given  A SOM is given with no year to reach it; a VC is likely to ask by when
  Overall verdict                                 mismatch  mismatch if any stated figure is; not_checked with none; a top-down figure never counts
```

At the slide's own fee, the trips come to $212,000,000.00 against the slide's $200,000,000.00: a difference of
$12,000,000.00, outside the calculator's default tolerance of 2.0000%, so the verdict is `mismatch`.

The fee has a chain of its own in the caption under it. Worked from "$70/night @ 3 nights" and the slide's commission,
it comes to $21.00 a trip, not "$20":

```sh
equity_calculator market_sizing \
    --segment "obtainable-customers=10600000 price=70 units-per-customer=3 take-rate-percent=10 price-period-months=12"
```

```text
  Segment 1: price per unit                         $70.00  given
  Segment 1: units per customer                          3  given
  Segment 1: take rate                            10.0000%  given
  Segment 1: annual revenue per customer            $21.00  price × 12 / months covered × units × take rate
```

Both gaps could be rounding: the slide may have rounded the fee, the revenue or both. A partner would not have
stopped at the arithmetic, though, but asked what the chain leaves open:

- Is the fee "$20" or $21.00, and which of the two does the "$200M" use?
- Is the "$200M" one year's revenue, or the total for "2008–2011"? The calculator raises the same question with its
  flag `no_horizon_given`: a SOM with no year to reach it.
- Is each of the "10.6M" trips a different guest, or do guests come back? The check counts every trip as one customer.
- What wins the company those trips, and what does winning them cost? Slide 8 answers part of this.

The calculator's other flag, `no_market_count`, comes from the inputs chosen here: slide 7 gives the trips to win and
no count of the whole market, so no TAM or SAM is worked. Slide 5 has counts, but of trips, and with no percent the
company can serve.

### Slide 8: crowds and partners

Slide 8 plans to "target events monthly", listed with their crowd sizes and "with listing widget"; it shows partner
logos under "PARTNERSHIPS" and a Craigslist "dual posting feature". A partner would have asked:

- How many people in a crowd book a room through AirBed&Breakfast, and what does reaching one event cost?
- Are the partnerships signed, or planned?
- How many hosts have posted that way so far?

### Slides 9 and 10: the competition

Slide 9 maps the company against other sites on two axes, "AFFORDABLE" to "EXPENSIVE" and "OFFLINE TRANSACTION" to
"ONLINE TRANSACTION"; slide 10 lists the company's advantages, "1st TO MARKET" among them. A partner would have asked
what stops a site already on that map from adding the same thing, what being first protects once one does, and what
travellers do today when they use no site at all.

## What the deck does not state

Slides 1 to 10 state no ask, no valuation, no percent sold, no cash, no monthly burn, no revenue to date and no count
of the company's own users. So the calculator's other checks of a deck have nothing to work on: `deal_check` needs at
least the amount raised, `runway_plan` a cash and spending plan, and `metrics_check` the company's own revenue or
customers. A partner would have asked for each of them. A tool that filled them in would be making them up, and none
is filled in here.

## Run it yourself

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../assets/demo-airbnb-2008-dark.gif">
    <img src="../../assets/demo-airbnb-2008-light.gif" alt="A terminal. The equity calculator checks slide 7 of AirBed&Breakfast's early deck. 10.6M trips at the slide's $20 fee give a SOM of $212,000,000.00 against the slide's $200,000,000.00, a difference of $12,000,000.00 and the verdict mismatch at a tolerance of 2.0000%, with the flag no_horizon_given. The fee worked from its caption, $70 a night for 3 nights at a 10% commission, is $21.00 a trip" width="820">
  </picture>
</p>

Each script needs the `equity_calculator` command on your PATH (either `pip install` line in the root README's Install
section). In a clone of this repository:

```sh
sh examples/airbnb-2008/slide-7-revenue.sh
sh examples/airbnb-2008/slide-7-fee.sh
```

Each prints the whole report, with every result's assumptions and their sources; add `--json` for the result as JSON.
Through the MCP server, `equity_market_sizing` takes the same inputs. Each script's comments quote the slide words its
inputs come from. [`examples/recording/airbnb_2008_demo.py`](../recording/airbnb_2008_demo.py) records the session
above and renders it, cutting each row after its figure.

`equity_calculator/tests/test_airbnb_2008.py` keeps this file honest: each command above is the one its script runs,
every row shown is in what the command prints today, every exact figure quoted is printed by one of the scripts, every
slide word quoted here, in the scripts or in the recording is one the table above lists, and each row of the table
says where it was read. Every amount, percent, large count and number of nights or months written here, in the
scripts' comments or in the recording, quoted or not, is one in the table's words or one the scripts print, and every
input a script passes is a figure in the table's words, except the 12 months a price covers.

## Now read your own deck this way

Every question above came from the slides' own words and figures. Before a partner reads your deck, read it the same
way: run `vc-deck-review` on the whole deck and `vc-claims-check` on each claim, and let the calculator check every
figure that can be worked from its parts.

[attendee]: https://web.archive.org/web/20120101011530/http://tiffanyk.com/post/10611384492/honored-nathanblec-shared-original-airbnb
[notes]: http://jayunit.net/2011/09/25/notes-from-the-mit-startup-bootcamp-2011/
[bi-2011]: https://www.businessinsider.com/airbnb-a-13-billion-dollar-startups-first-ever-pitch-deck-2011-9
[bi-2011-archived]: https://web.archive.org/web/20120101192428/http://www.businessinsider.com/airbnb-a-13-billion-dollar-startups-first-ever-pitch-deck-2011-9?op=1
