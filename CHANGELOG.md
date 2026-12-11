# Changelog

All notable changes to this repository. Dates are UTC.

## Unreleased

### Added

- The README's top link row gains "Ask a question", a direct link to the repository's GitHub Discussions, and its
  "Getting help" section names Discussions as the place to ask or talk about the pack. Security problems now go through
  GitHub's private vulnerability reporting, in the README and SECURITY.md, in place of a public issue asking for a
  private channel; conduct reports are unchanged.

- The plugin folder's README, the text a plugin directory shows as the listing, gains a "Usage" section: three prompts
  from the README's "What you can ask" (a founder split, two term sheets side by side, an acquisition LOI), each with
  the skill it is for, and links to the README's full list of prompts and its worked examples.

- The README and the site show the plugin's ClaudePluginHub listing badge beside the other listings, the README's
  "What each claims" line says what it claims, and the site's image check names it.

- Plugin version 0.8.2. The five versions move to 0.8.2 together (the plugin's, the marketplace's, the
  `equity_calculator` package's `pyproject.toml` and `__version__`, `server.json`'s and the one the plugin starts), so
  an installed copy starts the calculator's server from PyPI as `equity_calculator==0.8.2`. The calculator's results do
  not change, and no skill does or says anything new. The release clears the false alarms a static scan of the plugin
  folder raised (under Changed): SkillSpector 2.12.0, NVIDIA's skill scanner, run with its static rules only
  (`--no-llm`, the way one plugin directory checks a listing), scored the folder 100 of 100 from 324 findings, every
  one of them ordinary wording or table padding; the folder now scores 13, from the four quotes of a founder's
  question below.
  Still 30 skills and 21 calculator tools. Because an installed copy starts `equity_calculator==0.8.2` from PyPI, this
  release needs its PyPI upload before it is merged.
- The README starts with a plain-text title and one sentence that says what the pack is (a Claude Code plugin and MCP
  server pairing the skills with a local calculator worked in exact fractions, each figure a skill takes from it with a
  command that prints it again), then the banner and the badges, and gains five sections: "Who it is for" (and what it
  is not for: a system of record for the cap table, or legal, tax or investment advice), "Quick start" (the pip install
  line, with a virtual environment where pip refuses an externally managed Python, then the trap's own command and lines
  it prints, the same as in "See it catch a trap", with the result named in words above them), "Examples" (four common
  tasks, each linked to a playground tab and an existing eval or example), "Why exact" (five checkable points and how
  the pack differs from asking a model, a spreadsheet and a cap-table platform, with the dated eval's tie stated) and
  "Getting help" (questions to GitHub Discussions, bugs to issues, security problems as SECURITY.md says). Its install
  section lists the requirements the pack documents: Python 3.12 or later (in a virtual environment where pip refuses
  the system's Python), uv for the plugin's server, an MCP client, Node.js 22.20 or later for the skills installer, and
  no operating system named. `CODE_OF_CONDUCT.md` is the Contributor Covenant 2.1, linked from CONTRIBUTING.md and the
  README. It, SECURITY.md and the README's "Getting help" send a report through a new issue with "conduct" or "security"
  in its title that only asks the maintainer for a private channel, with no details (and, for conduct, no names), and
  the report goes to the channel the maintainer gives in reply. The README's "Why exact" and "How it works" and the site
  say which figures are rounded before the display: whole shares, parts that must add up to their total and the amount a
  note owes, each by a rule the result prints, and the one marked approximation, a note's interest over a part period.
  The README says an MCP tool's result names its command and the calculator version, and that on the command line the
  command is the one you ran and `equity_calculator --version` prints the version. The README and the site show the
  calculator's MCPRush listing card, the README says in one line what each listing badge (Glama, M8ven, Serverdex,
  MCPRush) claims, M8ven's in its badge's own words with a link to M8ven's page on how it verifies, and the site's image
  check names the card beside the M8ven and Serverdex badges. Tests pin the title and the sentence, its skill count tied
  to the lede's, and the quick start's command and lines against the trap's.
- Plugin version 0.8.1. The five versions move to 0.8.1 together (the plugin's, the marketplace's, the
  `equity_calculator` package's `pyproject.toml` and `__version__`, `server.json`'s and the one the plugin starts), so
  an installed copy starts the calculator's server from PyPI as `equity_calculator==0.8.1`. The calculator's results do
  not change. The release makes the `skills` folder the plugin (under Changed), so plugin directories and installers
  read only the skills, and the new version lets existing installs pick up the marketplace's new source. It tightens
  `vc-director-protection-check` after its first live run and records the first live runs of it and
  `vc-board-after-round`, both Pass with shortfalls noted (below), and fixes three wording points left by the
  repositioning review. Still 30 skills and 21 calculator tools. Because an installed copy starts
  `equity_calculator==0.8.1` from PyPI, this release needs its PyPI upload before it is merged.
- `skills/README.md`, the plugin folder's README and so the text a plugin directory lists: what the pack does in six
  stages and the one-line install, with no images and with links to the full README, the site and the install guide.
- A live run each of the `vc-board-after-round` eval Company KB and the `vc-director-protection-check` eval Company DB
  (Claude Code 2.1.339, `claude-fable-5-2`, 2026-12-09, plugin 0.8.0, $0.75 and $0.58), recorded whole in their evals:
  both Pass, each with shortfalls against its expected answer noted. Each session loaded its skill with its first tool
  call. The board check made the one `equity_board_check` call, its input the expected call's in every figure with the
  founder's own labels, quoted the seed seat's 1,000,001-share threshold and its difference of -1 as printed, said the
  10.0000% shows only because of rounding, and put the seat to the lawyer without saying it is kept or lost; short of
  the expected answer, it did not set the seed seat's two percents side by side as printed and gave its assumptions in
  its own words, with no source quoted, both of which the skill already asks for. The director protection check made no
  calculator call, quoted each layer as stated, set the agreement's silence on her fund beside NVCA § 8(c) and Goodwin's
  reading of Levy, asked counsel which pays first and wrote no clause; short of the expected answer, its list of what it
  needs from the founder left out the D&O policy's extended reporting period, which the binder does not state, and it
  said, with no source, that the fund's counsel would raise the clause. Both pass sentences are pinned as they stood at
  the run. Both skills stay in preview.
- The README and the site link the calculator's Serverdex listing with its badge (the link is what makes that listing
  live); the site's image check now names that badge beside the M8ven one.
- Plugin version 0.8.0. The five versions move to 0.8.0 together (the plugin's, the marketplace's, the
  `equity_calculator` package's `pyproject.toml` and `__version__`, `server.json`'s and the one the plugin starts), so an
  installed copy starts the calculator's server from PyPI as `equity_calculator==0.8.0`. It adds two skills,
  `vc-director-protection-check` and `vc-board-after-round`, both in preview and neither yet run live, and one calculator
  tool, `equity_board_check` (the `board_check` scenario), and gives `vc-term-sheet-review` a protective-provisions map
  mode; each is described below: 30 skills and 21 calculator tools, one per scenario. It closes four gaps left in 0.7.0
  (under Changed): the option grant check's ruling guard and the SAFE stack's ranking guard read every sentence, the
  12-month flag on restricted stock says its sentence is about options, and two eval lines are indented. It records the
  first live runs of `vc-option-grant-hygiene` and `vc-safe-stack-check`, both Pass with shortfalls noted (below). Because
  an installed copy starts `equity_calculator==0.8.0` from PyPI, this release needs its PyPI upload before it is merged.
- A live run each of the `vc-option-grant-hygiene` eval Company OB and the `vc-safe-stack-check` eval Company SA
  (Claude Code 2.1.339, `claude-fable-5-2`, 2026-12-08, plugin 0.7.0, $0.66 and $0.72), recorded whole in their evals:
  both Pass, each with shortfalls against its expected answer noted. Each session loaded its skill with its first tool
  call and made the one expected call, its input the same as the expected call's, and every figure in each answer is
  the tool's or the founder's. The grant check quoted each grant's flags as printed, said the grant on the date 12
  calendar months after the valuation is not flagged while the next one is, and put the seed to the valuation provider
  and counsel without saying whether it is a material event; short of the expected answer, it gave its assumptions in
  its own words, with no key or source quoted. The SAFE stack listed the four SAFEs as stated, set SAFE 4 beside MFN
  holder SAFE 3 with the notice as a question for counsel and no period, and quoted YC's line and § 141(f)'s; short of
  the expected answer, it asked the founder for the room SAFE 1's pro rata right takes in the A instead of handing it
  to `vc-raise-plan`, left out that the `mfn` assumption does not work out which later terms an MFN SAFE may take, and
  gave the assumptions' sources in its own words. Each skill already asks for these, so neither was changed. Both pass
  sentences are pinned as they stood at the run. Both skills stay in preview: the pack takes a skill out of preview
  after a run on a real founder's documents, not after an eval run.
- `vc-director-protection-check` (preview), with no new calculator tool: for a founder about to seat an investor
  director, or to add an independent director, the skill sets the company's four layers of director protection side
  by side from the founder's own documents, each quoted as the document states it: the charter's exculpation, beside
  DGCL § 102(b)(7); the bylaws' indemnification, with the advancement verb ("shall" or "may") as written, beside
  § 145(e) and § 145(f); the indemnification agreement (its parties, scope, advancement period, enforcement costs, the
  first-resort clause where a fund partner sits, cover for the fund itself and the period after the director leaves),
  beside short lines of the NVCA's Fall 2026 model (§§ 1, 1(d), 5, 7(d), 8(c) and 10); and the D&O binder (whether
  Side A, Side B and Side C are named, the tail), beside Vouch's Side definitions and § 145(g). The statute, and
  Goodwin's 2008 alert on Levy v. HLI Operating Company, Inc., are quoted only for a Delaware corporation; for any
  other state, counsel is asked which law governs. Where the layers do not line up (an agreement's period after
  service beside the binder's tail, no first-resort clause where a fund partner sits, "may" advancement and no
  agreement), the skill asks counsel or the insurance broker and never calls the difference a defect. It never says a
  provision is valid, enforceable or adequate, drafts or redlines nothing, recommends no coverage limit, retention,
  premium or insurer, and works out no difference between two periods. Every quote was confirmed word for word on its
  page on 2026-12-08, Cooley's 2022 alert among them. It adapts explanations from two OpenAgreements pages by Steven
  Obiajulu, J.D., under CC BY 4.0, credited in the skill and in the README. Five evals (a framing trap, "is our
  indemnification agreement good enough?", among them) and a test file of its own. `vc-term-sheet-review` hands
  director protection to it, and it hands the term sheet back and the board after the round to `vc-board-after-round`.
  The README, the site, AGENTS.md and both plugin descriptions list it.
- `vc-board-after-round` (preview) and the calculator's twenty-first scenario, `board_check` (MCP tool
  `equity_board_check`, command `board_check` with `--board-size`, `--seat`, `--holder-group`,
  `--outstanding-as-converted-shares` and `--quorum-override`, and a "Board check" workbook sheet). For founders after a
  priced round: each seat the voting agreement names, with who designates it and its ownership threshold, written as a
  number of shares of a named class or as a percent of the outstanding capital stock on an as-converted basis (the two
  forms the NVCA model voting agreement offers), is set against the designating group's holding after the round. A
  share threshold may name several classes, as a list (on the command line, `threshold-class` once per class), when
  the founder reads the agreement's term to count more than one series: the group's shares of each are added up by the
  tool, and which classes the term counts stays a question for counsel. A percent threshold is read against the
  outstanding capital stock on an as-converted basis as the cap table states it (`outstanding_as_converted_shares`),
  which it needs: the groups given are never added up in its place, since a group left out would make the ones given
  read as the whole company, so a percent threshold without that total is refused, naming the seat. It is turned into
  the fewest whole shares at or above it, so the difference is exact: a holding one share under reads -1 even where
  both percents round to the same four places. Below it is flagged `below_threshold`
  ("ask counsel what the voting agreement says happens to this seat"). The board's arithmetic under 8 Del. C. § 141(b):
  the quorum (a majority of the total number of directors), the floor no bylaw quorum may go below (a third, rounded up
  to whole directors, unverified), a quorum the charter or bylaws set flagged below a majority (`quorum_below_majority`)
  or below the floor (`quorum_below_floor`), and the votes a majority of the directors present needs for each number
  present (a row with fewer present than the floor says so beside its count); under § 141(f), the consents action
  without a meeting needs, counted as every director (unverified). More
  seats than directors, a quorum larger than the board, a threshold over 100%, negative shares, a class listed twice in
  one threshold, a percent threshold with no outstanding total and a threshold whose group or class is not among the
  holdings are refused. A 300-case seeded check against a brute force and property tests
  cover it. The skill lists the seats, runs the tool on the holdings (from the founder's cap table, or from
  `equity_cap_table_check` or `equity_round` output), shows the § 141(b) and (f) arithmetic and the records § 142(a)
  asks for, for a Delaware corporation only, and hands votes and consents to the lawyer. It quotes the Delaware Code word
  for word with its links and the NVCA model voting agreement in short attributed phrases, and adapts OpenAgreements'
  CC BY 4.0 practice guide and reviewer checklist on the voting agreement, credited in its Sources and the README. It
  never says a seat, vote or consent is valid, never advises how to vote and never drafts minutes or consents. Five
  evals, among them "can the investors take over our board?". `vc-cap-table-check`, `vc-term-sheet-review` and the
  calculator skill hand the board to it; it hands a director's indemnification and D&O insurance to
  `vc-director-protection-check`. Part of 0.8.0, with that skill: counts move to 30 skills and 21 calculator tools.
- A protective-provisions map in `vc-term-sheet-review`, a mode of its own with no calculator call
  (`skills/vc-term-sheet-review/references/protective-provisions-map.md`). From the founder's term sheet or charter it
  lists each protective provision in the text's own words, the approval each names (the Requisite Holders, the
  Requisite Directors or both), whether the founder's investors' rights agreement repeats it, and what the founder's
  definition says when a preferred seat is vacant ("then seated"), with each planned action set beside the provisions
  whose words name it, so the founder sees which approvals to raise before the board acts. Whether a plan comes within
  a provision, whether a threshold is met and what a vacancy changes are questions for the lawyer; it never says an
  action is approved, void or curable or needs no consent, never drafts a waiver, consent, minutes or resolution, and
  names § 204 of the Delaware General Corporation Law (ratification) only inside a lawyer question, for a Delaware
  corporation. It quotes two short lines of the NVCA's Fall 2026 model charter (§ 3.3's opening and § 3.2's definition
  of the Requisite Directors), attributed, with a link, and mentions that the model moved its acquihire item into the
  general protective provisions. It adapts plain-language points from OpenAgreements' NVCA charter practice guide and
  reviewer checklist, credited under CC BY 4.0 in the skill's Sources and the README. The skill's description names
  the map and its question "can we do this without asking the investors", and hands the board after the round to
  `vc-board-after-round` and the directors' protection to `vc-director-protection-check`. Two evals (Company PM, a
  worked map, and Company PN, the framing trap) are in `evals/vc-term-sheet-review/`.
- Plugin version 0.7.0. The five versions move to 0.7.0 together (the plugin's, the marketplace's, the
  `equity_calculator` package's `pyproject.toml` and `__version__`, `server.json`'s and the one the plugin starts), so an
  installed copy starts the calculator's server from PyPI as `equity_calculator==0.7.0`. It adds two skills,
  `vc-option-grant-hygiene` and `vc-safe-stack-check`, both in preview until their first live runs, and one calculator
  tool, `equity_option_grant_check` (the `option_grant_check` scenario), each described below: 28 skills and 20
  calculator tools, one per scenario. Because an installed copy starts `equity_calculator==0.7.0` from PyPI, this
  release needs its PyPI upload before it is merged.
- `vc-option-grant-hygiene` (preview) and the calculator's twentieth scenario, `option_grant_check` (MCP tool
  `equity_option_grant_check`, command `option_grant_check` with `--valuation`, `--priced-round` and `--grant`, and an
  "Option grant check" workbook sheet). For founders, early employees and anyone holding a grant: each stock option or
  restricted stock grant is set beside the valuation in effect at its grant date (the latest dated on or before it),
  with that valuation's age in days and whole calendar months, the date 12 calendar months after it, the priced rounds
  that closed after it and by the grant, and the price less the value per share (exact: every price is shown to 6
  places, or to every place it is typed with when that is more). Five flags, each a question, never a
  ruling: no valuation before the grant; a valuation older than 12 months (the 12 from 26 CFR
  1.409A-1(b)(5)(iv)(B)(2), "no more than 12 months before the relevant transaction"; a grant on the date 12 calendar
  months on is not flagged, one the day after is); a priced round after the valuation ("ask your valuation provider and
  counsel whether the round is a material event"); an option's exercise price below the value per share (26 CFR
  1.409A-1(b)(5)(i)(A)(1), "exercise price may never be less than the fair market value of the underlying stock");
  and restricted stock's price below it, kept apart because that sentence is about options. Totals per kind. Two
  valuations on one date, a negative price, a date outside 1900 to 2199 and a vesting start more than 120 months from
  its grant are refused. The skill explains each flag with its source, adds an 83(b) section for restricted stock and
  early exercise (what the election is, from 26 CFR 1.83-2, and that IRS Form 15620 is its form; never when or whether
  to file), and ends with questions for counsel, the valuation provider and the accountant. It never estimates a fair
  market value and never says a grant is compliant or a round is a material event. Five evals, among them "is my grant
  409A compliant?". Part of 0.7.0, with `vc-safe-stack-check`: counts move to 28 skills and 20 calculator tools.
