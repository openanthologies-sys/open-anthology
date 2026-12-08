"""Draft locators for candidate works (discovery; the output is reviewed before import).

For a work in canon/works.csv this finds:

- witnesses: every indexed PG anthology that contains it (``gutenberg:<n>#first=…``, resolved to
  explicit anchors at import time);
- a copy-text, in the plan's order of preference (§3.6): a Standard Ebooks article whose first
  line matches, else a scan-backed Wikisource page at quality 3 or 4 from the earliest edition
  published by 1930, with start and end anchors taken from the page's own lines.

Anchors are copied by code from the source; nothing here writes verse.

The year: ``published`` and ``pub_evidence`` from works.csv when a source gave them (a Wikidata
P577). Otherwise, when the copy-text is a scan on Wikisource, the year on that edition's title
page (its Index page) as an upper bound, and pub_evidence says so; the book prints no date for
it. With neither, the entry is marked YEAR TO SOURCE and the build will refuse the poem.
"""

from __future__ import annotations

import difflib
from html import unescape as html_unescape
import re
import urllib.parse
from pathlib import Path

from .canon import CANON, INDEXERS, SIGNALS, first_line_key, pg_number, read_csv
from .extract import (ExtractError, extract, se_files, ws_current_revid, ws_lines_with_offsets, ws_pages_url,
                      ws_parse)
from .fetch import FetchError, Fetcher, Locator, se_raw, wikisource_api
from .importer import load_editions
from .normalize import normalize, word_chars

PG_OF = {name: pg_number(name) for name in INDEXERS}
SE_ORG = "https://api.github.com/orgs/standardebooks/repos?per_page=100&page={}&sort=full_name"
# Words in an SE repo name that mark a verse collection (novels are not searched).
SE_VERSE = ("poetry", "poems", "songs", "sonnets", "ballads", "verse", "lyrics", "odes", "idylls",
            "leaves-of-grass", "a-shropshire-lad", "spoon-river", "the-rime-of", "barrack-room",
            "goblin-market", "in-memoriam", "the-raven", "paradise-lost", "the-prelude", "hymns")


def se_repos(fetcher: Fetcher) -> dict[str, list[str]]:
    """Verse repos of the Standard Ebooks GitHub organisation, by author slug."""
    names = []
    for page in range(1, 40):
        d = fetcher.get_json(SE_ORG.format(page))
        if not d:
            break
        names += [r["name"] for r in d]
    out: dict[str, list[str]] = {}
    for n in names:
        *authors, work = n.split("_")
        if authors and any(v in work for v in SE_VERSE):
            for a in authors:
                out.setdefault(a, []).append(n)
    return out


def _ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, word_chars(a).casefold(), word_chars(b).casefold(), autojunk=False).ratio()


def se_first_lines(fetcher: Fetcher, repo: str) -> list[tuple[str, str, str]]:
    """(article id, first verse line, file) for every poem article in an SE repo."""
    out = []
    for f in se_files(fetcher, repo):
        if not f.startswith("text/") or any(x in f for x in ("titlepage", "imprint", "colophon", "uncopyright",
                                                               "halftitle", "toc", "endnotes", "dedication")):
            continue
        text = fetcher.get_text(se_raw(repo, "src/epub/" + f))
        for m in re.finditer(r'<(article|section)\b[^>]*\bid="([^"]+)"[^>]*epub:type="[^"]*z3998:poem', text):
            ident = m.group(2)
            try:
                ex = extract(Locator("se", repo, ident, {"file": f}), fetcher)
                body = normalize(ex.text, ex.fmt)
            except Exception:
                continue
            first = next((l.strip() for l in body.split("\n") if l.strip()), "")
            if first:
                out.append((ident, first, f))
    return out


def _phrase(first_line: str) -> str:
    # a hyphen in the index's line may be a space in the edition ("Hog-Butcher" / "Hog Butcher")
    words = first_line.replace("_", "").replace("-", " ").split()
    return '"' + " ".join(words[:8]).strip(",;:.!?\"“”") + '"'


def ws_candidates(fetcher: Fetcher, first_line: str, limit: int = 6) -> list[str]:
    d = fetcher.get_json(wikisource_api({"action": "query", "list": "search", "srsearch": _phrase(first_line),
                                         "srlimit": str(limit), "srnamespace": "0", "srprop": ""}))
    return [r["title"] for r in d.get("query", {}).get("search", [])]


