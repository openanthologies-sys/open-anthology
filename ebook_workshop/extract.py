"""Extractors: locator + cached source file -> raw excerpt.

An extractor finds exactly one place in a source and returns the source's own bytes for it
(as text). It fails loudly when an anchor is missing or ambiguous; the fix is a better locator,
never an edited output.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import urllib.parse
from dataclasses import dataclass, field
from html import unescape

from .fetch import Fetcher, Locator, parse_locator, pg_text, se_raw, wikisource_api
from .normalize import parse_ws_html, word_chars


class ExtractError(ValueError):
    pass


@dataclass
class Excerpt:
    locator: str
    fmt: str
    text: str
    title: str  # the source's heading for the poem, raw
    url: str  # file the excerpt was cut from
    sha256: str  # of that file, as cached
    meta: dict = field(default_factory=dict)


def extract(loc: Locator | str, fetcher: Fetcher) -> Excerpt:
    if isinstance(loc, str):
        loc = parse_locator(loc)
    from .lic import extract_lic  # lic imports this module

    fn = {"se": extract_se, "gutenberg": extract_pg, "wikisource": extract_ws, "poetrydb": extract_poetrydb,
          "lic": extract_lic, "wspages": extract_wspages}
    return fn[loc.kind](loc, fetcher)


def _sha(fetcher: Fetcher, url: str) -> str:
    return fetcher.sha256(url)


# ---------------------------------------------------------------- Standard Ebooks


def _element_span(text: str, ident: str) -> tuple[int, int, str]:
    """Return (start, end, tag) of the element with id=ident, by matching its tags in the source."""
    hits = [m for m in re.finditer(r'<(\w+)\b[^>]*\bid="' + re.escape(ident) + r'"', text)]
    if len(hits) != 1:
        raise ExtractError(f"id {ident!r} found {len(hits)} times")
    m = hits[0]
    tag = m.group(1)
    depth = 0
    for t in re.finditer(r"<(/?)" + tag + r"\b[^>]*?(/?)>", text[m.start():]):
        if t.group(2):
            continue
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return m.start(), m.start() + t.end(), tag
    raise ExtractError(f"element {ident!r} is not closed")


def se_files(fetcher: Fetcher, repo: str) -> list[str]:
    """Spine files of an SE ebook, from its content.opf."""
    opf = fetcher.get_text(se_raw(repo, "src/epub/content.opf"))
    items = dict(re.findall(r'<item[^>]*\bid="([^"]+)"[^>]*href="([^"]+)"', opf))
    items.update({i: h for h, i in re.findall(r'<item[^>]*href="([^"]+)"[^>]*\bid="([^"]+)"', opf)})
    spine = re.findall(r'<itemref[^>]*idref="([^"]+)"', opf)
    return [items[i] for i in spine if i in items]


def se_sources(fetcher: Fetcher, repo: str) -> list[str]:
    opf = fetcher.get_text(se_raw(repo, "src/epub/content.opf"))
    return re.findall(r"<dc:source>([^<]+)</dc:source>", opf)


def extract_se(loc: Locator, fetcher: Fetcher) -> Excerpt:
    repo, ident = loc.source, loc.place
    file = loc.params.get("file")
    if not file:
        toc = fetcher.get_text(se_raw(repo, "src/epub/toc.xhtml"))
        hrefs = set(re.findall(r'href="(text/[^"#]+)#' + re.escape(ident) + '"', toc))
        hrefs |= set(re.findall(r'href="(text/' + re.escape(ident) + r'\.xhtml)"', toc))
        if len(hrefs) != 1:
            raise ExtractError(f"se:{repo}#{ident}: found in {len(hrefs)} files of toc.xhtml; add ?file=")
        file = hrefs.pop()
    url = se_raw(repo, "src/epub/" + file)
    text = fetcher.get_text(url)
    start, end, _ = _element_span(text, ident)
    excerpt = text[start:end]
    title = ""
    m = re.search(r'<(h\d|p|span|header)[^>]*epub:type="[^"]*\btitle\b[^"]*"[^>]*>(.*?)</\1>', excerpt, re.S)
    if m:
        # a note reference in the heading ("Annabel Lee<a epub:type="noteref">46</a>") is not title
        title = re.sub(r'<a[^>]*epub:type="[^"]*noteref[^"]*"[^>]*>.*?</a>', "", m.group(2), flags=re.S)
        title = re.sub(r"<[^>]+>", "", title)
        title = " ".join(unescape(title).split())
    return Excerpt(str(loc), "se-xml", excerpt, title, url, _sha(fetcher, url),
                   {"repo": repo, "file": file, "dc_source": se_sources(fetcher, repo)})


# ---------------------------------------------------------------- Project Gutenberg

_PG_START = re.compile(r"^\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG.*$", re.M)
_PG_END = re.compile(r"^\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG.*$", re.M)


def pg_body(text: str) -> list[str]:
    """The lines of a PG file between its START and END markers (header and licence removed)."""
    text = text.replace("\r\n", "\n").lstrip("﻿")
    s = _PG_START.search(text)
    e = _PG_END.search(text)
    body = text[s.end() if s else 0: e.start() if e else len(text)]
    return body.split("\n")


def _find(lines: list[str], anchor: str, lo: int = 0, hi: int | None = None) -> list[int]:
    hi = len(lines) if hi is None else hi
    a = " ".join(anchor.split())
    return [i for i in range(lo, hi) if " ".join(lines[i].split()) == a]


def extract_pg(loc: Locator, fetcher: Fetcher) -> Excerpt:
    url, text = pg_text(fetcher, loc.source)
    lines = pg_body(text)
    p = loc.params
    occ = int(p.get("occurrence", "1"))
    starts = _find(lines, p["start"])
    if not starts:
        raise ExtractError(f"PG #{loc.source}: start anchor not found: {p['start']!r}")
    if len(starts) > 1 and "occurrence" not in p:
        raise ExtractError(f"PG #{loc.source}: start anchor found {len(starts)} times; add occurrence")
    if occ > len(starts):
        raise ExtractError(f"PG #{loc.source}: occurrence {occ} of start anchor, only {len(starts)} found")
    s = starts[occ - 1]
    ends = _find(lines, p["end"], s)
    if not ends:
        raise ExtractError(f"PG #{loc.source}: end anchor not found after start: {p['end']!r}")
    eocc = int(p.get("end_occurrence", "1"))  # a refrain: the end line recurs inside the poem
    if eocc > len(ends):
        raise ExtractError(f"PG #{loc.source}: end_occurrence {eocc}, only {len(ends)} found after start")
    if "end_occurrence" not in p:
        near = [i for i in ends if i - ends[0] <= _refrain_window(ends[0] - s)]
        if len(near) > 1:  # the first match may be a refrain inside the poem, not its last line
            raise ExtractError(f"PG #{loc.source}: end anchor found {len(near)} times within "
                               f"{near[-1] - s + 1} lines of the start; add end_occurrence")
    e = ends[eocc - 1]
    if e - s > 3000:
        raise ExtractError(f"PG #{loc.source}: span of {e - s} lines is implausibly long")
    title = ""
    title_at = None
    if p.get("title"):
        hits = _find(lines, p["title"], max(0, s - 40), s + 1)
        if not hits:
            raise ExtractError(f"PG #{loc.source}: title anchor not found within 40 lines above start")
        title_at = hits[-1]
        title = lines[title_at].strip()
    excerpt = "\n".join(lines[s: e + 1]) + "\n"
    out = pg_outside(lines, s, e, title_at)
    meta = {"ebook": loc.source, "outside": {k: out[k] for k in ("before", "after")}}
    if out.get("suggest"):
        meta["suggested_locator"] = _suggested(loc, out["suggest"])
    return Excerpt(str(loc), "pg-text", excerpt, title, url, _sha(fetcher, url), meta)


def _refrain_window(span: int) -> int:
    """How far past the first match of an end anchor a repeat still counts as ambiguous: a refrain
    recurs within the poem, so a match far beyond it (another poem's last line) does not count."""
    return max(200, 3 * span)


_ROMAN_LINE = re.compile(r"^[\[(]?(?=[IVXLC])[IVXLC]+[.)\]]?$|^\d+\.?$")


def _numeral(text: str) -> int | None:
    """The value of a bare stanza number ("II.", "[XIV]", "12."), or None."""
    if not _ROMAN_LINE.match(text.strip()):
        return None
    t = re.sub(r"[^\dIVXLC]", "", text)
    if t.isdigit():
        return int(t)
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total = 0
    for i, ch in enumerate(t):
        v = vals[ch]
        total += -v if i + 1 < len(t) and vals[t[i + 1]] > v else v
    return total


class _Numbering:
    """Stanza numbers outside a span count as this poem's only if they continue its own sequence:
    walking back from a span whose first number is III, a II is passed over and then a I, but
    not the XXII that heads the poem's section of a longer work."""

    def __init__(self, inside: list[int], step: int):
        self.next = (inside[0] - 1 if step < 0 else inside[-1] + 1) if inside else None
        self.step = step

    def passes(self, text: str) -> bool:
        n = _numeral(text)
        if n is None or self.next is None or n != self.next:
            return False
        self.next += self.step
        return True


_SMALL_WORDS = {"a", "an", "and", "as", "at", "by", "de", "for", "from", "in", "of", "on", "or", "the", "to", "with"}


def verse_like(line: str) -> bool:
    """A line that reads as verse rather than a heading, number, note, caption, signature, date,
    epigraph-style aside or prose paragraph."""
    raw = " ".join(line.split())
    t = raw.replace("_", "")
    if len(t) < 8 or not re.search(r"[a-z]", t) or _ROMAN_LINE.match(t) or len(t) > 150:
        return False
    if t.startswith(("[", "*", "↑", "Footnote", "FOOTNOTE", "Layout ")) or re.match(r"^(?:\d+\.\s|[A-Z][A-Z .,'’\-]{3,}$)", t):
        return False
    letters = [c for c in t if c.isalpha()]
    if sum(c.isupper() for c in letters) > 0.6 * len(letters):
        return False
    if re.match(r"^[A-Z][\w .,'’\-]{2,60} \[[^\]]*\d{3,4}[^\]]*\]$", t):  # "Ben Jonson [1573?-1637]"
        return False
    if re.fullmatch(r"\(.*\)\.?", t) or re.fullmatch(r"_[^_]+_\.?", raw):  # "(War Time)"; an italic headnote
        return False
    if re.fullmatch(r"(?:[A-Z][a-z]+\.? )?\d{1,2},? \d{4}\.?|[A-Z][a-z]+ \d{1,2},? \d{4}\.?", t):  # "March 20, 1799"
        return False
    # a title or signature: a few words, each capitalised or a small word ("R. Herrick",
    # "Sir J. Suckling", "The Love Song of J. Alfred Prufrock", "Quod Skelton, Laureat.")
    words = re.findall(r"[^\s—–-]+", t)
    if len(words) <= 12 and not re.search(r"[;:!?]\s*$|,\s*$", t) and all(
            w[0].isupper() or not w[0].isalpha() or w.lower().strip(".,") in _SMALL_WORDS for w in words):
        return False
    return True


_GLOSS_LINE = re.compile(r"^[^\s\[\]][^\[\]]{0,40}\] \S[^\[\]]*$")  # OBEV's page-foot glosses: "town] stead."


def pg_outside(lines: list[str], s: int, e: int, title_at: int | None = None) -> dict:
    """Verse lines in the same block as the span but outside it (plan: a span that starts or ends
    inside a poem is an error unless it is a declared excerpt). A block ends at a line that is not
    verse (a heading, attribution, note), at three blank lines, or at two unless the line beyond is
    indented like the span's verse (a page break inside a poem leaves two blank lines in many PG
    texts; a title is set further left). Glosses printed at a page's foot inside a poem are passed
    over. A title anchor bounds the block above. ``suggest`` holds the anchors of the whole block."""
    indents = [len(l) - len(l.lstrip()) for l in lines[s:e + 1] if l.strip()]
    base = min(indents) if indents else 0
    # stanza numbers ("II.") inside the span number this poem's stanzas: see _Numbering
    inside = [n for l in lines[s:e + 1] if (n := _numeral(l)) is not None]

    def walk(start: int, step: int, stop: int) -> list[tuple[int, str]]:
        out, blanks, k = [], 0, start
        numbers = _Numbering(inside, step)
        while 0 <= k < len(lines) and k != stop and len(out) < 3000:
            line = lines[k]
            t = line.strip()
            if not t:
                blanks += 1
                if blanks >= 3:
                    break
            elif _GLOSS_LINE.search(t) or numbers.passes(t):
                blanks = 0  # a gloss block, or a stanza number, between two parts of the poem
            else:
                ind = len(line) - len(line.lstrip())
                if blanks == 2 and not (base and ind >= base):
                    break
                if blanks and base and ind < base:  # a note or headnote set at the margin, verse indented
                    break
                if not verse_like(t):
                    break
                out.append((k, t))
                blanks = 0
            k += step
        return out[::-1] if step < 0 else out

    bef = walk(s - 1, -1, title_at if title_at is not None else -1)
    aft = walk(e + 1, 1, len(lines))
    out = {"before": [t for _, t in bef], "after": [t for _, t in aft]}
    if bef or aft:
        ns, ne = (bef[0][0] if bef else s), (aft[-1][0] if aft else e)
        st, en = lines[ns].strip(), lines[ne].strip()
        starts, ends = _find(lines, st), _find(lines, en, ns)
        sug = {"start": st, "end": en}
        if len(starts) > 1:
            sug["occurrence"] = str(starts.index(ns) + 1)
        if len(ends) > 1:
            sug["end_occurrence"] = str(ends.index(ne) + 1)
        out["suggest"] = sug
    return out


def _suggested(loc: Locator, sug: dict | None) -> str:
    """The locator with its anchors replaced by those covering the whole block."""
    if not sug:
        return ""
    params = {k: v for k, v in loc.params.items() if k not in ("start", "end", "occurrence", "end_occurrence")}
    first = {k: sug[k] for k in ("start", "end", "occurrence", "end_occurrence") if k in sug}
    return str(Locator(loc.kind, loc.source, loc.place, {**first, **params}))


def pg_find_first_line(lines: list[str], first_line: str, min_ratio: float = 0.85) -> list[tuple[float, int]]:
    """Candidate line numbers for a poem's first line, best first (fuzzy, on letters only)."""
    key = word_chars(first_line).casefold()
    out = []
    for i, l in enumerate(lines):
        w = word_chars(l).casefold()
        if not w or abs(len(w) - len(key)) > max(6, len(key) // 3):
            continue
        r = difflib.SequenceMatcher(None, key, w).ratio()
        if r >= min_ratio:
            out.append((r, i))
    return sorted(out, reverse=True)


# ---------------------------------------------------------------- Wikisource


def ws_parse(fetcher: Fetcher, title: str, revid: str) -> dict:
    return fetcher.get_json(wikisource_api({"action": "parse", "oldid": revid, "prop": "text|revid|displaytitle|templates"}))["parse"]


def ws_current_revid(fetcher: Fetcher, title: str) -> tuple[str, str]:
    """(resolved title, revid) of a page now. Not cached-stable: call only when choosing a locator."""
    d = fetcher.get_json(wikisource_api({"action": "query", "titles": title, "prop": "revisions",
                                         "rvprop": "ids", "redirects": "1", "curtimestamp": "1"}))
    page = d["query"]["pages"][0]
    if "missing" in page:
        raise ExtractError(f"Wikisource page not found: {title}")
    return page["title"], str(page["revisions"][0]["revid"])


def ws_lines_with_offsets(html: str) -> list[tuple[str, int, int]]:
    """Split the HTML at <br>, block tags, into (text, start, end) chunks with source offsets."""
    out = []
    pos = 0
    for m in re.finditer(r"<br\s*/?>|</?(?:p|div|h\d|li|dd|dt|blockquote|center|tr|td|table|section)\b[^>]*>", html):
        chunk = html[pos:m.start()]
        text = unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(style|script)\b.*?</\1>", "", chunk, flags=re.S)))
        text = " ".join(text.replace("​", "").split())
        if text:
            out.append((text, pos, m.start()))
        pos = m.end()
    return out


def _plain(s: str) -> str:
    return " ".join(s.replace("_", "").split())


def extract_ws(loc: Locator, fetcher: Fetcher) -> Excerpt:
    parsed = ws_parse(fetcher, loc.source, loc.place)
    url = wikisource_api({"action": "parse", "oldid": loc.place, "prop": "text|revid|displaytitle|templates"})
    html = parsed["text"]
    if str(parsed.get("revid")) != loc.place:
        raise ExtractError(f"Wikisource returned revid {parsed.get('revid')} for {loc}")
    meta = {
        "revid": loc.place,
        "page": loc.source,
        "url": "https://en.wikisource.org/w/index.php?" + urllib.parse.urlencode({"title": loc.source, "oldid": loc.place}),
    }
    return _ws_excerpt(loc, html, url, fetcher, loc.source.rsplit("/", 1)[-1], meta)


def ws_pages_url(index: str, rng: str) -> str:
    a, _, b = rng.partition("-")
    text = f'<pages index="{index}" from={a} to={b or a} />'
    return wikisource_api({"action": "parse", "text": text, "contentmodel": "wikitext", "title": index,
                           "prop": "text", "disablelimitreport": "1"})


def extract_wspages(loc: Locator, fetcher: Fetcher) -> Excerpt:
    """Scan pages rendered as a transclusion would render them (same HTML, with page quality).

    The Page: pages are read at their current revisions when first fetched; those revision IDs
    are recorded (and the response is cached), as for transclusion from a main-namespace page.
    """
    url = ws_pages_url(loc.source, loc.place)
    html = fetcher.get_json(url)["parse"]["text"]
    a, _, b = loc.place.partition("-")
    titles = [f"Page:{loc.source}/{n}" for n in range(int(a), int(b or a) + 1)]
    revids = {}
    # the API takes at most 50 titles a query (more fails, and a long URL is refused with HTTP 431);
    # a range of 50 pages or fewer makes the same single request as before, so caches still match
    for i in range(0, len(titles), 50):
        rv = fetcher.get_json(wikisource_api({"action": "query", "titles": "|".join(titles[i:i + 50]),
                                              "prop": "revisions", "rvprop": "ids"}))
        if "query" not in rv:
            raise ExtractError(f"Wikisource revision query failed for {loc.source} pages {i + 1}-: {str(rv)[:200]}")
        revids.update({p["title"]: p["revisions"][0]["revid"] for p in rv["query"]["pages"] if "revisions" in p})
    meta = {"index": loc.source, "page_revids": revids,
            "url": "https://en.wikisource.org/wiki/" + urllib.parse.quote(titles[0].replace(" ", "_"))}
    return _ws_excerpt(loc, html, url, fetcher, "", meta)


def _ws_excerpt(loc: Locator, html: str, url: str, fetcher: Fetcher, default_title: str, meta: dict) -> Excerpt:
    chunks = ws_lines_with_offsets(html)
    p = loc.params
    if p.get("start"):
        st = [c for c in chunks if c[0] == _plain(p["start"])]
        en = [c for c in chunks if c[0] == _plain(p["end"])] if p.get("end") else []
        occ = int(p.get("occurrence", "1"))
        if not st or (len(st) > 1 and "occurrence" not in p):
            raise ExtractError(f"{loc}: start anchor found {len(st)} times")
        s = st[occ - 1]
        en = [c for c in en if c[1] >= s[1]]
        eocc = int(p.get("end_occurrence", "1"))  # a refrain: the end line recurs inside the poem
        if len(en) < eocc:
            raise ExtractError(f"{loc}: end anchor occurrence {eocc} not found after start ({len(en)} found)")
        if "end_occurrence" not in p and en:
            i0 = chunks.index(en[0])
            near = [c for c in en if chunks.index(c) - i0 <= _refrain_window(i0 - chunks.index(s))]
            if len(near) > 1:
                raise ExtractError(f"{loc}: end anchor found {len(near)} times after the start; add end_occurrence")
        a, b = s[1], en[eocc - 1][2]
        outside = ws_outside(html, chunks, chunks.index(s), chunks.index(en[eocc - 1]))
    else:
        # whole page body (the page is the poem): skip the header template
        a, b = 0, len(html)
        outside = {"before": [], "after": []}
    # prefix the scan page marker governing the start of the excerpt, so the excerpt itself
    # records which scan page (and proofreading quality) it came from
    marks = [m for m in re.finditer(r'<span[^>]*class="pagenum[^"]*"[^>]*data-page-quality.*?</span></span>', html)
             if m.start() <= a]
    prefix = marks[-1].group() if marks and marks[-1].end() <= a else ""
    excerpt = prefix + html[a:b]
    if b < len(html):
        excerpt += "\n"
    if p.get("title"):
        # the title must be a heading in the page above the start of the poem
        hits = [c for c in chunks if c[0] == _plain(p["title"]) and c[1] <= a]
        if not hits:
            raise ExtractError(f"{loc}: title anchor not found above the start anchor")
        title = hits[-1][0]
    else:
        title = default_title
    pr = parse_ws_html(excerpt)
    meta = {**meta, "page_qualities": pr.meta["qualities"], "scan_pages": pr.meta["pages"],
            "outside": {k: outside[k] for k in ("before", "after")}}
    if outside.get("suggest"):
        meta["suggested_locator"] = _suggested(loc, outside["suggest"])
    return Excerpt(str(loc), "ws-html", excerpt, title, url, _sha(fetcher, url), meta)




_WS_BREAK = re.compile(r'<h\d|<style\b|<table\b|<hr\b|<div class="ws-poem[" ]'
                       r'|class="[^"]*(?:center|heading|title|wst-sc|smallcaps)', re.I)


def ws_outside(html: str, chunks: list[tuple[str, int, int]], si: int, ei: int) -> dict:
    """Verse chunks next to the span in the same run of verse (see pg_outside). Between two chunks
    of one poem the source has only line, stanza or paragraph breaks and scan-page markers; a
    heading, a centred or small-capitals line, or a new poem container closes the run."""
    def gap_breaks(i: int, j: int) -> bool:  # chunks i < j
        return bool(_WS_BREAK.search(html[chunks[i][2]:chunks[j][1]]))

    # stanza numbers inside the span ("II.", often centred) number this poem's stanzas: those
    # outside it, and the breaks around them, do not end the run
    inside = [n for c in chunks[si:ei + 1] if (n := _numeral(c[0])) is not None]

    def walk(i: int, step: int) -> list[int]:
        out = []
        prev = i
        k = i + step
        free = False  # the step out of a stanza number is not tested for a break
        numbers = _Numbering(inside, step)
        while 0 <= k < len(chunks) and len(out) < 3000:
            a, b = (k, prev) if step < 0 else (prev, k)
            if numbers.passes(chunks[k][0]):
                prev, k, free = k, k + step, True
                continue
            if (not free and gap_breaks(a, b)) or not verse_like(chunks[k][0]):
                break
            free = False
            out.append(k)
            prev = k
            k += step
        return out[::-1] if step < 0 else out

    bef, aft = walk(si, -1), walk(ei, 1)
    out = {"before": [chunks[k][0] for k in bef], "after": [chunks[k][0] for k in aft]}
    if bef or aft:
        ns, ne = (bef[0] if bef else si), (aft[-1] if aft else ei)
        st, en = chunks[ns][0], chunks[ne][0]
        starts = [k for k, c in enumerate(chunks) if c[0] == st]
        ends = [k for k, c in enumerate(chunks) if c[0] == en and k >= ns]
        sug = {"start": st, "end": en}
        if len(starts) > 1:
            sug["occurrence"] = str(starts.index(ns) + 1)
        if len(ends) > 1:
            sug["end_occurrence"] = str(ends.index(ne) + 1)
        out["suggest"] = sug
    return out


def ws_quality(excerpt: Excerpt) -> int | None:
    q = excerpt.meta.get("page_qualities") or []
    return min(q) if q else None


# ---------------------------------------------------------------- PoetryDB


def extract_poetrydb(loc: Locator, fetcher: Fetcher) -> Excerpt:
    url = "https://poetrydb.org/author/" + urllib.parse.quote(loc.source) + "/title,author,lines.json"
    data = fetcher.get_json(url)
    if isinstance(data, dict):
        raise ExtractError(f"PoetryDB: {data.get('reason', data)}")
    key = word_chars(loc.place).casefold()
    scored = []
    for i, rec in enumerate(data):
        first = next((l for l in rec["lines"] if l.strip()), "")
        r = difflib.SequenceMatcher(None, key, word_chars(first).casefold()).ratio()
        scored.append((r, i))
    scored.sort(reverse=True)
    if not scored or scored[0][0] < 0.85:
        raise ExtractError(f"PoetryDB: no poem by {loc.source} starts like {loc.place!r}")
    if len(scored) > 1 and scored[1][0] >= scored[0][0] - 0.02 and scored[1][0] >= 0.85:
        r0 = data[scored[0][1]]["lines"]
        r1 = data[scored[1][1]]["lines"]
        if r0 != r1:
            raise ExtractError(f"PoetryDB: first line {loc.place!r} matches two different poems")
    rec = data[scored[0][1]]
    excerpt = json.dumps({"title": rec["title"], "author": rec["author"], "lines": rec["lines"]},
                         ensure_ascii=False, indent=0) + "\n"
    return Excerpt(str(loc), "poetrydb-json", excerpt, rec["title"], url, _sha(fetcher, url), {})


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
