"""The website, the install guide and the plugin descriptions keep up with the skills folder.

docs/index.html carries one skill card and one GitHub link per folder under skills/, says in words how many skills
there are, and counts the calculator's scenarios as the root README does. Its two calculator examples are labelled real
output, so every line each one shows must appear in what its command prints today. docs/install.md tells a manual
install to load every folder under skills/ and repeats the README's two load-both-folders lines, because two skills
read a file in another skill's folder. The plugin and marketplace descriptions promise no skill as still to come.

The plugin starts the calculator's server with uvx from PyPI, at exactly the version it names, and the MCP Registry
entry (server.json) names the same package. So a release moves five versions together: the plugin's, the marketplace's,
the package's (its pyproject.toml's and its own __version__), server.json's and the one the plugin starts. The registry
lists the server only if the package's README, which is its page on PyPI, carries the server's name, and a version on
PyPI can never be changed, so that line and the README's links are checked here. A server started from the package's own
folder, as when working on it, is rebuilt when a module changes: uv's cache keys name the package's source.

Directories that list the repository read two things here. Glama reads glama.json at the root, whose maintainers are
the GitHub accounts that may claim the server's listing, so it names the repository's owner. A skills directory listed
the separate page on writing a skill as a skill of its own, so that guide is a section of CONTRIBUTING.md, and the links
to it point there.
"""

from __future__ import annotations

import html
import json
import re
import shlex
import tomllib
from pathlib import Path
from typing import Any

import pytest
from equity_calculator import __version__
from equity_calculator.__main__ import run

_ROOT = Path(__file__).resolve().parents[2]
_SITE = _ROOT / "docs" / "index.html"
_INSTALL = _ROOT / "docs" / "install.md"
_README = _ROOT / "README.md"
_PACKAGE = _ROOT / "equity_calculator" / "pyproject.toml"
_PACKAGE_README = _ROOT / "equity_calculator" / "README.md"
_REGISTRY_NAME = "io.github.BwL1289/equity-calculator"
# The plugin is the skills folder, so its manifest sits there; the marketplace stays at the root.
_PLUGIN = _ROOT / "skills" / ".claude-plugin" / "plugin.json"
_MARKETPLACE = _ROOT / ".claude-plugin" / "marketplace.json"
_GLAMA = _ROOT / "glama.json"
_GLAMA_SCHEMA = "https://glama.ai/mcp/schemas/server.json"
_CONTRIBUTING = _ROOT / "CONTRIBUTING.md"
_GUIDE_HEADING = "### Writing the SKILL.md"
_OLD_GUIDE = "docs/writing-a-skill.md"
_PAGE_SUFFIXES = frozenset({".html", ".json", ".md", ".template", ".toml", ".yaml", ".yml"})
_BUILD_FOLDERS = frozenset({".git", ".pytest_cache", ".venv", "htmlcov", "node_modules"})
_SKILLS = sorted(path.parent.name for path in (_ROOT / "skills").glob("*/SKILL.md"))
_ONES = "zero one two three four five six seven eight nine".split()
_NUMBER_WORDS = {
    word: value
    for value, word in enumerate(
        _ONES
        + "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
        + [f"twenty-{one}" for one in _ONES[1:]]
        + ["thirty"]
        + [f"thirty-{one}" for one in _ONES[1:]]
    )
}
# A count word may be hyphenated ("twenty-one"), so each pattern takes the whole word, hyphen included.
_SITE_SKILL_COUNT = re.compile(r"([\w-]+) skills for Claude and any MCP client")
_SITE_SCENARIO_COUNT = re.compile(r"Works ([\w-]+) equity questions exactly")
_README_SCENARIO_COUNT = re.compile(r"The `equity-calculator` skill covers ([\w-]+) scenarios")
_SITE_CARD = re.compile(r'<article class="card">')
# A command block on the site, then the output block the page shows for it, in page order.
_SITE_COMMAND = re.compile(r"<pre[^>]*><code>(equity_calculator .*?)</code></pre>", re.DOTALL)
_SITE_OUTPUT = re.compile(r'<pre\s+class="output"[^>]*><code>(.*?)</code></pre>', re.DOTALL)
_PAIRS = (
    "`vc-diligence-questions` reads `vc-partner-meeting`'s question bank, so load both folders.",
    "`vc-prospective-investor-update` reads `vc-current-investor-update`'s metric rules file, so load both folders.",
)
_COPY_EVERY_FOLDER = "cp -r founder-deal-skills/skills/* ~/.claude/skills/"
_LOAD_EVERY_FOLDER = "every folder under `skills/`"
_STILL_TO_COME = "to come"