def ws_page_hits(fetcher: Fetcher, first_line: str, limit: int = 10) -> list[dict]:
    """Proofread scan pages (quality >= 3) containing the first line, with where they are transcluded."""
    d = fetcher.get_json(wikisource_api({"action": "query", "list": "search", "srsearch": _phrase(first_line),
                                         "srlimit": str(limit), "srnamespace": "104", "srprop": ""}))
    titles = [r["title"] for r in d.get("query", {}).get("search", [])]
    if not titles:
        return []
    d = fetcher.get_json(wikisource_api({"action": "query", "titles": "|".join(titles), "prop": "proofread|transcludedin",
                                         "tinamespace": "0", "tilimit": "max"}))
    out = []
    for pg in d["query"]["pages"]:
        q = (pg.get("proofread") or {}).get("quality", 0)
        m = re.match(r"Page:(.+)/(\d+)$", pg["title"])
        if q >= 3 and m:
            out.append({"index": m.group(1), "n": int(m.group(2)), "quality": q,
                        "transcluded": [t["title"] for t in pg.get("transcludedin", [])]})
    return out


def ws_index_year(fetcher: Fetcher, index: str) -> int | None:
    d = fetcher.get_json(wikisource_api({"action": "query", "titles": "Index:" + index, "prop": "revisions",
                                         "rvprop": "content", "rvslots": "main"}))
    page = d["query"]["pages"][0]
    if "missing" in page:
        return None
    text = page["revisions"][0]["slots"]["main"]["content"]
    m = re.search(r"^\|\s*Year\s*=\s*\D*(\d{4})", text, re.M)
    return int(m.group(1)) if m else None


_BREAK = re.compile(r"^(?:[IVXLC]+\.?|\d+\.?|\d+\.\s+\S.*|[A-Z][A-Z’'\- ,.]+|[ivxlc]+)$")
MAX_VERSE_CHUNK = 100  # a longer chunk is prose: the span ran out of the poem
# Wikisource layout switches: page furniture, never a poem's last line nor a break between poems
_FURNITURE = re.compile(r"^Layout \d+$")
# pages that list poems rather than print them: indexes, contents, "Versions of" disambiguation
_NOT_A_TEXT = re.compile(r"(?i)index of first lines|/contents$|/index$|^versions of |\(disambiguation\)")


def _span(chunks: list[str], first_line: str, last_line: str, surname: str) -> tuple[int, int, bool] | None:
    """(start, end, loose) chunks of the poem. Start by first line. End at a break (heading, number,
    attribution, page end) whose preceding line best matches the indexed last line; if none
    matches (the index's last line can be wrong, editions differ), the first break, marked loose."""
    starts = [(r, i) for i, c in enumerate(chunks) if (r := _ratio(c, first_line)) >= 0.85]
    if not starts:
        return None
    # best match; of equal matches the first (a poem whose opening line returns later as a refrain)
    s = min(starts, key=lambda x: (-x[0], x[1]))[1]
    best = first_break = None
    for e in range(s, min(len(chunks), s + 400)):
        if len(chunks[e]) > MAX_VERSE_CHUNK:
            break
        if not chunks[e].strip() or _FURNITURE.match(chunks[e]):
            continue
        nxt = next((c for c in chunks[e + 1:] if c.strip() and not _FURNITURE.match(c)), "")
        is_break = (not nxt or _BREAK.match(nxt.strip()) or (surname and surname[:4].lower() in nxt.lower()
                    and len(nxt) < 40) or e == len(chunks) - 1)
        if not is_break:
            continue
        if first_break is None and e - s >= 3:
            first_break = e
        r = _ratio(chunks[e], last_line) if last_line else 0
        if r >= 0.6 and (best is None or r > best[0]):
            best = (r, e)
        if best and e > best[1]:
            break
    if best:
        return s, best[1], False
    return (s, first_break, True) if first_break is not None else None


def _anchors(chunks: list[str], s: int, e: int) -> dict | None:
    params = {"start": chunks[s], "end": chunks[e]}
    starts = [i for i, c in enumerate(chunks) if c == chunks[s]]
    if len(starts) > 1:
        params["occurrence"] = str(starts.index(s) + 1)
    if next(i for i, c in enumerate(chunks) if i >= s and c == chunks[e]) != e:
        return None  # the end line recurs inside the poem (a refrain); leave for a person
    return params


