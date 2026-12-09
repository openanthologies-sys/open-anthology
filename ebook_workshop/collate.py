"""Collation: compare a poem's text with a witness and classify every difference.

| class        | examples                                                       | action            |
|--------------|----------------------------------------------------------------|-------------------|
| identical    |                                                                | none              |
| accidental   | punctuation, capitals, hyphenation, &/and, water'd/watered,     | counted           |
|              | listed spelling variants, stanza spacing, indentation          |                   |
| substantive  | a different, missing or extra word or line; lines reordered     | adjudicate        |

Comparison is by word *keys*: lower-cased letters and digits of each token, after the
equivalences in ``accidentals.toml``. Tokens are split on whitespace, dashes and ellipses,
and quotation marks are detached, so punctuation never makes two words differ.
"""

from __future__ import annotations

import difflib
import re
import tomllib
import unicodedata
from dataclasses import dataclass, field
from importlib import resources

_SPLIT = re.compile(r"[\s—–‒―…]+|-{2,}|\.{3,}")


def _load_equivalences() -> tuple[dict[str, str], list[tuple[str, str]]]:
    data = tomllib.loads(resources.files("ebook_workshop").joinpath("accidentals.toml").read_text(encoding="utf-8"))
    words: dict[str, str] = {}
    for group in data.get("words", []):
        canon = group[0]
        for w in group:
            words[w] = canon
    suffixes = [tuple(x) for x in data.get("suffixes", [])]
    return words, suffixes


WORDS, SUFFIXES = _load_equivalences()


def word_key(token: str) -> str:
    t = unicodedata.normalize("NFKD", token)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.casefold().replace("&", "and").replace("æ", "ae").replace("œ", "oe")
    t = t.replace("ſ", "s")
    t = "".join(c for c in t if c.isalnum())
    if t in WORDS:
        return WORDS[t]
    for inf in ("s", "es", "ed", "d", "ing"):  # neighbours ~ neighbors: the table's groups, inflected
        if t.endswith(inf) and t[: -len(inf)] in WORDS:
            return WORDS[t[: -len(inf)]] + inf
    for a, b, unless in SUFFIXES:
        if t.endswith(a) and not t.endswith(unless) and len(t) > len(a) + 1:
            cand = t[: -len(a)] + b
            return WORDS.get(cand, cand)
    return t


_APOS = re.compile(r"(?<=\w)['’](?=\w)|(?<=\w)['’]$")


def elided_e(raw: str, other_key: str) -> bool:
    """True if restoring an elided "e" at each apostrophe in ``raw`` gives ``other_key``."""
    if not _APOS.search(raw):
        return False
    return word_key(_APOS.sub("e", raw).replace(" ", "")) == other_key or         "".join(word_key(t) for t in _APOS.sub("e", raw).split()) == other_key


def tokens(line: str) -> list[str]:
    line = re.sub(r"(?<=\w)_(?=[’'])", "", line)  # _Næra_’s: closing italics inside a word
    line = line.replace("_", " ")
    out = []
    for raw in _SPLIT.split(line):
        # a hyphen joins a compound; keep compounds as one token (hyphenation is accidental)
        k = word_key(raw)
        if k:
            out.append(raw)
    return out


@dataclass
class Difference:
    kind: str  # "substantive"
    copy_line: int | None  # 1-based verse line in the copy-text (None for pure insertions)
    witness_line: int | None
    copy_words: str
    witness_words: str
    copy_text: str = ""
    witness_text: str = ""

    def key(self) -> str:
        """Stable identity used to attach an adjudication."""
        return f"{self.copy_line}:{self.copy_words}->{self.witness_words}"


@dataclass
class Collation:
    lines_copy: int
    lines_witness: int
    identical: int = 0
    accidental: int = 0
    substantive: list[Difference] = field(default_factory=list)
    stanza_breaks_differ: bool = False

    @property
    def agrees(self) -> bool:
        return not self.substantive


def verse_lines(body: str) -> tuple[list[str], list[int]]:
    """(lines, stanza-start indices) of a normalized poem body."""
    lines, starts = [], []
    prev_blank = True
    for l in body.split("\n"):
        if not l.strip():
            prev_blank = True
            continue
        if prev_blank:
            starts.append(len(lines))
        lines.append(l.strip())
        prev_blank = False
    return lines, starts


_ATTRIBUTION = re.compile(r"_[^_]{2,60}_[.,]?|[A-Z][\w .,'’\-]{2,60} \[[^\]]*\d{3,4}[^\]]*\]?"
                          r"|_?(?:Unknown|Anonymous|Anon\.)_?\.?|Published \d{4}\.")


def _fold(s: str) -> str:
    s = s.replace("_", "")
    for a, b in (("“", '"'), ("”", '"'), ("‘", "'"), ("’", "'"), ("⁠", ""), (" ", "")):
        s = s.replace(a, b)
    return " ".join(s.split())


def collate(copy_body: str, witness_body: str) -> Collation:
    a_lines, a_st = verse_lines(copy_body)
    b_lines, b_st = verse_lines(witness_body)
    # an anthology's attribution after the poem ("_Laurence Binyon_") is not a line of it
    while b_lines and _ATTRIBUTION.fullmatch(b_lines[-1]) and (not a_lines or _fold(a_lines[-1]) != _fold(b_lines[-1])):
        b_lines.pop()
    res = Collation(len(a_lines), len(b_lines), stanza_breaks_differ=(a_st != b_st))

    def flat(lines):
        toks = []
        for i, l in enumerate(lines):
            for t in tokens(l):
                toks.append((word_key(t), t, i))
        return toks

    A, B = flat(a_lines), flat(b_lines)
    sm = difflib.SequenceMatcher(None, [k for k, _, _ in A], [k for k, _, _ in B], autojunk=False)
    bad_a: set[int] = set()
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        ka = "".join(k for k, _, _ in A[i1:i2])
        kb = "".join(k for k, _, _ in B[j1:j2])
        if ka == kb:
            continue  # compounding / hyphenation / word division only
        if elided_e(" ".join(t for _, t, _ in A[i1:i2]), kb) or elided_e(" ".join(t for _, t, _ in B[j1:j2]), ka):
            continue  # wander’st / wanderest, whisp’ring / whispering, th’ / the
        ca = A[i1][2] if i1 < i2 else None
        cb = B[j1][2] if j1 < j2 else None
        line_a = ca if ca is not None else (A[i1 - 1][2] if i1 else 0)
        res.substantive.append(
            Difference(
                "substantive",
                (ca + 1) if ca is not None else None,
                (cb + 1) if cb is not None else None,
                " ".join(t for _, t, _ in A[i1:i2]),
                " ".join(t for _, t, _ in B[j1:j2]),
                a_lines[line_a] if a_lines else "",
                b_lines[cb] if cb is not None else "",
            )
        )
        for k in range(i1, i2):
            bad_a.add(A[k][2])
        if ca is None:
            bad_a.add(line_a)
    # line classification for the copy-text, paired by position in the word alignment
    pair: dict[int, int] = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            pair.setdefault(A[blk.a + k][2], B[blk.b + k][2])
    for i, line in enumerate(a_lines):
        if i in bad_a:
            continue
        j = pair.get(i)
        if j is not None and _fold(line) == _fold(b_lines[j]):
            res.identical += 1
        else:
            res.accidental += 1
    return res
