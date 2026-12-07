"""Check the browser playground in a real browser: each tab prints what the command line prints, and nothing leaks.

Opt-in, outside the default test run (CI has no browser): it needs Playwright for Python and its Chromium
(``pip install playwright && python -m playwright install chromium``), and the network, for the pinned Pyodide CDN.
It serves ``docs/`` from a local static server, opens ``/playground/`` and checks:

- each tab's prefilled made-up example, run in the browser, prints exactly what its command prints
  (``python -m equity_calculator ...``, run with ``--cli-python`` on ``equity_calculator/src``), and an edited trap
  (the deck's founders' percent changed to 60) prints what the edited command prints;
- the trap's verdict is shown as the calculator prints it, and a value the command line's reader refuses is named at
  its field, with the last answer hidden; a refusal names each field by its label and keeps its plain words;
- every tab's result card is a PNG of the inputs of the run and its figures, ending with the not-advice line and the
  pack's name (what the canvas draws is recorded), and a founder split with a role changed, a role cleared and a
  founder added still shows every founder's figures; after an edit without a new run the Copy buttons are off until
  the form matches the run again or the calculator runs again;
- the exit tab shows what each holder takes home, under the card's note that the common stock is the founders', the
  common stock first, with $0.00 at the made-up $465,000,000 sale, and the total paid out last; its cap table and
  preferences start folded and open on a refusal inside them; an edited sale price prints what the edited command
  prints; its Check it yourself command prints the report it shows, and its link opens the tab again with the same
  inputs and the same report;
- the visit counter's pinned script loads, and the address it would count for a link carrying inputs is the fixed
  path, with nothing after the #;
- every request the page makes goes to the page's own server, the pinned Pyodide folder or GoatCounter's pinned counter
  script (it counts nothing from 127.0.0.1), none sends a body, a CDN file whose bytes do not match its pinned hash is
  refused (``pyodide.asm.wasm`` through fetch, ``pyodide.mjs`` through the import map), a browser that ignores
  import-map hashes is refused before anything is downloaded (simulated by serving ``integrity-probe.mjs`` empty, which
  matches its pin), and so is any browser when the probe does not arrive as JavaScript (a 404, the wrong type, a failed
  download) or when its plain fetch arrives but the module imports fail (a blocker scoped to script requests, which
  refuses ``integrity-ok.mjs`` too), either of which would otherwise read as a check;
- the page fits a 375px-wide screen (the trap and the exit tab), follows dark mode, and copies the result card as a
  PNG image.

    python scripts/playground_browser_check.py [--cli-python PYTHON] [--shots DIR] [--chromium BINARY]

It prints one line per check and exits 1 when any fails. ``--shots`` saves screenshots and the copied card there.
"""

from __future__ import annotations

