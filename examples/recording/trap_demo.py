"""Record and render the README's "See it catch a trap" recording.

    python examples/recording/trap_demo.py record        # writes assets/demo-trap.cast
    python examples/recording/trap_demo.py render dark   # writes assets/demo-trap-dark.gif from the cast
    python examples/recording/trap_demo.py render light  # writes assets/demo-trap-light.gif from the cast

``record`` runs ``examples/option-pool-shuffle.sh`` in a real terminal (bash in a pseudo-terminal, typed at a human
pace) and keeps everything the session prints as an asciicast v2 file. It needs the ``equity_calculator`` command on
PATH. ``render`` draws the recorded terminal (pyte) as HTML in headless Chromium, one frame every tenth of a second,
and joins the frames with ffmpeg. Only time changes: typing plays faster and pauses are capped, and every character on
screen is one the session printed. The GIF opens on the finished screen, which a README shows as its still image.

Neither step is part of the calculator. They need ``pip install pexpect pyte playwright``, ``playwright install
chromium`` and ffmpeg on PATH (or ``pip install imageio-ffmpeg``); ``TRAP_DEMO_CHROMIUM`` may name the Chromium to use.
``equity_calculator/tests/test_readme_trap_demo.py`` checks the cast against what the example prints today.
"""

from __future__ import annotations

import codecs
import html
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAST = ROOT / "assets" / "demo-trap.cast"
COLS, ROWS = 96, 34
COMMANDS = [
    ("# Before: the round's terms, and the deck's two claims", 18.0, 0.4),
    ("cat examples/option-pool-shuffle.sh", 22.0, 4.0),
    ("# After: the equity calculator checks the deck's 20% and 68%", 18.0, 0.4),
]
PIPE = "sh examples/option-pool-shuffle.sh |"
FILTER = "grep -E '^  (Eff|After|Investors. percent: v|Holder group.s|A VC|Overall)' | cut -c1-90"
THEMES = {
    "dark": {"bg": "#0d1117", "fg": "#c9d1d9", "bar": "#161b22", "edge": "#30363d"},
    "light": {"bg": "#ffffff", "fg": "#1f2328", "bar": "#f6f8fa", "edge": "#d0d7de"},
}
FPS, START_HOLD, END_HOLD = 10, 1.2, 4.5
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]|\x1b[=>78]")


