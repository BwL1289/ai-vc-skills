# Security

## What runs on your machine

- The skills are Markdown instructions; they run nothing by themselves.
- The MCP server (`equity_calculator mcp`, or `equity_calculator_mcp`) runs locally over stdio and makes no network
  calls. The package's own code reads no files; the MCP library it runs on reads a `.env` file in the folder the
  server starts in, and its `FASTMCP_*` environment variables (no value there changes this server's settings).
- The server writes nothing unless it is started with an output folder (the plugin starts it without one). With one,
  it writes each new workbook there, and the Excel library writes and deletes a short-lived file in the system's
  temporary folder while saving.
- The Claude Code plugin starts the server with `uvx`, which downloads the `equity_calculator` package, at the exact
  version the plugin names, and its dependencies (Pydantic, openpyxl and the MCP SDK) from PyPI the first time. A pip
  install downloads the same, an install for the command line alone included: the MCP SDK is a dependency of the
  package, though a scenario never loads it.
- The package on PyPI is built and uploaded by this repository's
  [publishing workflow](.github/workflows/publish-pypi.yml) from a tagged release, with PyPI's Trusted Publishing: no
  upload token is stored in the repository.

No document, deal term or result leaves your machine through this repository's code. What your AI client sends to
its model provider is governed by that client.

## Reporting a vulnerability

Please report security problems privately through GitHub's
[private vulnerability reporting](https://github.com/BwL1289/ai-vc-skills/security/advisories/new) rather than in a
public issue. Include what you ran, what happened, and what you expected.