def ws_draft(fetcher: Fetcher, first_line: str, last_line: str, max_year: int, surname: str = "") -> dict | None:
    """Best scan-backed Wikisource copy-text for a poem (earliest edition, then quality), or None."""
    cands = []
    hits = ws_page_hits(fetcher, first_line)
    for h in hits:
        if h["transcluded"]:
            cands += [("page", t) for t in h["transcluded"][:2]]
        else:
            cands.append(("pages", h))
    if not hits:
        cands = [("page", t) for t in ws_candidates(fetcher, first_line, 4)]
    best, seen = None, set()
    years: dict[str, int | None] = {}
    for kind, c in cands:
        key = c if kind == "page" else (c["index"], c["n"])
        if key in seen or (kind == "page" and _NOT_A_TEXT.search(c)):
            continue
        seen.add(key)
        try:
            if kind == "page":
                t, rev = ws_current_revid(fetcher, c)
                html = ws_parse(fetcher, t, rev)["text"]
            else:
                rng = f"{c['n']}-{c['n'] + 2}"
                html = fetcher.get_json(ws_pages_url(c["index"], rng))["parse"]["text"]
        except (ExtractError, FetchError, KeyError):
            continue
        chunks = [x[0] for x in ws_lines_with_offsets(html)]
        sp = _span(chunks, first_line, last_line, surname)
        if not sp:
            continue
        params = _anchors(chunks, sp[0], sp[1])
        if not params:
            continue
        # quality and index over the poem's own pages only
        offs = ws_lines_with_offsets(html)
        a, b = offs[sp[0]][1], offs[sp[1]][2]
        marks = []
        for m in re.finditer(r"<span[^>]*data-page-quality[^>]*>", html):
            qq = re.search(r'data-page-quality="(\d)"', m.group())
            nn = re.search(r'data-page-name="Page:([^"]+?)/\d+"', m.group())
            if qq and nn:
                marks.append((m.start(), int(qq.group(1)), html_unescape(nn.group(1))))
        inside = [m for m in marks if m[0] <= b]
        before = [m for m in inside if m[0] <= a][-1:] + [m for m in inside if m[0] > a]
        if not before:
            continue
        q = min(m[1] for m in before)
        idx = {m[2] for m in before}
        if q < 3 or len(idx) != 1:
            continue
        index = idx.pop()
        if index not in years:
            years[index] = ws_index_year(fetcher, index)
        year = years[index]
        if year is None or year > max_year:
            continue
        if kind == "page":
            loc = f"wikisource:{t}@{rev}#" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        else:
            pages = sorted({int(n) for n in re.findall(r'data-page-name="Page:[^"]+?/(\d+)"', html[:b + 1])
                            if int(n) >= c["n"]}) or [c["n"]]
            rng = f"{c['n']}-{pages[-1]}" if pages[-1] > c["n"] else str(c["n"])
            loc = f"wspages:{index}@{rng}#" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        cand = {"locator": loc, "index": index, "year": year, "quality": q, "end": "loose" if sp[2] else "last line"}
        k = (sp[2], year, -q)
        if best is None or k < best[0]:
            best = (k, cand)
    return best[1] if best else None