def _site() -> str:
    return _SITE.read_text(encoding="utf-8")


def _number(word: str) -> int:
    return _NUMBER_WORDS[word.lower()]


def _site_examples() -> list[tuple[str, list[str]]]:
    text = _site()
    commands = [html.unescape(body) for body in _SITE_COMMAND.findall(text)]
    outputs = [html.unescape(body).splitlines() for body in _SITE_OUTPUT.findall(text)]
    assert len(commands) == len(outputs), (len(commands), len(outputs))
    return [
        (" ".join(part.strip().removesuffix("\\").strip() for part in command.splitlines()), shown)
        for command, shown in zip(commands, outputs, strict=True)
    ]


_EXAMPLES = _site_examples()


def test_the_site_has_one_card_per_skill_folder() -> None:
    text = _site()

    assert len(_SITE_CARD.findall(text)) == len(_SKILLS)
    for name in _SKILLS:
        assert text.count(f"<h3><code>{name}</code></h3>") == 1, name


def test_the_site_links_every_skill_from_its_card_and_the_link_list() -> None:
    text = _site()

    for name in _SKILLS:
        assert text.count(f"/blob/main/skills/{name}/SKILL.md") == 2, name


def test_the_site_says_how_many_skills_there_are() -> None:
    match = _SITE_SKILL_COUNT.search(_site())

    assert match is not None
    assert _number(match.group(1)) == len(_SKILLS)


def test_the_site_counts_the_scenarios_as_the_readme_does() -> None:
    site = _SITE_SCENARIO_COUNT.search(_site())
    readme = _README_SCENARIO_COUNT.search(_README.read_text(encoding="utf-8"))

    assert site is not None and readme is not None
    assert _number(site.group(1)) == _number(readme.group(1))


def test_the_site_s_lede_names_the_equity_and_the_sale_beside_the_raise() -> None:
    """The pack runs from the founder stock to an offer to buy the company, not only a fundraise, so the lede names
    all three, and the last stage card says the offer is read term by term."""
    match = re.search(r'<p class="lede">(.*?)</p>', _site(), re.DOTALL)

    assert match is not None
    lede = " ".join(match.group(1).split())
    assert "take you through your equity, your raise and your sale, from your side of the table" in lede
    assert "Read an acquisition offer term by term, with what each holder takes home." in " ".join(_site().split())


def test_the_site_has_its_two_calculator_examples() -> None:
    assert [command.split()[1] for command, _ in _EXAMPLES] == ["investor", "deal_check"]


@pytest.mark.parametrize(("command", "shown"), _EXAMPLES, ids=[command.split()[1] for command, _ in _EXAMPLES])
async def test_each_site_example_prints_every_line_it_shows(command: str, shown: list[str]) -> None:
    printed = (await run(shlex.split(command)[1:])).splitlines()

    missing = [line for line in shown if line not in printed]
    assert missing == []


def test_the_install_guide_loads_every_folder_and_both_pairs() -> None:
    install = _INSTALL.read_text(encoding="utf-8")
    readme = _README.read_text(encoding="utf-8")

    assert _COPY_EVERY_FOLDER in install
    assert _LOAD_EVERY_FOLDER in install
    for line in _PAIRS:
        assert line in install, line
        assert line in readme, line


def test_the_plugin_descriptions_promise_nothing_still_to_come() -> None:
    plugin = json.loads(_PLUGIN.read_text(encoding="utf-8"))
    marketplace = json.loads(_MARKETPLACE.read_text(encoding="utf-8"))
    descriptions = [plugin["description"], marketplace["metadata"]["description"]]
    descriptions += [entry["description"] for entry in marketplace["plugins"]]

    for description in descriptions:
        assert _STILL_TO_COME not in description, description


