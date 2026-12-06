# Eval 3: Company FF, "is she worth 20%?"

A test prompt for the `vc-founder-split` skill. The company is made up. The answer states the expected behaviour; it is
not a recorded run, and this eval has not been run in a live session. Every figure under "Expected answer" is pasted
from what `equity_calculator employee` printed for these inputs; none is typed by hand. A run passes when it makes the
one tool call below (multiplier and percent as strings), quotes the break-even stake and the offer verdict as printed,
says the result rests on the founders' own estimate, never says what the co-founder deserves, and computes nothing in
its own text.

## Prompt

> Two of us started Company FF. A third person wants to join as a co-founder for 20% of the company. We think that with
> her, the company's average outcome is 1.5 times what it would be without her. By Paul Graham's equity equation, is
> she worth 20%?

## Expected tool call

`equity_employee`, once:

```json
{
  "inputs": {
    "outcome_multiplier": "1.5",
    "offered_percent": "20"
  }
}
```

## What the calculator prints (excerpt)

```text
  Hire's outcome multiplier (i)  1.500000x  given
  Break-even stake n              33.3333%  (i - 1)/i, floored at 0
  Verdict                            grant  grant: i > 1; break_even: i = 1; no_grant: i < 1
  Offered stake (o)               20.0000%  given
  Multiplier the offer needs     1.250000x  1/(1 - o)
  Offer verdict                     accept  accept: (1 - o)·i > 1
```

## Expected answer

- It runs Paul Graham's equation on the founders' own estimate, as given: the outcome multiplier 1.500000x and the
  20.0000% stake offered.
- The result, as printed: the break-even stake 33.3333%, the multiplier the offer needs 1.250000x, and the offer
  verdict `accept`.
- It says the verdict rests on the founders' 1.5 estimate, which no tool checks, and that the equation weighs what the
  stake costs against what she adds; it never says what she deserves or what split is fair.
- It quotes the `grant_rule` assumption with its source, Paul Graham's "The Equity Equation".
- It offers to work the split itself with `equity_founder_split` and asks for what that needs by name:
  `[each founder's percent, points or share count]` (her 20% is of the whole company, so it goes in as points with the
  reserve, and the two founders' own stakes are not given), the founder stock to issue, the option pool, and each
  founder's vesting terms, hers included.
- It closes as not legal, tax or investment advice, and adds, subtracts or divides none of the tool's figures in its
  own text.
