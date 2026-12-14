"""Import and verify: locator -> poem file + raw excerpts + provenance record.

Files written for ``<poet>/<poem>``::

    anthology/poems/<poet>/<poem>.txt          front matter + normalize(copy-text excerpt) + emendations
    sources/excerpts/<poet>/<poem>.<n>.<ext>   raw excerpts: n=1 copy-text, 2.. witnesses
    anthology/provenance/<poet>/<poem>.json    machine-written record (locators, hashes, collation)

Verification levels (expansion plan §3.5):

0  one transcription, no proofreading known
1  copy-text from a proofread source (Standard Ebooks; Distributed Proofreaders via PG;
   Wikisource scan pages at quality 3 or 4)
2  level 1, and an independent witness agrees on every word (or every substantive difference
   is adjudicated and accepted)
3  level 2, and checked against a scan: copy-text is a Wikisource transclusion whose pages are
   all quality 4, or a person's scan check is recorded in the provenance file
"""

from __future__ import annotations

import difflib
import json
import re
import tomllib
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from . import collate as C
from .extract import Excerpt, ExtractError, _refrain_window, extract, pg_body, pg_find_first_line, ws_quality
from .fetch import REPO, FetchError, Fetcher, Locator, parse_locator, pg_text
from .normalize import VERSION as NORMALIZER_VERSION
from .normalize import apply_emendations, clean_title, normalize, parse, word_chars

ANTHOLOGY = REPO / "anthology"
EXCERPTS = REPO / "sources" / "excerpts"
EDITIONS = REPO / "sources" / "editions.toml"
EXT = {"se-xml": "se.xml", "pg-text": "pg.txt", "ws-html": "ws.html", "poetrydb-json": "pdb.json", "lic-xml": "lic.xml"}
NOT_INDEPENDENT = {"unknown", "poetrydb"}


class ImportError_(RuntimeError):
    pass


def slugify(text: str) -> str:
    t = unicodedata.normalize("NFKD", text)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"['’]", "", t)
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return "-".join(t.split("-")[:8]) or "untitled"


# ---------------------------------------------------------------- edition registry


def load_editions(path: Path = EDITIONS) -> dict[str, dict]:
    """Edition records: sources/editions.toml, plus the editions files written beside import
    batches (canon/imports/*-editions.toml), so batches worked in parallel never edit one shared
    file. A record in sources/editions.toml wins over a batch's record for the same source."""
    out: dict[str, dict] = {}
    if path == EDITIONS:
        for f in sorted((REPO / "canon" / "imports").glob("*-editions.toml")):
            for k, v in tomllib.loads(f.read_text(encoding="utf-8")).get("source", {}).items():
                out.setdefault(k, v)
    if path.exists():
        out.update(tomllib.loads(path.read_text(encoding="utf-8")).get("source", {}))
    return out


def source_key(ex: Excerpt) -> str:
    loc = parse_locator(ex.locator)
    if loc.kind == "se":
        return f"se:{loc.source}"
    if loc.kind == "gutenberg":
        return f"pg:{loc.source}"
    if loc.kind in ("wikisource", "wspages"):
        pages = ex.meta.get("scan_pages") or []
        if pages:
            return "ws:" + pages[0].split(":", 1)[1].rsplit("/", 1)[0]
        return "ws-page:" + loc.source.split("/")[0]
    if loc.kind == "lic":
        return f"lic:{loc.source}"
    return "poetrydb"


def source_info(ex: Excerpt, editions: dict[str, dict]) -> dict:
    key = source_key(ex)
    info = dict(editions.get(key, {}))
    info["key"] = key
    if "family" not in info:
        info["family"] = ("poetrydb" if key == "poetrydb" else "lic" if key.startswith("lic:")
                          else "unknown" if key.startswith("ws-page:") else key)
    return info


