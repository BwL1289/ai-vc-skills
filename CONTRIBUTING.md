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
2. Write the `SKILL.md`. [docs/writing-a-skill.md](docs/writing-a-skill.md) has the rules: the frontmatter, a
   description that says when to use the skill, steps that get every number from a tool, and the limits.
3. Add a row to the skills table in the [README](README.md#skills) and a line under "Unreleased" in
   [CHANGELOG.md](CHANGELOG.md).
4. Run the checks below, then open a pull request.

The plugin picks up every folder in `skills/` by itself; there is nothing to register.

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

Every release bumps three versions together, to the same number: `version` in
[`.claude-plugin/plugin.json`](.claude-plugin/plugin.json), `metadata.version` in
[`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json), and `version` in
[`equity_calculator/pyproject.toml`](equity_calculator/pyproject.toml); a test fails when they differ. The plugin starts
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