class Recorder:
    """A bash session in a pseudo-terminal; every chunk it prints is kept with its time since the start."""

    def __init__(self) -> None:
        import pexpect

        self.pexpect = pexpect
        env = {"HOME": tempfile.mkdtemp(), "TERM": "xterm-256color", "LANG": "C.UTF-8", "PS1": "$ "}
        env["PATH"] = os.environ["PATH"]
        self.start = time.monotonic()
        self.events: list[tuple[float, str]] = []
        self.decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self.child = pexpect.spawn(
            "bash", ["--norc", "--noprofile", "-i"], env=env, cwd=str(ROOT), dimensions=(ROWS, COLS), encoding=None
        )
        self.child.logfile_read = self
        self.rand = random.Random(7)

    def write(self, data: bytes) -> None:
        text = self.decoder.decode(data)
        if text:
            self.events.append((time.monotonic() - self.start, text))

    def flush(self) -> None:
        pass

    def pump(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            try:
                self.child.read_nonblocking(65536, timeout=0.1)
            except self.pexpect.TIMEOUT:
                pass

    def type(self, text: str, cps: float) -> None:
        for char in text:
            self.child.send(char.encode())
            self.pump(max(0.02, self.rand.gauss(1 / cps, 0.25 / cps)))

    def screen(self) -> str:
        import pyte

        screen = pyte.Screen(COLS, ROWS)
        stream = pyte.Stream(screen)
        for _, text in self.events:
            stream.feed(text)
        return "\n".join(line.rstrip() for line in screen.display)

    def wait_prompt(self, timeout: float = 60) -> None:
        """Wait until the last non-blank line on screen is the bare ``$`` prompt."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            lines = [line for line in self.screen().splitlines() if line.strip()]
            if lines and lines[-1] == "$":
                return
            self.pump(0.15)
        raise TimeoutError(self.screen())

    def save(self) -> None:
        self.child.terminate(force=True)
        header = {"version": 2, "width": COLS, "height": ROWS, "env": {"TERM": "xterm-256color"}}
        lines = [json.dumps(header)] + [json.dumps([round(at, 4), "o", text]) for at, text in self.events]
        CAST.write_text("\n".join(lines) + "\n", encoding="utf-8")


def record() -> None:
    rec = Recorder()
    rec.wait_prompt()
    rec.pump(0.8)
    for command, cps, after in COMMANDS:
        rec.type(command + "\r", cps)
        rec.wait_prompt()
        rec.pump(after)
    rec.type(PIPE + "\r", 26.0)
    rec.pump(0.3)
    rec.type(FILTER + "\r", 26.0)
    rec.wait_prompt()
    rec.pump(4.5)
    rec.save()
    print(rec.screen())


def _retimed(events: list[list]) -> list[list]:
    """Cap every pause at 0.6 s and play 1.2 times faster; a keystroke's echo (at most 3 characters) plays 8 times
    faster still, and a deliberate pause of 3 s or more lasts exactly 3.2 s, so a result stays on screen to be read."""
    out, last_in, now = [], 0.0, 0.0
    for at, kind, text in events:
        if at - last_in >= 3.0:
            now += 3.2
        else:
            delta = min(at - last_in, 0.6) / 1.2
            now += delta / 8.0 if len(_ANSI.sub("", text).strip("\r\n")) <= 3 else delta
        last_in = at
        out.append([round(now, 4), kind, text])
    return out


def render(theme_name: str) -> None:
    import pyte
    from playwright.sync_api import sync_playwright

    theme = THEMES[theme_name]
    out = ROOT / "assets" / f"demo-trap-{theme_name}.gif"
    header, *rest = CAST.read_text(encoding="utf-8").splitlines()
    size = json.loads(header)
    events = _retimed([json.loads(line) for line in rest])
    screen = pyte.Screen(size["width"], size["height"])
    stream = pyte.Stream(screen)

    def html_at(index: int, t: float) -> tuple[int, str]:
        while index < len(events) and events[index][0] <= t:
            stream.feed(events[index][2])
            index += 1
        rows = []
        for y in range(screen.lines):
            text = "".join(screen.buffer[y][x].data for x in range(screen.columns))
            if not screen.cursor.hidden and y == screen.cursor.y:
                x = screen.cursor.x
                cursor = f'<span style="background:{theme["fg"]};color:{theme["bg"]}">'
                under = html.escape(text[x : x + 1] or " ")
                text = html.escape(text[:x]) + cursor + under + "</span>" + html.escape(text[x + 1 :])
            else:
                text = html.escape(text)
            rows.append(text.rstrip())
        return index, "\n".join(rows)

    # The playback starts 0.4 s before the first comment is typed.
    probe = pyte.Screen(size["width"], size["height"])
    probe_stream = pyte.Stream(probe)
    start = 0.0
    for at, _, text in events:
        probe_stream.feed(text)
        if "$ # B" in "\n".join(probe.display):
            start = max(0.0, at - 0.4)
            break
    end = events[-1][0] + END_HOLD
    width = round(size["width"] * 11.44 + 42)
    height = round(size["height"] * 22.8 + 34 + 32)
    dot = "width:13px;height:13px;border-radius:50%;display:block;background:"
    page = (
        f'<html><body style="margin:0;background:{theme["bg"]}"><div style="box-sizing:border-box;width:{width}px;'
        f'height:{height}px;border:1px solid {theme["edge"]};overflow:hidden"><div style="background:{theme["bar"]};'
        f"height:34px;display:flex;align-items:center;gap:9px;padding-left:16px;border-bottom:1px solid "
        f'{theme["edge"]}"><i style="{dot}#ff5f57"></i><i style="{dot}#febc2e"></i><i style="{dot}#28c840"></i></div>'
        f"<pre id=\"t\" style=\"margin:0;padding:16px 20px;font:19px/1.2 'DejaVu Sans Mono',monospace;"
        f'color:{theme["fg"]};white-space:pre"></pre></div></body></html>'
    )
    with tempfile.TemporaryDirectory() as tmp:
        frames = Path(tmp)
        hold = round(START_HOLD * FPS)
        first = round(start * FPS)
        index, last = 0, None
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ.get("TRAP_DEMO_CHROMIUM") or None)
            tab = browser.new_page(viewport={"width": width, "height": height})
            tab.set_content(page)
            count = round(end * FPS) - first
            for i in range(count):
                index, shown = html_at(index, (first + i) / FPS)
                if shown != last:
                    tab.evaluate("h => document.getElementById('t').innerHTML = h", shown)
                    last = shown
                tab.screenshot(path=str(frames / f"{hold + i:05d}.png"))
            browser.close()
        # Open on the finished screen (the terms above, the verdict below), then play from the empty prompt.
        final = (frames / f"{hold + count - 1:05d}.png").read_bytes()
        for i in range(hold):
            (frames / f"{i:05d}.png").write_bytes(final)
        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg is None:
            import imageio_ffmpeg

            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        palette = (
            "scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];"
            "[b][p]paletteuse=dither=none:diff_mode=rectangle"
        )
        subprocess.run(
            [ffmpeg, "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "%05d.png"), "-vf", palette]
            + ["-loop", "0", str(out)],
            check=True,
        )
        total = hold + count
    print(out.relative_to(ROOT), out.stat().st_size, "bytes,", total, "frames,", total / FPS, "s")


if __name__ == "__main__":
    if sys.argv[1:] == ["record"]:
        record()
    elif len(sys.argv) == 3 and sys.argv[1] == "render" and sys.argv[2] in THEMES:
        render(sys.argv[2])
    else:
        sys.exit(__doc__)