def proofread_reason(ex: Excerpt, info: dict) -> str:
    """Why the copy-text counts as proofread (level 1), or '' if it does not."""
    if ex.fmt == "se-xml":
        return "Standard Ebooks production (proofread against page scans)"
    if ex.fmt == "ws-html":
        q = ws_quality(ex)
        if q is not None and q >= 3:
            return f"Wikisource scan-backed text, page quality {q} (min over pages)"
        return ""
    if ex.fmt == "pg-text" and info.get("proofread"):
        return str(info["proofread"])
    return ""


# ---------------------------------------------------------------- witness resolution

_HEADING = re.compile(r"^\s*(_?\d+\._?\s|[A-Z][A-Z .,'’\-]{3,}$|_[A-Z].*_$)")
_ATTRIBUTION = re.compile(r"^(?=.*[A-Z]{2})[A-Z][A-Z .,'’\-]*\.$"
                          r"|^[A-Z][\w .,'’\-]{2,60} \[[^\]]*\d{3,4}[^\]]*\]$")  # "Ben Jonson [1573?-1637]"
_GLOSS = re.compile(r"\S\]\s")


def resolve_pg_witness(fetcher: Fetcher, num: str, copy_body: str, first: str | None = None,
                       occurrence: int | None = None) -> Locator:
    """Find a poem in a PG text by its first lines and return an explicit anchor locator."""
    lines_c, _ = C.verse_lines(copy_body)
    first = first or lines_c[0]
    _, text = pg_text(fetcher, num)
    L = pg_body(text)
    cands = pg_find_first_line(L, first, 0.8)
    second = word_chars(lines_c[1]).casefold() if len(lines_c) > 1 else ""
    good = []
    for r, i in cands:
        nxt = next((L[k] for k in range(i + 1, min(i + 4, len(L))) if L[k].strip()), "")

        r2 = difflib.SequenceMatcher(None, second, word_chars(nxt).casefold()).ratio() if second else 1
        if r2 >= 0.7:
            good.append((r + r2, i))
    if not good:
        raise ExtractError(f"PG #{num}: no poem starting like {first!r}")
    # rank candidates by how well the following lines match the whole copy-text (a refrain or
    # an index of first lines matches only its first line or two)

    want = word_chars(" ".join(lines_c)).casefold()

    def whole(i: int) -> float:
        got = [l for l in L[i: i + len(lines_c) * 2 + 20] if l.strip()][: len(lines_c)]
        return difflib.SequenceMatcher(None, want, word_chars(" ".join(got)).casefold(), autojunk=False).ratio()

    ranked = sorted(((whole(i), i) for _, i in good), reverse=True)
    if occurrence is not None:
        s = sorted(i for _, i in good)[occurrence - 1]
    else:
        if ranked[0][0] < 0.6:
            raise ExtractError(f"PG #{num}: best match for {first!r} is weak ({ranked[0][0]:.2f})")
        if len(ranked) > 1 and ranked[1][0] > ranked[0][0] - 0.1:
            raise ExtractError(f"PG #{num}: {len(ranked)} places start like {first!r} (lines {[i for _, i in ranked]}); give occurrence")
        s = ranked[0][1]
    target = len(lines_c)
    base = len(L[s]) - len(L[s].lstrip())
    got, blank, last = 0, 0, s
    for k in range(s, min(len(L), s + target * 3 + 40)):
        line = L[k]
        if not line.strip():
            blank += 1
            if blank >= 2 and got >= target:
                break
            continue
        if k > s and _GLOSS.search(line):
            blank = 0  # a page-foot gloss inside the poem (OBEV): pass over it, the verse goes on
            continue
        if k > s and blank >= 2 and _HEADING.match(line):
            break
        if k > s and blank >= 2 and len(line) - len(line.lstrip()) < base:
            break
        if k > s and _ATTRIBUTION.match(line.strip()):
            break  # "W. SHAKESPEARE." after a poem in an anthology
        blank = 0
        got += 1
        last = k
        if got >= target + 12:
            break
    start_text, end_text = L[s].strip(), L[last].strip()
    params = {"start": start_text, "end": end_text}
    # occurrence among exact matches of the start anchor
    exact = [i for i, l in enumerate(L) if " ".join(l.split()) == " ".join(start_text.split())]
    if len(exact) > 1:
        params["occurrence"] = str(exact.index(s) + 1)
    ends = [i for i in range(s, len(L)) if " ".join(L[i].split()) == " ".join(end_text.split())]
    near = [i for i in ends if i - ends[0] <= _refrain_window(ends[0] - s)]
    if len(near) > 1:  # the last line is a refrain, or recurs soon after: say which one
        params["end_occurrence"] = str(ends.index(last) + 1)
    return Locator("gutenberg", str(num), "", params)


