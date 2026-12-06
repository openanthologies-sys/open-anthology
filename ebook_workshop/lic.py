"""Literature in Context (UVA) witness extractor.

LiC transcribes poems afresh from first printings into TEI XML (github.com/LiteratureInContext/LiC-data),
so it is an independent transcription family for collation. Locator form::

    lic:<Author>/<file>.xml|<first line of the poem>

The file's metadata is not trusted (titles and sourceDesc can be wrong); a poem is picked from
a file by its first line, matched on letters and digits only.
"""

from __future__ import annotations

import csv
import difflib
import re
import urllib.parse
from pathlib import Path
from xml.etree import ElementTree as ET

from .extract import Excerpt, ExtractError
from .fetch import Fetcher, Locator
from .normalize import Parsed, VLine, word_chars

TEI_NS = "http://www.tei-c.org/ns/1.0"
LIC_RAW = "https://raw.githubusercontent.com/LiteratureInContext/LiC-data/main/"
LIC_TREE = "https://api.github.com/repos/LiteratureInContext/LiC-data/git/trees/main?recursive=1"
MIN_RATIO = 0.85

_POEM_OPEN = re.compile(r"""<div\b[^>]*\btype=["']poem["'][^>]*>""")
_DIV_TAG = re.compile(r"<!--.*?-->|<(/?)div\b[^>]*?(/?)>", re.S)
_SKIP = {"note", "pb", "fw", "head", "gap", "space", "milestone", "figure", "graphic"}


def lic_tree(fetcher: Fetcher) -> list[str]:
    """Paths of every data/**/*.xml in the repository (one GitHub API call, cached)."""
    tree = fetcher.get_json(LIC_TREE)["tree"]
    return sorted(t["path"] for t in tree if t["path"].startswith("data/") and t["path"].endswith(".xml"))


# ---------------------------------------------------------------- finding poems in the raw text


def poem_spans(text: str) -> list[tuple[int, int]]:
    """(start, end) offsets of each <div type="poem"> element, matched by tags in the raw text."""
    spans = []
    for m in _POEM_OPEN.finditer(text):
        if spans and m.start() < spans[-1][1]:
            continue  # nested inside the previous poem div
        if m.group().endswith("/>"):
            continue
        depth = 0
        for t in _DIV_TAG.finditer(text, m.start()):
            if t.group().startswith("<!--") or t.group(2):
                continue
            depth += -1 if t.group(1) else 1
            if depth == 0:
                spans.append((m.start(), t.end()))
                break
        else:
            raise ExtractError("a <div type=\"poem\"> is not closed")
    return spans


def _wrap(fragment: str) -> ET.Element:
    try:
        return ET.fromstring(f'<root xmlns="{TEI_NS}">{fragment}</root>')
    except ET.ParseError as e:
        raise ExtractError(f"LiC excerpt is not well-formed XML: {e}") from e


def _local(tag) -> str:
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _plain(el: ET.Element) -> str:
    """Text of an element without notes, whitespace collapsed."""
    parts = [el.text or ""]
    for ch in el:
        if _local(ch.tag) not in _SKIP - {"head"}:
            parts.append(_plain(ch))
        parts.append(ch.tail or "")
    return " ".join("".join(parts).split())


def _head(el: ET.Element) -> str:
    h = next((c for c in el if _local(c.tag) == "head"), None)
    return _plain(h) if h is not None else ""


def _first_line(fragment: str) -> str:
    p = parse_lic_xml(fragment)
    return p.stanzas[0][0].text if p.stanzas else ""


def _source_strings(raw: str) -> dict:
    """The title, publisher and date strings of the sourceDesc, as found (may be wrong)."""
    m = re.search(r"<sourceDesc\b.*?</sourceDesc>", raw, re.S)
    desc = m.group() if m else ""
    out = {}
    for key, tag in (("title", "title"), ("publisher", "publisher"), ("date", "date")):
        out[key] = [" ".join(re.sub(r"<[^>]+>", "", x).split()) for x in re.findall(rf"<{tag}\b[^>]*>(.*?)</{tag}>", desc, re.S)]
    out["date_when"] = re.findall(r"<date\b[^>]*\bwhen=\"([^\"]*)\"", desc)
    return out


# ---------------------------------------------------------------- extractor


def _loc_str(loc: Locator) -> str:
    return str(loc)