import argparse
import base64
import functools
import http.server
import importlib
import json
import os
import shlex
import struct
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SPECS = json.loads((DOCS / "playground" / "scenarios.json").read_text(encoding="utf-8"))
CDN = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/"
# GoatCounter's visit counter: its pinned script, the one address it sends a visit to, and the fixed path it counts.
# It counts nothing from 127.0.0.1, so this check sees the script load but never a count.
COUNTER_SCRIPT = "https://gc.zgo.at/count.v5.js"
COUNTER_ENDPOINT = "https://eugoinc.goatcounter.com/count"
COUNTER_PATH = "/ai-vc-skills/playground/"
FIRST_RUN_TIMEOUT_MS = 180_000
RUN_TIMEOUT_MS = 30_000
MOBILE_WIDTH = 375
DARK_BACKGROUND = "rgb(13, 17, 23)"
CARD_WIDTH = 2160
EDITED_HOLDER_PERCENT = "60"
EXAMPLE_RAISE = "3000000"
EDITED_RAISE = "5000000"
PROBE = "integrity-probe.mjs"
CONTROL = "integrity-ok.mjs"
TAMPERED = ("pyodide.asm.wasm", "pyodide.mjs")
# Every string the result card's canvas draws, recorded for the card checks.
RECORD_CANVAS = """
window.__drawn = [];
const fillText = CanvasRenderingContext2D.prototype.fillText;
CanvasRenderingContext2D.prototype.fillText = function (text, ...rest) {
  window.__drawn.push(String(text));
  return fillText.call(this, text, ...rest);
};
"""
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# The PNG on the clipboard, as base64.
CLIPBOARD_PNG = """async () => {
    const items = await navigator.clipboard.read();
    const blob = await items[0].getType("image/png");
    const bytes = new Uint8Array(await blob.arrayBuffer());
    let text = "";
    for (const byte of bytes) text += String.fromCharCode(byte);
    return btoa(text);
}"""
# For the tabs whose lists hold lists: rows the card must draw for the made-up example, nested items numbered "1.1.".
NESTED_CARD_ROWS = {
    "paths": ("1. Funding path", "1.1. Priced round", "1.2. Priced round", "2.1. Priced round", "$11,555,555.56"),
    "sheets": (
        "1. Term sheet",
        "2. Term sheet",
        "liquidation preference (standard: 1x, non-participating)",
        "$1.250000",
    ),
}
# The founder split with a role changed, a role cleared and a fourth founder: each founder's two figures, then the totals.
EDITED_FOUNDERS_FIGURES = [
    ("Founder 1: whole shares", "3,600,000"),
    ("Founder 1: of fully diluted", "36.0000%"),
    ("Founder 2 (COO): whole shares", "2,700,000"),
    ("Founder 2 (COO): of fully diluted", "27.0000%"),
    ("Founder 3: whole shares", "1,800,000"),
    ("Founder 3: of fully diluted", "18.0000%"),
    ("Founder 4: whole shares", "900,000"),
    ("Founder 4: of fully diluted", "9.0000%"),
    ("Founder stock (N)", "9,000,000"),
    ("Reserve (R)", "1,000,000"),
    ("Fully diluted shares (FD)", "10,000,000"),
]
FIGURES_HEADING = "THE CALCULATOR'S FIGURES"
# Founder 1's percent raised from 50 to 55: the refusal as the page shows it, field names as labels, plain words kept.
PERCENTS_OFF_REFUSAL = (
    "percents_do_not_add_to_100: the founders' percents add up to 105, not 100: give percents of the founder stock that "
    "add up to exactly 100, or give each founder points (“Points (instead of a percent)”) instead, which are normalised "
    "(1, 1, 1 for three equal founders). Percents of the whole company, with the reserve counted in them, go in as "
    "points, with the reserve as “Option-pool reserve, percent of FD”"
)
# The card's last two lines, as playground.js draws them.
CARD_LINE = "Exact arithmetic on your inputs, not advice."
CARD_SOURCE = "ai-vc-skills"
# The exit tab: its made-up sale, the founders' (the common stock's) take-home there, and an edited price.
EXIT_PRICE = "$465,000,000"
EXIT_COMMON = ("Common stock's payout", "$0.00")
EXIT_TOTAL = ("Total paid out", "$465,000,000.00")
EDITED_EXIT_PRICE = "1000000000"
# Inputs a link can carry that the calculator refuses inside the exit tab's folded cap table (no common shares).
REFUSED_EXIT_INPUTS = {"exit_amount": "465000000", "common_shares": "0", "classes": []}


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    # The base class's own signature (its parameter is named ``format``), so the override stays compatible.
    def log_message(self, format: str, *args: Any) -> None:
        return


def _serve(directory: Path) -> tuple[http.server.ThreadingHTTPServer, str]:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_QuietHandler, directory=directory))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def _cli(python: str, argv: Sequence[str]) -> str:
    """What ``equity_calculator ARGV`` prints, run from src with ``python``."""
    env = {**os.environ, "PYTHONPATH": str(ROOT / "equity_calculator" / "src")}
    completed = subprocess.run(
        [python, "-m", "equity_calculator", *argv], capture_output=True, text=True, env=env, check=True
    )
    return completed.stdout.removesuffix("\n")


