# Contributing

Thanks for helping. Ideas for new skills, fixes to the math, clearer docs: all welcome.

## Requesting a skill

Open an issue with the [skill request](https://github.com/BwL1289/ai-vc-skills/issues/new?template=skill_request.yml)
form: the question a founder asks, an example, and the source you would trust for the answer.

## Reporting a wrong number

Open a [bug report](https://github.com/BwL1289/ai-vc-skills/issues/new?template=bug_report.yml) with the exact command
or prompt, what it printed, and the number you expected with its source. A wrong number is the most important kind of
bug here.

## Adding a skill

1. Copy the template into a new folder as its `SKILL.md`:
   `mkdir skills/<your-skill-name> && cp template/SKILL.md.template skills/<your-skill-name>/SKILL.md`, then set
   `name:` to the folder name. The template is not named `SKILL.md`: as `template/SKILL.md`, `npx skills add` listed it
   as a skill. The validator fails on any `SKILL.md` outside `skills/<folder>/`.
2. Write the `SKILL.md`. [Writing the SKILL.md](#writing-the-skillmd), below, has the rules: the frontmatter, a
   description that says when to use the skill, steps that get every number from a tool, and the limits.
3. Add a row to the skills table in the [README](README.md#skills) and a line under "Unreleased" in
   [CHANGELOG.md](CHANGELOG.md).
4. Run the checks below, then open a pull request.

The plugin picks up every folder in `skills/` by itself; there is nothing to register.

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

Install the plugin from your clone (`/plugin marketplace add ./`, then `/plugin install ai-vc-skills@ai-vc-skills`),
start a new session, and ask the questions from your description. The skill should load on its own and every number
should come from a tool call you can see.

## Changing the calculator

The math lives in [`equity_calculator/`](equity_calculator/). Every formula comes with its source in the package
README's [The formulas](equity_calculator/README.md#the-formulas); a change to a formula needs the source that justifies
it, a test with a worked example, and an update to that section. Numbers are exact fractions: never introduce floating
point into a result. The website's playground runs a copy of the package: rebuild it with
`python scripts/build_playground_bundle.py` and commit `docs/playground/equity_calculator.zip` (a test fails until you
do).

## Checks

Set up a clone as in [docs/install.md](docs/install.md#from-a-clone), then:

```
pip install --group dev
pre-commit install
python scripts/validate_skills.py
pre-commit run --all-files
pytest
claude plugin validate .
```

CI runs the validator, the pre-commit hooks and pytest on every pull request.

## Releasing

Every release bumps four versions together, to the same number: `version` in
[`.claude-plugin/plugin.json`](.claude-plugin/plugin.json), `metadata.version` in
[`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json), `version` in
[`equity_calculator/pyproject.toml`](equity_calculator/pyproject.toml) and `__version__` in
[`equity_calculator/src/equity_calculator/__init__.py`](equity_calculator/src/equity_calculator/__init__.py), which
`equity_calculator --version` prints and each tool's Check it yourself text names; a test fails when they differ. After
the `__init__.py` change, rebuild the playground's copy (`python scripts/build_playground_bundle.py`). The plugin starts
the calculator's server with `uvx` from that package's folder, and uv reuses its cached build of a folder until a file
in the package's cache keys changes. A plugin loaded from one folder that is updated in place (a clone pulled with git)
kept an old server that way, without the newest tools, while the package's `pyproject.toml` stayed the same from
release to release; a plugin installed from the marketplace gets a new folder with each version, and so a new build.
The cache keys now name the package's modules as well, so an edited or added module rebuilds the server during
development, before any release; a module that is only deleted does not, until another listed file changes. Add the
release's lines to [CHANGELOG.md](CHANGELOG.md) as well.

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