# ---------------------------------------------------------------- poem files


def front_matter(meta: dict[str, str]) -> str:
    out = ["---"]
    for k, v in meta.items():
        if v is None or v == "" or v == []:
            continue
        if isinstance(v, list):
            v = ", ".join(v)
        out.append(f"{k}: {v}")
    out.append("---")
    return "\n".join(out) + "\n"


def read_front_matter(path: Path) -> dict[str, str]:
    from .sources import split_front_matter

    meta, _ = split_front_matter(path.read_text(encoding="utf-8"), path)
    return meta


@dataclass
class Paths:
    poet: str
    slug: str

    @property
    def poem(self) -> Path:
        return ANTHOLOGY / "poems" / self.poet / f"{self.slug}.txt"

    @property
    def provenance(self) -> Path:
        return ANTHOLOGY / "provenance" / self.poet / f"{self.slug}.json"

    def excerpt(self, n: int, fmt: str) -> Path:
        return EXCERPTS / self.poet / f"{self.slug}.{n}.{EXT[fmt]}"


def rel(p: Path) -> str:
    return p.relative_to(REPO).as_posix()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def witness_record(copy_body: str, ex: Excerpt, info: dict, copy_family: str, path: Path,
                   adjudications: list[dict], excerpt: bool = False) -> dict:
    body = normalize(ex.text, ex.fmt)
    # a witness cut by its own anchors agrees with a copy-text cut the same way (limitations A3):
    # verse next to its span, when the poem is not a declared excerpt, keeps it from counting
    out = ex.meta.get("outside") or {}
    cut = {k: len(v) for k, v in out.items() if v} if not excerpt else {}
    col = C.collate(copy_body, body)
    accepted = {a["difference"] for a in adjudications if a.get("witness") == ex.locator and a.get("accepted")}
    drafted = {a["difference"] for a in adjudications if a.get("witness") == ex.locator}
    diffs = []
    for d in col.substantive:
        diffs.append({
            "key": d.key(),
            "copy_line": d.copy_line,
            "witness_line": d.witness_line,
            "copy": d.copy_words,
            "witness": d.witness_words,
            "copy_text": d.copy_text,
            "witness_text": d.witness_text,
            "status": "accepted" if d.key() in accepted else ("drafted" if d.key() in drafted else "open"),
        })
    independent = (
        info["family"] not in NOT_INDEPENDENT
        and copy_family not in NOT_INDEPENDENT
        and info["family"] != copy_family
    )
    return {
        "locator": ex.locator,
        "format": ex.fmt,
        "url": ex.url,
        "sha256": ex.sha256,
        "excerpt": rel(path),
        "source": info["key"],
        "edition": info.get("edition", ""),
        "family": info["family"],
        "independent": independent,
        "lines": [col.lines_copy, col.lines_witness],
        "identical_lines": col.identical,
        "accidental_lines": col.accidental,
        "stanza_breaks_differ": col.stanza_breaks_differ,
        "substantive": diffs,
        **({"span_cut": cut} if cut else {}),
        "agrees": all(d["status"] == "accepted" for d in diffs) and not cut,
    }