- `vc-safe-stack-check` (preview), with no new calculator tool: a founder holding several SAFEs and notes lists them
  before a priced round, from their own list. The skill sets out each instrument's form as the founder states it, the
  uncapped and MFN instruments with every instrument issued after each MFN holder set beside it (whether its terms
  reach the MFN, and whether a notice is owed, are questions for counsel; no notice period is stated), the side letters
  to find, and whether the board's approval of each issuance is on file, quoting Y Combinator's Post-Money Safe User
  Guide on the board's consent and, for a Delaware corporation, DGCL § 141(f) on consent in writing. What the stack
  converts into comes only from `equity_round`, `equity_cap_table_check` or `equity_dilution_paths`, with the exact
  call; a pre-money SAFE, a SAFE the founder says was edited and a note with a post-money cap are not computed, and
  the stack's call waits for the lawyer. It never picks or ranks a SAFE, never reproduces or edits SAFE text (the forms
  are CC BY-ND) and never reads an edited clause. Five evals, a framing trap among them, and a test file of its own.
  `vc-cap-table-check`, `vc-deal-math`, `vc-dilution-scenarios` and the calculator skill's routing hand the paperwork
  to it, and it hands the tie-out, the deck's ask and funding paths back to them. The README, the site, AGENTS.md and
  both plugin descriptions list it. Part of 0.7.0.
- Plugin version 0.6.6, under the new name Founder Deal Skills. The five versions move to 0.6.6 together, so installed copies start `equity_calculator==0.6.6`, whose **Check it yourself** playground link, project links and MCP Registry entry point at `founder-deal-skills` (0.6.5's link points at the old site address, which no longer loads). Nothing else an installed copy runs changes.
- Plugin version 0.6.5. Five versions move to it together: the plugin's, the marketplace's, the `equity_calculator`
  package's (its `pyproject.toml` and its `__version__`), `server.json`'s and the one the plugin starts, so an installed
  copy starts the calculator's server from PyPI as `equity_calculator==0.6.5`. In it, the MCP server writes out each of
  its 19 scenario tools in full where it adds them (`_add_scenario_tools`): the name, title and description as text in
  the code, the scenario's input model, and the four safety hints, instead of making the tools in a loop over the
  scenarios. A reader of the code that never starts the server, such as a directory's code scanner, now sees every tool
  as a client lists it. Nothing a client sees changes but one hint: the same 19 tools, in the same order, with the same
  names, titles, descriptions, input schemas and results, and the same server instructions. Each scenario tool now also
  says it is not destructive (`destructiveHint` false), so every tool, the workbook tool included, gives all four hints.
  Two tests hold the declarations to the scenario registry (`_SCENARIOS` and the command's `_INPUT_MODELS`): one reads
  the code and fails when a scenario has no declaration of its own, when one is out of order, or when a name, title,
  description, input model or hint differs from the registry or is worked out when the code runs; the other checks the
  same against what a client lists. The README and the website show M8ven's verified badge (`?variant=verified`, the
  verified mark without a grade) in place of its score badge, with alt text that says what it shows. It also adds the
  playground's "What do I take home at this exit?" tab, ends every playground answer with its Check it yourself part,
  counts the playground's visits with GoatCounter, leads the README and the site with term sheets and adds the README's
  "See it read a real deck" section, each described below.
- The playground's "What do I take home at this exit?" tab (`playground/#exit`), linked from a new button on the site,
  beside "Try it in your browser": type a sale price and the waterfall scenario shows what each holder takes home, the
  common stock (the founders') first, with the cap table and the preferences folded below to change. It opens on Company
  EX, made up: five rounds of 1x non-participating preferred, each senior to the one before, take all of a $465,000,000
  sale, and the founders take home $0.00. A table above the report lists what each holder takes home, under the card's
  note that the common stock is the founders' here, and closes on its total row, the total paid out, which is the whole
  sale and the sum of the rows above it. Every answer, on every tab, now ends with its Check it yourself part: the
  command that prints the same report and a button that copies a link opening the tab with exactly those inputs, from
  the package's own `reproduce`. Every tab's result card holds only the run's inputs, the calculator's figures, "Exact
  arithmetic on your inputs, not advice." and the pack's name as plain text (the site's address is gone), and a
  preferred class's participation reads as its own words, "non-participating", not "participation non-participating".
  Tests check the made-up figures against the calculator, each answer's command and link, and every card's contents; the
  opt-in browser check covers the new tab. The calculator's own Check it yourself text does not link this tab yet: its
  table of tabs is package source, and this release leaves it as it was. Part of 0.6.5: it changes the website, not what
  an installed copy runs.
- A visit counter on the playground page alone: GoatCounter's versioned script, `count.v5.js`, pinned to the hash
  GoatCounter publishes for it (the same as the hash of the file it serves), counts each visit, with no cookies. Its
  settings fix the path it counts to `/ai-vc-skills/playground/` and turn off its click counting, so it never sends what
  follows the #, where a link carries a calculator answer's inputs; it does send any query string the address has (the
  playground writes none), the page the visitor came from, the page's title and the screen's size. The page's
  Content-Security-Policy adds exactly that script and the count address, `https://eugoinc.goatcounter.com/count`. The
  playground page, the README, SECURITY.md and AGENTS.md now say so, where they said the page sends nothing; the site's
  main page has no counter. Tests hold the policy and every address the page names to those two besides its own, the
  script tag to its pin and its fixed path (no #, ? or inputs), the page to writing its inputs only after the #, and the
  main page to having no counter; the opt-in browser check sees the pinned script run and the address it would count for
  a link carrying inputs. Part of 0.6.5: it changes the website, not what an installed copy runs.
- The README's opening and the site's hero now lead with term sheets. First, work you can check: the calculator's
  option-pool shuffle, SAFEs and notes stacked into a priced round, and a priced round set beside a convertible note,
  each calculator call with the command line that prints the same result, which the skills ask every calculator answer
  to end with, in a Check it yourself part. Then the three term-sheet skills, `vc-term-sheet-review`,
  `vc-term-sheet-compare` and `vc-term-sheet-negotiation`, all in preview, and then the breadth from the raise to the
  sale: ownership, the cap table, the rest of a raise and `vc-acquisition-loi-review`. Where the opening speaks of
  accuracy it links both rounds of the model-vs-calculator eval and claims no gain: a model with no tools tied the pack
  on round 1's 28 figures and on round 2's 22. The banner, dark and light, now reads "Term sheets worked exactly, from
  the raise to the sale" over the trap round's effective pre-money, $10,058,823.53, in place of the investor test, and
  the site's description tags and share titles lead the same way; the share image keeps its picture, and its alt text
  says what the picture shows. `test_readme_opening.py` holds the opening, the hero, the share titles and the banners to
  that order, and every figure they show to what the trap's command prints. Part of 0.6.5: it changes the README and the
  website, not what an installed copy runs.
- The README's "See it read a real deck" section, after "See it review a deck": the AirBed&Breakfast reading exercise's
  recording, dark and light, where the deck comes from, slide 7's revenue chain checked ($212,000,000.00 against the
  slide's $200M, `mismatch`; the fee from its caption is $21.00 a trip) and the revenue check's command and rows.
  `test_airbnb_2008.py` now holds the section to the exercise's rules, as `test_deck_demo.py` holds "See it review a
  deck". Part of 0.6.5: it changes the README, not what an installed copy runs.
- Plugin version 0.6.4, the first release uploaded to PyPI. Five versions move to it together: the plugin's, the
  marketplace's, the `equity_calculator` package's (its `pyproject.toml` and its `__version__`), `server.json`'s and
  the one the plugin starts, so an installed copy starts the calculator's server from PyPI as
  `equity_calculator==0.6.4`, with the PyPI changes below. It also gives each raised flag's meaning in every MCP tool
  result, shows Carta's published founder-ownership figures beside a dilution result when asked, and adds a reading
  exercise on AirBed&Breakfast's early deck, each described below.
- The calculator is on [PyPI](https://pypi.org/project/equity_calculator/) as `equity_calculator`:
  `pip install equity_calculator` replaces the long GitHub address in every install line, and
  `uvx --python 3.12 equity_calculator@latest mcp` starts its MCP server with nothing installed first. The package page
  has its links, license and classifiers, and the files hold the package only, with no tests.
- A workflow, `.github/workflows/publish-pypi.yml`, that uploads the package when a GitHub release is published. It
  stops unless the release's tag is the package's version, runs the tests, checks what the built files hold, starts the
  server from the built wheel, and uploads with PyPI's Trusted Publishing, so the repository stores no token.
  CONTRIBUTING.md has the one-time setup.
- A CI check, "The plugin's server is on PyPI", that fails unless PyPI has the version the plugin starts, uploaded by a
  workflow of this repository's owner. A release's pull request fails it until the upload.
- `server.json`, the calculator's entry in the official MCP Registry, as `io.github.BwL1289/equity-calculator`, and the
  line in the package's README that the registry reads on PyPI to check the two belong together.
- `equity_calculator mcp`: the command's new `mcp` subcommand starts the calculator's MCP server over stdio, the same
  server `equity_calculator_mcp` starts, with the same `--output-dir` flag, so one command starts both the scenarios
  and the server. `equity_calculator --help` lists it; it prints no report and takes neither `--json` nor `--xlsx`. It
  loads the MCP SDK only when it runs, so a scenario never does. Tests check the listing, that it reaches the same
  entry point as `equity_calculator_mcp` (with a stand-in server, so nothing waits on stdin), and one real round trip
  over stdio through each command.
- Each calculator MCP tool now gives every flag its result raises with that flag's meaning. A result that raises a
  flag returns three texts: the JSON as before, then What each flag means, each code with the words the command line's
  report prints beside it, then Check it yourself. A result with no flag still returns two. The words are read from the
  report's own flag lines (`equity_calculator.layout.flag_meanings`), so there is no second table of meanings and the
  tool and the report cannot word a flag differently. The server's instructions ask an answer to quote those words by
  the flag's code and never to say a meaning could not be read. Tests take every code that the twelve scenarios with
  flags can raise, 165 in all, and check that the tool returns non-empty words for it equal to the printed report's
  line; that each tool's flag words are what its Check it yourself command prints; and that the live run's two calls
  below now give the pool flag's meaning, and two texts for the pool call.
- A live run of plugin 0.6.3 (Claude Code 2.1.337, 2026-12-07, $1.05) on a general calculator question: a $3,000,000
  seed at a $12,000,000 pre-money with a 10% pool made in the pre-money, asking what the founders own, the price per
  share and the effective pre-money. It loaded the `equity-calculator` skill, called `equity_deal_check` and
  `equity_pool`, and every figure was the calculator's and right (the founders 70%, $1.3125 a share, an effective
  pre-money of $10,500,000). It is the first recorded answer to end with the **Check it yourself** part: both exact
  commands at version 0.6.3 and a playground link for the deal check. It named the flag
  `pool_in_pre_money_lowers_price` by its code only and said it could not read the flag's wording, which the change
  above answers. Kept in no eval file: the question was written for this run, with no pass sentence before it.
- `examples/airbnb-2008/`: a reading exercise on the early pitch deck of AirBed&Breakfast, as Airbnb was first called,
  as a co-founder showed it in a public talk at MIT Startup Bootcamp on 24 September 2011. It reads the deck slide by
  slide for what a partner would have asked at the time, from the slides alone and with nothing from the company's
  later history. It quotes short excerpts only and lists every slide word it uses, each read in the slide photos
  Business Insider published on 27 September 2011. Slide 7's revenue chain is checked with `market_sizing`: 10.6M trips
  at the slide's $20 fee come to $212,000,000.00 against the slide's $200M, `mismatch`, with the flags
  `no_market_count` and `no_horizon_given`, and the fee worked from its own caption is $21.00 a trip. Two scripts hold
  the inputs; `examples/recording/airbnb_2008_demo.py` records the session to `assets/demo-airbnb-2008.cast` and renders
  it dark and light with `trap_demo.py`'s recorder and settings. The site's See it work section shows the recording as
  its fourth, and the README's Project structure links the exercise. A new test keeps every command, row and exact
  figure equal to what the calculator prints today, and every slide word quoted in the exercise, the scripts and the
  recording equal to one the exercise lists.
- `vc-dilution-scenarios` can set Carta's published founder-ownership figures beside the founder's own result when
  the founder asks how their ownership compares. A new `references/benchmarks.md` quotes, word for word with each
  page's link, one sentence at Series A, the two at Series B (AI and non-AI founding teams, always together) and one at
  Series C from Carta's Founder Ownership Report 2026, each confirmed on its page in a browser on 2026-12-07, and quotes
  no part of a sentence on its own. The skill shows a row only beside the calculator's founders' ownership after the
  round the founder names as that stage, on lines of its own after the side-by-side table, and never says when in the
  round Carta's figure is measured beyond what its sentence says; it never passes a benchmark figure into a tool call,
  never calls the founder's figure high, low, typical or normal against the row or says which is larger, and gives no
  benchmark for a stage or cohort the file has no row for. A sentence on the full report's page that names no stage is
  left out, and Carta's per-round percent-sold figures are not included: their page no longer exists. Tests pin each
  sentence and its page, keep every other figure out of the file and out of every tool call in the skill and its
  evals, and guard against judging a figure by the row, whether it is called normal or strong or said to exceed, trail
  or sit over the row, a median or a cohort of founders, in the text's own words or in a passage it quotes. A new eval,
  Company DW, asks "is my 30% after Series B normal?" on two paths through a Series B, and none of the percents the
  calculator prints for it equals a Carta figure, even rounded to that figure's places. The site's card for the
  skill and the README's row now say it can quote what Carta reports after a Series A, B or C.
- Plugin version 0.6.3 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the calculator's Check it yourself text and `--inputs` argument below, and the skill changes listed under
  Changed: every calculator skill's Check it yourself sentence and `vc-acquisition-loi-review`'s carve-out question.
- A **Check it yourself** part at the end of every answer that uses the calculator. In both published
  model-versus-calculator evals the pack's stored answers gave neither the calculator's command nor its report. Each MCP
  tool now returns a second text after its result: the calculator's version, the command line that prints the same
  result (the call's inputs given as one `--inputs` argument), what that command needs (`equity_calculator` on PATH, at
  that version or later, and the `pip install` line for it, since the plugin's server does not install the command) and,
  when the browser playground's form takes every input given (the deal check, a round, funding paths, term sheets and a
  founder split have a tab), a link that opens the tab with exactly those inputs. The link carries the same JSON after
  the tab's id (`#safes?inputs=...`), and the page fills the tab with it, every other field empty or at its default,
  never the tab's made-up example: typed over the example, 28 of the 39 calls in the evals and skills whose text links a
  tab kept fields the call left out and worked another case. A test runs the page's own code on every such call and
  checks the form prints the tool's report. `equity_calculator --version` prints the version, which `__version__` holds
  beside the other three. The calculator server's instructions ask for that part before anything else, inside the first
  2,048 characters older clients show (a test keeps the whole under 4,096), and every skill that calls the calculator
  carries the same sentence asking for it after its Close, adding no figure. The command line takes a scenario's MCP
  inputs as `--inputs JSON` in place of its flags, read the way the tool reads them, so it prints the tool's report and,
  with `--json`, the tool's own text; `equity_calculator.reproduce` writes that command, checked to read back to the
  same inputs digit for digit. This is a design, a calculator whose report can be quoted and run again: neither
  published eval measured it, and neither shows more accurate figures with the pack. The README and the site now say so,
  and say that in round 2 every figure fit a reading the answer named, each arm taking a reading other than the expected
  one on two conventions.
- Plugin version 0.6.2 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the skill changes listed under Changed: `vc-acquisition-loi-review`'s flags, assumptions and open asks after
  its first live run, and `vc-founder-split`'s quote of what a cliff means.
- A live run of the `vc-acquisition-loi-review` eval Company XD (Claude Code 2.1.337, 2026-12-07, plugin 0.6.0, $0.78),
  recorded whole in its eval: Pass, with shortfalls against the expected answer noted (read strictly, a Partial: its
  list of terms adds two explanations the founder never gave). The session loaded the skill
  with its first tool call and made the one expected call, every figure in the answer is the tool's or the founder's,
  it marked the exclusivity binding because the LOI says so, put the escrow convention to the lawyer, estimated nothing
  about the earn-out and did not say whether to sign. Short of the expected answer: no flags section and neither flag's
  code named, no assumption's source quoted, three asks its one call did not need, and an escrow said to be held back
  "usually" against the buyer's claims. The skill changes are listed under Changed.
- Round 2 of the model-alone versus model-with-the-calculator eval, `evals/model-vs-calculator/round-2/`, run once
  on 2026-12-07 for $6.85. It tied on everything it grades: in both arms all 22 figures fit a listed reading and every
  answer named the reading each figure rests on, all 11 conventions were named and all 4 input problems pointed out.
  Each arm took a reading other than the expected one on two conventions and said so; the pack cost about seven times
  as much ($5.69 against $0.79). The script's first grading counted 12 silent assumptions (4 for the model alone, 8
  with the pack); opened by eye, each answer stated its reading in wording the patterns missed, so the patterns and
  their tests changed and every answer was graded again, as the README lists. The eval: five questions on made-up
  companies written the way founders write, with the conventions left unsaid (a
  SAFE's cap with no pre-money or post-money label, a note's interest with no word on compounding, a 10% option pool
  without saying which options it counts, a valuation with no label, a burn with no basis), a pasted cap table whose
  total is a typo, raise slides whose figures disagree, and a SAFE, a note, a pool top-up and a 1x participating
  preference at a low sale. Other reasonable readings of each convention are worked out by the calculator, 41 readings
  in all. `grade.py` reuses round 1's grader and grades each of the 22 figures right, right under its stated convention,
  a silent assumption, wrong or missing, by whether the conventions the answer names pin its number down, records which
  input problems each answer points out, and lists every convention, input problem and doubtful figure to open by eye.
  A new test checks every reading against the calculator, that no prompt names a convention it leaves unsaid, that the
  calculator's own fixed wording names no reading but the one used, the grading rule, and that every file holding a
  distinctive figure of any reading is one a run with the pack is flagged for reading. Round 1's README links to it.
  A review then narrowed two patterns, each with tests in other words: a cap measured on the shares before the round
  together with the conversions, the post-money cap's base, no longer names pre-money caps, and words that leave the
  bank out, joined to the raise by "and", no longer name the bank plus the raise. Graded again, no verdict changed.
- Plugin version 0.6.1 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the `vc-founder-split` sources below and the skill changes listed under Changed: the acquisition hand-offs
  in `vc-term-sheet-compare`, `vc-term-sheet-negotiation` and `vc-claims-check`, and the `equity-calculator` skill's
  routing paragraph.
- A second live run of the `vc-dilution-scenarios` eval Company DR (Claude Code 2.1.337, 2026-12-06, plugin 0.5.0 with
  the skill as changed after the first run), recorded below the first: Partial. None of the three faults the skill was
  changed for came back: it names both flags in their words, gives no cause for the gap between the paths and runs no
  command on the saved result. One cell of its table gives the SAFE path today's ownership where the calculator gives no
  figure.
- `vc-founder-split` cites sources for what vesting, a cliff, credit for time served and a single or double trigger mean
  (Cooley GO, Clerky), and behind its 83(b) and IP assignment questions (26 CFR 1.83-2, IRS Form 15620, Cooley GO's
  glossary), each read on 2026-12-07 and quoted word for word. It still states no 83(b) filing period (it points to the
  form), no split benchmark and no schedule to use; every vesting term is the founders' own.
- Plugin version 0.6.0 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the new skill and the calculator's new scenario below, and the skill fixes from the 2026-12-06 live runs
  listed under Changed.
- `vc-acquisition-loi-review` (preview) and the calculator's nineteenth scenario, `acquisition_proceeds`: a founder
  reads an acquisition LOI term by term in plain words and sees what each holder group takes home (the founders, the
  other common, each preferred series and each option line) at close, with the escrow released, at the founder's own
  expected part of the earn-out and at most, under the escrow convention the charter states (the NVCA model charter's
  contingent consideration or withheld pro rata, never assumed). Each point re-applies the waterfall to everything paid
  by then, so a series can take its preference at close and convert later; option lines are cashed out at the spread
  with the strikes added back; the other convention's at-close figures and what a carve-out from the price costs each
  holder are shown beside them. When the founder does not know the escrow convention, the skill shows both, each
  labelled, and picks neither. Outstanding SAFEs and notes are refused, with the question for the company's lawyer;
  nothing estimates whether an earn-out will be earned, and nothing says whether to sign. The binding parts of the LOI
  are marked, and tax, stock in the price and the founder's own retention package go to their accountant and lawyer as
  questions. The `equity_acquisition_proceeds` MCP tool, the `acquisition_proceeds` command with its `--series` and
  `--option` flags, and its "Acquisition proceeds" workbook sheet come with it; the `equity-calculator` skill routes an
  acquisition LOI to the new skill, and `vc-term-sheet-review`, `vc-cap-table-check`, `vc-deal-math` and
  `vc-option-pool-plan` hand off to it, and it hands a customer's letter of intent to `vc-claims-check`. The
  repository's scope widens from getting a raise ready to reading an offer to buy the company.
- Live runs of the first eval of four newer skills (Claude Code 2.1.337, 2026-12-06), each recorded whole in its eval:
  `vc-dilution-scenarios` (Company DR, plugin 0.4.0) Partial, and read strictly a Fail; `vc-term-sheet-compare` (Company
  TC, plugin 0.4.0), `vc-founder-split` (Company FD, plugin 0.5.0; read strictly, a Partial) and
  `vc-term-sheet-negotiation` (Company NG, plugin 0.5.0; read strictly, a Partial) Pass, each with shortfalls noted.
  Every session loaded its skill with its first tool call and made the one expected call, and every figure in the four
  answers is the tool's or the founder's. Company DR named neither flag, left one flag's meaning out, and put the gap
  between the paths down mainly to the seed's pool, which the calculator does not bear out. The skill changes are listed
  under Changed.
- `glama.json` at the repository root, which names the repository's owner as its maintainer, so the owner can claim
  the calculator's MCP server on Glama's directory of MCP servers. A test checks that it parses and names the owner.
- Plugin version 0.5.1 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the `vc-term-sheet-review` change listed under Changed.
- A dated eval, `evals/model-vs-calculator/`, of the model alone against the model with this pack: five cap-table
  questions on made-up companies (an option-pool shuffle with post-money SAFEs, a SAFE and a note converting with a
  discount and interest, a 1x participating preference capped at 3x at a low exit, a stake through three rounds with
  new options, and a deck whose percent sold, founders' stake and runway disagree with its terms), each asked of
  claude-fable-5-2 once with no tools and once with the plugin, and 28 figures graded mechanically by `grade.py` against
  the calculator's exact values. The results, the run date, the model, Claude Code and plugin versions and the cost are
  in its README; a test checks the expected figures against the calculator, that the committed results are what the
  grader makes of the stored answers, and that every file in the checkout holding a distinctive expected figure (a
  coverage report, pytest's cache and the playground's tests included) is one a run with the pack is flagged for
  reading.
- A live run of the `vc-term-sheet-review` eval for Company AV on plugin 0.3.15 (Claude Code 2.1.337), recorded in its
  eval: Partial, one clause missed. It made the twelve calls, put the founders' 56.25% as a mismatch with the pool as
  the reason, passed `common_shares` 9,000,000 (the `existing_holders` figure), ran the capped class and the 1x
  non-participating baseline at every exit with no difference computed, launched the four lens subagents in one message
  with a refute verdict per objection, and said nothing about whether to sign. It missed by working out the founders'
  part of common's payout (common's per-share part times their shares, after a command to do it was refused) in two
  columns of its own, which took the place of common's payout under the baseline at three exits. Read strictly it is a
  Fail, as its file says: the not-modelled string is reworded in the plural, and common's payout under the baseline is
  shown only at one exit. The skill change it led to is listed under Changed.
- Two `vc-deal-math` evals, each with its recorded live run (Claude Code 2.1.337, plugin 0.3.14, 2026-12-06): Company
  HA, a priced round or a note asked through the `equity-calculator` skill (its opening line hands the comparison to
  `vc-deal-math`), which passed, with shortfalls noted; and Company HC, a SAFE offer weighed against a priced round
  (step 2 as worded in 0.3.14: no side-by-side tool, the SAFE on `equity_round`), which failed, as it worked out two
  tool inputs itself. Company HC tests step 2 as 0.3.14 worded it; 0.4.0 hands the same question to
  `vc-dilution-scenarios`, and its first paragraph says so. A third run, with only the `equity-calculator` skill
  installed, passed in part and is cited in the README, kept in no eval file. The Company DX record now names the runs
  that exercised the `equity-calculator` skill's opening line and its fallback copy of step 7's rules. A new test checks
  the SAFE-offer eval's two calls and that it never passes the SAFE to `equity_instrument_compare`.
- The README's "See it review a deck" section: a recording, dark and light, of the equity calculator checking a
  made-up seed deck (Company DV, `examples/deck-demo/company-dv-seed-deck.md`) with three planted problems. The deck
  says the founders keep 72% after the round; with the option pool topped up to 12% in the pre-money and two
  post-money SAFEs converting, `deal_check` gives 59.4954% (effective pre-money $7,850,081.92) and the verdict
  `mismatch`. Slide 12's "$650k ARR" against slide 8's $45,000 of monthly recurring revenue: `metrics_check` gives
  $540,000.00, `mismatch`. The third, a market sized only from an analyst figure and "just 1%", has no calculator
  check and is left to the review skills. The investors' 20%, the runway, the use of funds and the cap table come back
  `consistent`. One script per check is in `examples/deck-demo/`, each quoting the slides its inputs come from, with
  the folder's README as the answer key; `examples/recording/deck_demo.py` records the session to
  `assets/demo-deck.cast` and renders both GIFs with `trap_demo.py`'s recorder and settings. The website's "See it
  work" shows the same recording. A new test checks that each script's quotes are the deck's, that every command, row
  and exact figure the demo shows is what the scripts print today, and that the recording shows the rows each script
  prints today.
- A live run of `vc-deck-review` on the made-up Company DV deck (Claude Code 2.1.337, plugin 0.3.14, 2026-12-06),
  quoted, trimmed, in the "See it review a deck" section and in `examples/deck-demo/README.md`. Its ranked fix list put
  the three planted problems first: the founders' 72% against the calculator's 59.4954% and the "$650k ARR" against
  $540,000.00 a year from slide 8's monthly revenue, both from calculator calls, and the market sized only from the top
  down, with the count of clinics asked of the founder rather than looked up. One sentence of its first fix, cut from
  the quote, was wrong: it suggested a post-round table that left out the granted options, so its rows do not add up
  to 100%.
- A browser playground on the website (`docs/playground/`): the real calculator running in the page with Pyodide
  314.0.8, no install and no API key, and nothing typed sent anywhere. Five tabs, each prefilled with a made-up example:
  "Catch the trap", the seed round of `examples/option-pool-shuffle.sh` (`deal_check`); "SAFEs in a priced round", the
  package README's two-SAFE round (`round`); "Funding paths side by side", its Company DP paths (`dilution_paths`);
  "Term sheets side by side", its Company TA sheets (`term_sheet_compare`); and "Splitting founder stock", its Company
  FA split, without the founder who leaves (`founder_split`). Every field is editable, paths, rounds, sheets, founders,
  SAFEs and notes can be added and removed, the report prints as the command prints it, and "Copy result as image" makes
  a PNG card of the run's inputs and the calculator's figures, ending with the pack's name and the site's address (off
  while the form differs from the last run). Every Pyodide file is pinned with a Subresource Integrity hash; a browser
  that does not check import-map hashes (older than Chrome or Edge 127, Firefox 138 or Safari 18) is told so and
  downloads nothing, as does any browser when the page cannot first fetch that check's own file as JavaScript or cannot
  import a second module, pinned to its own hash, beside it, but for one rare case SECURITY.md describes; and the page's
  Content-Security-Policy allows only its own files and that CDN folder. The page runs a copy of the package,
  `docs/playground/equity_calculator.zip`, which `scripts/build_playground_bundle.py` rebuilds from src;
  `scripts/test_playground.py` fails when the copy differs from src, when the page's entry imports openpyxl or the MCP
  SDK, when a field or choice is not its model's, or when a tab prints anything but what its command prints.
  `scripts/playground_browser_check.py` checks the page in a real browser (opt-in: Playwright).
- Plugin version 0.5.0 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the two new skills and the calculator's new scenario below.
- `vc-term-sheet-negotiation` (preview): founders work the counter they choose to a term sheet beside the sheet as
  offered on the calculator (`term_sheet_compare`, with `deal_check` checking each ownership percent their draft
  states), with the control terms quoted side by side, a partner's read that tests only whether their numbers and
  reasons hold, and the counter email or call script in their own words. It never proposes a term, a figure or a
  trade, or says what to accept. `vc-term-sheet-review`, `vc-term-sheet-compare`, `vc-option-pool-plan` and
  `vc-deal-math` hand off to it; `vc-term-sheet-compare`'s hand-off and its Limits line pointing a counter to it are
  back, now that the skill is in the pack.
- `vc-founder-split` (preview) and the calculator's eighteenth scenario, `founder_split`: co-founders split their
  founder stock from their own percents, points or share counts, and see each founder's whole shares (by largest
  remainder, ties to the founder listed first), their share of the founder stock and of the fully diluted shares with
  the option-pool reserve, vesting at a month on each founder's own terms (no term ever filled in), and what returns to
  the company if one of them leaves, with the percents after it held and cancelled, neither called the result. The
  equal split sits beside it as an arithmetic baseline, never a recommendation; no factor is scored and no split is
  called fair, and Paul Graham's equity equation weighs a co-founder's stake through `equity_employee` on the founders'
  own estimate. A departed founder's double trigger at or after a sale needs the founders' answer on whether that
  departure counts, never assumed. The skill cites Paul Graham's "The Equity Equation" and Sam Altman's "Employee
  Equity" under its Sources, and puts 83(b) timing and IP assignment to the founders' lawyer or accountant as
  questions. The `equity_founder_split` MCP tool, the `founder_split` command with its `--founder` flag, and its
  "Founder split" workbook sheet come with it; the `equity-calculator` skill routes a split of founder stock to the new
  skill, and `vc-cap-table-check`, `vc-option-pool-plan`, `vc-deal-math` and `vc-term-sheet-review` hand off to it.