def _command(tab: dict[str, Any]) -> list[str]:
    return shlex.split(tab["command"])[1:]


class _Checks:
    def __init__(self) -> None:
        self.failed = 0

    def check(self, name: str, passed: bool, detail: str = "") -> None:
        print(f"{'PASS' if passed else 'FAIL'}  {name}{f': {detail}' if detail else ''}")
        if not passed:
            self.failed += 1


def _run_tab(page: Any, tab_id: str, timeout: int) -> str:
    """Select the tab, press Run, wait for the answer and return the report the page shows."""
    page.click(f"#tab-{tab_id}")
    panel = page.locator(f"#panel-{tab_id}")
    panel.get_by_role("button", name="Run the calculator").click()
    panel.locator("section.result").wait_for(state="visible", timeout=timeout)
    page.wait_for_function(
        "(id) => !document.querySelector(`#panel-${id} button[type=submit]`).disabled", arg=tab_id, timeout=timeout
    )
    return panel.locator("pre.report").text_content() or ""


def _copy_card(page: Any, panel: Any) -> list[str]:
    """Press Copy result as image, wait for its status line, and return every string the card's canvas drew."""
    # The card's own status line, a child of the result (the Check it yourself part has one of its own).
    status = panel.locator("section.result > p.status")
    status.evaluate("(node) => { node.textContent = ''; }")
    page.evaluate("() => { window.__drawn = []; }")
    panel.get_by_role("button", name="Copy result as image").click()
    status.filter(has_text="image").wait_for(timeout=RUN_TIMEOUT_MS)
    return page.evaluate("() => window.__drawn")


def _png_size(data: bytes) -> tuple[int, int]:
    assert data[:8] == PNG_SIGNATURE, "not a PNG"
    return struct.unpack(">II", data[16:24])


def _founders_checks(page: Any, checks: _Checks, shots: Path | None) -> None:
    """An edited founder split's card still holds every founder, and a refused split reads as the calculator wrote it."""
    page.click("#tab-founders")
    founders = page.locator("#panel-founders")
    roles = founders.get_by_label("Role", exact=True)
    percents = founders.get_by_label("Percent of the founder stock", exact=True)
    roles.nth(0).fill("")
    roles.nth(1).fill("COO")
    percents.nth(0).fill("40")
    founders.get_by_role("button", name="Add a founder").click()
    percents.nth(3).fill("10")
    _run_tab(page, "founders", RUN_TIMEOUT_MS)
    drawn = _copy_card(page, founders)
    figures = drawn[drawn.index(FIGURES_HEADING) + 1 : -2]
    checks.check(
        "founders: with a role changed, a role cleared and a founder added, the card holds every founder's figures",
        figures == [text for row in EDITED_FOUNDERS_FIGURES for text in row],
        " | ".join(figures),
    )
    if shots is not None:
        (shots / "card-founders-edited-light.png").write_bytes(base64.b64decode(page.evaluate(CLIPBOARD_PNG)))

    founders.get_by_role("button", name="Reset to the example").click()
    percents.nth(0).fill("55")
    founders.get_by_role("button", name="Run the calculator").click()
    refusal = founders.locator(".errors li").first
    refusal.wait_for(timeout=RUN_TIMEOUT_MS)
    message = refusal.text_content() or ""
    checks.check(
        "founders: percents off 100 are refused in the calculator's words, each field it names by its label",
        message == PERCENTS_OFF_REFUSAL,
        message,
    )


