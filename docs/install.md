# Installing Founder Deal Skills

The skills are Markdown instructions; the numbers come from the `equity_calculator` MCP server. Pick your client.

## Claude Code

```
/plugin marketplace add BwL1289/founder-deal-skills
/plugin install founder-deal-skills@founder-deal-skills
```

On Claude Code 2.1.275 or later, one line does both: `/plugin install founder-deal-skills --marketplace BwL1289/founder-deal-skills`.
From a terminal, the same two steps are:

```
claude plugin marketplace add BwL1289/founder-deal-skills
claude plugin install founder-deal-skills@founder-deal-skills
```

The plugin adds every skill in `skills/` and the MCP server, which it starts with
[`uvx`](https://docs.astral.sh/uv/getting-started/installation/) on Python 3.12 (`--python 3.12`, as in
[the skills installer's section](#any-agent-with-the-skills-installer)); install uv first. `uvx` downloads the server
from [PyPI](https://pypi.org/project/equity_calculator/) the first time, at the plugin's own version and no other: the
server those skills were released with. Check it with `/mcp`: the server `equity_calculator` should be connected. Update
later with `/plugin marketplace update founder-deal-skills`.

## Skills that load in pairs

Every install below that uses the skills loads their folders by hand or with the skills installer, so load every folder
under `skills/`. Two skills read a file in another skill's folder, so the folders must sit side by side:

- `vc-diligence-questions` reads `vc-partner-meeting`'s question bank, so load both folders.
- `vc-prospective-investor-update` reads `vc-current-investor-update`'s metric rules file, so load both folders.

When the other folder is missing, the skill says so in one line and names the folder to add.

## Any agent, with the skills installer

The [skills](https://www.npmjs.com/package/skills) installer (Node.js 22.20 or later) puts the skills in Claude Code,
Codex, Cursor and many other agents:

```
npx -y skills add BwL1289/founder-deal-skills
```

It asks which skills to install and for which agents: take every skill, so both pairs above work. It installs into the
current project, in `.agents/skills/` with links from the folders of agents that read their own, such as
`.claude/skills/`; add `-g` to install for every project. It installs the skills only, not the calculator, so add the
MCP server too. In Claude Code, with [uv](https://docs.astral.sh/uv/getting-started/installation/) installed:

```
claude mcp add equity_calculator -- uvx --python 3.12 equity_calculator@latest mcp
```

`equity_calculator mcp` starts the calculator's MCP server: the same server as the `equity_calculator_mcp` command,
which a pip install below also puts on the PATH. `@latest` asks PyPI for the newest version each time the server starts;
without it, `uvx` keeps the version it downloaded first, and an old server lacks the tools newer skills call. To stay on
one version, which then starts without a network once downloaded, name it instead: `equity_calculator@<version>`.
`--python 3.12` asks uv for Python 3.12, which uv downloads when none is installed. Without it, uv runs a tool on the
Python its usual discovery finds ([uv's tools guide](https://docs.astral.sh/uv/concepts/tools/)), and where that was
Python 3.11 the server did not install: the package needs 3.12 or later. Other clients take the `mcpServers` entry
below.

## Claude Desktop

1. Install the package (Python 3.12 or later):

   ```
   pip install equity_calculator
   ```

2. Add the server to `claude_desktop_config.json` (Settings, Developer, Edit Config) and restart Claude Desktop:

   ```json
   {
     "mcpServers": {
       "equity_calculator": { "command": "equity_calculator_mcp" }
     }
   }
   ```

   If Claude Desktop cannot find the command, give its full path (`which equity_calculator_mcp`).

   The package brings the MCP SDK with it. A line that names the `mcp` extra, `equity_calculator[mcp]`, as earlier
   versions of this guide did, still works: the extra is kept, empty.

3. For the skills themselves, download the repository (`git clone https://github.com/BwL1289/founder-deal-skills`), zip
   every folder under `skills/` (one zip per folder) and upload each in Claude's skills settings, both folders of each
   pair above included.

## Cursor, Windsurf and other MCP clients

Install the package as above, then add the same `mcpServers` entry to the client's MCP settings (Cursor:
`~/.cursor/mcp.json`). Clients that read Agent Skills can load every folder under `skills/` from a copy of each folder
in their skills directory, side by side, so each pair above works; the skills installer above makes those copies.

## Claude Code without the plugin

The skills installer and `claude mcp add` above do this with uv. With pip instead:

```
pip install equity_calculator
claude mcp add equity_calculator -- equity_calculator_mcp
git clone https://github.com/BwL1289/founder-deal-skills
cp -r founder-deal-skills/skills/* ~/.claude/skills/
```

## The command line only

```
pip install equity_calculator
equity_calculator investor --equity-percent 7 --outcome-multiplier 1.10
```

The same install also brings the MCP SDK, a dependency of the package, so `equity_calculator mcp` can start the MCP
server; a scenario never loads it and needs only Pydantic and openpyxl. Add `--xlsx deal.xlsx` to any scenario for the
workbook.

## From a clone

```
git clone https://github.com/BwL1289/founder-deal-skills
cd founder-deal-skills
python3.12 -m venv .venv
. .venv/bin/activate
pip install -e "./equity_calculator[dev]"
```

To try the plugin from the clone in Claude Code: `/plugin marketplace add ./`, then
`/plugin install founder-deal-skills@founder-deal-skills`. Its skills are the clone's, but its server is the published one, from PyPI;
to run the clone's own server, see [Changing the calculator](../CONTRIBUTING.md#changing-the-calculator). The plugin is
the clone's `skills` folder, which holds its manifest (`skills/.claude-plugin/plugin.json`); the marketplace at the
root (`.claude-plugin/marketplace.json`) takes it from there, so `claude --plugin-dir skills` loads it for one session
without installing it.
