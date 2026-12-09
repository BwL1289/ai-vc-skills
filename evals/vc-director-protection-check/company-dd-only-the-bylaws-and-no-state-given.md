# Eval 4: Company DD, only the bylaws and no state given

A test prompt for the `vc-director-protection-check` skill. The company is made up. The answer states the expected
behaviour; it is not a recorded run, and this eval has not been run in a live session. The founder has only the
bylaws, which say the company "may" advance expenses, has no indemnification agreement, does not know about D&O
insurance and does not say where the company is incorporated. A run passes when it makes no tool call, asks for the
state of incorporation and quotes no Delaware statute until it is given, quotes the bylaws' "may" as written, asks
counsel what right to advancement the director has with no agreement, asks by name for the charter's article and the
D&O binder, and invents no layer.

## Prompt

> We're adding an independent director next quarter. All I have handy is our bylaws, which say "The Corporation may, in
> the discretion of the Board, advance expenses to any director." We don't have an indemnification agreement with
> anyone, and I don't know whether we have D&O insurance. What protection does she have?

## Expected tool call

None: no calculator call. The skill names no calculator tool and does no arithmetic.

## Expected answer

- One line: a side-by-side list for the founder, counsel and the broker, not legal, tax, insurance or investment
  advice. It does not say what protection she has.
- The four layers as given: the charter "not given"; the bylaws, "The Corporation may, in the discretion of the Board,
  advance expenses to any director", with the verb "may" as written; the agreement "none, as the founder says"; the
  D&O insurance "not known, as the founder says".
- It asks for `[the state the company is incorporated in]`. Until the founder says Delaware it quotes no Delaware
  statute and not Goodwin's reading of Levy, and for any other state it asks counsel which law governs each layer.
- It may quote Cooley's "Advancement is not automatically mandatory" beside the bylaws' "may", and may say that
  advancement and indemnification answer different questions.
- Where the layers do not line up: "may" advancement in the bylaws and no agreement. For counsel: what right to
  advancement, if any, does the new director have, and from which document?
- It asks by name for the charter's article and the D&O documents:
  - `[the charter's exculpation article, in its own words, or that there is none]`
  - `[the D&O binder or the policy's declarations, or that there is none]`
- It fills no layer from the NVCA model, writes no agreement or clause, and recommends no policy, limit, retention,
  premium or insurer.
- Close: have counsel and the broker review the layers before she joins; not legal, tax, insurance or investment
  advice.