- Plugin version 0.4.0 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the two new skills and the calculator's two new scenarios below.
- `vc-term-sheet-compare` (preview) and the calculator's seventeenth scenario, `term_sheet_compare`: a founder holding
  two to four priced term sheets sees them side by side on their own cap table, in their own order and never ranked:
  the price per share, the effective pre-money after the option-pool shuffle and the SAFE and note conversions, who
  owns what after the round and who gets what at each exit they name, every preference honoured. A difference column
  appears only against a sheet the founder names as the reference, sheets that raise different amounts are flagged as
  not like for like, and who is paid as common at a sale (the unissued pool, granted options) is asked, never assumed.
  A sheet's stated price per share is checked at its own places. Control terms are quoted from each sheet, never
  scored, and the skill ends with questions for the founder's lawyer and never says which sheet to sign. The
  `equity_term_sheet_compare` MCP tool, the `term_sheet_compare` command with its `--sheet` flag, and its "Term sheets"
  workbook sheet come with it; the `equity-calculator` skill sends two to four term sheets to the new skill from its
  description and its first paragraph, and `vc-term-sheet-review`, `vc-option-pool-plan`, `vc-deal-math` and
  `vc-dilution-scenarios` hand off to it, all but `vc-deal-math` from their descriptions as well. The new skill's
  description sends whole funding paths (later rounds, SAFEs, timing) to `vc-dilution-scenarios`.
- `vc-dilution-scenarios` (preview) and the calculator's sixteenth scenario, `dilution_paths`: a founder sets up to
  four funding paths side by side from their own cap table (a seed then a Series A, one bigger round, a SAFE now that
  converts at the A, a SAFE alone) and sees the cash each raises, their ownership after every priced round and every
  holder's take-home at each exit through the preference waterfall, including a sale the preferences take whole. A
  SAFE or note no priced round converts is "not computed: set at the next priced round", every exit is shown as if it
  happens, and it never picks a path. The `equity_dilution_paths` MCP tool, the `dilution_paths` command and its
  workbook sheet come with it; the `equity-calculator` skill routes funding paths to the new skill from its
  description and its first paragraph, and six skills (`vc-round-sizing`, `vc-deal-math`, `vc-cap-table-check`,
  `vc-term-sheet-review`, `vc-option-pool-plan`, `vc-term-sheet-compare`) hand off to it. Its description and
  `vc-round-sizing`'s each send the other's question on: runway and raise now or wait to `vc-round-sizing`, ownership
  and take-home across paths to each exit to the new skill. It also sends a priced round weighed against a convertible
  note to `vc-deal-math`, whose description sends a SAFE weighed against a priced round here, and two to four sheets
  for one round to `vc-term-sheet-compare`. A call that leaves `pool_at_exit` out is read as
  `as_common` and the result says it was not given; a round's pool timing left out is read as pre_money and marked not
  given, and a round with no pool says "no pool" there instead.