def _exit_checks(page: Any, cli: Callable[[Sequence[str]], str], checks: _Checks, shots: Path | None) -> None:
    """What each holder takes home, founders first; the folded cap table; the Check it yourself command and link."""
    tab = next(each for each in SPECS["tabs"] if each["id"] == "exit")
    page.click("#tab-exit")
    panel = page.locator("#panel-exit")
    folded = panel.locator("details.more").first
    checks.check(
        "exit: the cap table and the preferences start folded, under a summary of their own",
        not folded.evaluate("(node) => node.open")
        and (folded.locator("summary").text_content() or "") == tab["more_label"],
    )
    first = panel.locator(".summary tbody tr").first
    shown = ((first.locator("th").text_content() or ""), (first.locator("td").text_content() or ""))
    checks.check(
        "exit: the take-home table leads with the common stock, the founders'", shown == EXIT_COMMON, str(shown)
    )
    note = panel.locator(".summary .summary-note").text_content() or ""
    total = panel.locator(".summary tfoot tr")
    totals = [(total.nth(index).locator("th").text_content(), total.nth(index).locator("td").text_content())
              for index in range(total.count())]
    checks.check(
        "exit: the card's note (common stock = the founders) sits above the table, which ends on its total",
        note == tab["card_note"] and totals == [EXIT_TOTAL],
        f"{note[:60]} | {totals}",
    )

    drawn = _copy_card(page, panel)
    joined = " ".join(drawn)
    wanted = [EXIT_PRICE, *EXIT_COMMON, "1. Preferred class", "non-participating", *EXIT_TOTAL]
    checks.check(
        "exit: the card draws the made-up sale and what each holder takes home",
        all(text in joined for text in wanted),
        ", ".join(text for text in wanted if text not in joined),
    )
    if shots is not None:
        (shots / "card-exit-light.png").write_bytes(base64.b64decode(page.evaluate(CLIPBOARD_PNG)))

    report = panel.locator("pre.report").text_content() or ""
    command = panel.locator("pre.command").text_content() or ""
    checks.check(
        "exit: the Check it yourself command prints the report the page shows",
        cli(shlex.split(command)[1:]) == report,
        command[:120],
    )
    panel.get_by_role("button", name="Copy a link to these inputs").click()
    link = page.evaluate("() => navigator.clipboard.readText()")
    opened = page.context.new_page()
    opened.goto(link)
    again = _run_tab(opened, "exit", RUN_TIMEOUT_MS)
    checks.check("exit: the copied link opens the tab with the same inputs and the same report", again == report, link)
    opened.close()

    panel.get_by_label("Sale price", exact=True).fill(EDITED_EXIT_PRICE)
    shown_report = _run_tab(page, "exit", RUN_TIMEOUT_MS)
    edited = [*_command(tab)]
    edited[edited.index("--exit-amount") + 1] = EDITED_EXIT_PRICE
    checks.check("exit: an edited sale price prints what the edited command prints", shown_report == cli(edited))

    panel.get_by_role("button", name="Reset to the example").click()

    # A link fills the folded fields too: one whose common shares the calculator refuses opens the fold on Run.
    refused = page.context.new_page()
    refused.goto(link.split("#")[0] + "#exit?inputs=" + quote(json.dumps(REFUSED_EXIT_INPUTS), safe=",:"))
    fold = refused.locator("#panel-exit details.more").first
    closed_before = not fold.evaluate("(node) => node.open")
    refused.locator("#panel-exit").get_by_role("button", name="Run the calculator").click()
    refusal = refused.locator("#panel-exit .field-error:not([hidden])").first
    refusal.wait_for(timeout=RUN_TIMEOUT_MS)
    checks.check(
        "exit: a refusal inside the folded cap table opens it, so the field it names shows",
        closed_before and fold.evaluate("(node) => node.open") and refusal.is_visible(),
        refusal.text_content() or "",
    )
    refused.close()


def _counter_checks(context: Any, base: str, checks: _Checks) -> None:
    """The counter's script runs (its bytes matched the pinned hash, the policy let it in), and the address it would
    count for a link carrying inputs is the fixed path, with nothing of what follows the #."""
    page = context.new_page()
    inputs = json.dumps({"investment": "3000000", "pre_money": "12000000"})
    # An async script runs before the load event goto waits for; one refused by its hash or the policy never runs.
    page.goto(f"{base}/playground/#trap?inputs=" + quote(inputs, safe=",:"))
    loaded = page.evaluate("() => typeof window.goatcounter?.url === 'function'")
    checks.check("the visit counter's pinned script loaded and ran", loaded)
    counted = page.evaluate("() => window.goatcounter?.url?.() ?? ''") if loaded else ""
    query = parse_qs(urlsplit(counted).query)
    checks.check(
        "the visit counter would count the fixed path alone, never the inputs after the #",
        counted.startswith(f"{COUNTER_ENDPOINT}?")
        and query.get("p") == [COUNTER_PATH]
        and not [part for part in ("inputs", "%23", "3000000", "trap") if part in counted],
        counted,
    )
    page.close()


