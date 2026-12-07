"""Display titles for essays: a deterministic clean-up of a source heading.

``display_title(raw)`` strips markup (underscores, asterisks, footnote marks), surrounding space and
trailing full stops; a heading set wholly in capitals is converted to title case by a fixed rule.
``resolve_title(raw, blocks)`` also handles a heading that is only a division number ("CHAPTER XVII.")
by taking the short heading that follows it, when there is one.
"""

from __future__ import annotations

import re

SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "nor", "of", "on", "or",
         "the", "to", "with"}
# strict Roman numerals, I to XXXIX (longer ones are far more often words in a capitals heading)
_ROMAN = re.compile(r"^(?=[IVX])X{0,3}(?:IX|IV|V?I{0,3})$")
_WORD = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*")
_MARK = re.compile(r"\.?\s*\[\^?[0-9A-Za-z]{1,4}\]")
_DIVISION = re.compile(r"^(?:(?:chapter|chap|book|lecture|section|part|letter|canto|essay|sermon|dialogue|"
                       r"discourse|article|paper|number|no)\.?\s+)?(?:[IVXLCDM]+|\d+)$", re.I)


def clean_heading(raw: str) -> str:
    s = _MARK.sub(" ", raw)
    s = s.replace("_", "").replace("*", "")
    s = " ".join(s.split())
    return s.rstrip(" .")


def _cap(part: str) -> str:
    part = part.lower()
    return part[:1].upper() + part[1:]


def title_case(s: str) -> str:
    words = list(_WORD.finditer(s))
    out, last = [], 0
    for n, m in enumerate(words):
        tok = m.group()
        if _ROMAN.match(tok):
            new = tok
        elif n not in (0, len(words) - 1) and tok.lower() in SMALL:
            new = tok.lower()
        else:
            new = "-".join(_cap(p) for p in tok.split("-"))
        out.append(s[last:m.start()] + new)
        last = m.end()
    return "".join(out) + s[last:]


def display_title(raw: str) -> str:
    s = clean_heading(raw)
    if any(c.isalpha() for c in s) and s == s.upper():
        s = title_case(s)
    return s


def is_division(raw: str) -> bool:
    """A heading that is only a division number: "CHAPTER XVII.", "BOOK II", "SECTION 4", "II."."""
    return bool(_DIVISION.match(clean_heading(raw)))


def resolve_title(raw: str, blocks: list) -> str:
    """The display title of an excerpt whose first heading is ``raw``; ``blocks`` is its parsed body.

    A bare division heading takes the title of the short (100 characters or fewer) heading block that
    follows it, if there is one; otherwise it is displayed as it is."""
    if is_division(raw) and len(blocks) > 1 and blocks[0].kind == "h" and blocks[1].kind == "h" \
            and len(blocks[1].text) <= 100 and display_title(blocks[1].text):
        return display_title(blocks[1].text)
    return display_title(raw)


def letters(s: str) -> str:
    return "".join(c for c in s.casefold() if c.isalnum())