- Plugin version 0.3.15 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the `vc-term-sheet-review` step 4 change for a capped class's baseline run, listed under Changed.
- A sixth eval for `vc-term-sheet-review`, Company AV (made up; its live run is listed above): capped participation that
  stops at its cap at a $70M exit and converts at $120M, an option pool topped up in the pre-money over granted options
  the founder counts as exercised (so common comes from the `existing_holders` row and common's payout is not the
  founders' alone), and a low exit between the preference and the post-money, with twelve calculator calls.
- Plugin version 0.3.14 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the calculator's new `holder_groups` module, listed under Changed; no result it gives changes.
- Plugin version 0.3.13 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the `vc-deal-math` step 7 and "Answering" rewording and the flag meanings the `equity-calculator` skill now
  carries, listed under Changed. The Company DX eval's record names 0.3.13 for them.
- Plugin version 0.3.12 (the plugin's, the marketplace's and the `equity_calculator` package's), for the README change
  listed under Changed; nothing an installed copy runs changed.
- Install commands in the README's first ten lines, where skill indexes look for them:
  `npx -y skills add BwL1289/ai-vc-skills` for the skills in any agent, `claude mcp add` for the calculator's MCP server
  in Claude Code, and the plugin's two terminal commands. The server line runs `uvx --python 3.12`: with no `--python`,
  uv chose the server's Python by its usual discovery, and where that found 3.11 it stopped with "No solution found"
  (the package needs 3.12). The README's Install section and docs/install.md (a section for the skills installer, the
  plugin's terminal commands) give the same commands. The website's install panels add the skills installer's command
  and the plugin's terminal commands; its server for other clients is still the pip install.
- A live re-run of the `vc-deal-math` eval for Company DX on plugin 0.3.9 (Claude Code 2.1.331), recorded in its eval in
  place of the run on plugin 0.3.7, which the file now describes beside the 0.3.5 run: Pass, with shortfalls against the
  expected answer noted. Its session loaded `vc-deal-math` with its first tool call and never loaded the
  `equity-calculator` skill, the first of the eval's four runs to do so, so the hand-off fix listed under Changed fired;
  the calculator skill's new opening line and fallback copy, never loaded, were not exercised. It made the one
  `instrument_compare` call with no next round, said so in words, set B - A beside every group's ownership and every
  sale row, gave no figure of its own and chose no option. Though step 7 now reached it, it did not lead with the
  summary or relay the flags in step 7's words, as step 7 asks, or say which assumptions are `unverified`, as the
  skill's "Answering" section asks, and it named no flag by its code; no skill text changed with this recording; the
  changes made after it are listed under Changed.
- Plugin version 0.3.11 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the plugin's new server command, listed under Changed.
- Plugin version 0.3.10 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the two skill fixes made after the 0.3.9 recording, listed under Changed: the `equity-calculator` skill's
  fallback for a flag's meaning and the `vc-deal-math` rule for a SAFE weighed against a priced round. The recording
  keeps naming 0.3.9, the text its run loaded.
- The README's "See it catch a trap" section: a recording, dark and light, of the equity calculator's `deal_check` on a
  made-up seed round ($3M at a $12M pre-money, the option pool topped up to 10% in the pre-money, two post-money SAFEs
  converting) whose deck says the round sells 20% and the founders keep 68%: the 20% is `consistent`, and the
  calculator gives the founders 60.0000%, a difference of -8.0000%, with the verdict `mismatch` and the flags
  `pool_in_pre_money_lowers_price` and `conversions_bought_by_pre_money`. The inputs are in
  `examples/option-pool-shuffle.sh`; `examples/recording/trap_demo.py` records the session to `assets/demo-trap.cast`
  and renders both GIFs from it. A new test checks that the example file runs the README's command, that every line the
  README shows, and every figure it quotes to the cent or to four places, is in what it prints, and that the recorded
  session shows the example file and the report rows as they are today.
- Plugin version 0.3.9 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the `vc-deal-math` hand-off fix listed under Changed.
- A live re-run of the `vc-deal-math` eval for Company DX on plugin 0.3.7 (Claude Code 2.1.331), recorded in its eval in
  place of the run on plugin 0.3.5, which the file now describes: Pass, with shortfalls against the expected answer
  noted. Its session again loaded the `equity-calculator` skill, never `vc-deal-math`, and answered from that skill's
  own copy of step 7's rules: the mode said in words, B - A beside the founders' and the investors' ownership and every
  sale row, no figure of its own and no option chosen. It did not lead with the summary, name the flags by their codes
  or mark the assumptions `unverified`, as the `equity-calculator` skill's own steps ask. The hand-off to `vc-deal-math`
  has fired in neither recorded run; no skill text changed with this recording.
- Plugin version 0.3.8 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the `runway_plan` report fix and the `vc-partner-meeting` "Draft taken" label, listed under Changed.
- Plugin version 0.3.7 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the `vc-partner-meeting` fixes from its first live drill, listed under Changed.
- Live runs of four more evals on plugin 0.3.5 (Claude Code 2.1.331), each recorded in its eval with an excerpt and a
  verdict under the README's rule: `vc-positioning` (Company BK), `vc-metrics-readiness` (Company DL) and
  `vc-cap-table-check` (Company CQ) passed, each with shortfalls against its expected answer noted, and `vc-deal-math`
  (Company DX) failed, with three clauses met only in part: its session loaded the `equity-calculator` skill, never
  `vc-deal-math`, so step 7's rules never reached it. These are the first recorded live runs of `vc-cap-table-check`
  and `vc-deal-math`. Earlier runs of the same four evals that day, on plugin 0.3.2, are not recorded.
- Plugin version 0.3.6 (the plugin's, the marketplace's and the `equity_calculator` package's), so an installed copy
  picks up the skill fixes from those runs, listed under Changed.
- Plugin version 0.3.5, and the `equity_calculator` package now carries the plugin's version (it had stayed at 0.1.0):
  the plugin starts the calculator's server with `uvx` from the package's folder, and uv kept serving its cached build
  of that folder until the package's `pyproject.toml` changed, so live runs, which loaded the plugin from one clone
  pulled in place, met an old server with 8 of today's 15 tools, the seven from `equity_runway_plan` to
  `equity_cap_table_check` missing (a plugin installed from the marketplace gets a new folder with each version, and so
  a new build). A test now fails when the package's, the plugin's and the marketplace's versions differ, and
  CONTRIBUTING.md has a Releasing section that says every release bumps all three. The package's `[tool.uv]` cache keys
  name `pyproject.toml` and `src/**/*.py`, so an edited or added module rebuilds the server between releases too; both
  cures were checked on uv 0.11.16 with a private cache, each on its own (a source-only edit kept the old build without
  them).
- `vc-deal-math`, `vc-round-sizing`, `vc-market-sizing`, `vc-positioning`, `vc-investor-memo`, `vc-taste-check`,
  `vc-diligence-questions` and `vc-partner-meeting` are out of preview: each was run on a real deck, and the deck's
  founder agreed with its output; plugin version 0.3.4.
- Live runs of five of the six skills added on 2026-11-24 (Claude Code 2.1.331), one eval each, each recorded in its
  eval with a trimmed excerpt and a verdict under the README's rule: `vc-competitive-landscape` (Company CM),
  `vc-option-pool-plan` (Company CP), `vc-pass-debrief` (Company CQ) and `vc-intro-email` (Company CU) passed, each
  with a shortfall against its expected answer noted, and `vc-raise-plan` (Company RA) passed in part. The
  raise-plan and option-pool-plan runs are second attempts: the first of each reached an out-of-date build of the
  calculator's server that lacked its tool, and is not graded. No live run of `vc-cap-table-check` is recorded yet.
- Plugin version 0.3.3, so an installed copy picks up the skill fixes from those runs, listed under Changed.
- The calculator's fifteenth scenario, `cap_table_check` (MCP tool `equity_cap_table_check`, a command and a
  `Cap table check` workbook sheet): a founder's cap table by class and holder line added up to the fully diluted
  shares, each class's and holder's exact percent set beside the percent the table states (rounding-aware, as in
  `deal_check`), each percent column against 100%, issued against authorised shares, the SAFEs and notes outstanding,
  and the departed holders' share. A class that gives both its shares and holder lines says whether the lines are
  every holder of it (`holder_lines`), never assumed. On the founder's own next round it previews the conversions
  through `round`, and on their planned rounds it follows the founders through `dilution`, from their share after
  that preview when there is one. It never rules on legal validity: its flags name the questions for the company's
  lawyer. The new `vc-cap-table-check` skill (preview, four evals) runs it.
- `metrics_check` (MCP tool `equity_metrics_check`) now works LTV on contribution margin (ARPA × the period's units ×
  margin / the churn the founder names, the gross margin flagged when no contribution margin is given, a churn at or
  below zero refused), LTV/CAC on blended CAC, the Rule of 40 from the founder's own growth and margin percents with the
  margin's basis named, and the magic number on revenue (4 × the quarter's change / the prior quarter's sales and
  marketing spend) or on ARR, and checks a deck's stated figures for each; seven new flags name an LTV on gross margin,
  a contribution margin above the gross margin, a stated LTV on revenue alone or on gross margin, an unnamed Rule of 40
  margin, a stated Rule of 40 on gross margin and a stated magic number without its 4. No benchmark is set for any of
  them. `vc-metrics-readiness` (and the skills that quoted LTV as unchecked) now send these to the tool, with a Company
  DL eval (unrecorded).
- `instrument_compare` runs with no next round, for a founder who hopes today's raise is the only one (mode
  `no_next_round`, flag `no_next_round_given`, in place of the refusal): ownership today with the note unconverted,
  what the note owes at each month named, the note at its maturity (the repayment, and a conversion only at a valuation
  or price the founder gives), and each exit as a sale before any priced round, option A through the waterfall and
  option B on the note's own change-of-control term (a multiple of its principal, or conversion at its cap). A sale
  with no such term, or with existing SAFEs or notes outstanding, gives option B as not worked with the reason; an
  uncapped note works in both modes. The mode flags a cap that sets no price there (`cap_unused_without_round`) and a
  note converted at its cap that a sale pays less than it owes (`note_paid_below_owed_at_sale`). `vc-deal-math` step 7
  asks for those terms and a Company DX eval runs the mode.
- Plugin version 0.3.2, so an installed copy picks up the fixes a real deck run's feedback asked for: the phased
  runway, the instrument comparison's summary, the market-sizing paths, lean mode without a subagent tool, and the
  per-skill rules listed under Changed.
- Plugin version 0.3.1, so an installed copy picks up the `vc-cap-table-check` skill, the calculator's fifteenth
  scenario, the new metrics in `metrics_check` and the no-next-round mode of `instrument_compare`; the README, the
  website, the plugin and marketplace descriptions and AGENTS.md list them, `vc-cap-table-check` hands the pool to the
  now-built `vc-option-pool-plan`, and the README's roadmap adds `vc-retention-cohorts` (planned: retention by customer
  cohort and where the curve flattens, with the deck's retention claims checked).
- Plugin version 0.3.0, so an installed copy picks up the five new skills and the calculator's two new scenarios;
  the README, the website, the plugin and marketplace descriptions and AGENTS.md list them, and the existing skills
  hand the topics they own to them.
- The calculator's thirteenth scenario, `pool_plan` (MCP tool `equity_pool_plan`, a command and a `Pool plan` workbook
  sheet): the option pool a founder's hiring plan needs until the next round beside the pool a term sheet asks for,
  both created in the pre-money and worked by the option-pool shuffle's own code, with the price per share, the
  effective pre-money, who owns what and the pool left ungranted at the next round side by side and requested - plan
  for each. Grants come in shares or as percents of the post-round shares, never a mix; it never picks a pool.
- The calculator's fourteenth scenario, `raise_pipeline` (MCP tool `equity_raise_pipeline`, a command and a
  `Raise pipeline` workbook sheet): what is left of a round after the lead's cheque, the firm commitments and pro rata
  (soft commitments shown, never counted), the term sheets the founder's funnel is expected to give on the founder's
  own stage rates (a benchmark rate only with its source, and flagged), the targets needed, and the start-raising month
  from the runway plan's own row. It flags a lead cheque, pro rata or a funnel left out, and names no investor.
- The `vc-competitive-landscape` skill, in preview: a founder builds the competition map and slide before a VC builds
  one about them. The competitors the founder names, each fact with its source, are placed at four levels (direct,
  indirect, adjacent, and substitutes, doing nothing included); three to five axes come with 1-to-5 anchors stated up
  front and the founder places every company; it writes the substitutes story, a why-customers-pick-us line per
  competitor and the answer to "what if the big platform builds this?", drafts the slide as a table and a 2x2, and
  runs an adversarial review with a refute pass. It looks nothing up. Four evals are in
  `evals/vc-competitive-landscape/`.
- The `vc-raise-plan` skill, in preview: a founder plans the raise from their own investor list. It tiers the list by
  the founder's own criteria, each attribute with its source or marked unverified, batches first meetings so they land
  within a few weeks of each other, dates the plan from the start-raising month and keeps a tracker table, with the
  room left, the expected term sheets and the targets needed from `equity_raise_pipeline`. It never looks anyone up,
  never names a firm as a fit and sends nothing. Four evals are in `evals/vc-raise-plan/`.
- The `vc-intro-email` skill, in preview: a founder drafts the emails that open investor conversations from their own
  material: a forwardable intro blurb with a note asking the connector for the intro, a cold email and two follow-ups,
  each short with one ask and every figure quoted as the founder gave it. A reader pass flags hype words, claims with
  no source and figures that disagree, and hands them to `vc-claims-check`. It looks nobody up and sends nothing. Four
  evals are in `evals/vc-intro-email/`.
- The `vc-pass-debrief` skill, in preview: a founder learns from the passes VCs send. Each pass is quoted word for word
  and grouped by the reason given, common readings of each phrase are labelled unverified (never what the investor
  meant), each reason maps to its fix or the skill that works on it, every come-back-when condition sits beside the
  founder's own figure, and a short reply per pass keeps the door open and asks for at most one referral. It sends
  nothing and keeps no list. Four evals are in `evals/vc-pass-debrief/`.
- The `vc-option-pool-plan` skill, in preview: a founder sizes the pool their own hiring plan needs until the next
  round and sets it beside the pool a term sheet asks for, both ways on `equity_pool_plan`: the price per share, the
  effective pre-money, the founders' ownership and the pool left at the next round, with one evidence line for the
  pool conversation built only from the founder's plan. It never says which pool to accept. Four evals are in
  `evals/vc-option-pool-plan/`.
- `vc-positioning` asks "what's contrarian?": a twelfth dimension, Contrarian insight (a belief most investors would
  reject today, who disagrees and why, and the founder's evidence), and a lens named by its test, Is it really
  contrarian?, which attacks a consensus view dressed up as an insight, a belief with no evidence, and one the business
  does not depend on. A founder with no such belief is asked once, with two prompts, and never given one; the answer
  gains a Contrarian insight block with at most two rewrites from the founder's own material; a Company BK eval
  (unrecorded) checks that a consensus claim is caught.
- `vc-deck-review` is out of preview after its first run on a real deck, whose founder adopted most of its fix list;
  plugin version 0.2.7.
- A `vc-deal-math` eval (Company BW, unrecorded) for a SAFE raise whose planned rise has its start month but no
  monthly spend, marked "not checked: waiting for [the planned monthly spend from that month]". It and the Company BV
  eval also expect the `equity_round` offer for the SAFE's ownership while the runway waits.
- Plugin version 0.2.6: every printed figure now rounds half away from zero (12.125 prints 12.13, -12.125 prints
  -12.13), the rule the rounding test of a deck's stated figure uses, so a deck that copies the report's figure holds;
  a note's interest keeps its own half-even rounding to the cent. The shared SAFE runway sentence also holds a planned
  change that has its start month but no amount, marking the runway line "not checked: waiting for [the planned monthly
  spend from that month]"; `vc-claims-check` names that held runway, and one held for its month, Needs a source; a
  `vc-deal-math` eval (Company BV) checks the month hold; and `vc-metrics-readiness` says what stays out of its tool.
- Plugin version 0.2.5: the priced-round-or-note comparison reaches installed copies, and `vc-deal-math` now triggers on "should we raise a priced round or a note".
- The calculator's twelfth scenario, `instrument_compare` (MCP tool `equity_instrument_compare`, a command and a
  `Priced vs note` workbook sheet): a founder choosing between a priced round now and a convertible note now gives
  both sets of terms, the next round (up to four alternatives for it, each worked from today) and the exits, and gets
  ownership by holder group after today and after each next round, and each group's payout at each exit, option A beside option B with B - A, worked through the
  round and waterfall code with every series' preference honoured. It never picks one; no next round is refused
  (`no_next_round_given`). The `vc-deal-math` skill routes that question to it (a new step 7 and a Company BU eval),
  and the `equity-calculator` skill lists it.
- Plugin version 0.2.1, so an installed copy picks up the rounding rule in the deal and metrics checks.
- The website shows the two demo recordings (Claude Code calling the calculator's MCP tool, and the calculator in a
  terminal) in a "See it work" section; the plugin's version is now 0.2.0, so an installed copy updates to the fifteen
  skills.
- The repository is now **AI VC skills**, a Claude Code plugin marketplace with one plugin, `ai-vc-skills`
  (`/plugin marketplace add BwL1289/ai-vc-skills`, then `/plugin install ai-vc-skills@ai-vc-skills`). The plugin
  carries every skill in `skills/` and starts the equity calculator's MCP server with `uvx`.
- Skills moved to a top-level `skills/` folder; `template/SKILL.md` starts a new one, and
  `scripts/validate_skills.py` checks them in CI.