def extract_lic(loc: Locator, fetcher: Fetcher) -> Excerpt:
    path = loc.source
    loc_s = _loc_str(loc)
    url = LIC_RAW + "data/" + path
    raw = fetcher.get_text(url)
    spans = poem_spans(raw)
    if not spans:
        raise ExtractError(f"{loc_s}: no <div type=\"poem\"> in {path}")
    firsts = [_first_line(raw[a:b]) for a, b in spans]
    if loc.place:
        key = word_chars(loc.place).casefold()
        scored = sorted(
            ((difflib.SequenceMatcher(None, key, word_chars(f).casefold()).ratio(), i) for i, f in enumerate(firsts)),
            reverse=True,
        )
        if scored[0][0] < MIN_RATIO:
            raise ExtractError(f"{loc_s}: no poem in {path} starts like {loc.place!r} (first lines: {firsts})")
        if len(scored) > 1 and scored[1][0] >= MIN_RATIO:
            raise ExtractError(f"{loc_s}: first line {loc.place!r} matches {sum(s[0] >= MIN_RATIO for s in scored)} poems in {path}")
        idx = scored[0][1]
    elif len(spans) == 1:
        idx = 0
    else:
        raise ExtractError(f"{loc_s}: {path} holds {len(spans)} poems; add the first line after '|'")
    a, b = spans[idx]
    text = raw[a:b]
    # page breaks: those inside the poem, and the last one before it (the page it begins on).
    # The page images are not in the repository; the URLs resolve facs next to the TEI file
    # (a guess at where they are served) and are never fetched. TEI metadata is reported as found.
    pb = re.compile(r"""<pb\b[^>]*\bfacs=["']([^"']+)["']""")
    before = pb.findall(raw[:a])
    facs = ([before[-1]] if before else []) + pb.findall(text)
    base = url.rsplit("/", 1)[0] + "/"
    meta = {"path": path, "pb_facs": facs,
            "pb_urls": [urllib.parse.urljoin(base, f) for f in facs], "pb_before_poem": bool(before),
            "source_strings": _source_strings(raw)}
    return Excerpt(loc_s, "lic-xml", text, _head(_wrap(text)[0]), url, fetcher.sha256(url), meta)


# ---------------------------------------------------------------- parser (normalize format "lic-xml")


def _indent(el: ET.Element) -> int:
    m = re.search(r"\bindent(?:[-_ ]?(\d+))?\b", el.get("rend", ""))
    if m:
        return 2 * int(m.group(1) or 1)
    m = re.search(r"margin-left\s*:\s*([\d.]+)\s*em", el.get("style", "") + " " + el.get("rend", ""))
    return round(2 * float(m.group(1))) if m else 0


def _line_text(el: ET.Element) -> str:
    parts = [el.text or ""]
    for ch in el:
        tag = _local(ch.tag)
        if tag in ("hi", "emph"):
            inner = _line_text(ch)
            if (tag == "emph" or "italic" in ch.get("rend", "")) and inner.strip():
                lead, core = inner[: len(inner) - len(inner.lstrip())], inner.strip()
                inner = f"{lead}_{core}_{inner[len(lead) + len(core):]}"
            parts.append(inner)
        elif tag == "lb":
            parts.append(" ")
        elif tag in _SKIP:
            pass
        else:
            parts.append(_line_text(ch))
        parts.append(ch.tail or "")
    return "".join(parts)


def parse_lic_xml(excerpt: str) -> Parsed:
    root = _wrap(excerpt)
    stanzas: list[list[VLine]] = []
    cur: list[VLine] = []

    def flush() -> None:
        nonlocal cur
        if cur:
            stanzas.append(cur)
        cur = []

    def walk(el: ET.Element) -> None:
        for ch in el:
            tag = _local(ch.tag)
            if tag in _SKIP:
                continue
            if tag == "l":
                text = " ".join(_line_text(ch).split())
                if text:
                    cur.append(VLine(text, _indent(ch)))
            elif tag == "lg":
                flush()
                walk(ch)
                flush()
            else:
                walk(ch)

    walk(root)
    flush()
    return Parsed(stanzas)


# ---------------------------------------------------------------- index


def index_lic(fetcher: Fetcher) -> list[dict]:
    """One row per poem in the repository (fetches, politely and cached, every data file)."""
    rows = []
    for path in lic_tree(fetcher):
        raw = fetcher.get_text(LIC_RAW + path)
        spans = poem_spans(raw)
        if not spans:
            continue
        when = _source_strings(raw)["date_when"]
        for a, b in spans:
            frag = raw[a:b]
            p = parse_lic_xml(frag)
            rows.append({
                "path": path,
                "author_dir": path.split("/")[1],
                "title": _head(_wrap(frag)[0]),
                "first_line": p.stanzas[0][0].text if p.stanzas else "",
                "n_lines": sum(len(s) for s in p.stanzas),
                "source_date_when": " ".join(when),  # as LiC states it; its metadata has errors
            })
    return rows


# No sourceDesc prose: LiC's notes are its own writing under an unclear licence.
COLUMNS = ["path", "author_dir", "title", "first_line", "n_lines", "source_date_when"]


def write_index(fetcher: Fetcher, out_path: Path) -> int:
    rows = index_lic(fetcher)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return len(rows)
