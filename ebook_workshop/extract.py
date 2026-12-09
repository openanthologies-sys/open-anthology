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
    e = ends[eocc - 1]
    if e - s > 3000:
        raise ExtractError(f"PG #{loc.source}: span of {e - s} lines is implausibly long")
    title = ""
    if p.get("title"):
        hits = _find(lines, p["title"], max(0, s - 40), s + 1)
        if not hits:
            raise ExtractError(f"PG #{loc.source}: title anchor not found within 40 lines above start")
        title = lines[hits[-1]].strip()
    excerpt = "\n".join(lines[s: e + 1]) + "\n"
    return Excerpt(str(loc), "pg-text", excerpt, title, url, _sha(fetcher, url), {"ebook": loc.source})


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
        a, b = s[1], en[eocc - 1][2]
    else:
        # whole page body (the page is the poem): skip the header template
        a, b = 0, len(html)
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
    meta = {**meta, "page_qualities": pr.meta["qualities"], "scan_pages": pr.meta["pages"]}
    return Excerpt(str(loc), "ws-html", excerpt, title, url, _sha(fetcher, url), meta)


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
