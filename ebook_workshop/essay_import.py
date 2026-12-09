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
from .essay_titles import resolve_title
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
    title = _norm(lines[s])
    if p.get("title"):
        # the printed title, when the span starts below it (after a by-line or a date)
        hits = [i for i in _find(lines, p["title"], max(0, s - 40)) if i <= s]
        if not hits:
            raise ExtractError(f"PG #{loc.source}: title anchor not found within 40 lines above start")
        title = _norm(lines[hits[-1]])
    return Excerpt(str(loc), "pg-text", "\n".join(body) + "\n", title, url, fetcher.sha256(url),
                   {"ebook": loc.source, "lines": [s, e]})


# ---------------------------------------------------------------- evidence lines


def source_lines(spec: str, fetcher: Fetcher) -> tuple[str, list[str]]:
    """(url, lines) of a source: gutenberg:N, se:<repo>/<file under src/epub/>, wikisource:<title>@<revid>,
    url:<https://...> (a web page, tags stripped)."""
    from html import unescape

    kind, _, rest = spec.partition(":")
    if kind == "gutenberg":
        url, text = pg_text(fetcher, rest)
        return url, text.replace("\r\n", "\n").split("\n")
    if kind == "se":
        repo, _, file = rest.partition("/")
        url = se_raw(repo, "src/epub/" + file)
        # one "line" per paragraph: SE breaks a colophon sentence over several source lines
        paras = re.split(r"</p>|</h\d>|</li>", fetcher.get_text(url))
        return url, [" ".join(unescape(re.sub(r"<[^>]+>", " ", p)).split()).replace(" .", ".").replace(" ,", ",")
                     for p in paras]
    if kind == "wikisource":
        from .extract import ws_parse
        from .fetch import wikisource_api

        title, _, rev = rest.rpartition("@")
        html = ws_parse(fetcher, title, rev)["text"]
        text = unescape(re.sub(r"<[^>]+>", "\n", html))
        url = wikisource_api({"action": "parse", "oldid": rev, "prop": "text|revid|displaytitle|templates"})
        return url, [" ".join(l.split()) for l in text.split("\n") if l.strip()]
    if kind == "url":
        # a catalogue record or other web page: tags stripped, one "line" per block element or table row
        html = fetcher.get_text(rest)
        html = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", html)
        html = re.sub(r"(?i)</(p|div|li|tr|table|h[1-6]|dt|dd|ul|ol|section|article)>|<br\s*/?>", "\n", html)
        text = unescape(re.sub(r"<[^>]+>", " ", html))
        return rest, [" ".join(l.split()) for l in text.split("\n") if l.strip()]
    raise ValueError(f"unknown evidence source {spec!r}")


def check_evidence(ev: dict, fetcher: Fetcher) -> dict:
    """A year read from a line of a cached source: the line must exist and contain the year.

    ``ev`` = {source = "gutenberg:1080", line = "1729", year = 1729, what = "date printed under the title"}.
    The line is matched by containment after whitespace folding; the first match is recorded, or the
    ``occurrence``-th (1-based) where the same text recurs on the page.
    """
    url, lines = source_lines(ev["source"], fetcher)
    want = _norm(ev["line"])
    hits = [i for i, l in enumerate(lines) if want in _norm(l)]
    if not hits:
        raise ExtractError(f"evidence line not found in {ev['source']}: {ev['line']!r}")
    y = str(abs(int(ev["year"])))
    if y not in want:
        raise ExtractError(f"evidence line {ev['line']!r} does not contain the year {ev['year']}")
    occ = int(ev.get("occurrence", 1))
    if not 1 <= occ <= len(hits):
        raise ExtractError(f"evidence line {ev['line']!r} occurs {len(hits)} times in {ev['source']}, not {occ}")
    return {"source": ev["source"], "url": url, "line_number": hits[occ - 1], "line": ev["line"], "year": int(ev["year"]),
            "what": ev.get("what", "")}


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
    if not ex.title:
        # a heading with no epub:type="title" part (e.g. a label and an ordinal): its text as parsed
        first = next((b for b in prose.parse_se_prose(ex.text) if b.kind == "h"), None)
        if first is not None:
            ex.title = first.text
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


