"""How one skill names another it hands off to, for the skill tests that check each hand-off is there.

A hand-off reads "the <name> skill", but the two investor-update skills are named on their own: "update skill" side by
side reads to static skill scanners as a skill that edits itself, a false alarm the pack avoids.
"""

from __future__ import annotations

import re

NAMED_BARE = frozenset({"vc-current-investor-update", "vc-prospective-investor-update"})


def hands_off_to(name: str, text: str, suffix: str = "") -> bool:
    """Whether ``text`` names the skill ``name`` (with ``suffix`` right after it) as a hand-off.

    A bare name counts only as a word of its own, never inside a path such as ``../<name>/references/``.
    """
    if name in NAMED_BARE:
        return re.search(rf"(?<![\w./-]){re.escape(name)}{re.escape(suffix)}(?![\w/-])", text) is not None
    return f"the {name} skill{suffix}" in text