def draft(fetcher: Fetcher, work_ids: list[str], out: Path, se_repos: dict[str, list[str]] | None = None,
          tier: str = "") -> None:
    works = {w["work_id"]: w for w in read_csv(CANON / "works.csv")}
    index = {}
    for name in INDEXERS:
        for r in read_csv(SIGNALS / f"{name}.csv"):
            index.setdefault(first_line_key(r["first_line"])[:30], []).append(r)
    editions = load_editions()
    from .locate import OBEV, title_proposal

    wdp = {r["work"]: r for r in read_csv(SIGNALS / "wikidata-poems.csv")}
    obev = {first_line_key(r["first_line"])[:30]: r for r in read_csv(SIGNALS / f"{OBEV}.csv")}
    labels = {q: r["label"] for q, r in wdp.items() if r.get("label")}
    se_repos = se_repos if se_repos is not None else globals()['se_repos'](fetcher)
    se_cache: dict[str, list] = {}
    lines, new_editions = [], []
    # poems already in the anthology, by Wikidata item: not drafted again
    from .importer import ANTHOLOGY
    from .sources import split_front_matter

    have = {}
    for f in (ANTHOLOGY / "poems").glob("*/*.txt"):
        m, _ = split_front_matter(f.read_text(encoding="utf-8"), f)
        if m.get("wikidata"):
            have[m["wikidata"]] = f"{f.parent.name}/{f.stem}"
    for wid in work_ids:
        w = works.get(wid)
        if not w:
            lines.append(f"# {wid}: not in works.csv\n")
            continue
        if w.get("wikidata") in have:
            lines.append(f"# {wid}: already imported as {have[w['wikidata']]}\n")
            print(f"have {wid}  {have[w['wikidata']]}", flush=True)
            continue
        rows = index.get(first_line_key(w["first_line"])[:30], [])
        surname = next((r["author"].split()[-1] for r in rows if r.get("author")), "").strip(".,")
        last = rows[0]["last_line"] if rows else ""
        wit = [f"gutenberg:{PG_OF[r['anthology']]}#first=" + urllib.parse.quote(r["first_line"]) for r in rows]
        copy = None
        for repo in _se_for(se_repos, w["poet_slug"]):
            if f"se:{repo}" not in editions:
                continue  # no edition record for the repo: the import would refuse it
            if repo not in se_cache:
                try:
                    se_cache[repo] = se_first_lines(fetcher, repo)
                except FetchError:
                    se_cache[repo] = []
            hits = sorted(((_ratio(fl, w["first_line"]), ident, f) for ident, fl, f in se_cache[repo]), reverse=True)
            if hits and hits[0][0] >= 0.9:
                copy = f"se:{repo}#{hits[0][1]}?file={hits[0][2]}"
                break
        note = ""
        ws = None
        if copy is None and not w["first_line"] and w.get("enwikisource"):
            # a poem known only from Wikidata: its own Wikisource page (the item's sitelink), whole
            try:
                t, rev = ws_current_revid(fetcher, w["enwikisource"])
                copy = f"wikisource:{t}@{rev}"
                note = f"Wikisource page {t!r} from the Wikidata sitelink; whole page, not checked against a scan"
            except (ExtractError, FetchError) as e:
                note = f"Wikisource sitelink failed: {e}"
        if copy is None and w["first_line"]:
            try:
                ws = ws_draft(fetcher, w["first_line"], last, 1930, surname)
            except FetchError as e:
                ws, note = None, f"wikisource search failed: {e}"
            if ws:
                copy = ws["locator"]
                note = f"Wikisource {ws['index']} ({ws['year']}), page quality {ws['quality']}"
                if f"ws:{ws['index']}" not in editions:
                    from .discover import ws_index_entry

                    new_editions.append(ws_index_entry(fetcher, ws["index"]))
                    editions[f"ws:{ws['index']}"] = {}
        poet, _, slug = wid.partition("/")
        lines.append("[[poem]]")
        lines.append(f'poet = "{poet}"')
        # no slug: the file is named from the copy-text's own title at import
        lines.append(f'work_id = "{wid}"')
        if copy and copy.startswith("wspages:") and "title=" not in copy:
            # a scan transcription carries no page title: the familiar title, with its source
            prop = title_proposal(w, obev, labels)
            if prop:
                lines.append(f"title = {_toml_str(prop[0])}")
                lines.append(f"title_evidence = {_toml_str(prop[1] + '; the copy-text pages carry no title')}")
            else:
                lines.append('title_from = "first-line"  # no title with a source')
        if copy:
            lines.append(f"copy = {_toml_str(copy)}")
        else:
            lines.append('copy = ""  # NO COPY-TEXT FOUND')
        lines.append("witnesses = [" + ", ".join(_toml_str(x) for x in wit) + "]")
        if w.get("wikidata"):
            lines.append(f'wikidata = "{w["wikidata"]}"')
        if tier:
            lines.append(f'tier = "{tier}"')
        year = (w.get("first_published") or "").strip()
        if year.isdigit() and w.get("pub_evidence"):
            lines.append(f"published = {int(year)}")
            lines.append(f"pub_evidence = {_toml_str(w['pub_evidence'])}")
        elif ws:
            page = "https://en.wikisource.org/wiki/" + urllib.parse.quote(("Index:" + ws["index"]).replace(" ", "_"))
            lines.append(f"published = {ws['year']}")
            lines.append(f"pub_evidence = {_toml_str('by ' + str(ws['year']) + ': title page of the copy-text edition, ' + page)}")
        else:
            lines.append("# YEAR TO SOURCE: no first-publication year with a source (the build refuses the poem)")
        if note:
            lines.append(f"# {note}")
        lines.append("")
        print(f"{'ok  ' if copy else 'NONE'} {wid}  {note}", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    if new_editions:
        out.with_name(out.stem + "-editions.toml").write_text("\n".join(new_editions), encoding="utf-8", newline="\n")


def _se_for(repos: dict[str, list[str]], poet: str) -> list[str]:
    if poet in repos:
        return repos[poet]
    last, first = poet.rsplit("-", 1)[-1], poet[0]
    return [r for a, rs in repos.items() if a.rsplit("-", 1)[-1] == last and a[0] == first for r in rs]


def _toml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
