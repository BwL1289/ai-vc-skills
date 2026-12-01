"""The skill validator passes this repository and names each kind of broken skill."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from validate_skills import DESCRIPTION_MAX, LOCAL_ONLY_DIRS, ROOT, check_repository, main

_GOOD = "---\nname: {name}\ndescription: Does one thing. Use when asked.\n---\n\n# Body\n"


def _repo(tmp_path: Path, skills: dict[str, str], readme_links: list[str] | None = None) -> Path:
    for folder, text in skills.items():
        (tmp_path / "skills" / folder).mkdir(parents=True)
        (tmp_path / "skills" / folder / "SKILL.md").write_text(text, encoding="utf-8")
    links = skills if readme_links is None else readme_links
    (tmp_path / "README.md").write_text("".join(f"[x](skills/{name}/SKILL.md)\n" for name in links), encoding="utf-8")
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "plugin.json").write_text(json.dumps({"skills": "./skills"}), encoding="utf-8")
    return tmp_path


def test_this_repository_passes(capsys: pytest.CaptureFixture[str]) -> None:
    count, problems = check_repository(ROOT)

    assert problems == []
    assert count >= 1
    assert main() == 0
    assert "no problems" in capsys.readouterr().out


def test_a_good_skill_passes(tmp_path: Path) -> None:
    assert check_repository(_repo(tmp_path, {"deal-math": _GOOD.format(name="deal-math")})) == (1, [])


@pytest.mark.parametrize(
    ("folder", "text", "expected"),
    [
        ("deal-math", "# no frontmatter\n", "no frontmatter"),
        ("deal-math", _GOOD.format(name="term-sheet"), "differs from the folder"),
        ("Deal_Math", _GOOD.format(name="Deal_Math"), "lowercase letters"),
        ("deal-math", "---\nname: deal-math\n---\n", "no description"),
        ("deal-math", f"---\nname: deal-math\ndescription: {'x' * (DESCRIPTION_MAX + 1)}\n---\n", "over 1024"),
        ("deal-math", "---\nname: deal-math\ndescription: Use <when> asked.\n---\n", "may not contain"),
    ],
)
def test_each_broken_skill_is_named(tmp_path: Path, folder: str, text: str, expected: str) -> None:
    _, problems = check_repository(_repo(tmp_path, {folder: text}))

    assert any(expected in problem and folder in problem for problem in problems), problems


def test_a_skill_missing_from_the_readme_is_named(tmp_path: Path) -> None:
    _, problems = check_repository(_repo(tmp_path, {"deal-math": _GOOD.format(name="deal-math")}, readme_links=[]))

    assert problems == ["README.md: no link to skills/deal-math/ in the skills table"]


def test_a_manifest_pointing_elsewhere_is_named(tmp_path: Path) -> None:
    root = _repo(tmp_path, {"deal-math": _GOOD.format(name="deal-math")})
    (root / ".claude-plugin" / "plugin.json").write_text(json.dumps({"skills": "./other"}), encoding="utf-8")

    _, problems = check_repository(root)

    assert problems == [".claude-plugin/plugin.json: skills is './other', not './skills'"]


def test_no_skills_at_all_is_named(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("", encoding="utf-8")

    assert check_repository(tmp_path) == (0, ["skills/: no skill folders"])


@pytest.mark.parametrize(
    "stray",
    ["template/SKILL.md", "SKILL.md", "skills/deal-math/references/SKILL.md", "docs/examples/skill.md"],
)
def test_a_skill_file_outside_a_skill_folder_is_named(tmp_path: Path, stray: str) -> None:
    root = _repo(tmp_path, {"deal-math": _GOOD.format(name="deal-math")})
    (root / stray).parent.mkdir(parents=True, exist_ok=True)
    (root / stray).write_text(_GOOD.format(name="my-skill-name"), encoding="utf-8")

    _, problems = check_repository(root)

    assert problems == [
        f"{stray}: only skills/<folder>/SKILL.md may be named SKILL.md: installers can list this file as a skill; "
        "rename it, or, if it is an installed copy, git-ignore its folder and add it to LOCAL_ONLY_DIRS"
    ]


def test_the_template_is_not_a_skill_file_and_local_folders_are_skipped(tmp_path: Path) -> None:
    root = _repo(tmp_path, {"deal-math": _GOOD.format(name="deal-math")})
    (root / "template").mkdir()
    (root / "template" / "SKILL.md.template").write_text(_GOOD.format(name="my-skill-name"), encoding="utf-8")
    (root / ".venv" / "lib" / "some-package").mkdir(parents=True)
    (root / ".venv" / "lib" / "some-package" / "SKILL.md").write_text(_GOOD.format(name="x"), encoding="utf-8")
    # `npx skills add` run inside a checkout installs here.
    (root / ".agents" / "skills" / "deal-math").mkdir(parents=True)
    (root / ".agents" / "skills" / "deal-math" / "SKILL.md").write_text(
        _GOOD.format(name="deal-math"), encoding="utf-8"
    )

    assert check_repository(root) == (1, [])
    assert (ROOT / "template" / "SKILL.md.template").is_file()
    assert not (ROOT / "template" / "SKILL.md").exists()


def test_the_installer_folder_the_validator_skips_is_git_ignored() -> None:
    """Skipping .agents is only safe while git keeps it out of the repository, where the validator never looks."""
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()

    assert ".agents" in LOCAL_ONLY_DIRS
    assert "/.agents/" in ignored