def _main_page_checks(
    browser: Any, base: str, cli: Callable[[Sequence[str]], str], checks: _Checks, shots: Path | None
) -> None:
    context = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme="light")
    context.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
    context.add_init_script(RECORD_CANVAS)
    page = context.new_page()
    requests: list[Any] = []
    console: list[str] = []
    page.on("request", lambda request: requests.append(request))
    page.on("console", lambda message: console.append(f"{message.type}: {message.text}"))
    page.goto(f"{base}/playground/")

    for index, tab in enumerate(SPECS["tabs"]):
        started = time.monotonic()
        shown = _run_tab(page, tab["id"], FIRST_RUN_TIMEOUT_MS if index == 0 else RUN_TIMEOUT_MS)
        seconds = time.monotonic() - started
        expected = cli(_command(tab))
        checks.check(
            f"{tab['id']}: the prefilled example prints what `{' '.join(shlex.split(tab['command'])[:2])} ...` prints",
            shown == expected,
            f"{len(shown.splitlines())} lines, {seconds:.1f}s{'' if index else ' (Pyodide loaded on this first run)'}",
        )
        if shots is not None:
            page.locator(f"#panel-{tab['id']}").screenshot(path=str(shots / f"desktop-light-{tab['id']}.png"))
        drawn = _copy_card(page, page.locator(f"#panel-{tab['id']}"))
        checks.check(
            f"{tab['id']}: Copy result as image draws a card of the made-up inputs and the figures, ending with the "
            "not-advice line and the pack's name",
            "MADE-UP INPUTS" in drawn and FIGURES_HEADING in drawn and drawn[-2:] == [CARD_LINE, CARD_SOURCE],
            " | ".join(drawn[-2:]),
        )

    # A list inside a list item (a path's rounds) is drawn on numbered rows of its own, an object's fields in brackets.
    for tab_id, wanted in NESTED_CARD_ROWS.items():
        page.click(f"#tab-{tab_id}")
        drawn = _copy_card(page, page.locator(f"#panel-{tab_id}"))
        # The card wraps a long value onto several lines at spaces, so the drawn lines are read joined.
        joined = " ".join(drawn)
        missing = [text for text in wanted if text not in joined]
        broken = [line for line in drawn if "[object" in line or "undefined" in line]
        checks.check(
            f"{tab_id}: the card draws each nested item on a numbered row of its own, with the run's figures",
            not missing and not broken,
            ", ".join(missing + broken),
        )
        if shots is not None:
            card = base64.b64decode(page.evaluate(CLIPBOARD_PNG))
            (shots / f"card-{tab_id}-light.png").write_bytes(card)

    _founders_checks(page, checks, shots)
    _exit_checks(page, cli, checks, shots)

    page.click("#tab-trap")
    trap = page.locator("#panel-trap")
    verdict = trap.locator("p.verdict").text_content() or ""
    checks.check(
        "trap: the verdict shows as the calculator prints it", verdict.startswith("Overall verdict: mismatch"), verdict
    )

    drawn = _copy_card(page, trap)
    card = base64.b64decode(page.evaluate(CLIPBOARD_PNG))
    width, height = _png_size(card)
    checks.check(
        "trap: Copy result as image puts a PNG card on the clipboard", width == CARD_WIDTH, f"{width}x{height}"
    )
    if shots is not None:
        (shots / "card-trap-light.png").write_bytes(card)
    wanted = {"MADE-UP INPUTS", "$3,000,000", "$1.058824", "60.0000%", "mismatch", SPECS["tabs"][0]["card_note"]}
    checks.check(
        "trap: the card draws the run's inputs and figures, labelled made-up, and who the holder group is",
        wanted <= set(drawn),
        ", ".join(sorted(wanted - set(drawn))),
    )
    checks.check(
        "trap: the card ends with the not-advice line, then the pack's name",
        drawn[-2:] == [CARD_LINE, CARD_SOURCE],
        " | ".join(drawn[-2:]),
    )

    raise_field = trap.get_by_label("Raise", exact=True)
    copies = [trap.get_by_role("button", name=name) for name in ("Copy result as image", "Copy the report as text")]
    stale = trap.locator(".stale-note")
    raise_field.fill(EDITED_RAISE)
    checks.check(
        "trap: an edit without a new run turns both Copy buttons off and says the figures are for the inputs run",
        all(button.is_disabled() for button in copies) and stale.is_visible(),
    )
    raise_field.fill(EXAMPLE_RAISE)
    checks.check(
        "trap: undoing the edit turns Copy back on (the form matches the run again)",
        not any(button.is_disabled() for button in copies) and stale.is_hidden(),
    )

    stated = trap.get_by_label("The deck says: founders' percent after")
    stated.fill(EDITED_HOLDER_PERCENT)
    shown = _run_tab(page, "trap", RUN_TIMEOUT_MS)
    edited = [*_command(SPECS["tabs"][0]), "--stated-holder-percent", EDITED_HOLDER_PERCENT]
    checks.check("trap: an edited input prints what the edited command prints", shown == cli(edited))
    provenance = trap.locator(".provenance").text_content()
    checks.check("trap: an edited form is labelled as the user's inputs", provenance == "Your inputs", str(provenance))
    drawn = _copy_card(page, trap)
    checks.check(
        "trap: the card of an edited run is labelled as the user's inputs and shows them as typed",
        "INPUTS" in drawn and "MADE-UP INPUTS" not in drawn and f"{EDITED_HOLDER_PERCENT}%" in drawn,
    )

    trap.get_by_role("button", name="Reset to the example").click()
    trap.get_by_role("button", name="Add a convertible note").click()
    notes = trap.get_by_role("heading", name="3. Convertible note")
    checks.check("trap: a note can be added to the SAFEs", notes.count() == 1)
    trap.get_by_role("button", name="Reset to the example").click()
    checks.check("trap: Reset brings back the made-up example", notes.count() == 0)
    trap.get_by_label("Raise", exact=True).fill("three million")
    trap.get_by_role("button", name="Run the calculator").click()
    refusal = trap.locator(".field-error:not([hidden])").first
    refusal.wait_for(timeout=RUN_TIMEOUT_MS)
    message = refusal.text_content() or ""
    checks.check(
        "trap: a refused value is named at its field", "must be a number, got 'three million'" in message, message
    )
    checks.check(
        "trap: a refused run hides the last answer, so no old figures can be copied",
        trap.locator("section.result").is_hidden(),
    )

    foreign = [
        request.url
        for request in requests
        if not (
            request.url.startswith((base, CDN, f"{COUNTER_ENDPOINT}?"))
            or request.url == COUNTER_SCRIPT
        )
    ]
    with_body = [request.url for request in requests if request.post_data]
    checks.check(
        "every request goes to the page's own server, the pinned Pyodide folder or GoatCounter's pinned counter",
        not foreign,
        ", ".join(foreign),
    )
    _counter_checks(context, base, checks)
    checks.check("no request sends a body", not with_body, ", ".join(with_body))
    cdn_files = sorted({request.url.removeprefix(CDN) for request in requests if request.url.startswith(CDN)})
    print(f"      CDN files loaded: {', '.join(cdn_files)}")
    urls = [request.url for request in requests]
    probe = next((index for index, url in enumerate(urls) if url.endswith(f"/playground/{PROBE}")), None)
    control = next((index for index, url in enumerate(urls) if url.endswith(f"/playground/{CONTROL}")), None)
    module = next((index for index, url in enumerate(urls) if url == f"{CDN}pyodide.mjs"), None)
    checks.check(
        "the page imported the integrity probe before Pyodide, and this browser refused it (it checks import-map hashes)",
        probe is not None and module is not None and probe < module,
        f"probe request {probe}, pyodide.mjs request {module}",
    )
    checks.check(
        "the page imported its control, pinned to its own hash, before Pyodide",
        control is not None and module is not None and control < module,
        f"control request {control}, pyodide.mjs request {module}",
    )
    # The probe is refused by design: its own integrity error is the check above, not a violation.
    violations = [
        line for line in console if ("Content Security Policy" in line or "integrity" in line) and PROBE not in line
    ]
    checks.check("no Content Security Policy or integrity error in the console", not violations, " | ".join(violations))
    context.close()