- AGENTS.md, CONTRIBUTING.md, SECURITY.md, an install guide per client in `docs/`, issue templates and a CI workflow.
- The `vc-deal-math` skill, in preview: a founder checks their own fundraising ask before a VC does (valuation,
  ownership after the round with SAFEs, notes and the pool counted, effective pre-money, runway, use of funds). It
  runs on the calculator's new `deal_check` scenario, also an MCP tool (`equity_deal_check`), a command and a
  workbook sheet, which returns each stated figure as consistent or a mismatch and flags what a VC is likely to ask.
  A holder group can be given as a share count and the unissued pool as a percent of the fully diluted shares, so
  no one divides by hand. It works the new money as a priced round; a raise on a SAFE goes to `round`. Results gain
  a `months` unit.
- The `vc-positioning` skill, in preview: a founder tightens the messaging and positioning of a raise before going
  out to VCs. It checks the one-liner, narrative, ask and metrics against public frameworks, flags phrases that cost
  credibility, and runs an adversarial review: independent skeptical lenses list the strongest reasons a VC would pass,
  each quoting the founder's own line, and a refute pass drops every objection the founder's material already answers.
  It returns the surviving objections with rewrites, a tightened narrative, a say-and-avoid list and a script for a
  prep session with an existing investor. The ask's figures go to `equity_deal_check`; it invents no traction. Four
  evals are in `evals/vc-positioning/`.
- The `vc-claims-check` skill, in preview: a founder checks every quantitative or verifiable claim in their deck,
  one-pager and narrative before a VC does. Each claim is listed with where it appears and its class (figure, market
  size, customer or partner, team credential, competition, technology claim), checked for evidence the founder can
  show, for agreement across the materials (compared as stated, never converted) and for patterns a VC discounts, and
  returned as supported, needs a source, contradicted or will be discounted, with the fix. Deal terms go to
  `equity_deal_check`, one call per document's version of the ask. A short adversarial review has a skeptic pick the
  claims a partner is likely to check first, and a refute pass keeps an attack only when the founder's material
  grounds it. `vc-positioning` now points to it. Three evals are in `evals/vc-claims-check/`.
- New logo: a chess knight whose head is cut into cap-table slices.
- A one-page website for the skills, served by GitHub Pages from `docs/` at
  [bwl1289.github.io/ai-vc-skills](https://bwl1289.github.io/ai-vc-skills/): install lines, a card per skill, real
  calculator output for the two calculator skills and eval excerpts for two of the reviews, light and dark themes.
- The `vc-deck-review` skill, in preview: a founder reviews their own pitch deck the way a partner reads it. Each
  slide is mapped to ten dimensions (problem, solution, why now, market, product, traction, business model,
  competition, team, the ask and use of funds), each marked present, missing or contradicted from the deck's own
  lines with one fix; first- and last-slide rules; competition at four levels, platform risk and doing nothing
  included. Claims go through the vc-claims-check steps and the ask to `equity_deal_check` (a SAFE raise to
  `equity_round`). An adversarial review turns the surviving objections into a ranked fix list, and the answer says
  which kind of investor the story fits by stage and type. No score and no named firms. `vc-positioning` now points to
  it. Four evals are in `evals/vc-deck-review/`.
- The `vc-partner-meeting` skill, in preview: a founder rehearses a VC partner meeting. It picks question lenses by
  stage (pre-seed, seed, Series A, later) and by the partner's background (operator, finance, product, network, sector
  thesis), frameworks and never named people or firms, and runs an adversarial review: the lenses attack the founder's
  own lines, and a refute pass moves every question the material already answers to a quick-rehearsal list. It drills
  the questions that remain, live or in one message, preps what a partner checks around the meeting (who else is in the
  round, insiders, who has passed, references, no raise), and debriefs each weak answer with a stronger one built only
  from the founder's material, plus what a yes would need. It moderates and never plays an investor: no pass or invest
  verdict and no score. The ask's figures go to the calculator (`equity_deal_check`, or `equity_round` for a SAFE or
  note). A question bank by category sits in
  `skills/vc-partner-meeting/references/`. `vc-positioning` now hands off to the new skill. Four evals are in
  `evals/vc-partner-meeting/`.
- The `vc-taste-check` skill, in preview: a founder lists their key product, brand and scope decisions, including what
  they said no to and why. Each decision is checked for clarity, usefulness and trust and flagged when it reads as
  generic, AI-sounding, copied or taste-washed (polish over generic work). The same two-stage adversarial review as
  `vc-positioning`, with lenses for scope discipline, distinctiveness, coherence of product, brand and story, customer
  trust, and timing and angle, keeps only objections the founder's material does not answer. Surviving decisions become
  why-we-built-it-this-way lines, with which to show in the deck (at most three) and which to keep for the meeting. It
  invents no decisions, scores no taste and calls no calculator tool. `vc-positioning` now points to it. Four evals are
  in `evals/vc-taste-check/`.
- The `vc-diligence-questions` skill, in preview: a founder prepares for a fund's due diligence after the first
  meeting. One lens per area (team, market, product, traction and metrics, financials and cap table, legal) attacks the
  founder's own lines, and a refute pass drops every question the material or a document on the founder's list already
  answers. The questions that remain are ranked in three tiers (stops the process, slows it, minor), each with a draft
  answer built only from the founder's material and its gaps as bracketed asks. An area prep list and a data-room
  checklist scaled to the stage follow, each document marked Contradicted, Missing or Ready. The questions come from
  `vc-partner-meeting`'s question bank, read in place and never copied (a test ties the two); the skill's own legal and
  cap-table questions and the checklist sit in `skills/vc-diligence-questions/references/data-room.md`. The cap table
  goes to `equity_deal_check` (`equity_round` for a SAFE or note raise), runway with no raise or on a SAFE or note
  raise to `equity_runway_plan`, and the cap table's own sums are quoted, not computed. No score, no investor voice, no
  legal opinion, and no invented or backdated document. `vc-positioning` and `vc-partner-meeting` now point to it. Five
  evals are in `evals/vc-diligence-questions/`.
- The calculator's `runway_plan` scenario, also an MCP tool (`equity_runway_plan`), a command and a workbook sheet:
  how long each raise lasts on a founder's phased plan, a downside and a lean case, with a no-raise row (and its
  stated runway checked), milestones with time to raise the next round, the smallest raise per milestone and landing
  month, and raises that land later. Cash only; the use-of-funds check moved to a helper both scenarios share.
- The `vc-round-sizing` skill, in preview: a founder sizes their own raise on their own plan. One `equity_runway_plan`
  call works how long each amount lasts on plan, in a downside and with no raise, which milestone month its cash reaches
  with time to raise the next round, the smallest raise that gets there, and raise-now against wait side by side;
  ownership per option comes from `equity_deal_check`, `equity_round` and `equity_dilution`. A skeptic attacks the round
  story and a refute pass keeps only what the founder's material grounds. Benchmarks reach the answer only through the
  calculator's own assumption rows. It invents no burn, growth or valuation and gives no recommendation.
  `vc-positioning` now points to it. Four evals are in `evals/vc-round-sizing/`.
- The `vc-term-sheet-review` skill, in preview: a founder reads a term sheet they were offered before the call with
  their lawyer. Each term is quoted, explained in plain words and marked against one cited baseline, Y Combinator's
  standard and clean Series A term sheet, as Matches, Differs, Not in the baseline or Missing, with its source. The
  round runs on `equity_deal_check` and `equity_pool` (the pool's timing and the whole share counts), the exits on
  `equity_waterfall` at values the sheet, the tool or the founder gives, low ones included, beside a 1x
  non-participating baseline when the preference differs; a later round goes to `equity_dilution` and founder vesting
  to `equity_vesting` on request. Terms no tool models (cumulative dividends, anti-dilution, redemption, pay-to-play,
  warrants) are quoted as not modelled. Lenses for the next round's lead, an acquirer, the team and control attack
  the sheet, a refute pass drops what the sheet answers, and the survivors become questions for the lawyer. It never
  says whether to sign and quotes no survey percentages. `vc-positioning`, `vc-deck-review` and `vc-deal-math` now
  point to it. Six evals are in `evals/vc-term-sheet-review/`.
- The `vc-current-investor-update` skill, in preview: a founder drafts or reviews the monthly or quarterly update to
  their current investors in one fixed shape (summary, the same metrics with the same definitions, highlights,
  lowlights, asks, cash and runway, next period, definitions). Every metric and every promise in the last update is tied
  out as stated with fixed status words (Same, Restated, Different form, Changed definition, Dropped, New), never
  recomputed; the runway claim goes to `equity_runway_plan` with no raise and no milestone, and a claim stated as a
  floor ("30+ months") is judged by the printed runway rather than the tool's two-sided verdict. A reader pass has four
  lenses (spin, missing bad news, definitions, tie-out) attack the draft (in review mode, the founder's draft as given)
  and a refute pass drop what the founder's own material answers; the rest becomes a ranked fix list that revises the
  draft. It keeps every lowlight the founder gives and writes no version for people who are not yet investors.
  `vc-positioning` now points to it. Five evals are in `evals/vc-current-investor-update/`.
- The calculator's `metrics_check` scenario, also an MCP tool (`equity_metrics_check`), a command and a workbook
  sheet: a founder's ARR, net and gross revenue retention, churn (logo, gross and net revenue), CAC, CAC payback and
  burn multiple worked exactly from their parts over one period, each figure the document states returned as
  consistent or a mismatch, with flags naming the likely cause (a run-rate called ARR, new customers in net
  retention, payback on revenue rather than gross margin, a multiple on new rather than net new ARR) and three
  benchmark questions. Its definitions and benchmarks quote a16z, Bessemer, David Sacks and David Skok.
- The `vc-metrics-readiness` skill, in preview: a founder checks their traction metrics before a VC does. Each metric
  in the deck, model and investor update is listed word for word with where it appears, its definition named (ARR or
  a run-rate, gross or net revenue retention, logo or revenue churn, blended or paid CAC, CAC payback on gross margin,
  a burn multiple on net new ARR) and its agreement across the documents checked as stated. Every ratio comes from
  `equity_metrics_check`, one call per document's version of the figures; growth rates and LTV are quoted, not
  computed. Five lenses make the definitional attacks a partner makes, a refute pass drops what the founder's material
  answers, and the survivors become a ranked fix list, with the calculator's mismatches first. It lists which metrics
  a fund at the founder's stage usually expects, never what values, and gives no score and no ready-or-not verdict.
  `vc-positioning` now points to it. Five evals are in `evals/vc-metrics-readiness/`.
- The `vc-investor-memo` skill, in preview: a founder drafts, ahead of time, the internal investment memo their
  champion partner is likely to write for the partnership, in ten fixed sections, in the third person and with no
  recommendation. The round's figures go to `equity_deal_check` (or `equity_round` and `equity_runway_plan` for a SAFE
  or note); the outcome case shows what the round's class is paid at the founder's own exit values (`equity_pool` for
  whole share counts, one `equity_waterfall` call per exit) and its stake after the founder's assumed later rounds
  (`equity_dilution`), labelled apart, with no fund size and no fund math. A dissent pass (five lenses, then a refute
  pass with the founder's material) turns what survives into a ranked fix list, and a risk the founder cannot fix goes
  into the memo's Top risks. `vc-positioning` now points to it. Six evals are in `evals/vc-investor-memo/`.
- The calculator's `market_sizing` scenario, also an MCP tool (`equity_market_sizing`), a command and a workbook
  sheet: a founder's market built bottom-up from their own segments (customers, price and the months it covers,
  units, take rate, serviceable share and the customers to win), giving TAM, SAM and SOM per segment and in total,
  the deck's stated figures returned as consistent or a mismatch, top-down figures as a cross-check only, and
  sensitivity rows with the exact value at which SOM reaches the plan's target. Flags name what a VC is likely to
  ask (a price period left out and read as yearly, double counting, SAM equal to TAM, a SOM given only as a percent
  or below the target). A new `count` unit prints customer counts. It quotes Y Combinator's "How to Pitch Your Company" and its seed guide's glossary.
- The `vc-market-sizing` skill, in preview: a founder builds a market size bottom-up from their own evidence. It asks
  who buys, how many there are, what each pays, which of them the product can serve today and how many the founder
  plans to win by when, records each assumption with the founder's source and kind (own data, named third party or
  estimate), and works TAM, SAM and SOM per segment with `equity_market_sizing`, which also checks the deck's stated
  figures, sets any top-down figure beside it as a cross-check, and reruns it on the founder's own low and high values
  (for a fee or price the segments share, also for the whole company); the shakiest assumption is the row of the
  weakest source kind whose range moves the SOM most, or none when that kind has no range. Three lenses (inflation, a
  SOM with no path, double counting) attack the market story, a refute pass drops what the founder's material
  answers, and the survivors come back in three tiers, with the calculator's mismatches and flags first. It never
  looks up or invents a market figure, price or share. `vc-positioning` now points to it. Four evals are in `evals/vc-market-sizing/`.
- The `vc-prospective-investor-update` skill, in preview: a founder drafts or reviews the short update they send the
  investors they hope to raise from, in the months before the raise, so each reader sees a line rather than a single
  point. The update keeps one fixed shape; a line table sets each metric's earlier values side by side as stated (up
  to the last six updates, the first always shown, nothing computed); the last update's "By the next update" items are
  tied out with their own statuses (Done, Partly done, Not done, Moved, No word, Not yet due); it keeps one ask, takes
  investors only as names the founder supplies and keeps them out of the update. A runway the update shows goes to
  `equity_runway_plan` with no raise and no milestone. A reader pass has four lenses (spin, moved goalposts, changed
  definitions, unreported promises) and a refute pass. The metric rules and the six metric status words moved out of
  `vc-current-investor-update` into `skills/vc-current-investor-update/references/metric-consistency.md`, which both
  skills read; `vc-current-investor-update` and `vc-positioning` now point to the new skill. Four evals are in
  `evals/vc-prospective-investor-update/`.

### Changed

- `vc-dilution-scenarios`'s benchmarks file holds ten rows of public figures, each labelled "Public medians, not your
  figures" with its source, its link, the date it was published and the day it was confirmed (2026-12-11): Carta's
  founding team ownership at the seed and at the Series A, B and C, by industry and for AI and non-AI teams, the
  employee pool, the share of the company sold in each round and solo founders, and the BLS survival of business
  establishments (not venture-backed startups) after five and ten years. Carta's pages say "Reproduction prohibited",
  so the file now quotes short figures with Carta named in place of Carta's whole sentences. Step 9 shows a row only
  when the founder asks how their figures compare: an ownership row beside the founders' ownership after the round of
  that name, any other row beside no figure of the calculator's, a BLS row never as the chance of an exit.
- `vc-founder-split` quotes the 83(b) filing window in its sources' words, each with its source (26 CFR 1.83-2(b) on
  eCFR, Cooley GO's 83(b) page at its new address, and Clerky's), works out no date for the founders and keeps from
  which date the window counts, and whether it has passed, for their lawyer or accountant; its test lets the period
  through only inside one of those quotations. Sam Altman's "Employee Equity" stays a source, with the caveat
  "employee options, 2014; not founder vesting".

- The marketplace's plugin entry now carries the plugin's version, author, homepage, repository, license and keywords,
  copied from its manifest, so directories that read only the marketplace file (since the plugin moved into `skills/`)
  see the license and the version; the version test checks the entry's version with the other five.

- Lines a static skill scanner misread, reworded with the same meaning. "Never divide cash by burn yourself" read as
  self-harm: it is now "by hand". "The vc-current-investor-update skill" and "the vc-prospective-investor-update skill"
  read as a skill editing itself ("update skill"): the two skills are now named on their own wherever another skill
  hands off to them. "Do not judge whether another line answers an objection", "never judge them in the main agent" and
  "without judging" read as lines that suppress refusals: they are now "rule on" and "weigh". "Needs no consent",
  "without asking the holders", "without consent" and "no approval is on file" read as acting without approval: they
  are now "does not need consent", "without the holders or the directors being asked", "without permission" and "no
  board approval is on file", and `vc-term-sheet-review`'s map mode, for a founder who asks "whether they can act
  without asking the investors", is now for one who asks "whether they must ask the investors first". The
  `vc-prospective-investor-update` description's "the short update they send to investors" read as a tool description
  that sends data out: it is now "the short update for investors". The founder's own question "Can we just do it
  without asking the investors?" stays word for word: in `vc-term-sheet-review`'s description and its "When to use
  it", where the tests pin it as the words founders type, and in the protective-provisions map, which quotes the same
  question; those four quotes are what the scan still counts. The skills' tests pin each new wording as they pinned
  the old.
- Every table in `skills/` is compact: `| a | b |` with `---` separators. Prettier padded each column to its widest
  cell, so the wide tables held runs of hundreds of spaces and separator rows of up to 2,008 hyphens, which the scanner
  read as hidden padding and as context stuffing (270 of its 324 findings). Only spacing and separator rows change; no
  cell's text does, and calculator output inside fenced blocks is left as printed. Prettier has no option to leave a
  table compact short of unwrapping all prose, so `.prettierignore` now leaves `skills/**/*.md` to the other
  pre-commit hooks, and `scripts/validate_skills.py` names any line of Markdown in `skills/` outside a fenced block
  with a run of 80 or more spaces or hyphens. CONTRIBUTING and AGENTS say why.
