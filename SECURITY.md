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
- The website's playground (`docs/playground/`) runs the calculator in your browser with Pyodide. The first run
  downloads Pyodide 314.0.8 and Pydantic from cdn.jsdelivr.net; your browser checks each file against a hash pinned in
  the page (the packages against the hashes in Pyodide's pinned lock file). Pyodide's two JavaScript modules are checked
  through the page's import map, which only Chrome and Edge 127+, Firefox 138+ and Safari 18+ enforce, so the page first
  imports a probe pinned to a hash it does not have: a browser that loads it is told it is too old and downloads
  nothing, and when the page cannot fetch the probe as JavaScript first (a failed download, a blocker, the wrong type),
  or cannot import a second module pinned to its own hash beside the probe, the refused import proves nothing, so it
  downloads nothing either. One case still reads as a check: a failure that refuses the probe's import alone, in a
  browser too old to check. The page also counts visits with GoatCounter, which sets no cookies. It loads GoatCounter's
  versioned script, `count.v5.js`, pinned to the hash GoatCounter publishes for it, so your browser runs it only if its
  bytes match, and that script sends one request a visit to the pack's counter, `eugoinc.goatcounter.com`: a fixed path,
  `/founder-deal-skills/playground/`, in place of the page's address, any query string the address has (the playground writes
  none), the page you came from, the page's title and your screen's size; like any web request, it also reaches GoatCounter with your IP address and browser details. It never sends what follows the #, where a
  link carries a calculator answer's inputs, and it counts nothing from localhost. The site's main page has no counter.
  The page's Content-Security-Policy lets it load and fetch only its own files, that one CDN folder, that one script and
  that one count address. What you type is worked in the page and sent nowhere.

No document, deal term or result leaves your machine through this repository's code. What your AI client sends to
its model provider is governed by that client.

## Reporting a vulnerability

Please report security problems privately, never with their details in a public issue. Open an
[issue](https://github.com/BwL1289/founder-deal-skills/issues/new) that only asks for a private contact, with no details
of the problem, and send your report to the contact a maintainer gives in reply. If the link to GitHub's
[private vulnerability reporting](https://github.com/BwL1289/founder-deal-skills/security/advisories/new) opens a form
for you, you can report there instead. Either way, include what you ran, what happened, and what you expected.