def compute_level(prov: dict) -> tuple[int, list[str]]:
    ct = prov["copy_text"]
    why = []
    if not ct.get("proofread"):
        # owner decision 2026-12-08 (plan §3.5): an unproofread copy-text that an independent
        # transcription (another edition, or another family) confirms word for word is level 1;
        # the agreement counts once, so it cannot also raise the poem to level 2
        agreeing = [w for w in prov["witnesses"] if w["independent"] and w["agrees"]]
        if agreeing:
            prov["basis"] = "collated"
            return 1, ['level 1: basis = "collated" (copy-text not from a known proofread source; agrees on '
                       "every word with the independent transcription " + ", ".join(w["source"] for w in agreeing) + ")"]
        prov.pop("basis", None)
        return 0, ["copy-text is not from a known proofread source"]
    level = 1
    why.append("level 1: " + ct["proofread"])
    agreeing = [w for w in prov["witnesses"] if w["independent"] and w["agrees"]]
    indep = [w for w in prov["witnesses"] if w["independent"]]
    q = ct.get("page_qualities") or []
    if not indep and ct["format"] == "ws-html" and q and min(q) == 4:
        # plan §3.4 rule 5: no independent witness exists; a copy-text validated on every page
        why.append('level 2: basis = "validated-scan" (no independent witness; every scan page validated, quality 4)')
        prov["basis"] = "validated-scan"
        return 2, why
    prov.pop("basis", None)
    if not agreeing:
        why.append("not level 2: " + ("independent witness has unresolved substantive differences"
                                      if indep else "no independent witness"))
        return level, why
    level = 2
    why.append("level 2: agrees with " + ", ".join(w["source"] for w in agreeing))
    if ct["format"] == "ws-html" and q and min(q) == 4:
        why.append("level 3: Wikisource scan pages all validated (quality 4)")
        return 3, why
    if prov.get("scan_checks"):
        why.append("level 3: scan check recorded")
        return 3, why
    return level, why


def check_span(ex: Excerpt, meta: dict) -> None:
    """A copy-text span must hold the whole poem (pipeline-limitations A1, A2): verse in the same
    run just before the start or just after the end means the anchors cut the poem. That is an
    error unless the poem is a declared excerpt (``excerpt_of``) or the batch entry says why the
    neighbouring lines are not part of the poem (``span_ok``, e.g. an epigraph or a gloss)."""
    out = ex.meta.get("outside") or {}
    before, after = out.get("before") or [], out.get("after") or []
    if (before or after) and not meta.get("excerpt_of") and not meta.get("span_ok"):
        bits = []
        if before:
            bits.append(f"{len(before)} verse line(s) just before the start (nearest: {before[-1]!r})")
        if after:
            bits.append(f"{len(after)} verse line(s) just after the end (nearest: {after[0]!r})")
        sug = ex.meta.get("suggested_locator")
        raise ImportError_(f"{ex.locator}: span cuts the poem: " + "; ".join(bits)
                           + ". Fix the anchors (occurrence, end_occurrence), or set excerpt_of or span_ok"
                           + (f". The whole run of verse is {sug}" if sug else ""))


