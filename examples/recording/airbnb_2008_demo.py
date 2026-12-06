"""Record and render the Airbnb 2008 reading exercise: the equity calculator checking slide 7's revenue chain.

    python examples/recording/airbnb_2008_demo.py record             # writes assets/demo-airbnb-2008.cast
    python examples/recording/airbnb_2008_demo.py render dark        # writes assets/demo-airbnb-2008-dark.gif
    python examples/recording/airbnb_2008_demo.py render light       # writes assets/demo-airbnb-2008-light.gif
    python examples/recording/airbnb_2008_demo.py mp4 dark <file>    # writes an MP4 of the same frames to <file>

``record`` runs the two scripts in ``examples/airbnb-2008/`` in a real terminal (bash in a pseudo-terminal, typed at a
human pace), each piped through ``grep`` and ``cut`` to the rows that answer the slide, and keeps everything the
session prints as an asciicast v2 file. It needs the ``equity_calculator`` command on PATH. ``render`` draws the
recorded terminal as ``trap_demo.py`` does, with the same window, theme colours, timing and GIF settings: only time
changes, and every character on screen is one the session printed. The GIF opens on the finished screen. ``mp4``
encodes the same frames as an H.264 video at full size, for posting where a GIF will not play.

The recorder, the theme colours and the retiming come from ``trap_demo.py`` beside this file, so the recordings look
the same; the tools they need are the ones its docstring lists, and ``mp4`` needs an ffmpeg with libx264 (the one
``imageio-ffmpeg`` ships has it). ``equity_calculator/tests/test_airbnb_2008.py`` checks the cast against what the
scripts print today, and every quote the typed comments make against the slide words the exercise lists.
"""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import trap_demo

ROOT = trap_demo.ROOT
CAST = ROOT / "assets" / "demo-airbnb-2008.cast"
DEMO = "examples/airbnb-2008"
# Each step is typed as (text, characters per second, seconds to wait after the prompt comes back). A step that ends
# with "|" is a pipe whose filter is the next step, typed on the continuation line. Keep each line under 95
# characters, so the terminal never wraps one.
STEPS = [
    ("# AirBed&Breakfast's early deck, as a co-founder showed it at MIT Startup Bootcamp in 2011", 18.0, 0.4),
    ('# Slide 7: "10.6M" trips, a "$20" average fee, "$200M" of revenue. Does it add up?', 18.0, 0.4),
    (f"sh {DEMO}/slide-7-revenue.sh |", 26.0, None),
    ("grep -E '^  (Segment 1: (price p|cust)|Tol|SOM: |A VC.*hor)' | cut -c1-58", 26.0, 3.5),
    ('# The slide says "2008–2011": is the "$200M" one year\'s revenue, or those years\' total?', 18.0, 0.4),
    ('# The fee from its own caption: "$70/night @ 3 nights" at a "10% commission"', 18.0, 0.4),
    (f"sh {DEMO}/slide-7-fee.sh |", 26.0, None),
    ("grep -E '^  Segment 1: (price p|units|take|annual)' | cut -c1-58", 26.0, 3.0),
    ('# $21.00, not "$20": a partner asks which fee the "$200M" uses, and for which years', 18.0, 4.5),
]
PROBE = "$ # A"


class Recorder(trap_demo.Recorder):
    """The trap demo's recorder, saving to this demo's cast."""

    def save(self) -> None:
        self.child.terminate(force=True)
        header = {"version": 2, "width": trap_demo.COLS, "height": trap_demo.ROWS, "env": {"TERM": "xterm-256color"}}
        lines = [json.dumps(header)] + [json.dumps([round(at, 4), "o", text]) for at, text in self.events]
        CAST.write_text("\n".join(lines) + "\n", encoding="utf-8")


def record() -> None:
    rec = Recorder()
    rec.wait_prompt()
    rec.pump(0.8)
    for text, cps, after in STEPS:
        rec.type(text + "\r", cps)
        if after is None:
            rec.pump(0.3)
            continue
        rec.wait_prompt()
        rec.pump(after)
    rec.save()
    print(rec.screen())


def _ffmpeg() -> str:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        import imageio_ffmpeg

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    return ffmpeg


def _frames(theme_name: str, frames: Path) -> int:
    """Draw every frame of the recording in ``theme_name`` into ``frames`` as numbered PNGs; return how many."""
    import pyte
    from playwright.sync_api import sync_playwright

    theme = trap_demo.THEMES[theme_name]
    header, *rest = CAST.read_text(encoding="utf-8").splitlines()
    size = json.loads(header)
    events = trap_demo._retimed([json.loads(line) for line in rest])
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
        if PROBE in "\n".join(probe.display):
            start = max(0.0, at - 0.4)
            break
    end = events[-1][0] + trap_demo.END_HOLD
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
    fps = trap_demo.FPS
    hold = round(trap_demo.START_HOLD * fps)
    first = round(start * fps)
    index, last = 0, None
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("TRAP_DEMO_CHROMIUM") or None)
        tab = browser.new_page(viewport={"width": width, "height": height})
        tab.set_content(page)
        count = round(end * fps) - first
        for i in range(count):
            index, shown = html_at(index, (first + i) / fps)
            if shown != last:
                tab.evaluate("h => document.getElementById('t').innerHTML = h", shown)
                last = shown
            tab.screenshot(path=str(frames / f"{hold + i:05d}.png"))
        browser.close()
    # Open on the finished screen (both checks), then play from the empty prompt.
    final = (frames / f"{hold + count - 1:05d}.png").read_bytes()
    for i in range(hold):
        (frames / f"{i:05d}.png").write_bytes(final)
    return hold + count


def render(theme_name: str) -> None:
    out = ROOT / "assets" / f"demo-airbnb-2008-{theme_name}.gif"
    with tempfile.TemporaryDirectory() as tmp:
        frames = Path(tmp)
        total = _frames(theme_name, frames)
        palette = (
            "scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];"
            "[b][p]paletteuse=dither=none:diff_mode=rectangle"
        )
        subprocess.run(
            [_ffmpeg(), "-loglevel", "error", "-y", "-framerate", str(trap_demo.FPS), "-i", str(frames / "%05d.png")]
            + ["-vf", palette, "-loop", "0", str(out)],
            check=True,
        )
    print(out.relative_to(ROOT), out.stat().st_size, "bytes,", total, "frames,", total / trap_demo.FPS, "s")


def mp4(theme_name: str, out: Path) -> None:
    """The same frames as ``render``, at full size and 30 frames a second, as H.264 in an MP4."""
    background = trap_demo.THEMES[theme_name]["bg"]
    with tempfile.TemporaryDirectory() as tmp:
        frames = Path(tmp)
        total = _frames(theme_name, frames)
        scale = f"fps=30,pad=ceil(iw/2)*2:ceil(ih/2)*2:color={background}"
        subprocess.run(
            [_ffmpeg(), "-loglevel", "error", "-y", "-framerate", str(trap_demo.FPS), "-i", str(frames / "%05d.png")]
            + ["-vf", scale, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart"]
            + [str(out)],
            check=True,
        )
    print(out, out.stat().st_size, "bytes,", total, "frames,", total / trap_demo.FPS, "s")


if __name__ == "__main__":
    if sys.argv[1:] == ["record"]:
        record()
    elif len(sys.argv) == 3 and sys.argv[1] == "render" and sys.argv[2] in trap_demo.THEMES:
        render(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "mp4" and sys.argv[2] in trap_demo.THEMES:
        mp4(sys.argv[2], Path(sys.argv[3]))
    else:
        sys.exit(__doc__)