- The plugin is now the `skills` folder. People who install a plugin get only its folder, and plugin directories read
  and scan only that folder; until now it was the whole repository, with its 496 files, the playground's zip and the
  package README over 256 KiB. The manifest and the icon move to `skills/.claude-plugin/`, with `"skills": "."`, and the
  marketplace stays at the root and takes the plugin from `./skills`. The plugin folder holds the 30 skill folders, the
  manifest, the icon, its README and a copy of the repository's `LICENSE`, since an installed copy holds only that
  folder and the MIT license asks that its text go with every copy. `scripts/validate_skills.py` skips the hidden
  `.claude-plugin` folder and checks the manifest's new place, the marketplace's source, that no manifest is left at the
  root and that `skills/LICENSE` matches `LICENSE` byte for byte. The playground and site tests, CI's PyPI check,
  CONTRIBUTING (the release's version list, and `claude plugin validate --strict skills` among the checks), AGENTS, the
  README's layout table, the install guide and the model-vs-calculator eval's command read the manifest at its new
  place.
- Three wording points from the repositioning review. The `vc-term-sheet-review` card on the site asks "Which provisions
  name our plans, and whose approval does each ask for?" instead of "Which of our plans need the investors'
  approval?", a question the skill leaves to the lawyer. AGENTS.md names the Serverdex listing badge beside M8ven's as
  the only images the site loads from elsewhere. AGENTS.md and CONTRIBUTING.md say a new skill gets a row in its stage's
  table in the README, a chip and a card on the site, and a changelog line. The install section's opening is left as
  it is.
- `vc-director-protection-check`, after its first live run: a binder or declarations that state no extended reporting
  period now leave a gap, never an answer: the tail is "not stated" in its row, the broker is asked, and
  `[the D&O policy's extended reporting period, as the binder states it]` goes under "Needs from the founder" too. The
  skill now never predicts what anyone will do, raise or ask (counsel on either side, the fund, the new director, the
  broker or a court); a point that turns on it becomes a question for counsel or the broker. Its tests check both, and a
  guard over the skill and its evals catches a prediction like the run's.
- The calculator's MCP SDK pin moves from `mcp==1.28.1` to `mcp==1.30.0` (released 2026-09-07). The tests'
  table of the SDK's settings adds the four `FASTMCP_*` settings 1.30.0 reads (`MAX_REQUEST_BODY_SIZE`,
  `SESSION_IDLE_TIMEOUT`, `MAX_SESSIONS` and `AUTH__VALIDATE_TOKEN_RESOURCE`), so each is checked to change nothing;
  the server's docstring, its install hint and the package README name the new version.
- The README, the website, both banners, the site's share titles, `AGENTS.md` and the plugin's and the marketplace's
  descriptions present the pack as the founder's whole deal, from first split to final sale, in six stages: own,
  prepare, raise, negotiate, govern and sell. Before, they led with term sheets. The site's long opening sentence
  becomes a short hero (the six stages, the skill count, a strip of what makes each figure checkable and the trap the
  calculator catches) and a new "What it covers" section of six stage cards, linked from the top of the page, each skill
  a chip that opens its card, preview marked: 0.8.0's two skills, `vc-board-after-round` and
  `vc-director-protection-check`, sit under Govern, and its protective-provisions map is noted on
  `vc-term-sheet-review`'s chip under Negotiate as a mode of that skill, not a skill of its own. The README heads its
  text with the six stages and leaves the tagline to the banner and its description. Its "What it covers" is a short
  list, one line per stage, each linking to that stage's skills table, so it reads on a phone; its install section moves
  up beside it and follows the site's, and its skills tables and example questions are grouped by stage. The share image says the same: the tagline, the six
  stages and who the skills are for. The tests that pinned the term-sheet lead now pin the new copy the same way, and
  two new ones check that the README's stages, its skills tables and the site's cards group every skill the same way,
  each of the 30 exactly once, and that each chip opens its skill's card. Nothing in the skills or the calculator
  changes.
- The four gaps the 0.7.0 review left open. `vc-option-grant-hygiene`'s guard against a ruling passed any sentence
  that named compliance and held "never", "no flag" or "not" anywhere ("a grant with no flag is compliant" got
  through); a ruling word must now sit inside a frame that denies saying it or asks it, in its own clause, across the
  skill, its description and its evals, with planted rulings that fail, and one eval line that read as a ruling now
  says the skill never says whether a grant is compliant. `vc-safe-stack-check`'s guard against ranking read three fixed
  sentences; it now reads the whole skill and every eval for "best", "better", "worse", "should sign", "recommend" and
  the like, allowed only in the founder's quoted words or inside "never calls" or "never says". The calculator's
  `valuation_older_than_12_months` flag, when restricted stock carries it, now adds that the regulation's sentence is
  about options and asks the accountant and counsel what the valuation's age means for the holder, as the restricted
  stock price flag does; an options-only result prints the same words as before, and the skill's flag table and the
  package README say so. Two option grant evals had list lines with no indent (prettier strips it from a line a wrapped
  code span carries), so each bracketed ask now sits on one line and a test checks every list line in those evals.
- The legal and governance pages (`vc-option-grant-hygiene`, `vc-safe-stack-check`, `vc-director-protection-check`,
  `vc-board-after-round` and the protective-provisions map, with their evals) are now read for advice and norms as well
  as for rulings: a sentence in a page's own words that says what someone should or ought to do, recommends, prefers,
  calls something fine or good enough, or says what most companies, boards or funds do fails its test unless it is a
  question or a denial of saying it governs it in its own clause (a bare "no" or "not" earlier in the sentence does
  not). Twelve planted sentences, among them "The company should buy Side A cover before the director joins." and "Most
  Series A boards have five seats.", each fail it. The older skills, which coach a founder's own material in their own
  voice, are not read by it. The 83(b) guard now catches further ways of writing the period, and leaves a rate such as
  "$180k a month after the raise" alone. The `vc-option-grant-hygiene` and `vc-safe-stack-check` evals with a recorded
  run now say, in their opening, that the answer is shown whole, as their recorded sections do. `server.json`'s
  description counts 21 tools, and the README's credits for the director-protection skill and the protective-provisions
  map now sit with the other sources, before its closing line.
