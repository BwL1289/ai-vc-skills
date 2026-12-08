"""The README's opening, the site's hero and the banners lead with the founder's whole deal, and every figure is real.

The pack runs from the first split of founder stock to the sale of the company, so the opening (the README up to its
first section), the site's hero and both banners lead with that: six stages (own, prepare, raise, negotiate, govern,
sell), worked from the founder's side, and the site's share titles say the same. The README's "What it covers" table and
the site's stage cards group the skills the same way, every skill folder exactly once, the calculator under every
stage, and the items of the next release shown as coming, never as links. Each chip on the site opens its skill's card
and marks preview where the card does. The opening still puts work you can check first: each calculator call comes
with the command that prints the same result, and the skills ask every calculator answer to end with it, in a Check it
yourself part. Where it speaks of accuracy it links both rounds of the model-vs-calculator eval and claims no gain over
a model alone, since both rounds tied. It says what the pack never does: pick a term sheet, a funding path or a split.
Every figure to the cent or to four places that the opening, the hero and the banners show is one the trap demo's
command prints today, and the round they describe is that command's.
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
_SKILLS = sorted(path.parent.name for path in (_ROOT / "skills").glob("*/SKILL.md"))
_FIGURE = re.compile(r"-?\$[\d,]+\.\d\d\b|-?\d+\.\d{4}%")
# The recording at the top answers another question (a SAFE in a round), so its alt text's figures are not the trap's.
_OTHER_RECORDING = re.compile(r'<img src="assets/demo-claude\.gif"[^>]*>')
_BANNER_ALT = re.compile(r'<img alt="([^"]+)" src="assets/banner-light\.svg"')
_ARIA_LABEL = re.compile(r'aria-label="([^"]+)"')
_SVG_TEXT = re.compile(r"<text\b.*?</text>", re.DOTALL)
_HERO = re.compile(r'<div class="hero">(.*?)<div class="cta">', re.DOTALL)
_EYEBROW = re.compile(r'<p class="eyebrow">(.*?)</p>', re.DOTALL)
_PITCH = re.compile(r'<p class="pitch">(.*?)</p>', re.DOTALL)
_LEDE = re.compile(r'<p class="lede">(.*?)</p>', re.DOTALL)
_FINE = re.compile(r'<p class="fine-print">(.*?)</p>', re.DOTALL)
_STAGES = ("Own", "Prepare", "Raise", "Negotiate", "Govern", "Sell")
_EVERY_STAGE = "Every stage"
_CALCULATOR = "equity-calculator"
# The next release's three items, shown as coming until it lands: each name and the stage it sits in. When they ship,
# the two skills become chips and links like the rest, and this list loses them.
_COMING = {
    "protective-provisions map": "Negotiate",
    "vc-board-after-round": "Govern",
    "vc-director-protection-check": "Govern",
}
_PITCH_LINE = "Own. Prepare. Raise. Negotiate. Govern. Sell."
_TAGLINE = "From first split to final sale. Worked from your side."
_EYEBROW_LINE = "For founders · from first split to final sale"
_LEDE_TAIL = (
    "skills for Claude and any MCP client that take you through your equity, your raise and your sale, from your side"
    " of the table."
)
_NEVER = "It never picks a term sheet, a funding path or a split for you. Not investment, legal or tax advice."
_SUBTITLE = "From first split to final sale, worked from your side"
# What a screen reader says for either banner, and how the README's description of it starts.
_LABEL = "Founder Deal Skills: from first split to final sale, worked from your side"
# The README's "What it covers" rows: the bold stage label (numbered for the six stages), its line, its skills.
_COVERS = re.compile(r"^## What it covers\n(.*?)^## ", re.MULTILINE | re.DOTALL)
_COVERS_ROW = re.compile(r"^\| \*\*(?:\d\. )?([^*]+)\*\* +\|(.*?)\|(.*?)\|$", re.MULTILINE)
_SKILL_LINK = re.compile(r"\[`([a-z0-9-]+)`\]\(skills/([a-z0-9-]+)/SKILL\.md\)")
_COMING_ITEM = "_coming:_ "
# The site's stage cards and what each holds.
_STAGE_LIST = re.compile(r'<ol class="stages">(.*?)</ol>', re.DOTALL)
_STAGE_LABEL = re.compile(r"<h3>([^<]+)</h3>")
_STAGE_LINE = re.compile(r"</h3>\s*<p>(.*?)</p>", re.DOTALL)
_CHIP = re.compile(r'<a\s+class="chip( preview)?"\s+href="#skill-([a-z0-9-]+)"\s*>\s*<code>([a-z0-9-]+)</code')
_COMING_CHIP = re.compile(r'<span\s+class="chip coming"\s*>\s*<code>([^<]+)</code')
_CALCULATOR_CHIP = re.compile(r'<a\s+class="chip calc"\s+href="#skill-([a-z0-9-]+)"\s*>\s*<code>([a-z0-9-]+)</code')
_CARD_HEAD = re.compile(
    r'<div class="card-head" id="skill-([a-z0-9-]+)">\s*<h3><code>([a-z0-9-]+)</code></h3>\s*'
    r'<span class="badge (available|preview)">'
)


def _flat(text: str) -> str:
    return " ".join(text.split())


def _opening() -> str:
    """The README up to its first section heading, line breaks taken out."""
    return _flat(_README.read_text(encoding="utf-8").split("\n## ", 1)[0])


def _site_text(pattern: re.Pattern[str]) -> str:
    match = pattern.search(_SITE.read_text(encoding="utf-8"))
    assert match is not None
    return _flat(html.unescape(re.sub(r"<[^>]+>", " ", match.group(1))))


def _site_words(pattern: re.Pattern[str]) -> str:
    """Like ``_site_text``, but a tag inside a word (the pitch's coloured full stops) joins it, not splits it."""
    match = pattern.search(_SITE.read_text(encoding="utf-8"))
    assert match is not None
    return _flat(html.unescape(re.sub(r"<[^>]+>", "", match.group(1))))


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


def _readme_stages() -> list[tuple[str, str, list[str], list[str]]]:
    """Each row of the README's "What it covers": its label, its line, the skills it links and the items coming."""
    section = _COVERS.search(_README.read_text(encoding="utf-8"))
    assert section is not None
    rows = []
    for label, line, cell in _COVERS_ROW.findall(section.group(1)):
        parts = [part.strip() for part in cell.split("<br>")]
        links = _SKILL_LINK.findall(cell)
        assert all(name == folder for name, folder in links), links
        coming = [
            part.removeprefix(_COMING_ITEM).removeprefix("a ").strip("`")
            for part in parts
            if part.startswith(_COMING_ITEM)
        ]
        rows.append((label.strip(), _flat(line.replace("<br>", " ")), [name for name, _ in links], coming))
    return rows


def _site_stages() -> list[tuple[str, str, list[tuple[bool, str, str]], list[str]]]:
    """Each stage card on the site: its label, its line, its chips (preview, the card it opens, its name), coming."""
    stages = _STAGE_LIST.search(_SITE.read_text(encoding="utf-8"))
    assert stages is not None
    cards = []
    for card in stages.group(1).split('<li class="stage">')[1:]:
        label, line = _STAGE_LABEL.search(card), _STAGE_LINE.search(card)
        assert label is not None and line is not None
        chips = [(bool(preview), target, name) for preview, target, name in _CHIP.findall(card)]
        cards.append((label.group(1), _flat(html.unescape(line.group(1))), chips, _COMING_CHIP.findall(card)))
    return cards


def test_the_readme_opens_with_the_tagline_the_six_stages_and_the_site_s_lede() -> None:
    opening = _opening()
    count = re.search(r"([\w-]+) " + re.escape(_LEDE_TAIL), opening)

    assert f'<h3 align="center">{_TAGLINE}</h3>' in opening
    assert f"<b>{_PITCH_LINE}</b>" in opening
    assert count is not None
    # The README's subhead is the site's lede word for word, count included: the site's count is checked elsewhere.
    assert _site_text(_LEDE) == f"{count.group(1)} {_LEDE_TAIL}"
    places = [opening.index(words) for words in (_TAGLINE, _PITCH_LINE, count.group(0), "**The trap it catches.**")]
    assert places == sorted(places)


def test_the_opening_says_how_to_check_a_figure_and_what_the_pack_never_does() -> None:
    opening = _opening()

    assert "each calculator call comes with the command line that prints the same result" in opening
    assert "The skills ask every calculator answer to end with it, in a short **Check it yourself** part" in opening
    assert _NEVER in opening
    assert _site_text(_FINE) == _NEVER


def test_the_readme_and_the_site_group_every_skill_in_the_same_six_stages() -> None:
    readme = _readme_stages()
    site = _site_stages()
    calculator = _CALCULATOR_CHIP.findall(_SITE.read_text(encoding="utf-8"))

    assert [label for label, *_ in readme] == [*_STAGES, _EVERY_STAGE]
    assert [label for label, *_ in site] == list(_STAGES)
    for (label, line, skills, coming), (_, site_line, chips, site_coming) in zip(readme, site, strict=False):
        assert site_line == line, label
        assert [name for _, _, name in chips] == skills, label
        assert site_coming == coming, label
    assert readme[-1][2] == [_CALCULATOR] and calculator == [(_CALCULATOR, _CALCULATOR)]
    listed = [name for _, _, skills, _ in readme for name in skills]
    assert sorted(listed) == _SKILLS, "every skill folder sits in exactly one stage"
    assert {name: label for label, _, _, coming in readme for name in coming} == _COMING


def test_every_chip_opens_its_skill_s_card_and_marks_preview_as_the_card_does() -> None:
    text = _SITE.read_text(encoding="utf-8")
    heads = _CARD_HEAD.findall(text)
    badges = {anchor: badge for anchor, name, badge in heads if anchor == name}
    chips = [chip for _, _, stage_chips, _ in _site_stages() for chip in stage_chips]

    assert len(badges) == len(heads) and sorted(badges) == _SKILLS
    for preview, target, name in chips:
        assert target == name, name
        assert preview == (badges[name] == "preview"), name
    # A coming item has no card or folder yet, so it is never a link; when it ships, it becomes a chip like the rest.
    for name in _COMING:
        assert f'href="#skill-{name}"' not in text, name
        assert not (_ROOT / "skills" / name).exists(), f"{name} has shipped: make it a chip and drop it from _COMING"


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


def test_the_site_hero_leads_with_the_six_stages_then_the_proof_and_the_trap() -> None:
    hero = _site_text(_HERO)

    assert _site_text(_EYEBROW) == _EYEBROW_LINE
    assert _site_words(_PITCH) == _PITCH_LINE
    assert _site_text(_LEDE).endswith(_LEDE_TAIL)
    places = [hero.index(words) for words in ("Exact", "Checkable", "Local", "The trap it catches")]
    assert places == sorted(places)


def test_both_banners_carry_the_tagline_and_the_readme_describes_them() -> None:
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


def test_the_site_s_share_titles_carry_the_tagline_and_the_image_alt_says_what_it_shows() -> None:
    share = {name: _flat(html.unescape(content)) for name, content in _SHARE.findall(_SITE.read_text(encoding="utf-8"))}

    assert share["og:title"] == share["twitter:title"] == _LABEL
    assert share["og:image:alt"] == share["twitter:image:alt"]
    assert share["og:image:alt"].startswith("The Founder Deal Skills knight logo")
    assert all(words in share["og:image:alt"] for words in _SHARE_IMAGE_WORDS)


async def test_every_figure_the_opening_the_hero_and_the_banners_show_is_the_trap_command_s() -> None:
    printed = await run(_example_argv())
    opening = _OTHER_RECORDING.sub("", _opening())
    hero = _site_text(_HERO)
    shown = {
        "the README's opening": set(_FIGURE.findall(opening)),
        "the site's hero": set(_FIGURE.findall(hero)),
        **{path.name: set(_FIGURE.findall(" ".join(_banner_lines(path)))) for path in _BANNERS},
    }
    script = _EXAMPLE.read_text(encoding="utf-8")

    assert {"$10,058,823.53", "60.0000%"} <= shown["the README's opening"]
    assert {"$10,058,823.53", "60.0000%"} <= shown["the site's hero"]
    assert all({"$10,058,823.53"} <= shown[path.name] for path in _BANNERS)
    missing = {place: sorted(figure for figure in figures if figure not in printed) for place, figures in shown.items()}
    assert missing == dict.fromkeys(shown, [])
    # The round the opening, the hero and the banners describe is the command's: a $12M pre-money, and a deck that
    # says 68%.
    assert "$12M pre-money" in script and "the founders keep 68%" in script
    assert "a $12M pre-money" in opening and "not the 68% the deck says" in opening
    assert "$12M pre-money" in hero and "not the 68% the deck says" in hero
    assert all(
        line.startswith("$12M pre, pool + 2 SAFEs inside") for line in (_banner_lines(path)[2] for path in _BANNERS)
    )