def import_poem(
    copy_locator: str,
    poet: str,
    fetcher: Fetcher,
    *,
    witnesses: list[str] = (),
    slug: str | None = None,
    title: str | None = None,
    title_from: str = "source",
    extra_meta: dict | None = None,
    editions: dict | None = None,
) -> Paths:
    editions = load_editions() if editions is None else editions
    ex = extract(copy_locator, fetcher)
    check_span(ex, extra_meta or {})
    info = source_info(ex, editions)
    body = normalize(ex.text, ex.fmt)
    lines, _ = C.verse_lines(body)
    if title:
        title_source = "editor"
    elif title_from == "first-line":
        title, title_source = re.sub(r"[,;:.!?—–-]+$", "", lines[0].replace("_", "")), "first line"
    else:
        if not ex.title:
            raise ImportError_("source gives no title; pass title= (editorial) or title_from=first-line")
        title, title_source = clean_title(ex.title), "source heading"
    paths = Paths(poet, slug or slugify(title))
    old_prov = json.loads(paths.provenance.read_text(encoding="utf-8")) if paths.provenance.exists() else {}
    emendations = old_prov.get("emendations", [])
    adjudications = old_prov.get("adjudications", [])
    scan_checks = old_prov.get("scan_checks", [])
    final = apply_emendations(body, emendations)

    # excerpts
    p1 = paths.excerpt(1, ex.fmt)
    for old in p1.parent.glob(f"{paths.slug}.*.*"):
        old.unlink()
    _write(p1, ex.text)
    wit = []
    failed: list[dict] = []
    for n, wl in enumerate(witnesses, 2):
        wloc = parse_locator(wl) if not wl.startswith("gutenberg:") or "start=" in wl else None
        if wloc is None:  # gutenberg:<n> or gutenberg:<n>#first=… -> resolve anchors
            num, _, frag = wl.partition(":")[2].partition("#")
            params = dict(p.split("=", 1) for p in frag.split("&") if "=" in p) if frag else {}
            import urllib.parse as up

            params = {k: up.unquote(v) for k, v in params.items()}
            try:
                wloc = resolve_pg_witness(fetcher, num, final, params.get("first"),
                                          int(params["occurrence"]) if "occurrence" in params else None)
            except (ExtractError, FetchError) as e:
                failed.append({"locator": wl, "error": str(e)})
                continue
        try:
            wex = extract(wloc, fetcher)
        except (ExtractError, FetchError) as e:
            failed.append({"locator": str(wloc), "error": str(e)})
            continue
        pw = paths.excerpt(n, wex.fmt)
        _write(pw, wex.text)
        wit.append(witness_record(final, wex, source_info(wex, editions), info["family"], pw, adjudications,
                                  excerpt=bool((extra_meta or {}).get("excerpt_of"))))

    prov = {
        "poem": f"{poet}/{paths.slug}",
        "normalizer": NORMALIZER_VERSION,
        "copy_text": {
            "locator": ex.locator,
            "format": ex.fmt,
            "url": ex.url,
            "sha256": ex.sha256,
            "retrieved": fetcher.manifest.get(ex.url, {}).get("fetched", ""),
            "excerpt": rel(p1),
            "source": info["key"],
            "edition": info.get("edition", ""),
            "edition_year": info.get("edition_year"),
            "edition_evidence": info.get("evidence", ""),
            "family": info["family"],
            "proofread": proofread_reason(ex, info),
            "title": title,
            "title_source": title_source,
            **({"outside_span": {k: len(v) for k, v in ex.meta["outside"].items()}}
               if any((ex.meta.get("outside") or {}).values()) else {}),
            **({"page_qualities": ex.meta.get("page_qualities"), "scan_pages": ex.meta.get("scan_pages"),
                "page_url": ex.meta.get("url")} if ex.fmt == "ws-html" else {}),
            **({"dc_source": ex.meta.get("dc_source")} if ex.fmt == "se-xml" else {}),
        },
        "witnesses": wit,
        "failed_witnesses": failed,
        "emendations": emendations,
        "adjudications": adjudications,
        "scan_checks": scan_checks,
    }
    level, why = compute_level(prov)
    prov["level"] = level
    prov["level_reasons"] = why
    _write(paths.provenance, json.dumps(prov, indent=1, ensure_ascii=False) + "\n")

    meta = dict(extra_meta or {})
    # release gate (plan §3.5): the core tier needs level 2; below it a core poem waits as
    # core-pending until its witness differences are adjudicated
    if meta.get("tier") in ("core", "core-pending"):
        meta["tier"] = "core" if level >= 2 else "core-pending"
    # year rule (plan §3.5, owner 2026-12): with no sourced first-publication year, the year on
    # the title page of the named copy-text edition is an upper bound ("by YEAR")
    if not meta.get("published") and info.get("edition") and info.get("edition_year"):
        meta["published"] = str(info["edition_year"])
        meta["pub_evidence"] = (f"by {info['edition_year']}: title page of the copy-text edition, "
                                + (info.get("evidence") or info.get("url") or info["key"]))
    source_url = (ex.meta.get("url") if ex.fmt == "ws-html" else "") or info.get("url", "") or ex.url
    fm = {
        "title": title,
        "published": meta.pop("published", ""),
        "pub_evidence": meta.pop("pub_evidence", ""),
        "edition": info.get("edition", ""),
        "edition_year": info.get("edition_year", ""),
        "source": info.get("citation") or info.get("edition", ""),
        "source_url": source_url,
        "copy_text": ex.locator,
        "verified": str(level),
        **meta,
    }
    _write(paths.poem, front_matter(fm) + final)
    return paths


