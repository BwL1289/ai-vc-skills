"""The README's opening, the site's hero and the banner lead with term sheets, and every figure they show is real.

The opening (the README up to its first section) puts work you can check first: each calculator call comes with the
command that prints the same result, and the skills ask every calculator answer to end with it, in a Check it yourself
part. It then names the three term-sheet skills, in that order and marked preview as the skills table marks them, before
the breadth that runs to the sale, ``vc-acquisition-loi-review`` last. Where it speaks of accuracy it links both rounds
of the model-vs-calculator eval and claims no gain over a model alone, since both rounds tied. The site's hero and the
banner, dark and light, lead the same way, and so do the site's share titles. Every figure to the cent or to four places
that the opening, the hero and the banners show is one the trap demo's command prints today, and the round they describe
is that command's.
"""

from __future__ import annotations

import html
import re
import shlex
from pathlib import Path

from equity_calculator.__main__ import run

_ROOT = Path(__file__).resolve().parents[2]
_README = _ROOT / "README.md"
_SITE = _ROOT / "docs" / "index.html"
_EXAMPLE = _ROOT / "examples" / "option-pool-shuffle.sh"
_BANNERS = (_ROOT / "assets" / "banner-light.svg", _ROOT / "assets" / "banner-dark.svg")
_ROUND_1 = _ROOT / "evals" / "model-vs-calculator" / "README.md"
_ROUND_2 = _ROOT / "evals" / "model-vs-calculator" / "round-2" / "README.md"
_FIGURE = re.compile(r"-?\$[\d,]+\.\d\d\b|-?\d+\.\d{4}%")
_TERM_SHEET_SKILLS = ("vc-term-sheet-review", "vc-term-sheet-compare", "vc-term-sheet-negotiation")
_SALE_SKILL = "vc-acquisition-loi-review"
# The recording at the top answers another question (a SAFE in a round), so its alt text's figures are not the trap's.
_OTHER_RECORDING = re.compile(r'<img src="assets/demo-claude\.gif"[^>]*>')
_BANNER_ALT = re.compile(r'<img alt="([^"]+)" src="assets/banner-light\.svg"')
_ARIA_LABEL = re.compile(r'aria-label="([^"]+)"')
_SVG_TEXT = re.compile(r"<text\b.*?</text>", re.DOTALL)
_HERO = re.compile(r'<div class="hero">(.*?)<div class="cta">', re.DOTALL)
_EYEBROW = re.compile(r'<p class="eyebrow">(.*?)</p>', re.DOTALL)
_PITCH = re.compile(r'<p class="pitch">(.*?)</p>', re.DOTALL)
_SUBTITLE = "Term sheets worked exactly, from the raise to the sale"
# What a screen reader says for either banner, and how the README's description of it starts.
_LABEL = "Founder Deal Skills: term sheets worked exactly, from the raise to the sale"


def _flat(text: str) -> str:
    return " ".join(text.split())


def _opening() -> str:
    """The README up to its first section heading, line breaks taken out."""
    return _flat(_README.read_text(encoding="utf-8").split("\n## ", 1)[0])


def _tagline() -> str:
    match = re.search(r"<b>(.*?)</b>", _opening())
    assert match is not None
    return match.group(1)


def _site_text(pattern: re.Pattern[str]) -> str:
    match = pattern.search(_SITE.read_text(encoding="utf-8"))
    assert match is not None
    return _flat(html.unescape(re.sub(r"<[^>]+>", " ", match.group(1))))


def _banner_lines(path: Path) -> list[str]:
    svg = path.read_text(encoding="utf-8")
    return [html.unescape(re.sub(r"<[^>]+>", "", text)) for text in _SVG_TEXT.findall(svg)]


def _example_argv() -> list[str]:
    """The trap demo's command, as ``examples/option-pool-shuffle.sh`` runs it, without the program and the "$@"."""
    lines = [line for line in _EXAMPLE.read_text(encoding="utf-8").splitlines() if not line.startswith("#")]
    command = " ".join(line.strip().removesuffix("\\").strip() for line in lines if line.strip())
    argv = shlex.split(command)
    assert argv[0] == "equity_calculator" and argv[-1] == "$@"
    return argv[1:-1]


def test_the_tagline_puts_work_you_can_check_and_term_sheets_before_the_breadth() -> None:
    tagline = _tagline()

    assert tagline.startswith("Read your term sheet with math you can check")
    assert tagline.index("each result with the command that prints it again") < tagline.index("Then your ownership")
    assert tagline.index("Then your ownership") < tagline.index("an offer to buy the company")


def test_the_opening_says_how_to_check_a_figure_before_it_names_a_skill() -> None:
    opening = _opening()
    first_skill = min(opening.index(f"(skills/{name}/SKILL.md)") for name in (*_TERM_SHEET_SKILLS, _SALE_SKILL))

    assert "each calculator call comes with the command line that prints the same result" in opening
    assert "The skills ask every calculator answer to end with it, in a short **Check it yourself** part" in opening
    assert opening.index("**Check it yourself**") < first_skill


def test_the_opening_names_the_term_sheet_skills_first_and_the_sale_last() -> None:
    opening = _opening()
    places = [opening.index(f"(skills/{name}/SKILL.md)") for name in _TERM_SHEET_SKILLS]
    sale = opening.index(f"(skills/{_SALE_SKILL}/SKILL.md)")

    assert places == sorted(places)
    assert places[-1] < opening.index("From there the pack covers the rest of a raise, then the sale.") < sale
    assert opening.index("For your ownership") < opening.index("For the raise") < sale


