"""Import essays: locator -> raw excerpt (committed) -> work file + provenance record.

Files written for ``<author>/<slug>``::

    essays/works/<author>/<slug>.txt                   front matter + prose.normalize(excerpt)
    sources/excerpts/essays/<author>/<slug>.1.<ext>    raw copy-text excerpt
    sources/excerpts/essays/<author>/<slug>.2.<ext>    raw witness excerpt (optional)
    essays/provenance/<author>/<slug>.json             locators, hashes, sanity checks, collation

The batch file is ``essays/canon/locators.toml``; each ``[[work]]`` names a copy-text locator and
the sourced facts (publication year with evidence, translator and translation year with evidence).
"""

from __future__ import annotations

import difflib
import json
import re
import tomllib
import urllib.parse
from pathlib import Path

from . import prose
from .extract import Excerpt, ExtractError, extract, extract_se, pg_body, se_raw
from .fetch import REPO, Fetcher, Locator, parse_locator, pg_text
from .importer import front_matter

ESSAYS = REPO / "essays"
EXCERPTS = REPO / "sources" / "excerpts" / "essays"
LOCATORS = ESSAYS / "canon" / "locators.toml"
EXT = {"pg-text": "pg.txt", "se-xml": "se.xml", "ws-html": "ws.html"}
MAX_LINES = 4000


def _norm(s: str) -> str:
    return " ".join(s.split())


def _find(lines: list[str], anchor: str, lo: int = 0) -> list[int]:
    a = _norm(anchor)
    return [i for i in range(lo, len(lines)) if _norm(lines[i]) == a]


def extract_pg_prose(loc: Locator, fetcher: Fetcher) -> Excerpt:
    """A span of a PG text from a start line to an end line (inclusive) or a stop line (exclusive).

    The start anchor must match exactly once (or name its ``occurrence``); the span ends at the
    first match of ``end``/``stop`` after it (or its ``end_occurrence``).
    """
    url, text = pg_text(fetcher, loc.source)
    lines = pg_body(text)
    p = loc.params
    starts = _find(lines, p["start"])
    if not starts:
        raise ExtractError(f"PG #{loc.source}: start anchor not found: {p['start']!r}")
    if len(starts) > 1 and "occurrence" not in p:
        raise ExtractError(f"PG #{loc.source}: start anchor found {len(starts)} times; add occurrence")
    occ = int(p.get("occurrence", "1"))
    if occ > len(starts):
        raise ExtractError(f"PG #{loc.source}: occurrence {occ}, only {len(starts)} found")
    s = starts[occ - 1]
    key = "stop" if "stop" in p else "end"
    ends = _find(lines, p[key], s + 1)
    if not ends:
        raise ExtractError(f"PG #{loc.source}: {key} anchor not found after start: {p[key]!r}")
    eocc = int(p.get("end_occurrence", "1"))
    if eocc > len(ends):
        raise ExtractError(f"PG #{loc.source}: end_occurrence {eocc}, only {len(ends)} found after start")
    e = ends[eocc - 1] + (0 if key == "stop" else 1)
    if e - s > int(p.get("max_lines", MAX_LINES)):
        raise ExtractError(f"PG #{loc.source}: span of {e - s} lines is implausibly long")
    body = lines[s:e]
    while body and not body[-1].strip():
        body.pop()
    return Excerpt(str(loc), "pg-text", "\n".join(body) + "\n", _norm(lines[s]), url, fetcher.sha256(url),
                   {"ebook": loc.source, "lines": [s, e]})


def extract_se_prose(loc: Locator, fetcher: Fetcher) -> Excerpt:
    """One SE section, with the endnotes it references appended as ``<aside data-endnotes="">``."""
    ex = extract_se(loc, fetcher)
    refs = re.findall(r'href="endnotes\.xhtml#(note-[\w-]+)"', ex.text)
    if refs:
        notes_url = se_raw(ex.meta["repo"], "src/epub/text/endnotes.xhtml")
        notes = fetcher.get_text(notes_url)
        lis = []
        for r in dict.fromkeys(refs):
            m = re.search(r'<li[^>]*\bid="' + re.escape(r) + r'"[^>]*>.*?</li>', notes, re.S)
            if not m:
                raise ExtractError(f"{loc}: endnote {r} not found")
            lis.append(m.group())
        ex.text += '\n<aside data-endnotes="">\n<ol>\n' + "\n".join(lis) + "\n</ol>\n</aside>\n"
        ex.meta["endnotes_url"] = notes_url
        ex.meta["endnotes_sha256"] = fetcher.sha256(notes_url)
    return ex