FRONT_KEYS = ["title", "title_source", "coauthors", "published", "published_exact", "pub_evidence", "original_title",
              "language", "language_name", "region", "translator", "translation_published", "translation_exact", "translation_evidence",
              "edition", "edition_year", "excerpt_of", "source", "source_url", "copy_text", "verified",
              "strand", "lineage_of", "themes", "form", "wikidata", "lead", "words"]


def import_work(entry: dict, fetcher: Fetcher, write: bool = True) -> dict:
    """Import one ``[[work]]`` entry. Returns its provenance record (raises on extraction faults)."""
    wid = entry["id"]
    P = paths(wid)
    loc = locator_string(entry["copy_text"])
    ex = extract_prose(loc, fetcher)
    opts = entry.get("normalize", {})
    body = prose.normalize(ex.text, ex.fmt, **opts)
    check = prose.sanity(ex.text, ex.fmt, body, allow=entry.get("allow", []), **opts)
    reason = proofread_reason(ex)
    level = 1 if reason else 0
    rec: dict = {
        "work": wid,
        "normalizer": prose.VERSION,
        "copy_text": {"locator": ex.locator, "format": ex.fmt, "options": opts, "url": ex.url, "sha256": ex.sha256,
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
    title = entry.get("title") or resolve_title(ex.title, prose.parse_body(body))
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
    for k in ("translator", "coauthors", "lineage_of"):
        if isinstance(meta.get(k), list):
            meta[k] = ", ".join(meta[k])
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


def as_list(v) -> list[str]:
    """A slug or a list of slugs (locators ``author``/``translator``/``coauthors``) as a list."""
    if not v:
        return []
    if isinstance(v, str):
        return [x.strip() for x in v.split(",") if x.strip()]
    return list(v)


def _death_year(e: dict) -> int | None:
    from . import wikidata as W
    from .essay_canon import _coarse_year

    val = W.year(e, "P570").value
    return _coarse_year(e, "P570") if val is None else val


def check_year(spec: dict, fetcher: Fetcher, author_qid: str | list[str] = "") -> dict:
    """Confirm a year from its source. Forms (in locators.toml)::

        {year = 1841, wikidata = "Q1234"}                 the work's Wikidata item, P577 (or P571)
        {year = 1729, source = "gutenberg:1080", line = "1729", what = "..."}   a line of a source
        {year = 1841, source = "url:https://...", line = "1841", what = "..."}  a line of a web page
        {year = -348, basis = "author-death"}             written by the author's death (P570)

    ``exact = false`` marks an upper bound ("by YEAR"), e.g. a title-page year of a later edition.

    A ``url:`` source is a catalogue record (a library or museum record page); it is fetched through
    the Fetcher, tags are stripped, and the page is split into lines like any other source. It is
    evidence for the year only, and the recorded evidence starts "catalogue record <url>" so the
    report can show it.

    ``author_qid`` (for the death bases) may be a list: a joint work or translation is bounded by
    the latest death among the people named, and an error names the death year of each.
    """
    from . import wikidata as W

    y = int(spec["year"])
    out = {"year": y, "exact": bool(spec.get("exact", True))}
    if spec.get("wikidata"):
        q = spec["wikidata"]
        e = W.entities(fetcher, [q])[q]
        prop = spec.get("property", "P577")
        got = W.year(e, prop)
        if got.value != y:
            raise ExtractError(f"wikidata {q} {prop} gives {got.value} ({got.note}), not {y}")
        out["evidence"] = f"wikidata:{q} {prop}"
    elif spec.get("basis") in ("author-death", "translator-death"):
        qids = as_list(author_qid)
        if not qids:
            raise ExtractError("author-death basis needs the author's QID")
        ents = W.entities(fetcher, qids)
        deaths = {q: _death_year(ents[q]) for q in qids}
        missing = [q for q, d in deaths.items() if d is None]
        if missing:
            raise ExtractError(f"wikidata {', '.join(missing)} P570 gives no death year")
        val = max(deaths.values())
        if val != y:
            raise ExtractError("; ".join(f"wikidata {q} P570 gives {d}" for q, d in deaths.items())
                               + ("" if len(qids) == 1 else f" (latest {val})") + f", not {y}")
        out["exact"] = False
        who = "translator" if spec["basis"] == "translator-death" else "author"
        if len(qids) == 1:
            out["evidence"] = f"wikidata:{qids[0]} P570 (made by the {who}'s death)"
        else:
            out["evidence"] = f"wikidata:{', '.join(qids)} P570 (made by the last {who}'s death)"
        out["basis"] = spec["basis"]
    elif spec.get("source"):
        rec = check_evidence(spec, fetcher)
        what = f" ({spec['what']})" if spec.get("what") else ""
        head = f"catalogue record {spec['source'][4:]}" if spec["source"].startswith("url:") else spec["source"]
        out["evidence"] = f"{head} line {rec['line_number']}: \"{spec['line']}\"" + what
    else:
        raise ExtractError(f"year {y} has no source")
    return out


def resolve_facts(entry: dict, fetcher: Fetcher, people: dict[str, dict]) -> dict:
    """Front-matter facts for an entry, each confirmed from its source.

    ``author`` is a slug (the folder owner); ``coauthors`` is an optional list of slugs; ``translator``
    is a slug, ``"anonymous"``, or a list of slugs. Lists are written to the front matter comma-separated."""
    authors = [entry["author"]] + as_list(entry.get("coauthors"))
    for a in authors[1:]:
        if a not in people:
            raise ExtractError(f"coauthor {a} is not in the people list")
    pub = check_year(entry["published"], fetcher, [people[a].get("qid", "") for a in authors if people[a].get("qid", "")]
                     if len(authors) > 1 else people[authors[0]].get("qid", ""))
    facts = {"published": pub["year"], "pub_evidence": pub["evidence"]}
    if len(authors) > 1:
        facts["coauthors"] = ", ".join(authors[1:])
    if not pub["exact"]:
        facts["published_exact"] = "no"
    translators = as_list(entry.get("translator"))
    if translators:
        anon = translators == ["anonymous"]  # an early printing that names no translator
        if "anonymous" in translators and not anon:
            raise ExtractError("anonymous cannot be one of several translators")
        death_basis = entry.get("translation", {}).get("basis") == "translator-death"
        for t in translators:
            if anon:
                continue
            if t not in people:
                raise ExtractError(f"translator {t} is not in the people list")
            # a Wikidata item is needed when the translator's death year bounds the translation; a
            # translation dated by its own printing needs only the name the printing gives
            if death_basis and not people[t].get("qid"):
                raise ExtractError(f"translator {t} has no Wikidata item (needed for a translator-death bound)")
        if not entry.get("translation"):
            raise ExtractError("translation has no year")
        if anon and entry["translation"].get("basis"):
            raise ExtractError("an anonymous translation needs a dated source line")
        tr = check_year(entry["translation"], fetcher, "" if anon else [people[t]["qid"] for t in translators if people[t].get("qid")])
        facts["translator"] = ", ".join(translators)
        facts["translation_published"] = tr["year"]
        facts["translation_evidence"] = tr["evidence"]
        if not tr["exact"]:
            facts["translation_exact"] = "no"
    return facts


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
    return body, prose.normalize(excerpt, ct["format"], **ct.get("options", {}))


# ---------------------------------------------------------------- batch driver


def people_index() -> dict[str, dict]:
    from .essay_canon import RESOLVED, read_csv

    return {r["slug"]: r for r in read_csv(RESOLVED)} if RESOLVED.exists() else {}


def dry_run(entry: dict, fetcher: Fetcher, people: dict[str, dict]) -> dict:
    """Extract, normalize and check one entry without writing: words, sanity, facts."""
    out = {"id": entry["id"]}
    try:
        ex = extract_prose(locator_string(entry["copy_text"]), fetcher)
        opts = entry.get("normalize", {})
        body = prose.normalize(ex.text, ex.fmt, **opts)
        s = prose.sanity(ex.text, ex.fmt, body, allow=entry.get("allow", []), **opts)
        out.update(words=s.words, problems=s.problems, first=s.first_sentence, last=s.last_sentence,
                   heading=ex.title, level=1 if proofread_reason(ex) else 0)
    except Exception as e:
        out["error"] = f"extract: {e}"
        return out
    try:
        out["facts"] = resolve_facts(entry, fetcher, people)
    except Exception as e:
        out["error"] = f"facts: {e}"
    return out


def import_entry(entry: dict, fetcher: Fetcher, people: dict[str, dict]) -> dict:
    facts = resolve_facts(entry, fetcher, people)
    e = {**entry, **facts}
    e["themes"] = entry.get("themes", [])
    return import_work(e, fetcher)