def test_the_opening_marks_preview_where_the_skills_table_does() -> None:
    """The opening calls all three term-sheet skills, and the LOI review, preview: the table must agree."""
    rows = {
        name: line
        for line in _README.read_text(encoding="utf-8").splitlines()
        for name in (*_TERM_SHEET_SKILLS, _SALE_SKILL)
        if line.startswith(f"| [`{name}`](skills/{name}/SKILL.md)")
    }
    opening = _opening()

    assert set(rows) == {*_TERM_SHEET_SKILLS, _SALE_SKILL}
    assert all(line.rstrip(" |").endswith("🧪 Preview") for line in rows.values()), rows
    assert "Three skills, all in preview, read the term sheets themselves." in opening
    assert f"[`{_SALE_SKILL}`](skills/{_SALE_SKILL}/SKILL.md) (preview)" in opening


def test_the_opening_links_both_eval_rounds_and_claims_no_gain_over_the_model_alone() -> None:
    opening = _opening()
    round_1 = _flat(_ROUND_1.read_text(encoding="utf-8"))
    round_2 = _flat(_ROUND_2.read_text(encoding="utf-8"))

    assert "[dated eval](evals/model-vs-calculator/README.md)" in opening
    assert "[second round](evals/model-vs-calculator/round-2/README.md)" in opening
    assert "not a claim that a model gets the math wrong" in opening
    # The counts are each round's own: round 1 graded 28 figures, round 2 graded 22.
    assert "got all 28 figures right, as the same model did with the pack" in opening
    assert "the model alone got all 28 figures right" in round_1
    assert "tied again: in both arms each of its 22 figures fit a reading the answer named" in opening
    assert "In both arms every one of the 22 figures fits a listed reading" in round_2


def test_the_site_hero_leads_with_term_sheets_then_runs_to_the_sale() -> None:
    hero = _site_text(_HERO)

    assert _site_text(_EYEBROW) == "Term sheets, worked exactly"
    assert _site_text(_PITCH) == (
        "Read your term sheet with math you can check: every calculator result comes with the command that prints it"
        " again."
    )
    assert "in three skills in preview" in hero
    assert hero.index("They start at the term sheet") < hero.index("your cap table tied out")
    assert hero.index("your cap table tied out") < hero.index("an acquisition LOI read term by term")


def test_both_banners_lead_with_term_sheets_and_the_readme_describes_them() -> None:
    light, dark = (_banner_lines(path) for path in _BANNERS)
    labels = [_ARIA_LABEL.search(path.read_text(encoding="utf-8")) for path in _BANNERS]
    alt = _BANNER_ALT.search(_README.read_text(encoding="utf-8"))

    assert light == dark
    assert light[1] == _SUBTITLE
    assert _LABEL.endswith(_SUBTITLE[0].lower() + _SUBTITLE[1:])
    assert [label.group(1) if label else None for label in labels] == [_LABEL, _LABEL]
    assert alt is not None and alt.group(1).startswith(f"{_LABEL}. ")


_SHARE = re.compile(r'<meta\s+(?:property|name)="((?:og|twitter):(?:title|image:alt))"\s+content="([^"]+)"', re.DOTALL)
# The words og.png itself shows: the share image keeps its picture, so its alt text quotes them.
_SHARE_IMAGE_WORDS = (
    "See your raise the way a VC will.",
    "Exact equity math and skeptical reviews of your deck, for founders, in Claude and any MCP client.",
)


def test_the_site_s_share_titles_lead_with_term_sheets_and_the_image_alt_says_what_it_shows() -> None:
    share = {name: _flat(html.unescape(content)) for name, content in _SHARE.findall(_SITE.read_text(encoding="utf-8"))}

    assert share["og:title"] == share["twitter:title"] == _LABEL
    assert share["og:image:alt"] == share["twitter:image:alt"]
    assert share["og:image:alt"].startswith("The Founder Deal Skills knight logo")
    assert all(words in share["og:image:alt"] for words in _SHARE_IMAGE_WORDS)


async def test_every_figure_the_opening_the_hero_and_the_banners_show_is_the_trap_command_s() -> None:
    printed = await run(_example_argv())
    opening = _OTHER_RECORDING.sub("", _opening())
    shown = {
        "the README's opening": set(_FIGURE.findall(opening)),
        "the site's hero": set(_FIGURE.findall(_site_text(_HERO))),
        **{path.name: set(_FIGURE.findall(" ".join(_banner_lines(path)))) for path in _BANNERS},
    }
    script = _EXAMPLE.read_text(encoding="utf-8")

    assert {"$10,058,823.53", "60.0000%"} <= shown["the README's opening"]
    assert all({"$10,058,823.53"} <= shown[path.name] for path in _BANNERS)
    missing = {place: sorted(figure for figure in figures if figure not in printed) for place, figures in shown.items()}
    assert missing == dict.fromkeys(shown, [])
    # The round the opening and the banners describe is the command's: a $12M pre-money, and a deck that says 68%.
    assert "$12M pre-money" in script and "the founders keep 68%" in script
    assert "a $12M pre-money" in opening and "not the 68% the deck says" in opening
    assert all(
        line.startswith("$12M pre, pool + 2 SAFEs inside") for line in (_banner_lines(path)[2] for path in _BANNERS)
    )