def extract_prose(loc: Locator | str, fetcher: Fetcher) -> Excerpt:
    if isinstance(loc, str):
        loc = parse_locator(loc)
    if loc.kind == "gutenberg":
        return extract_pg_prose(loc, fetcher)
    if loc.kind == "se":
        return extract_se_prose(loc, fetcher)
    if loc.kind in ("wikisource", "wspages"):
        return extract(loc, fetcher)
    raise ExtractError(f"no prose extractor for {loc.kind}")


def locator_string(spec) -> str:
    """A locator from the batch file: a string, or a table {source = "gutenberg:575", start = …}."""
    if isinstance(spec, str):
        return spec
    spec = dict(spec)
    src = spec.pop("source")
    kind, _, rest = src.partition(":")
    if kind == "gutenberg":
        return f"gutenberg:{rest}#" + urllib.parse.urlencode({k: str(v) for k, v in spec.items()}, quote_via=urllib.parse.quote)
    if kind in ("wikisource", "wspages") and spec:
        return src + "#" + urllib.parse.urlencode({k: str(v) for k, v in spec.items()}, quote_via=urllib.parse.quote)
    if kind == "se" and spec:
        return src + "?" + urllib.parse.urlencode({k: str(v) for k, v in spec.items()})
    return src


# ---------------------------------------------------------------- levels


def proofread_reason(ex: Excerpt) -> str:
    """Level 1 sources (plan E4): Standard Ebooks; Project Gutenberg; Wikisource scans at quality 3-4."""
    if ex.fmt == "se-xml":
        return "Standard Ebooks production (proofread against page scans)"
    if ex.fmt == "pg-text":
        return "Project Gutenberg transcription (proofread source under plan E4)"
    if ex.fmt == "ws-html":
        q, _ = prose.ws_page_info(ex.text)
        if q and min(q) >= 3:
            return f"Wikisource scan-backed text, page quality {min(q)} (min over pages)"
    return ""


def tokens(body: str) -> list[str]:
    blocks = [b for b in prose.parse_body(body) if b.kind != "note"]
    text = " ".join(" ".join(t for _, t in b.lines) if b.kind == "verse" else b.text for b in blocks)
    text = re.sub(r"\[\^[^\]]+\]", " ", text)
    return [w.casefold() for w in re.findall(r"[^\W_]+(?:['’][^\W_]+)*", text)]


def collate(copy_body: str, witness_body: str, sample: int = 12) -> dict:
    """Word-token comparison (plan §6): counts and a sample of differences. Reported, not adjudicated."""
    a, b = tokens(copy_body), tokens(witness_body)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    diffs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            diffs.append({"op": op, "copy": " ".join(a[i1:i2])[:120], "witness": " ".join(b[j1:j2])[:120],
                          "context": " ".join(a[max(0, i1 - 5):i1])[-60:]})
    return {"copy_words": len(a), "witness_words": len(b), "differences": len(diffs),
            "ratio": round(sm.ratio(), 5), "sample": diffs[:sample]}


# ---------------------------------------------------------------- import

def paths(work_id: str) -> dict[str, Path]:
    author, slug = work_id.split("/")
    return {
        "work": ESSAYS / "works" / author / f"{slug}.txt",
        "prov": ESSAYS / "provenance" / author / f"{slug}.json",
        "excerpts": EXCERPTS / author,
    }


FRONT_KEYS = ["title", "title_source", "published", "published_exact", "pub_evidence", "original_title",
              "language", "language_name", "translator", "translation_published", "translation_evidence",
              "edition", "edition_year", "excerpt_of", "source", "source_url", "copy_text", "verified",
              "strand", "themes", "form", "wikidata", "lead", "words"]