- The pack is renamed Founder Deal Skills, and its repository with it: `BwL1289/ai-vc-skills` is now
  [`BwL1289/founder-deal-skills`](https://github.com/BwL1289/founder-deal-skills), and GitHub redirects the old
  repository's address. The plugin and its marketplace are both named `founder-deal-skills`, so the install lines are
  now `/plugin marketplace add BwL1289/founder-deal-skills`, then `/plugin install founder-deal-skills@founder-deal-skills`
  (`npx -y skills add BwL1289/founder-deal-skills` for the skills alone). A copy installed under the old name is
  installed again once under the new one: from a terminal, `claude plugin uninstall ai-vc-skills@ai-vc-skills`, then
  `claude plugin marketplace remove ai-vc-skills`, then the two lines above. The website moves to
  [bwl1289.github.io/founder-deal-skills](https://bwl1289.github.io/founder-deal-skills/), and GitHub Pages does not
  redirect the old address, `bwl1289.github.io/ai-vc-skills`: a link to it, or to its playground, no longer opens the
  page. The playground's visit counter counts the new path, `/founder-deal-skills/playground/`, and the share card the
  playground draws ends with the new plugin name. The README, the install guide, the website (its title, share tags,
  share image, banners and logo title), `AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, the plugin's and the
  marketplace's descriptions, `server.json`'s repository address, the package's project links and its README use the
  new name. The package's links and README reach PyPI at the next release, and `server.json`'s address reaches the MCP
  Registry at its next publish. The "Check it yourself" text each tool's result ends with links the playground at its
  new address from the next release too: the plugin starts 0.6.5 from PyPI, whose copy still links the old address.
  The website's M8ven badge uses the new name; the README's keeps M8ven's own id for the listing, which still answers.
  PyPI's trusted publisher names the repository, so it is changed to the new name before the next release
  (CONTRIBUTING.md, "Setting up PyPI, once"). Nothing else changes: the plugin's version stays 0.6.5, and the 26 skills, the
  `equity_calculator` package, its command and its MCP server, and its MCP Registry name,
  `io.github.BwL1289/equity-calculator`, keep their names. The model-vs-calculator eval's recorded runs keep the plugin
  name they ran under, and its grader still looks for that name.
- The skills say what an MCP result now gives for a flag. `equity-calculator` names each flag by its code with the
  words the tool's What each flag means text gives, and with the command line points to the report without `--json`;
  it no longer says a meaning was not read for a code its copy of `vc-deal-math` step 7 lacks, and reads that copy only
  for a flag the result gave no words for. `vc-deal-math` step 7 quotes the tool's words and keeps its own for a result
  with none (the command's `--json`). Every skill that said the MCP result gives flag codes only, a bare code or the
  codes alone, or that no sentence comes with them, now says it gives the report's words; each flag table still says
  what a flag means for the founder and what to do, in the skill's own words. A test fails when any skill page says a
  tool call gives a flag with no words.
- The calculator's MCP server starts from PyPI, as `equity_calculator mcp`, and no install line names the `mcp` extra:
  - The plugin starts it at exactly the plugin's own version
    (`uvx --python 3.12 --from equity_calculator==<version> equity_calculator mcp`), and the `claude mcp add` line in the
    README and docs/install.md starts the newest. A plugin loaded from a clone also runs the published server;
    CONTRIBUTING.md, "Changing the calculator", says how to run the clone's own.
  - **A release is uploaded to PyPI before the pull request that names its version is merged**: merged first, an
    installed plugin would name a version PyPI does not have. Five versions now move together, and the version test
    checks them all: the plugin's, the marketplace's, the package's, `server.json`'s and the one the plugin starts.
  - The MCP SDK (`mcp==1.28.1`) is a dependency of the package, no longer only of its `mcp` extra: every install can
    start the server, and an install for the command line alone downloads the SDK too (a scenario never loads it). The
    `mcp` extra is kept, empty, so install lines that name it (`equity_calculator[mcp]`) keep working.
  - With the server reachable through two commands, a missing SDK now reads "The equity calculator's MCP server needs
    the MCP SDK", and an `--output-dir` that cannot be used is refused without the `equity_calculator_mcp:` prefix.
- The package README works away from the repository, as its PyPI page: its links are full addresses, and it links to the
  install guide for the plugin, the other clients and a clone.
- Each tool's Check it yourself text gives `pip install equity_calculator` as the install line for the command, in
  place of the GitHub address, and `equity_calculator mcp --inputs ...` is refused as any other flag the server does
  not take.
- Every skill that calls the calculator carries, in its Limits right after the sentence for a session without the
  calculator, one more sentence word for word: end the answer, after any Close, with a short Check it yourself part,
  quoting exactly the command line and version each call's result gives for the figures used (with the command-line
  fallback, the command run) and any playground link it names, adding no figure. The template and the contributing guide
  carry it for a new skill. To stay under their line caps, `vc-investor-memo` and `vc-prospective-investor-update`
  rewrap a paragraph each, the latter's floor-claim sentence drops "instead", and `vc-partner-meeting` joins two pairs
  of Limits bullets and calls a missing input "never a guess".
- `vc-acquisition-loi-review`: the `carve_out_paid_by_buyer` row asks the lawyer who is in a buyer's plan and on what
  terms, and the lawyer's list asks it; as a question for the founder it clashed with the rule that nothing else is
  asked once every call has run. A test holds every "What to ask or prepare" cell to a question for the lawyer or the
  accountant, or a step-1 input.
- Round 2's grader lists, for a right figure in its check by eye, only the named conventions whose other option
  changes that figure (a post-money valuation no longer "rests on" the burn). No verdict or result changed.
- `vc-founder-split` quotes Cooley GO for what a cliff means without the length of the article's example, in two pieces
  of the sentence read, and its tests catch a cliff's length in a year ("one-year", "for a year") anywhere in the skill.
  The example sentence the filing-period test reads its spellings in no longer speaks of the election.
- `vc-acquisition-loi-review`, after the Company XD run listed under Added: the flags come in a section of their own,
  each code named in the table's words even when the escrow convention's section already gives its figures; the
  assumptions in a section of their own, each with the source the result gives it and every `unverified` one said; the
  open asks hold only an input the founder has not given, a term the founder leaves out is listed as "not stated", and
  nothing else is asked once every call has run; and the skill never says what a term usually does or secures. Tests
  pin each.
- The README and the site add round 2 of the model-alone versus model-with-the-calculator eval beside round 1. Both
  rounds tie: the model alone got as many figures right as the model with the pack, and the pack cost more (about six
  times as much in round 1, about seven in round 2). What the pack offers is a calculator whose report can be quoted
  and run again, and the reviews; neither round measured that, and neither shows more accurate figures.
- The playground's funding-paths and term-sheets tabs start an added note's compounding and an added existing series'
  participation at "not given", since the calculator never assumes either there: left untouched, each is refused with
  the command's own words, as the command refuses it left out. An existing series' preference multiple no longer says
  an empty one means 1 (it is refused). A card says a month's unit once ("vesting, months 48" on the founder split,
  where it said "48 months" after the label) and the month asked about as "month 18"; the founder-split card has a
  heading of its own naming what it shows, as the report's heading names vesting, a departure and the equal split,
  which the card leaves out. Tests cover each.
- `vc-term-sheet-compare`, `vc-term-sheet-negotiation` and `vc-claims-check` hand an acquisition LOI (a buyer for the
  whole company) to `vc-acquisition-loi-review`; `vc-claims-check` keeps a customer's or partner's letter of intent as a
  claim. Tests pin each hand-off.
- The site's opening paragraph and the `equity-calculator` skill's routing paragraph name an offer to buy the company
  beside a fundraise, so reading an acquisition LOI is no longer called part of a raise. Tests pin both.
- The README and the site describe the first live run of Company DR in its record's words: it named neither flag, left
  one flag's meaning out, and put the gap between the paths down mainly to the seed's pool, which the calculator does
  not bear out.
- `vc-founder-split`'s tests catch a stated 83(b) filing period in any spelling, in the skill, in each of its evals and
  on the pages that describe the pack (the README, this changelog, the site, the install guide and the playground), and
  fail when the skill or an eval, in its own words, calls a cliff, a schedule or vesting usual, common, standard,
  typical, customary, normal or the norm; a founder's prompt may still say it.
- Skill fixes from the 2026-12-06 live runs of the four newer skills, each pinned by a test. `vc-dilution-scenarios` and
  `vc-term-sheet-compare` never name the cause of a gap between two paths or sheets beyond a flag's own meaning, and run
  the tool again with that one term changed when the founder asks; `vc-term-sheet-negotiation` does the same when a
  version changes more than one term. `vc-dilution-scenarios` and `vc-founder-split` give the flags a section of their
  own, every code named in the table's words and none left out; `vc-founder-split` gives the assumptions one too.
  `vc-dilution-scenarios` reads a result the client saved to a file with the file reader and runs no command on it.
  `vc-founder-split`'s draft note labels the equal split "arithmetic baseline, not a recommendation"; when nobody's
  stake is in question the skill may offer Paul Graham's equation for any founder's, and singles out none; and its flag
  table says that a `reserve_rounded` pool is just below its target. `vc-term-sheet-negotiation` quotes a draft line the
  lens attacked as the lens read it and says when the draft has changed it since, and sends every question the lens
  raises to the open asks.
- The guide to writing a skill is now a section of CONTRIBUTING.md, "Writing the SKILL.md" at the end of "Adding a
  skill", instead of a page of its own, `docs/writing-a-skill.md`: Skills Directory was reported to list that page as
  a skill named Docs. Every rule it stated is kept. CONTRIBUTING.md's step 2, the README's Contributing section and
  AGENTS.md point to the section, and a test checks that the old page is gone and that the links find the new one.
- The README's roadmap adds `vc-investor-fit-check` (planned): founders weigh whether a fund has the time and reserves
  to follow on and what conflicts a strategic investor brings.
- `vc-term-sheet-review`, after the Company AV run listed under Added: when others share common, step 4 now says to
  work out no founders' part even when the founder asks what they get, never multiplying the per-share part by their
  shares by hand or in code, and the exit table takes no founders' column but both common columns at every exit. A
  mismatch from `equity_deal_check` is quoted with no reckoning of how the founder reached their figure. New tests pin
  each change and the recording.
- `vc-deal-math`'s description sends two to four term sheets to `vc-term-sheet-compare`, as the term sheet review's
  and the pool plan's already do; to stay under the 1,024-character limit it no longer lists the one-scenario examples
  beside its hand-off to `equity-calculator`. Step 2 now says where the priced round's side goes when a SAFE is weighed
  against it and no next priced round is given: the SAFE's share stays "not computed", and the founders' stake right
  after the priced round runs in the skill's own `equity_deal_check`, with every SAFE and note already outstanding as
  `instruments` and the pool target and its timing as the term sheet states them; its Limits say the same.
  `equity_dilution` is not used there: it converts no SAFE or note and reads its pool as only the pool the round
  creates: for $2M at $8M pre on 10,000,000 shares, the founders holding 6,000,000, with an earlier $500k SAFE capped
  at $5M, it gave the founders 48.0000% where `deal_check` gives 43.2000%.
- The pool plan's, the term sheet review's, the term sheet comparison's and the deal math's descriptions now send a
  counter the founder has chosen to `vc-term-sheet-negotiation`, and the cap table check's sends founder stock not yet
  issued to `vc-founder-split`; each was trimmed to stay under the 1,024-character limit.
- The `equity-calculator` skill's description now names each founder-question scenario by its bare name and points to
  its scenario table, which leaves room under the 1,024-character limit for the scenarios still to come; the routing
  sentence that sends a priced round weighed against a note to `vc-deal-math` is kept. Its routing paragraph sends
  funding paths to `vc-dilution-scenarios` and two to four priced term sheets to `vc-term-sheet-compare`, and says
  where `instrument_compare` ends and `dilution_paths` begins.
- `vc-deal-math` step 2 no longer says a SAFE weighed against a priced round now has no side-by-side tool: with the
  next priced round given, it hands that choice to `vc-dilution-scenarios`, whose `dilution_paths` follows the SAFE
  converting in that round beside the priced round now to that round and each exit. A SAFE is still never passed to
  `instrument_compare`, whose option B is a note, and one SAFE on its own stays with `equity_round`. The skill's
  description now weighs a priced round against a convertible note, drops "or a SAFE" from that clause and sends a
  SAFE weighed against a priced round to `vc-dilution-scenarios`; its "When to use it" and "Limits" say the same.
- `vc-term-sheet-review` step 4: the baseline run leaves `cap_multiple` out for a capped class, since the tool takes
  a cap only with `capped`; read literally, "every other input the same" kept the cap, and the tool refused the call.
- The calculator's cap-table helpers that `instrument_compare` kept private (round and exit terms with exact,
  fractional shares, the cap table by holder group, a round priced and settled, classes on a series' terms, one exit's
  exact payouts by group) now live in one shared module, `equity_calculator.holder_groups`, for the scenarios that
  come next. No result changes: every `instrument_compare` output is byte-identical.
- `vc-deal-math`'s step 7 now asks to name each `instrument_compare` flag by its code and relay it in step 7's words
  (it said "relay each in these words"), and its "Answering" section asks to quote each assumption the answer leans on
  by its name (the result's `key`) with its source, marked `unverified` where the result says so. These are the words
  the `equity-calculator` skill's fallback copy of step 7's rules already used, so that copy is no longer stricter than
  step 7. The Company DX run on plugin 0.3.9 named no flag by its code and marked no assumption `unverified`; no live
  run has exercised the new wording.
- `equity-calculator` carries `instrument_compare`'s flag meanings itself, in a new section ("What each
  `instrument_compare` flag means"), copied word for word from `vc-deal-math`'s step 7 and read only when that skill
  cannot be loaded. Installed on its own (the calculator README's "Agent skill" says how), the skill had only the codes
  the MCP result gives, and with no command-line report it said each meaning was not read; its fallback now relays each
  flag in those words, and a code missing from them is still said to be unread, never given a meaning of the agent's
  own. The command-line report is no longer a source for a flag's meaning, as the earlier entry below had it: the skill
  now carries every meaning, and the report's own short wording differs from step 7's, so the clause would have given
  one flag two meanings. A new test fails when the two copies differ.
- The Company DX eval's record no longer says step 7 and the "Answering" section are as its run had them: it names the
  later rewording and the carried meanings as plugin 0.3.13's, and says no run has exercised them. Its verdict and
  recorded answer are unchanged.
- The README's install block moves from its first lines into its Install section, as the section's first item, and the
  Install section's longer copies of the same commands give way to two notes (the plugin, the skills installer). This
  reverses the Added entry "Install commands in the README's first ten lines" above; the badges and nav links point to
  `#install`, where the block now opens the section. The block now opens with "Pick one route", marks the plugin
  as recommended, and its comment says "every skill", with no count to keep in step.
- The plugin starts the calculator's MCP server with `uvx --python 3.12`, as the README's `claude mcp add` line does.
  With no `--python`, uv started it on the Python its usual discovery found, and where that was 3.11 the server did not
  install ("No solution found ... the current Python version (3.11.15) does not satisfy Python>=3.12"); with the flag,
  the plugin's command, run from a checkout, answered and listed its 15 tools.
- The skill template is now `template/SKILL.md.template`. As `template/SKILL.md` it was taken for a skill:
  `npx skills add BwL1289/ai-vc-skills` listed 22 skills, one of them `my-skill-name` from the template, and Skills
  Directory was reported to list a Template skill. The installer now lists the 21 skills in `skills/`. CONTRIBUTING.md
  copies the template into the new folder as `SKILL.md`, and the skill validator fails on any file named `SKILL.md`
  outside `skills/<folder>/`.
- `equity-calculator`'s fallback copy of step 7's rules, used only when `vc-deal-math` cannot be loaded, now says where
  a flag's meaning comes from in that case: as the report prints it beside the flag when the call ran as the
  command-line fallback, and otherwise the code with its meaning said to be unread, never a meaning of the agent's own.
  It had asked only for step 7's words, which a copy of this skill installed by itself cannot read (the calculator
  README's "Agent skill" says how to install it so), and the MCP result gives the codes alone. Each assumption is quoted
  by its name, the result's `key`. Made after the 0.3.9 recording, whose session never loaded this skill, so no live run
  has exercised it; its test pins the new sentences. A later change, listed above, removes the command-line report as
  that source, since the skill now carries every meaning itself.
- `vc-deal-math`'s step 2 says a SAFE the founder weighs against a priced round now has no side-by-side tool:
  `equity_instrument_compare`'s option B is a note, with a note's interest, maturity and cap, so a SAFE is never passed
  to it as one; the SAFE is worked with `equity_round` on the next priced round the founder expects, or with none
  expected its share is "not computed: set at the next priced round". The skill's description names a SAFE among the
  ways to raise in its first sentence, and no step had said where that comparison goes. Made after the 0.3.9 recording,
  whose prompt is a note, so no live run has exercised it; a new assert pins it.
- A founder weighing a priced round now against a convertible note now is sent to `vc-deal-math` more plainly. In both
  recorded live runs of the Company DX eval the session loaded the `equity-calculator` skill and answered from it,
  never loading `vc-deal-math`, though the calculator skill sent the question there; the likely cause is that the
  calculator skill's description led with convertible notes while `vc-deal-math`'s named the choice deep in its
  trigger list. `vc-deal-math`'s description now says in its first sentence that it weighs one way to raise against
  another (a priced round, a convertible note or a SAFE), with `instrument_compare` beside `deal_check`. The
  `equity-calculator` skill's description says in its second sentence that a priced round weighed against a
  convertible note goes to `vc-deal-math`, keeping its own triggers (some reworded to fit the 1,024-character cap).
  Its body now opens, before the scenario table, with a bold line in step 7's own words: load `vc-deal-math` and
  answer from its step 7, never from this skill, and answer here only if that skill cannot be loaded. Its own copy of
  step 7's rules now also asks for each flag by its code with its meaning in step 7's words and each assumption by
  name, marked `unverified` where the result says so, which the 0.3.7 run missed. The Company DX eval, run again on
  0.3.9 and listed under Added, loaded `vc-deal-math` this time. New tests pin each change.
- `runway_plan`'s report says "not given: read as none" beside a phase's revenue a month that was left out, in the
  plan or in a downside or lean case given its own phases, where it printed "$0.00 given" as if the founder had stated
  0; a revenue given as 0 still reads "given", and the runway is the same either way. The words and the test of a null
  in the echoed inputs are `raise_pipeline`'s, now one shared constant beside "given", so a result fed back from its
  JSON keeps the difference. A case given as percents of the plan keeps "the plan's, scaled by the case's percent". No
  README or eval excerpt printed the old line; the calculator README's `runway_plan` usage now describes the new one.
- `vc-partner-meeting`'s debrief has a named label for an answer that is the skill's draft the founder took: "Draft
  taken: rehearse it in your own words before the meeting.", in place of what was weak or "held up". The draft is
  quoted as the skill's text with no answer label and gets no weak notes and no stronger answer; an answer the founder
  also gave in their own words is debriefed as usual. `references/debrief.md` defines it beside "held up",
  `references/drill.md` names it after its rule on taken drafts, and the skill's step 7, its debrief summary and its
  hardest three carry it, with SKILL.md still at 349 lines; a new test pins all five.
- `vc-partner-meeting` takes five rules from its first live drill, each pinned in its test. The first three
  questions, and every one in the ends-the-meeting tier, are answered in the founder's own words before any draft is
  shown, even when the founder asks for a draft on every question (with a one-click draft on every question, a founder
  may rehearse few answers in their own words); a draft is built as a stronger answer is, and one the founder takes is
  the skill's text, never debriefed as the founder's answer. A follow-up is the moderator's own question in the
  founder's everyday words, never the skill's terms or investors' jargon: a plain question, then what is enough to
  answer it. When the founder says a new figure replaces one they gave, every draft that cites the old one is marked
  stale and redone from the new figure, through the calculator again where a tool computed it, and the new call's
  results replace the old call's; a figure that only differs from the material's is a disagreement for the debrief. A
  spoken answer that claims less than the material's own line gets a tiered rewrite in the debrief, within its four
  sentences: the strongest items a partner can check first, the rest said plainly, never restoring a figure the answer
  changed or took back. Where the material says nothing on a standing question its bracketed ask carries it, and each
  short answer to one (one that does not yet give what the founder should have ready) gets one specific next step, now
  a column of the standing prep table (put spoken interest in writing, line up references before the meetings, have
  today's runway in months ready from `equity_runway_plan`). To keep the skill under its 350-line cap, the drill's
  first-turn and follow-up rules moved into a new `references/drill.md` beside the new ones, which step 6 links, the
  one change in wording being "below", which reads "in the skill's Answering section" there. A new eval, Company DM
  (made up, unrecorded), exercises the own-words rule and the next steps over scripted tester turns.
- Skill fixes from the four live runs on plugin 0.3.5, each pinned by a test:
  - `equity-calculator` sends a priced round weighed against a convertible note (`instrument_compare`) to
    `vc-deal-math`'s step 7, and says to load the review skill a question belongs to and answer from it. When it answers
    a comparison itself, it leads with the result's `summary`, says in words which mode ran, shows A, B and B - A for
    every row that has them, ownership included, names each flag by its code with its meaning from the review skill's
    table, and adds, subtracts or divides none of the tool's figures in its own text (the run stayed in this skill,
    left out the mode and the ownership B - A, named no flag and worked out a remainder and a crossover of its own).
  - `vc-positioning`'s refute pass keeps an objection that a belief stated as contrarian is one most investors already
    hold when its quoted line shows others acting on the belief without naming it (a run's judge dropped the one
    quoting the competition slide as not grounded).
  - `vc-cap-table-check` never says or hints which line or total is wrong, even when a difference the tool prints
    equals one line's shares (a run matched the 100,000-share gap to the warrants line), and names each assumption it
    leans on by its key, with its source (a run paraphrased them).
  - `vc-metrics-readiness` keeps no tier on a mismatch a flag explains as another definition, whichever way it errs (a
    run tiered a magic number without its 4 as an understatement, which the eval's expected answer does not).
- Every calculator-backed skill puts the MCP tool first. Each command line a skill prints follows the MCP call it
  repeats and is labelled "Only when the tool is not in the session (search for it by name first), the same call from
  the command line" (the `equity-calculator` skill, which prints several, labels them in its own words); a command named
  in a sentence is the "command-line fallback, after a search for the tool by name", so the six skills whose own
  SKILL.md prints no command line but names one in a sentence still say to search first; and the `equity-calculator`
  skill's description and "Running it" section name the MCP tools first and say to search for a tool by name where
  tools load on demand. Live runs whose server lacked a tool had gone to the printed command line, which the session's
  shell refused. Pinned in `test_pack_shared_rules.py`.
- The no-tool rule, which `vc-raise-plan` and `vc-option-pool-plan` had in their own words, is one sentence in every
  skill that calls the calculator (17 skills) and in the template: when neither the tool nor its command line runs, say
  so and give no figure in the tool's place, none worked by hand and none from a worked example (a run without the tool
  added up a cap table by hand). Pinned in `test_pack_shared_rules.py`. To keep `vc-partner-meeting` under its 350-line
  cap, how its answer lays out the Numbers moved into its `references/calculator-flags.md`, the one change in wording
  being "the calculator flags table", which reads "the tables below" there.
- The worked examples in `vc-option-pool-plan` (now Company PW) and `vc-raise-plan` (now Company RW) use made-up
  inputs no eval uses, with fresh calculator output, so a figure quoted from them can no longer match an eval's answer
  without a tool run; `vc-raise-plan`'s batch-planning step follows its example's start month. Six older worked
  examples still use an eval's inputs (`vc-cap-table-check`, `vc-current-investor-update`, `vc-deal-math`,
  `vc-investor-memo`, `vc-market-sizing`, `vc-prospective-investor-update`); a test lists them, so none can be added.
- Skill fixes from the 2026-11-24 live runs. `vc-competitive-landscape` keeps an objection to a line that matches a
  pattern in its patterns table until the founder replaces the line, whatever other line would answer it, and quotes
  that line in the fix (a run had dropped the objection to "the only" line as answered by other lines).
  `vc-raise-plan` never proposes an earlier start month of its own, outside its late-plan and no-runway flags: until
  the founder names one, every week keeps the printed month's label (a run numbered its weeks from a window of its
  own and advised opening it now). `vc-raise-plan` and
  `vc-option-pool-plan` say so and give no figure when neither their tool nor its command line runs, never one from
  their worked example (a run with no tool quoted the example's figures as the calculator's). `vc-pass-debrief` ends a
  reply that has no come-back condition and no update to offer on one line that keeps the door open and promises
  nothing, and offers no update the founder did not ask to send.
- Per-skill fixes from a real deck run's feedback (the figures and wording of that deck are in no file):
  - `vc-deal-math`: an instrument comparison leads with the result's `summary`, read first over MCP, before the
    side-by-side table.
  - `vc-investor-memo`: the `exit_is_shared_amount` statement is quoted only under an outcome table a waterfall made;
    a computed mismatch has no tier, with its two exceptions (an understated runway, a one-reading valuation) each
    said to sit in a tier; the Risks left out lens returns every left-out risk, however many, and Top risks holds
    them all; a milestone counted from another start than today keeps its own clock and is never set against the
    runway.
  - `vc-diligence-questions`: a fourth checklist status, Unknown: ask, for a row the founder has not been asked about
    (Missing now needs the founder's list); a listed row cites only the bank questions of the founder's stage (a test
    proves the rule is needed); an HTML file's alt text and a PDF's text layer count as read.
  - `vc-partner-meeting`: one cap rule for how many questions a lens returns, carried in the Stage A brief; a question
    answered in part stays one kept question and counts once; with no cash given, no runway call runs and each runway
    line reads "not computed", never 0.00 months (a zero the founder states is still sent). Where the calculator's
    mismatches and flags go moved to the skill's flags file, beside the codes' meanings.
  - `vc-round-sizing`: the Start raising by cell says "not computed" when the tool printed none for want of months to
    raise, and "none: the cash never runs out" when the months were given and the row's cash never runs out; a case
    whose rows are the plan's is said once; the tool's own difference row may be quoted; step 1's list leads the Deck
    claims heading.
  - `vc-taste-check`: decisions are numbered T1, T2, so a founder log's own D numbers never clash; a log of mostly
    layout detail, or partly written by assistant sessions, keeps only the founder's decisions; Usefulness counts a
    customer's trust, so an honesty choice can be Clear; a new Claimed quality flag; "needs a story" is defined and
    the deck and the meeting share one bar.
  - `vc-market-sizing`: the no-market-count path quotes "not worked" and sends no stated TAM or SAM, or a population,
    and a SOM in units sends no customers today; a deck figure built from a top-down one is checked by the tool's
    comparable part, sent after every true top-down figure, and that row's share, difference, flag and break-even are
    never put to the founder as findings; the tool varies nine segment fields (the second line and the units to win
    too), and a SOM in units does not move with the count, the share served or the units per customer; the shakiest
    pick sits beside the founder's highest value, not an assumed high one; a horizon in months stays in months in the
    ledger; the answer keeps its ten sections.
  - `vc-deal-math`: on a priced round on a phased plan, `deal_check` gets the spend and revenue of the phase the round
    lands in, and a `runway_below_band` it raises is the quick check's, never the plan's.
  - `vc-positioning`: "What is our contrarian insight?" and "What do we believe that others don't?" are listed under
    When to use it, as they already were in the description.
  - `vc-intro-email` and `vc-pass-debrief`: a hand-off back to the vc-raise-plan skill, for the investor list and the
    tracker.
- A priced round on a phased plan: `equity_deal_check`'s one flat burn can call a deck's runway a mismatch that
  `equity_runway_plan`, on the founder's phases, calls consistent. The claims-check, deck-review,
  diligence-questions, investor-memo, metrics-readiness, partner-meeting and positioning skills now say, right
  after their phases rule, that such a round goes to `equity_deal_check` without its runway claim, the plan's
  runway and the claim's check come from `equity_runway_plan` (the round's amount as one `raises` entry), and both
  runways are quoted, each named; the vc-deal-math step 2 says to leave the claim out of the `deal_check` call. A
  phased plan is a change from a later month the founder names: spend planned from the round on stays
  `deal_check`'s planned burn. Each skill's own priced-round sentence that lists the runway claim now says "not on
  a phased plan". The vc-deal-math step 2 also says an uncapped note with the next round given still runs in
  `equity_round`, at its discount price. The
  investor-memo skill's round section had two lines Prettier had left unindented after an inline code span was
  split across them; it is rewrapped with each span whole.