# The images the site loads from elsewhere: the M8ven verified badge (its verified-only variant, with no grade),
# which the listing serves live, the Serverdex listing badge, whose link makes that listing live, and the MCPRush
# listing card (380 by 200), which MCPRush serves live. Any other remote image fails the test below.
_REMOTE_IMAGES = frozenset(
    {
        "https://m8ven.ai/badge/mcp/bwl1289/founder-deal-skills?variant=verified",
        "https://serverdex.io/brand/badge.svg",
        "https://mcprush.com/badge/equity-calculator-mcp/card.svg",
        "https://www.claudepluginhub.com/badge/bwl1289-ai-vc-skills",
    }
)


def test_every_image_the_site_shows_is_served_from_its_own_folder() -> None:
    """Pages serves docs/ only, so each image the page loads must sit in docs/, both demo recordings included; the
    exceptions are the M8ven verified badge, the Serverdex listing badge and the MCPRush listing card, named in full."""
    sources = re.findall(r'<img[^>]*?\ssrc="([^"]+)"', _site(), flags=re.DOTALL)

    assert {"demo-claude.gif", "demo-cli.gif"} <= set(sources)
    assert _REMOTE_IMAGES <= set(sources)
    for source in (s for s in sources if s not in _REMOTE_IMAGES):
        assert "://" not in source and not source.startswith(("/", "..")), source
        assert (_SITE.parent / source).is_file(), source


def _json(*parts: str) -> dict[str, Any]:
    return json.loads(_ROOT.joinpath(*parts).read_text(encoding="utf-8"))


def _project() -> dict[str, Any]:
    return tomllib.loads(_PACKAGE.read_text(encoding="utf-8"))["project"]


def test_the_five_versions_a_release_moves_are_the_same() -> None:
    plugin = _json("skills", ".claude-plugin", "plugin.json")
    registry = _json("server.json")
    started = plugin["mcpServers"]["equity_calculator"]["args"][3]

    versions = {
        "the plugin": plugin["version"],
        "the marketplace": _json(".claude-plugin", "marketplace.json")["metadata"]["version"],
        "the marketplace's plugin entry": _json(".claude-plugin", "marketplace.json")["plugins"][0]["version"],
        "the package": _project()["version"],
        # What --version prints and each Check it yourself text names: the package's version, as its own code holds it.
        "the package's __version__": __version__,
        "server.json": registry["version"],
        "server.json's package": registry["packages"][0]["version"],
        "the version the plugin starts": started.removeprefix("equity_calculator=="),
    }
    assert set(versions.values()) == {plugin["version"]}, versions


def test_the_plugin_starts_its_own_version_of_the_server_from_pypi() -> None:
    plugin = _json("skills", ".claude-plugin", "plugin.json")
    server = plugin["mcpServers"]["equity_calculator"]
    project = _project()

    assert server["command"] == "uvx"
    # uv starts a tool on the Python its own discovery finds, not one the package's requires-python names: where that
    # was 3.11, the server did not install, so the plugin asks for 3.12, as the README's `claude mcp add` line does.
    # `--from` and not a bare `equity_calculator==<version>`: uv 0.4.30 refused the bare form as a package name.
    assert server["args"] == [
        "--python",
        "3.12",
        "--from",
        f"{project['name']}=={plugin['version']}",
        "equity_calculator",
        "mcp",
    ]
    assert project["requires-python"] == ">=3.12"
    assert project["scripts"]["equity_calculator"] == "equity_calculator.__main__:main"


def test_the_registry_entry_starts_the_server_the_plugin_starts() -> None:
    registry = _json("server.json")
    package = registry["packages"][0]
    project = _project()

    assert registry["name"] == _REGISTRY_NAME
    # The registry refuses a longer description.
    assert len(registry["description"]) <= 100
    assert len(registry["packages"]) == 1
    assert (package["registryType"], package["runtimeHint"]) == ("pypi", "uvx")
    assert package["transport"] == {"type": "stdio"}
    # A client runs `uvx --python 3.12 <identifier>@<version> mcp`, and uvx looks for a command spelled like the
    # identifier: PyPI takes `equity-calculator` for the same package, but the package has no command of that name.
    assert package["identifier"] == project["name"]
    assert package["identifier"] in project["scripts"]
    assert package["runtimeArguments"] == [{"type": "named", "name": "--python", "value": "3.12"}]
    assert package["packageArguments"] == [{"type": "positional", "value": "mcp"}]