def _tamper_check(browser: Any, base: str, checks: _Checks, name: str) -> None:
    """A CDN file whose bytes differ from its pinned hash must stop the load."""
    context = browser.new_context()
    page = context.new_page()
    console: list[str] = []
    page.on("console", lambda message: console.append(message.text))

    def tampered(route: Any) -> None:
        response = route.fetch()
        body = bytearray(response.body())
        body[-1] ^= 0xFF
        route.fulfill(response=response, body=bytes(body))

    page.route(f"{CDN}{name}", tampered)
    page.goto(f"{base}/playground/")
    page.get_by_role("button", name="Run the calculator").first.click()
    errors = page.locator("#panel-trap .errors")
    errors.wait_for(state="visible", timeout=FIRST_RUN_TIMEOUT_MS)
    refused = page.locator("#panel-trap section.result").is_hidden()
    integrity = [line for line in console if name in line and ("integrity" in line.lower() or "digest" in line.lower())]
    checks.check(
        f"a tampered {name} is refused by its pinned hash",
        refused and bool(integrity),
        (integrity[0] if integrity else (errors.text_content() or ""))[:160],
    )
    context.close()


def _unchecked_browser_check(browser: Any, base: str, checks: _Checks) -> None:
    """A browser that ignores import-map hashes loads the probe: the page must say so and download nothing."""
    context = browser.new_context()
    page = context.new_page()
    requests: list[str] = []
    page.on("request", lambda request: requests.append(request.url))
    # Served empty, the probe matches its pin and loads, as it would in a browser that does not check the hashes.
    page.route(
        f"**/playground/{PROBE}", lambda route: route.fulfill(status=200, content_type="text/javascript", body="")
    )
    page.goto(f"{base}/playground/")
    page.get_by_role("button", name="Run the calculator").first.click()
    errors = page.locator("#panel-trap .errors")
    errors.wait_for(state="visible", timeout=RUN_TIMEOUT_MS)
    message = errors.text_content() or ""
    downloaded = [url for url in requests if url.startswith(CDN)]
    checks.check(
        "a browser that ignores import-map hashes is told so and downloads nothing from the CDN (simulated)",
        "does not check the hashes" in message and not downloaded,
        ", ".join(downloaded) or message[:160],
    )
    context.close()