def verify_poem(poem_path: Path, fetcher: Fetcher, editions: dict | None = None) -> dict:
    """Re-run import for an existing poem from its recorded locators (re-collating), keeping metadata."""
    editions = load_editions() if editions is None else editions
    poet, slug = poem_path.parent.name, poem_path.stem
    paths = Paths(poet, slug)
    prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
    meta = read_front_matter(poem_path)
    keep = {k: v for k, v in meta.items()
            if k not in ("title", "edition", "edition_year", "source", "source_url", "copy_text", "verified")}
    ct = prov["copy_text"]
    import_poem(ct["locator"], poet, fetcher, witnesses=[w["locator"] for w in prov["witnesses"]],
                slug=slug, title=ct["title"] if ct["title_source"] == "editor" else None,
                title_from="first-line" if ct["title_source"] == "first line" else "source",
                extra_meta=keep, editions=editions)
    return json.loads(paths.provenance.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- offline re-derivation


def rederive(poem_path: Path) -> tuple[str, str]:
    """(body in poem file, normalize(excerpt)+emendations) for the offline provenance test."""
    from .sources import split_front_matter

    _, body = split_front_matter(poem_path.read_text(encoding="utf-8"), poem_path)
    paths = Paths(poem_path.parent.name, poem_path.stem)
    prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
    ct = prov["copy_text"]
    excerpt = (REPO / ct["excerpt"]).read_bytes().decode("utf-8")
    return body, apply_emendations(normalize(excerpt, ct["format"]), prov.get("emendations", []))


def relevel_offline(poem_path: Path) -> tuple[int, int, dict]:
    """Recompute collation and level from committed excerpts only. (recorded, recomputed, prov)."""
    paths = Paths(poem_path.parent.name, poem_path.stem)
    prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
    _, body = rederive(poem_path)
    fresh = json.loads(json.dumps(prov))
    for w in fresh["witnesses"]:
        wtext = (REPO / w["excerpt"]).read_bytes().decode("utf-8")
        col = C.collate(body, normalize(wtext, w["format"]))
        accepted = {a["difference"] for a in prov.get("adjudications", [])
                    if a.get("witness") == w["locator"] and a.get("accepted")}
        w["agrees"] = all(d.key() in accepted for d in col.substantive) and not w.get("span_cut")
    level, _ = compute_level(fresh)
    return prov["level"], level, prov


# ---------------------------------------------------------------- batches

META_KEYS = ("published", "pub_evidence", "wikidata", "work_id", "tier", "forms", "themes", "collection", "title_evidence",
             "basis_published", "basis_editor_died", "order", "excerpt_of", "first_line_number",
             "excerpt_evidence", "span_ok")


def import_batch(path: Path, fetcher: Fetcher, only: list[str] = ()) -> int:
    """Import every [[poem]] in a TOML batch file. Returns the number of failures."""
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    editions = load_editions()
    failures = 0
    for entry in data.get("poem", []):
        ident = entry.get("work_id") or f"{entry['poet']}/{entry.get('slug', '?')}"
        if only and ident not in only and entry["poet"] not in only:
            continue
        meta = {}
        for k in META_KEYS:
            if k in entry:
                v = entry[k]
                meta[k] = ", ".join(v) if isinstance(v, list) else str(v)
        try:
            paths = import_poem(
                entry["copy"], entry["poet"], fetcher, witnesses=entry.get("witnesses", []),
                slug=entry.get("slug"), title=entry.get("title") or None,
                title_from=entry.get("title_from", "source"), extra_meta=meta, editions=editions,
            )
            prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
            subs = sum(len(w["substantive"]) for w in prov["witnesses"])
            print(f"level {prov['level']}  {paths.poet}/{paths.slug}  ({subs} substantive differences)")
        except Exception as e:  # report and carry on with the batch
            failures += 1
            print(f"FAILED  {ident}: {type(e).__name__}: {e}")
    return failures