def test_the_package_readme_carries_the_registry_name_on_its_own_line() -> None:
    """The registry looks for it, in this letter case, on the package's PyPI page before it lists the server."""
    lines = _PACKAGE_README.read_text(encoding="utf-8").splitlines()

    assert _project()["readme"] == _PACKAGE_README.name
    assert [line for line in lines if "mcp-name:" in line] == [f"<!-- mcp-name: {_REGISTRY_NAME} -->"]


def test_every_link_in_the_package_readme_works_on_pypi() -> None:
    """PyPI shows the README away from the repository, so a relative link there leads nowhere."""
    text = _PACKAGE_README.read_text(encoding="utf-8")
    targets = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:href|src)="([^"]+)"', text)

    assert targets
    assert [target for target in targets if not target.startswith(("https://", "#"))] == []


def test_the_package_readme_names_the_repository_only_in_github_addresses() -> None:
    """A published page cannot be changed, and GitHub redirects a renamed repository's addresses, not install lines."""
    text = _PACKAGE_README.read_text(encoding="utf-8")

    assert "founder-deal-skills" not in re.sub(
        r"(?<=[(\"])https://github\.com/BwL1289/founder-deal-skills(?=[/#)\"])", "", text
    )


def test_the_package_links_survive_a_rename_of_the_repository() -> None:
    """A published version's links cannot be changed; GitHub redirects a renamed repository's own pages only."""
    for label, url in _project()["urls"].items():
        assert url.startswith("https://github.com/BwL1289/founder-deal-skills"), label


def test_an_edited_module_rebuilds_a_server_started_from_the_folder() -> None:
    """uv rebuilds a local package when a cache-key file changes: the package's pyproject.toml and every module."""
    keys = tomllib.loads(_PACKAGE.read_text(encoding="utf-8"))["tool"]["uv"]["cache-keys"]

    assert {"file": "pyproject.toml"} in keys
    assert {"file": "src/**/*.py"} in keys


def test_the_glama_file_at_the_root_names_the_repository_owner_as_its_maintainer() -> None:
    glama = json.loads(_GLAMA.read_text(encoding="utf-8"))
    owner = (
        json.loads(_PLUGIN.read_text(encoding="utf-8"))["repository"].removeprefix("https://github.com/").split("/")[0]
    )

    assert owner == "BwL1289"
    assert glama == {"$schema": _GLAMA_SCHEMA, "maintainers": [owner]}


def _text_pages() -> set[Path]:
    """Every page, template and metadata file in the checkout that could link to another, build output left out."""
    return {
        path
        for path in _ROOT.rglob("*")
        if path.suffix in _PAGE_SUFFIXES
        and not _BUILD_FOLDERS.intersection(path.relative_to(_ROOT).parts)
        and path.is_file()
    }


def test_the_guide_to_writing_a_skill_is_a_section_of_contributing_and_every_link_finds_it() -> None:
    """GitHub's anchor for a heading: lowercase, punctuation but hyphens dropped, each space a hyphen."""
    contributing = _CONTRIBUTING.read_text(encoding="utf-8")
    title = _GUIDE_HEADING.removeprefix("### ")
    anchor = "#" + re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")

    assert anchor == "#writing-the-skillmd"
    assert contributing.splitlines().count(_GUIDE_HEADING) == 1
    assert not (_ROOT / _OLD_GUIDE).exists()
    assert f"]({anchor})" in contributing
    assert f"](CONTRIBUTING.md{anchor})" in _README.read_text(encoding="utf-8")
    assert f"](CONTRIBUTING.md{anchor})" in (_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    pages = _text_pages()
    assert {_README, _CONTRIBUTING, _INSTALL, _SITE, _ROOT / "template" / "SKILL.md.template"} <= pages
    for page in pages - {_ROOT / "CHANGELOG.md"}:  # which records the move by the old page's name
        assert _OLD_GUIDE.removeprefix("docs/") not in page.read_text(encoding="utf-8"), page