def _probe_not_served_check(
    browser: Any, base: str, checks: _Checks, how: str, files: str, serve: Callable[[Any], None]
) -> None:
    """A probe the page cannot get as JavaScript proves nothing about the browser: the page must download nothing."""
    context = browser.new_context()
    page = context.new_page()
    requests: list[str] = []
    page.on("request", lambda request: requests.append(request.url))
    page.route(f"**/playground/{files}", serve)
    page.goto(f"{base}/playground/")
    page.get_by_role("button", name="Run the calculator").first.click()
    errors = page.locator("#panel-trap .errors")
    # A page that fails open loads Pyodide and shows an answer instead of an error: wait for either.
    page.locator("#panel-trap .errors:visible, #panel-trap section.result:visible").first.wait_for(
        timeout=FIRST_RUN_TIMEOUT_MS
    )
    message = (errors.text_content() or "") if errors.is_visible() else "the page loaded Pyodide and ran"
    downloaded = [url for url in requests if url.startswith(CDN)]
    checks.check(
        f"a probe {how} stops the load before anything is downloaded from the CDN",
        "could not load its own test files" in message and not downloaded,
        ", ".join(downloaded) or message[:160],
    )
    context.close()


def _imports_blocked(route: Any) -> None:
    """A blocker scoped to script requests: the probe's plain fetch arrives, empty as it would load unchecked, and the
    imports of the probe and the control both fail."""
    if route.request.resource_type == "script":
        route.abort()
    elif route.request.url.endswith(f"/{PROBE}"):
        route.fulfill(status=200, content_type="text/javascript", body="")
    else:
        route.continue_()


