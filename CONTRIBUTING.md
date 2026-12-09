# Contributing

Thanks for helping. Ideas for new skills, fixes to the math, clearer docs: all welcome. Everyone taking part follows
the [code of conduct](CODE_OF_CONDUCT.md), the Contributor Covenant 2.1.

## Requesting a skill

Open an issue with the [skill request](https://github.com/BwL1289/founder-deal-skills/issues/new?template=skill_request.yml)
form: the question a founder asks, an example, and the source you would trust for the answer.

## Reporting a wrong number

Open a [bug report](https://github.com/BwL1289/founder-deal-skills/issues/new?template=bug_report.yml) with the exact command
or prompt, what it printed, and the number you expected with its source. A wrong number is the most important kind of
bug here.

## Adding a skill

1. Copy the template into a new folder as its `SKILL.md`:
   `mkdir skills/<your-skill-name> && cp template/SKILL.md.template skills/<your-skill-name>/SKILL.md`, then set
   `name:` to the folder name. The template is not named `SKILL.md`: as `template/SKILL.md`, `npx skills add` listed it
   as a skill. The validator fails on any `SKILL.md` outside `skills/<folder>/`.
2. Write the `SKILL.md`. [Writing the SKILL.md](#writing-the-skillmd), below, has the rules: the frontmatter, a
   description that says when to use the skill, steps that get every number from a tool, and the limits.
3. Add a row to its stage's table under [Skills](README.md#skills) in the README, a chip in its stage's card and a
   skill card on the [site](docs/index.html), and a line under "Unreleased" in [CHANGELOG.md](CHANGELOG.md).
4. Run the checks below, then open a pull request.

The plugin picks up every folder in `skills/` by itself; there is nothing to register. The plugin is the `skills`
folder itself: its manifest is `skills/.claude-plugin/plugin.json`, and the marketplace at the root takes the plugin
from `./skills`, so keep everything a skill needs inside `skills/`.

### Writing the SKILL.md

A skill is a folder in `skills/` holding a `SKILL.md`: YAML frontmatter, then Markdown instructions the agent follows.
Start from [`template/SKILL.md.template`](template/SKILL.md.template), copied into the new folder as `SKILL.md`; the
template has its own name because, as `template/SKILL.md`, the `npx skills add` installer listed it as a skill.

#### Anatomy

```
skills/<skill-name>/
├── SKILL.md          required: frontmatter + instructions (under 500 lines)
└── references/       optional: long material the instructions link to, loaded only when needed
```

```
┌──────────────────────────────────────────────────────────┐
│ SKILL.md                                                 │
│ ┌─ frontmatter ────────────────────────────────────────┐ │
│ │ name: <skill-name>        same as the folder         │ │
│ │ description: what it does + when to use it           │ │
│ └──────────────────────────────────────────────────────┘ │
│ When to use it   → the questions that trigger it         │
│ Steps            → which tool, which inputs, in order    │
│ Answering        → verdict, numbers, assumptions         │
│ Limits           → what it does not cover; not advice    │
└──────────────────────────────────────────────────────────┘
```

#### The frontmatter

- `name`: lowercase letters, digits and single hyphens, at most 64 characters, the same as the folder.
- `description`: at most 1,024 characters, no `<` or `>`. It is the only part the agent sees before it decides to load
  the skill, so say what the skill does and list the questions and documents that should trigger it, in the words
  users type ("Should we take this term sheet?", "what does the SAFE convert at").

`python scripts/validate_skills.py` checks both, and that the README's skills table links the folder.

Keep every table in `skills/` compact: `| a | b |` with `---` separators, never padded to its widest cell. Prettier
pads tables, so `.prettierignore` leaves the Markdown in `skills/` to the other hooks, and the validator names any line
outside a fenced block with a run of 80 or more spaces or hyphens: static skill scanners read such a run as hidden
padding.

#### The rules every skill here follows

1. **Numbers come from tools.** Call the `equity_calculator` MCP tools for every figure; never let the model do
   arithmetic in its head. Show the MCP call first and the command only as the fallback, labelled "Only when the tool is
   not in the session (search for it by name first), the same call from the command line". A skill that calls the
   calculator also carries, in its Limits, the pack's sentence for a session where neither runs and, right after it,
   the one that ends every answer with a short **Check it yourself** part: the command line each call's result gives
   (its inputs as one `--inputs` argument), so the founder can print the same figures again (both pinned in
   `equity_calculator/tests/test_pack_shared_rules.py`), and a new worked example uses made-up inputs no eval uses, so a
   figure from it cannot pass for a tool's output (that test lists the older examples that still share an eval's
   inputs). Quote figures from a user's document as the document states them.
2. **Ask, never guess.** A missing input is asked for, by name.
3. **Show the working.** Answer with the verdict, then the numbers, then the assumptions and their sources.
4. **Frameworks, not people.** A review lens is a named framework (YC's application questions, a standard term-sheet
   checklist), never an imitation of a named investor or firm.
5. **Not advice.** Say what a lawyer or accountant should check; never present investment, legal or tax advice as fact.
6. **Nothing leaves the machine.** A skill never sends a user's document to any service.
7. **The founder is the user.** A skill answers a founder's question; an investor's view is a lens a review applies,
   never the role the skill plays.

#### Testing a skill by hand

Install the plugin from your clone (`/plugin marketplace add ./`, then `/plugin install founder-deal-skills@founder-deal-skills`),
start a new session, and ask the questions from your description. The skill should load on its own and every number
should come from a tool call you can see.

## Changing the calculator

The math lives in [`equity_calculator/`](equity_calculator/). Every formula comes with its source in the package
README's [The formulas](equity_calculator/README.md#the-formulas); a change to a formula needs the source that justifies
it, a test with a worked example, and an update to that section. Numbers are exact fractions: never introduce floating
point into a result. The website's playground runs a copy of the package: rebuild it with
`python scripts/build_playground_bundle.py` and commit `docs/playground/equity_calculator.zip` (a test fails until you
do).

The plugin starts the published server, from PyPI, so a change in your clone does not reach it, even with the plugin
installed from the clone. To try your own server in Claude Code, start it from the package's folder, at the root of the
clone:

```
claude mcp add equity_calculator_dev -- uvx --python 3.12 --from "$PWD/equity_calculator" equity_calculator mcp
```

uv reuses its cached build of a folder until a file in the package's cache keys changes. They name `pyproject.toml` and
every module, so an edited or added module rebuilds the server the next time it starts; a module that is only deleted
does not, until another listed file changes.

## Checks

Set up a clone as in [docs/install.md](docs/install.md#from-a-clone), then:

```
pip install --group dev
pre-commit install
python scripts/validate_skills.py
pre-commit run --all-files
pytest
claude plugin validate .
claude plugin validate --strict skills
```

The first `claude plugin validate` checks the marketplace at the root; the second checks the plugin, which is the
`skills` folder (its manifest is `skills/.claude-plugin/plugin.json`), so that plugin directories and installers read
the skills only.

CI runs the validator, the pre-commit hooks and pytest on every pull request. A second check, **The plugin's server is
on PyPI**, fails while the version the plugin starts is not on PyPI: on a release's pull request it fails until the
upload (below), and on any other it should pass.

## Releasing

Every release moves five versions together, to the same number; a test fails when they differ:

1. The plugin's: `version` in [`skills/.claude-plugin/plugin.json`](skills/.claude-plugin/plugin.json).
2. The marketplace's: `metadata.version` and the plugin entry's `version` in
   [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json).
3. The package's: `version` in [`equity_calculator/pyproject.toml`](equity_calculator/pyproject.toml) and `__version__`
   in [`equity_calculator/src/equity_calculator/__init__.py`](equity_calculator/src/equity_calculator/__init__.py),
   which `equity_calculator --version` prints and each tool's Check it yourself text names. After the `__init__.py`
   change, rebuild the playground's copy (`python scripts/build_playground_bundle.py`).
4. The MCP Registry entry's: both `version` fields in [`server.json`](server.json), the server's and its package's.
5. The version the plugin starts: `equity_calculator==<version>` under `mcpServers` in
   [`skills/.claude-plugin/plugin.json`](skills/.claude-plugin/plugin.json).

**PyPI comes first: a release is on PyPI before the pull request that names its version is merged.** The plugin
downloads its server from PyPI at exactly the version it names, and the marketplace serves what is on `main`. Merged
first, every new install would name a version PyPI does not have, and its server would not start. So, in this order:

1. Open the release's pull request as a draft (`gh pr create --draft`), with the five versions, higher than `main`'s,
   and the release's lines in [CHANGELOG.md](CHANGELOG.md), and wait for CI. Every check must pass except **The
   plugin's server is on PyPI**, which fails until step 2 has uploaded the version. The draft is what stops an early
   merge: GitHub refuses to merge a draft, from the web page and from `gh`, and CI runs on it all the same. Merge
   nothing else until step 5: a conflict found after the upload is harder to resolve.
2. Publish a GitHub release tagged `v<version>` on the pull request's last commit:
   `gh release create v<version> --target <commit> --title v<version> --notes "See CHANGELOG.md."`. The
   [publishing workflow](.github/workflows/publish-pypi.yml) checks that the tag is the package's version, runs the
   tests, builds the package, starts the server from the built wheel and uploads it. PyPI never takes the same version
   twice: a mistake found after the upload needs a new number.
3. Start what the plugin will start, with its input closed so that it stops again. This must print `0`:

   ```
   uvx --refresh-package equity_calculator --python 3.12 \
     --from equity_calculator==<version> equity_calculator mcp </dev/null; echo $?
   ```

   `--refresh-package` makes uv ask PyPI again: without it, uv can reuse the package list it saved before the upload
   and report that the version does not exist.

4. Re-run the failed check, **The plugin's server is on PyPI**, from the pull request's checks. It must pass now.
5. Mark the pull request ready (`gh pr ready <number>`), then merge it with a merge commit, so the tagged commit is part
   of `main`.
6. Update the [MCP Registry](https://registry.modelcontextprotocol.io) entry, in a checkout of the tag:
   `mcp-publisher login github`, then `mcp-publisher publish`. It reads `server.json`, and the registry checks that the
   package's page on PyPI carries the `mcp-name` line from the top of
   [`equity_calculator/README.md`](equity_calculator/README.md), in the same letter case as `name` in `server.json`.

Between releases `main` keeps the last release's versions, and the plugin its last published server. A skill that needs
a calculator change therefore goes out in the same release as the change, never before it.

### Setting up PyPI, once

The workflow uploads with PyPI's [Trusted Publishing](https://docs.pypi.org/trusted-publishers/): PyPI trusts this
repository's workflow, so there is no token to store. The owner sets it up once, before the first release:

1. On GitHub, in the repository's Settings, Environments, create the environment `pypi` and allow deployments only from
   tags matching `v*`. Do this first: GitHub creates a missing environment, with no rules, when a workflow first names
   it, and any branch could then upload. Publishing a GitHub release starts the upload at once, so the release is the
   step to check before; a required reviewer on the environment is optional and adds an approval click.
2. On [pypi.org](https://pypi.org/manage/account/publishing/), in your account's Publishing page, add a pending
   publisher for GitHub with these values. It creates the project at the first upload; it does not reserve the name
   before then.

   | Field             | Value                 |
   | ----------------- | --------------------- |
   | PyPI Project Name | `equity_calculator`   |
   | Owner             | `BwL1289`             |
   | Repository name   | `founder-deal-skills` |
   | Workflow name     | `publish-pypi.yml`    |
   | Environment name  | `pypi`                |

PyPI matches the repository, the workflow's file name and the environment by name. If any of them is renamed, add a
publisher with the new name on the project's Publishing page before the next release; GitHub's redirects do not cover
it. If the repository moves to another account, change the owner in the PyPI check in
[ci.yml](.github/workflows/ci.yml) too. The package's name and the registry's name,
`io.github.BwL1289/equity-calculator`, never change.

## Quality checklist for a skill

- [ ] The founder is the user: the skill answers a founder's question, and an investor's view appears only as a lens
      in a review, never as the role the skill plays.
- [ ] The description says what the skill does and when to use it, in the words users actually type.
- [ ] Every number comes from a tool or the user's document; the skill says so.
- [ ] Missing inputs are asked for, never guessed.
- [ ] The skill states its limits, including that it is not investment, legal or tax advice.
- [ ] No named investor or firm is imitated; frameworks are named, people are not.
- [ ] `SKILL.md` is under 500 lines; long reference material sits in files beside it.

## License

By contributing you agree that your contribution is licensed under the repository's [MIT license](LICENSE).