def import_work(entry: dict, fetcher: Fetcher, write: bool = True) -> dict:
    """Import one ``[[work]]`` entry. Returns its provenance record (raises on extraction faults)."""
    wid = entry["id"]
    P = paths(wid)
    loc = locator_string(entry["copy_text"])
    ex = extract_prose(loc, fetcher)
    body = prose.normalize(ex.text, ex.fmt)
    check = prose.sanity(ex.text, ex.fmt, body, allow=entry.get("allow", []))
    reason = proofread_reason(ex)
    level = 1 if reason else 0
    rec: dict = {
        "work": wid,
        "normalizer": prose.VERSION,
        "copy_text": {"locator": ex.locator, "format": ex.fmt, "url": ex.url, "sha256": ex.sha256,
                      "excerpt": f"sources/excerpts/essays/{wid}.1.{EXT[ex.fmt]}", "source_heading": ex.title,
                      "proofread": reason, **{k: v for k, v in ex.meta.items() if k in ("ebook", "lines", "repo", "file", "dc_source", "revid", "page", "url", "page_qualities", "scan_pages", "endnotes_url", "endnotes_sha256")}},
        "sanity": {"ok": check.ok, "problems": check.problems, "source_words": check.source_words,
                   "words": check.words, "first_sentence": check.first_sentence, "last_sentence": check.last_sentence},
        "witnesses": [],
    }
    if ex.fmt == "ws-html":
        q, pages = prose.ws_page_info(ex.text)
        rec["copy_text"]["page_qualities"] = q
        rec["copy_text"]["scan_pages"] = pages
    wit_excerpts = []
    for n, wspec in enumerate(entry.get("witnesses", []), 2):
        wloc = locator_string(wspec)
        try:
            wx = extract_prose(wloc, fetcher)
        except Exception as e:  # a witness is information, not a gate
            rec["witnesses"].append({"locator": wloc, "error": str(e)})
            continue
        wbody = prose.normalize(wx.text, wx.fmt)
        col = collate(body, wbody)
        rec["witnesses"].append({"locator": wx.locator, "format": wx.fmt, "url": wx.url, "sha256": wx.sha256,
                                 "excerpt": f"sources/excerpts/essays/{wid}.{n}.{EXT[wx.fmt]}",
                                 "family": entry.get("witness_family", ""), **col})
        wit_excerpts.append((n, wx))
        if col["differences"] == 0 and entry.get("witness_independent"):
            level = max(level, 2)
    rec["level"] = level
    title = entry.get("title") or ex.title
    meta = {k: entry.get(k, "") for k in FRONT_KEYS}
    meta.update({
        "title": title,
        "title_source": entry.get("title_source", "source heading" if not entry.get("title") else "editorial (longlist), checked against the source heading"),
        "source": entry.get("source") or _source_label(ex),
        "source_url": ex.meta.get("url") or ex.url,
        "copy_text": ex.locator,
        "verified": str(level),
        "words": str(check.words),
        "themes": ", ".join(entry.get("themes", [])),
    })
    meta = {k: str(v) for k, v in meta.items() if v not in ("", None, [])}
    if write:
        P["excerpts"].mkdir(parents=True, exist_ok=True)
        _write(REPO / rec["copy_text"]["excerpt"], ex.text)
        for n, wx in wit_excerpts:
            _write(REPO / f"sources/excerpts/essays/{wid}.{n}.{EXT[wx.fmt]}", wx.text)
        P["work"].parent.mkdir(parents=True, exist_ok=True)
        _write(P["work"], front_matter(meta) + body)
        P["prov"].parent.mkdir(parents=True, exist_ok=True)
        _write(P["prov"], json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    return rec


def _source_label(ex: Excerpt) -> str:
    if ex.fmt == "pg-text":
        return f"Project Gutenberg ebook #{ex.meta['ebook']}"
    if ex.fmt == "se-xml":
        return f"Standard Ebooks, {ex.meta['repo']}"
    return "Wikisource, " + (ex.meta.get("page") or ex.meta.get("index", ""))


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def load_batch(path: Path = LOCATORS) -> list[dict]:
    return tomllib.loads(path.read_text(encoding="utf-8")).get("work", [])


def rederive(work_path: Path) -> tuple[str, str]:
    """(body in the work file, normalize(committed excerpt)) for the offline provenance test."""
    from .sources import split_front_matter

    _, body = split_front_matter(work_path.read_text(encoding="utf-8"), work_path)
    rel = work_path.relative_to(ESSAYS / "works")
    prov = json.loads((ESSAYS / "provenance" / rel.with_suffix(".json")).read_text(encoding="utf-8"))
    ct = prov["copy_text"]
    excerpt = (REPO / ct["excerpt"]).read_bytes().decode("utf-8")
    return body, prose.normalize(excerpt, ct["format"])