# Ways the probe can fail to arrive as JavaScript, in a browser that checks the hashes or one that does not: how, the
# files routed, and what they are answered with.
PROBE_NOT_SERVED: tuple[tuple[str, str, Callable[[Any], None]], ...] = (
    (
        "answered with a 404",
        PROBE,
        lambda route: route.fulfill(status=404, content_type="text/plain", body="not found"),
    ),
    ("served as text/plain", PROBE, lambda route: route.fulfill(status=200, content_type="text/plain", body="")),
    ("whose download fails", PROBE, lambda route: route.abort()),
    ("fetched as JavaScript whose module imports fail", "integrity-*.mjs", _imports_blocked),
)


def _mobile_and_dark_checks(browser: Any, base: str, checks: _Checks, shots: Path | None) -> None:
    for scheme in ("light", "dark"):
        context = browser.new_context(
            viewport={"width": MOBILE_WIDTH, "height": 812}, is_mobile=True, has_touch=True, color_scheme=scheme
        )
        page = context.new_page()
        page.goto(f"{base}/playground/")
        for index, tab_id in enumerate(("trap", "exit")):
            _run_tab(page, tab_id, RUN_TIMEOUT_MS if index else FIRST_RUN_TIMEOUT_MS)
            overflow = page.evaluate("() => document.documentElement.scrollWidth")
            checks.check(
                f"{MOBILE_WIDTH}px wide, {scheme}, {tab_id}: the page does not scroll sideways",
                overflow <= MOBILE_WIDTH,
                f"{overflow}px",
            )
        if scheme == "dark":
            background = page.evaluate("() => getComputedStyle(document.body).backgroundColor")
            checks.check("dark mode uses the site's dark background", background == DARK_BACKGROUND, background)
        if shots is not None:
            page.screenshot(path=str(shots / f"mobile-{scheme}.png"), full_page=True)
        context.close()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check docs/playground/ in a real browser (needs Playwright).")
    parser.add_argument("--cli-python", default=sys.executable, help="The Python that runs the command line.")
    parser.add_argument("--shots", type=Path, help="A folder for screenshots and the copied card.")
    parser.add_argument("--headed", action="store_true", help="Show the browser.")
    parser.add_argument("--chromium", help="A Chromium binary, when Playwright's own build is not installed.")
    args = parser.parse_args(argv)

    # Imported here, by name, so the default test run (which imports every module under scripts/) and the type check
    # need no Playwright: it is this opt-in check's own requirement, not the repository's.
    sync_playwright = importlib.import_module("playwright.sync_api").sync_playwright

    if args.shots is not None:
        args.shots.mkdir(parents=True, exist_ok=True)
    checks = _Checks()
    server, base = _serve(DOCS)
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=not args.headed, executable_path=args.chromium)
            print(f"      {browser.browser_type.name} {browser.version}, serving docs/ at {base}")
            _main_page_checks(browser, base, functools.partial(_cli, args.cli_python), checks, args.shots)
            for name in TAMPERED:
                _tamper_check(browser, base, checks, name)
            _unchecked_browser_check(browser, base, checks)
            for how, files, serve in PROBE_NOT_SERVED:
                _probe_not_served_check(browser, base, checks, how, files, serve)
            _mobile_and_dark_checks(browser, base, checks, args.shots)
            browser.close()
    finally:
        server.shutdown()

    print(f"{checks.failed} failed" if checks.failed else "all checks passed")
    return 1 if checks.failed else 0


if __name__ == "__main__":
    sys.exit(main())
