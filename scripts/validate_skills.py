"""Check every agent skill in skills/ against the Agent Skills rules and this repository's own.

Run from anywhere: ``python scripts/validate_skills.py``. It exits 1 and prints one line per problem, or prints how
many skills it checked. The rules:

- each ``skills/<folder>/SKILL.md`` starts with a ``---`` frontmatter block holding ``name`` and ``description``;
- ``name`` equals the folder, is at most 64 characters, and uses only lowercase letters, digits and single hyphens;
- ``description`` is at most 1,024 characters, and neither field contains ``<`` or ``>``;
- the root README links every skill folder, so the skills table never falls behind;
- the plugin is the ``skills`` folder: its manifest, ``skills/.claude-plugin/plugin.json``, points its ``skills`` field
  at that folder itself (``"."``), the marketplace at the root (``.claude-plugin/marketplace.json``) takes the plugin
  from ``./skills``, and no ``plugin.json`` sits at the root, so plugin directories and installers read the skills only;
- the plugin folder carries the license: ``skills/LICENSE`` is the root ``LICENSE`` byte for byte, since an installed
  copy holds only that folder and the MIT license asks that its text go with every copy;
- every folder in ``skills/`` but the hidden ``.claude-plugin`` is a skill;
- no file named ``SKILL.md`` sits anywhere but ``skills/<folder>/SKILL.md``: ``npx skills add`` listed the template as a
  skill when it was ``template/SKILL.md``, and other installers and skill directories may search the same way, so the
  template is ``template/SKILL.md.template``. Folders that never reach the published repository are skipped, among
  them ``.agents/``, where ``npx skills add`` installs the skills when it runs inside a checkout (git ignores it);
- no line of Markdown in ``skills/`` outside a fenced block holds a run of 80 or more spaces or hyphens: tables stay
  compact (``| a | b |`` with ``---`` separators, never padded to the widest cell), since static skill scanners read
  such runs as hidden padding (calculator output inside a fence is left as printed).
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NAME_MAX = 64
DESCRIPTION_MAX = 1024
FENCE = "---"
SKILL_FILE = "SKILL.md"
# The plugin is the skills folder: its manifest sits in it, and the marketplace at the root takes the plugin from it.
PLUGIN_MANIFEST = Path("skills") / ".claude-plugin" / "plugin.json"
MARKETPLACE = Path(".claude-plugin") / "marketplace.json"
ROOT_MANIFEST = Path(".claude-plugin") / "plugin.json"
PLUGIN_SKILLS = (".", "./")
PLUGIN_SOURCE = ("./skills", "./skills/")
# An installed copy holds only the plugin folder, and the MIT license asks that its text go with every copy.
LICENSE = Path("LICENSE")
PLUGIN_LICENSE = Path("skills") / "LICENSE"
# Folders a clone may hold that never reach the published repository: git's own, virtual environments, caches, builds,
# and `.agents`, where `npx skills add` installs the skills when it runs inside a checkout. Git never tracks `.git`,
# and .gitignore lists every other one.
LOCAL_ONLY_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "htmlcov",
    ".agents",
}
# Static skill scanners read a long run of spaces or hyphens as hidden padding; a padded Markdown table makes one.
PADDING = re.compile(r" {80,}|-{80,}")
MARKDOWN_FENCE = re.compile(r"^\s*(```|~~~)")
PADDED_LINE = "a run of {count} {kind}: keep tables compact (| a | b | with --- separators), never padded"
STRAY_SKILL_FILE = (
    "only skills/<folder>/SKILL.md may be named SKILL.md: installers can list this file as a skill; "
    "rename it, or, if it is an installed copy, git-ignore its folder and add it to LOCAL_ONLY_DIRS"
)


def frontmatter(text: str) -> dict[str, str] | None:
    """The ``key: value`` lines of a leading ``---`` block, or None when the file has no such block."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != FENCE:
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == FENCE:
            return fields
        key, sep, value = line.partition(":")
        if sep and not line.startswith((" ", "\t")):
            fields[key.strip()] = value.strip()
    return None


def check_skill(folder: Path) -> list[str]:
    """Every problem with one skill folder, each as a line naming the folder."""
    where = f"skills/{folder.name}"
    skill_file = folder / "SKILL.md"
    if not skill_file.is_file():
        return [f"{where}: no SKILL.md"]
    fields = frontmatter(skill_file.read_text(encoding="utf-8"))
    if fields is None:
        return [f"{where}/SKILL.md: no frontmatter block between --- lines at the top"]

    problems = []
    name, description = fields.get("name", ""), fields.get("description", "")
    if not name:
        problems.append(f"{where}/SKILL.md: no name")
    elif name != folder.name:
        problems.append(f"{where}/SKILL.md: name {name!r} differs from the folder {folder.name!r}")
    if name and (len(name) > NAME_MAX or not NAME_PATTERN.match(name)):
        problems.append(f"{where}/SKILL.md: name {name!r} must be lowercase letters, digits and single hyphens")
    if not description:
        problems.append(f"{where}/SKILL.md: no description")
    elif len(description) > DESCRIPTION_MAX:
        problems.append(f"{where}/SKILL.md: description is {len(description)} characters, over {DESCRIPTION_MAX}")
    if any(mark in name + description for mark in "<>"):
        problems.append(f"{where}/SKILL.md: name and description may not contain < or >")
    return problems