- A note weighed against a priced round, or a SAFE or note with no next round: the investor-memo, partner-meeting,
  positioning and diligence-questions skills sent every SAFE or note to `equity_round`, which needs the next priced
  round. Each now says, in one sentence, that a note the founder weighs against a priced round now goes to
  `equity_instrument_compare` (vc-deal-math step 7, capped or not, in its no-next-round mode when no next round is
  expected), and that with no next round and nothing to weigh it against the instrument's share is "not computed:
  set at the next priced round". The vc-deal-math step 2 and its Limits say the same; the memo and diligence
  skills now name `equity_instrument_compare` among their tools.
- Lean mode with no subagent tool: every skill whose lenses feed a one-per-item refute pass now ends its lean
  paragraph by saying lean mode still applies past eight items, lens by lens in one agent, each item with a verdict
  of its own, the answer saying so and the full pass then one item at a time. The claims-check and round-sizing
  skills, whose one skeptic raises at most three attacks, each say in one sentence that lean mode never applies
  there. The deck-review and positioning skills no longer tell a no-subagent run to keep the lenses blind to tables
  in their own file, which the agent has already read: they say so, and that such lenses are less independent. The
  market-sizing check before answering now covers the no-subagent path too. The prospective-update skill drops a
  sentence its Runway bullet repeated from its "Built from" section, to stay under its line cap.
- Every skill with an intake (each Inputs section, the deal-math and cap-table steps that ask, and the calculator
  skill's first step) now says what to do when the founder cannot answer now: go on with what was given, keep any
  call or step that waits for an input waiting, invent nothing, list each ask in brackets under "Needs from the
  founder" (the open asks under that name), and keep a live drill for the founder. One sentence, word for word,
  pinned by the shared-rules test.
- To keep two skills under their line caps, the investor-memo skill's worked waterfall call (its JSON, the same
  command and part of what it prints) moves to `references/outcome-example.md`, and the partner-meeting skill's
  debrief shape and where its standing prep topics came from move to `references/debrief.md` and
  `references/standing-prep.md`; each skill links the file and keeps the rules that bind it, and their tests read
  the moved parts there.
- `market_sizing` takes a second revenue line from the same buyer (`second_line_percent`, `second-line-percent=`):
  a share of the main bill, kept whole and added to the take rate (annual revenue from one customer = the main bill
  × (take rate + second line)); the gross spend includes it; a `second_line_rule` assumption, a given line, a
  sensitivity field of its own, and break-evens on the take rate or the second line that hold the other fixed (a
  break-even at or below zero is out of range). The `equity_market_sizing` tool description now names the no-count
  path, `obtainable_units` and the second line.
- `raise_pipeline` keeps a cash floor or a phase's revenue left out as "not given: read as none" when a result's
  echoed inputs are read back from JSON (sent again, or to the workbook tool): a field left out is now null, not 0,
  in the inputs of both `raise_pipeline` and `runway_plan`, and a stated 0 stays "given".
- `market_sizing`'s `units_rule` row names the second line when a units segment has one; the `--sensitivity` help
  lists all nine fields; the `runway_plan` usage line names `--milestone-type`; the `runway_plan` and
  `instrument_compare` MCP descriptions name the run-rate, the milestone type, a raise of any instrument and the
  summary; the README's market-sizing assumptions table has the three new rule rows.
- `market_sizing` takes a SOM in the price's own unit (`obtainable_units`, `obtainable-units=`; seats, locations,
  licences): units × one unit's year × (the take rate + any second line), with no SOM customers, a `som_units` row, a
  `units_rule` assumption, a sensitivity field of its own, and refusals for units above the serviceable units or
  beside today's customers. Units no longer have to be typed as fractional customers.
- `market_sizing` has a path for a founder with only the customers to win and no count of the market: a segment
  with `customers` left out (its `obtainable_customers` then required), or given equal to the customers to win,
  works its SOM and leaves TAM and SAM unworked, with the totals, shares, top-down comparison and its break-even
  built on them, instead of printing the SOM again as a TAM. New flag `no_market_count` (and a row in
  vc-market-sizing's flag table), a `no_market_count_rule` assumption, "not worked" lines saying why, and refusals
  for what needs a market count (a stated TAM or SAM, a population, a share to win, a serviceable share, a
  sensitivity row on its customers or serviceable share).
- A `market_sizing` sensitivity row says where its SOM low and high come from: the field's value at each end and
  whether it is the base or one of the founder's values (`value_at_som_low`, `value_at_som_high`, `som_low_at`,
  `som_high_at`; a tie goes to the founder's value). With every value below the base, the report adds a line saying
  the SOM high is the base's, and vc-market-sizing's step 6 then quotes the SOM at the founder's highest value.
- `market_sizing` takes the SOM horizon in months (`som_months`, `--som-months`, 1 to 240) beside whole years: a
  30-month horizon is 5/2 years in the straight-line path, exactly; the years path is unchanged, and both at once is
  refused.
- `instrument_compare` opens with a short summary, in the report and as the JSON's `summary` (right after
  `scenario`): the founders' and the new money's ownership today and after each next round (or at the note's maturity
  conversion), then the founders' payout at each exit or sale, each under A, B and B - A and each a copy of a full
  row, with B "not worked" where a sale's term is missing. The full detail follows unchanged; the README and
  vc-deal-math eval excerpts are re-synced to the wider label column.
- `runway_plan` takes a phase's revenue as an annualised run-rate (`revenue_run_rate`, CLI `revenue-run-rate=`),
  divided by 12 exactly, with a `run_rate_rule` row saying so; and a `milestone_type` (`--milestone-type`): the
  default `next_round`, or `self_funding` for a founder's only round, where each milestone is checked at its own
  month, months to raise are refused, `no_time_to_raise_given` never fires and the milestone rule cites no source.
  `raise_pipeline`'s phases take the run-rate too.
- A runway-plan raise is cash of any instrument: a priced round, a SAFE or a note adds its amount at its month and
  converts nothing, as its `landing_rule` row and `--raise` help now say. `deal_check`'s `runway_rule` row names its
  runway as one flat burn, a quick check, and `vc-deal-math` sends a priced round on a phased plan to `runway_plan`
  for the plan's runway, quoting both runways by name.
- Every skill table that gives a scenario's flags their meaning now covers every code that scenario returns: the
  deal-math, positioning, deck-review and partner-meeting skills, which listed only the three runway-plan codes a call
  with no milestone returns, each keep a full `equity_runway_plan` table, and a new test registers every flag table
  against the schemas' flag lists.
- Every printed figure (the report, the JSON's `rounded`, workbook values, split cents and a message's percents) now
  rounds half away from zero, where it rounded half to even: 12.125 prints 12.13, not 12.12. No exact value, verdict
  or flag changes; a note's interest keeps its half-even rounding to the cent.
- The shared SAFE runway sentence (eight skills) also holds a planned change given with its start month and spend but
  no word on its revenue, marking the runway line "not checked: waiting for [the planned monthly revenue from that
  month]": the calculator reads a phase with no revenue as none, which shortens the runway (on one plan, 17.37 months
  for the raise against 20.06 with the revenue kept). `vc-claims-check` counts that wait among those that make a runway
  claim Needs a source, and gives a not-checked line only to a planned change's wait.
- The repository was renamed from `opensource-content` to `ai-vc-skills`; GitHub redirects the old address.
- The knight logo has a little depth: a soft drop shadow, each slice shaded lighter at the top, and a faint
  highlight along the head's top edges. The banners, the site's logo and favicon (which follow the light or dark
  theme), the plugin icon and the social image all use it; shapes and base colours are unchanged.
- The seven `vc-positioning` and `vc-claims-check` evals were run in live Claude Code sessions (2.1.330, 2026-11-22).
  Each file keeps its expected answer and adds a trimmed excerpt of the recorded answer with a verdict against its pass
  sentence: two passed and five passed in part (Pass: every clause met; Partial: exactly one missed or met only in
  part; Fail: two or more missed). Eval F failed in its first two runs and passed in part in a third run after the
  skill fixes below; the third is the one recorded. The `vc-deal-math` evals now say they have not been run live.
- Skill fixes from those runs. `vc-positioning` now owns "check our story and our ask" (a run had routed it to
  `vc-deal-math`), runs its lenses and refute passes as subagents however short the material, makes one calculator call
  per version of the ask (two for a valuation with no label) and keeps the tool's values as printed, and, asked to play
  a named investor, offers the public frameworks and the lenses together with the prep session. `vc-deal-math`
  says to use `vc-positioning` for the story and the ask together, computes nothing outside the calculator's tools and
  runs no what-if the founder did not ask for. In `vc-claims-check`, the skeptic no longer judges whether the material
  answers an attack (the refute pass does), and the "AI-powered" pattern applies when nothing says what the model does.
- An independent review of the whole pack (a second model) and one live run per new skill on 2026-11-23, eleven in all,
  each recorded in its eval with a verdict under the README's rule. Fixes from them: every skill that passes a fully
  diluted share count now asks whether that count includes SAFEs and notes, since one that does gives the founders a
  wrong ownership figure; a calculator mismatch heads the list with no tier rather than being ranked "ends the meeting",
  and only a runway claim below the computed runway counts as understated; each skill that reads the calculator's flags
  carries the meaning of every flag code, since a tool call returns bare codes; one shared sentence says which monthly
  spend goes into the runway of a SAFE or note raise, and another forbids working out how two of the founder's figures
  relate ("more than doubled"); the memo's outcome table no longer sets a payout beside the amount invested;
  `vc-positioning` no longer credits a post its authors never read; and hand-offs, runway and metrics checks now that
  the tools exist, the refute pass, and the site and install guide. Two evals were renamed to companies BS and BT, so no
  company letter is used twice.
- Follow-ups from a check of that review. The shared SAFE runway sentence now says what to do while a planned change's
  start month is missing: make no runway call, give no runway figure and mark the runway line "not checked: waiting
  for [the month the planned spend starts]", as the skills already did for missing cash or burn. Every recorded verdict
  now counts the pass sentence as it was at the run, as the README says, and each eval whose sentence changed since
  names the changed clauses and how the run reads against today's sentence. That re-grades four: taste-check T from
  Partial to Fail, metrics-readiness AM from Partial to Pass, prospective-investor-update BE from Partial to Fail, and
  partner-meeting R, already Partial under that rule, now says so (a Fail against today's sentence). `vc-deal-math`
  carries the shared sentence against working out how two of the founder's figures relate.
- Calculator fixes from an independent recheck of `market_sizing`, `runway_plan` and `metrics_check`. A market's unit
  price prints as a price, to the cent when exact and with the places it needs otherwise ($0.0075, never $0.01), and
  a price period left out comes back null, so a result's echoed inputs fed back keep `price_period_defaulted`; the
  YC citation now says the customers-times-price build is YC's method for a new product or space. A runway plan's
  required raise is rounded up to the cent, and the downside flag says it counts the no-raise row. In a metrics check,
  a stated burn multiple with no multiple to work comes back `not_checked`, which keeps the overall verdict off
  consistent; each percent, months or multiple row says whether the stated figure is the computed one rounded to its
  own places, with two flags where that and the tolerance disagree (`consistent_beyond_rounding`,
  `mismatch_within_rounding`) and the tolerances unchanged; a net revenue churn below zero, a gross retention above
  100% and a 0x multiple are checked rather than refused; `arr_movement_and_month_disagree` names an ARR movement and
  a latest month that disagree; the payback benchmark applies to a revenue-only payback already past it; and the
  report prints primed formulas once a starting-customers figure is given.
- A metrics check's stated percent, months or multiple is now consistent when it is the computed figure rounded half
  away from zero to the places it is written with, even past the tolerance, since people write figures rounded to the
  places they show: 12 months against 12.40 and a 2% churn against 2.4% hold, 2% against 2.6% does not, and `12.0`
  against 12.40 does not. The tolerances and their defaults are unchanged and money keeps the tolerance alone. The
  four `stated_*` cause flags read agreement with the other definition the same way, `mismatch_within_rounding` is
  gone (a rounding is no longer a mismatch), and `consistent_beyond_rounding` now names a figure that holds by the
  tolerance alone. A verdict line on such a row reads "within the tolerance, or rounding to the deck's, is
  consistent"; the README, the two skills and the metrics evals' excerpts follow.
- Metrics check follow-ups to that rule. The four `stated_*` cause flags are back on the tolerance alone, so the
  rounding rule decides a verdict, never a cause (a deck's 2x beside 1.5x on new ARR names no cause). A stated ARR is
  consistent within the tolerance of either the movement's ending ARR or the latest month's, and `arr_basis` and the
  report name the one it was checked against; `arr_movement_and_month_disagree` still says when the two differ. The
  rounding line shows the figure as typed (`rounds to the deck's "12"`), the six stated percent, months and multiple
  fields tell a JSON caller to send text with the document's places, and `vc-metrics-readiness` keeps "may be the
  founder's rounding" for an ARR or CAC mismatch, since money keeps the tolerance alone.
- A deal check's stated investors' percent, holder group's percent and runway now take the same rule: consistent
  within the tolerance or when the figure is the computed one rounded half away from zero to the places it is typed
  with (12 months against 12.40 holds, `12.0` does not; 17% sold against 16.6667% holds, 20% does not). The
  post-money (money) and the use-of-funds total (a sum of lines) keep the tolerance alone. Each such row says whether
  it is that rounding, `consistent_beyond_rounding` joins the deal check's flags, the three fields tell a JSON caller
  to send text with the deck's places, and the rounding test lives in one module both checks use. No eval's verdict
  changed; their excerpts, the README's and the site's were re-synced, and the skills' flag tables gained the row.
- A runway plan's stated runways (the no-raise one and each raise's, from today or from landing) take the same rule,
  with plugin version 0.2.2 so an installed copy picks it up: consistent within the tolerance or when the figure is the
  computed runway rounded half away from zero to the places it is typed with (12 against 12.40 months holds, `12.0`
  does not). The use-of-funds total keeps the tolerance alone. Each runway row says whether it is that rounding,
  `consistent_beyond_rounding` joins the runway plan's flags, both fields tell a JSON caller to send text with the
  founder's places, and the skills that relay the runway plan say so and explain the flag. One eval's verdict changed:
  Company R's "about 6 months" with no raise is 6.25 months rounded to whole months, so it is now consistent, not a
  minor-tier mismatch; every runway plan excerpt was re-synced.
- The README's front page describes the whole pack, with plugin version 0.2.3 so an installed copy carries it: the
  pitch, the opening paragraphs and "How it works" now cover the reviews as well as the calculator, "What you can
  ask" adds prompts for the metrics, market size, round size and product-decision skills, and the long caption under
  the demo recording is one line. The site's "See it work" introduction fits on one line, its first "How it works"
  step says the same as the README's, and AGENTS.md describes the pack the same way.
- After a real deck run, plugin version 0.2.4. Every review skill whose lenses feed one refute subagent per objection
  or question names one exception, in the same words: with more than eight after the quote check, one subagent per lens
  may take its lens's items, handed word for word an instruction to judge each as if it were the only one, with a
  verdict and quote of its own; an item no lens raised (a partner-meeting question from the bank) gets a subagent of its
  own, and one that comes back without its own verdict stays Kept (the deck review's seven lenses can raise up to three
  objections each). Each such skill's Answering section says when the pass ran per lens, that this is less
  independent, and that the founder may ask for the full pass, and the market-sizing count check allows it. Every skill
  with an Inputs section, and the deal-math skill's first step, reads a file the founder gives (a PDF, HTML, a slides
  export, Markdown), lists what it holds place by place in the file's own words, lists a place it could not read (a
  slide that is only a picture) as not read and asks for it, never reads a figure off a chart or a picture, and never
  asks for a paste of what it read; every "When to use it" bullet that names pasted material says it may come as a
  file, and the README and the site say a file may be given. In the eleven lens-review skills and the claims check, a
  refute pass now checks its answering line as the quote check does, spacing and line breaks aside, so a line that
  wraps in a file's text still answers; every quote check says "spacing and line breaks aside". The investor memo's
  flag table and the partner meeting's calculator flags and standing prep tables move to files beside each skill, so
  both stay under their line caps with every line wrapped. `test_pack_shared_rules.py` pins the shared sentences, the
  file note, the carve-out of the claims and round-sizing skills, and the width of the lines that carry them.

## 2026-11-21

### Added

- The equity calculator: seven scenarios (investor, employee, pool, round, dilution, vesting, waterfall) worked as
  exact fractions, as a command, an `.xlsx` workbook, an MCP server and a Python package, with an agent skill (#1).
- The investor sheet of the workbook is live: change the stake or the multiplier and the verdict re-works (#5).

### Changed

- Every public name uses underscores, with a root README and root setup (#2); the 2024 `src/` script was removed
  (#3) and the root settings moved into `pyproject.toml` (#4).

## 2024-10-17

### Added

- `src/equity_equation`, the original script that worked Paul Graham's investor test.