def stray_skill_files(root: Path) -> list[str]:
    """Every file named SKILL.md (in any case) that is not ``skills/<folder>/SKILL.md``, as a path from ``root``."""
    strays = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(name for name in dirs if name not in LOCAL_ONLY_DIRS and not name.endswith(".egg-info"))
        for name in sorted(files):
            if name.lower() != SKILL_FILE.lower():
                continue
            path = (Path(folder) / name).relative_to(root)
            if not (name == SKILL_FILE and len(path.parts) == 3 and path.parts[0] == "skills"):
                strays.append(path.as_posix())
    return strays


def padded_lines(root: Path) -> list[str]:
    """Every line of Markdown in ``skills/`` outside a fenced block that holds a run of 80 or more spaces or hyphens."""
    problems = []
    for path in sorted((root / "skills").rglob("*.md")):
        fenced = False
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if MARKDOWN_FENCE.match(line):
                fenced = not fenced
                continue
            run = None if fenced else PADDING.search(line)
            if run:
                kind = "spaces" if run.group().startswith(" ") else "hyphens"
                where = path.relative_to(root).as_posix()
                problems.append(f"{where}:{number}: " + PADDED_LINE.format(count=len(run.group()), kind=kind))
    return problems


def check_plugin(root: Path) -> list[str]:
    """Every problem with the plugin's layout: its manifest in the skills folder, the marketplace's source, no root
    manifest, and the license's copy in the plugin folder."""
    problems = []
    manifest = root / PLUGIN_MANIFEST
    if manifest.is_file():
        skills_field = json.loads(manifest.read_text(encoding="utf-8")).get("skills")
        if skills_field not in PLUGIN_SKILLS:
            problems.append(f"{PLUGIN_MANIFEST.as_posix()}: skills is {skills_field!r}, not '.'")
    else:
        problems.append(f"{PLUGIN_MANIFEST.as_posix()}: missing; the plugin is the skills folder")
    if (root / ROOT_MANIFEST).exists():
        problems.append(
            f"{ROOT_MANIFEST.as_posix()}: the plugin's manifest belongs in skills/.claude-plugin/, so that installers "
            "and plugin directories read the skills folder only"
        )
    marketplace = root / MARKETPLACE
    if marketplace.is_file():
        for plugin in json.loads(marketplace.read_text(encoding="utf-8")).get("plugins", []):
            if plugin.get("source") not in PLUGIN_SOURCE:
                name, source = plugin.get("name"), plugin.get("source")
                problems.append(f"{MARKETPLACE.as_posix()}: {name!r} has source {source!r}, not './skills'")
    license_file, license_copy = root / LICENSE, root / PLUGIN_LICENSE
    if license_file.is_file():
        if not license_copy.is_file():
            problems.append(f"{PLUGIN_LICENSE.as_posix()}: missing; copy {LICENSE.as_posix()} into the plugin folder")
        elif license_copy.read_bytes() != license_file.read_bytes():
            problems.append(f"{PLUGIN_LICENSE.as_posix()}: differs from {LICENSE.as_posix()}; copy it again")
    return problems


def check_repository(root: Path) -> tuple[int, list[str]]:
    """How many skills there are and every problem across the skills, the README and the plugin's layout."""
    skills_dir = root / "skills"
    # A hidden folder, the plugin's .claude-plugin among them, is not a skill.
    folders = (
        sorted(path for path in skills_dir.iterdir() if path.is_dir() and not path.name.startswith("."))
        if skills_dir.is_dir()
        else []
    )
    problems = [] if folders else ["skills/: no skill folders"]
    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").is_file() else ""
    for folder in folders:
        problems += check_skill(folder)
        if f"(skills/{folder.name}" not in readme:
            problems.append(f"README.md: no link to skills/{folder.name}/ in the skills table")

    problems += check_plugin(root)
    problems += padded_lines(root)
    for path in stray_skill_files(root):
        problems.append(f"{path}: {STRAY_SKILL_FILE}")
    return len(folders), problems


def main() -> int:
    count, problems = check_repository(ROOT)
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print(f"{count} skill(s) checked, no problems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
