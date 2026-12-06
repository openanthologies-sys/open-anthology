"""Draft locators for candidate works (discovery; the output is reviewed before import).

For a work in canon/works.csv this finds:

- witnesses: every indexed PG anthology that contains it (``gutenberg:<n>#first=…``, resolved to
  explicit anchors at import time);
- a copy-text, in the plan's order of preference (§3.6): a Standard Ebooks article whose first
  line matches, else a scan-backed Wikisource page at quality 3 or 4 from the earliest edition
  published by 1930, with start and end anchors taken from the page's own lines.

Anchors are copied by code from the source; nothing here writes verse.
"""

from __future__ import annotations

import difflib
import re
import urllib.parse
from pathlib import Path

from .canon import CANON, INDEXERS, SIGNALS, first_line_key, read_csv
from .extract import ExtractError, extract, se_files, ws_current_revid, ws_lines_with_offsets, ws_parse
from .fetch import FetchError, Fetcher, Locator, se_raw, wikisource_api
from .importer import load_editions
from .normalize import normalize, word_chars

PG_OF = {"pg66619-obev": "66619", "pg19221-golden-treasury": "19221", "pg11986-negro-poetry": "11986",
         "pg58992-untermeyer": "58992"}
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


def ws_candidates(fetcher: Fetcher, first_line: str, limit: int = 6) -> list[str]:
    q = '"' + " ".join(first_line.replace("_", "").split()[:8]).strip(",;:.!?") + '"'
    d = fetcher.get_json(wikisource_api({"action": "query", "list": "search", "srsearch": q,
                                         "srlimit": str(limit), "srnamespace": "0"}))
    return [r["title"] for r in d.get("query", {}).get("search", [])]


def ws_index_year(fetcher: Fetcher, index: str) -> int | None:
    d = fetcher.get_json(wikisource_api({"action": "query", "titles": "Index:" + index, "prop": "revisions",
                                         "rvprop": "content", "rvslots": "main"}))
    page = d["query"]["pages"][0]
    if "missing" in page:
        return None
    text = page["revisions"][0]["slots"]["main"]["content"]
    m = re.search(r"^\|\s*Year\s*=\s*\D*(\d{4})", text, re.M)
    return int(m.group(1)) if m else None


def ws_draft(fetcher: Fetcher, first_line: str, last_line: str, max_year: int) -> dict | None:
    """Best scan-backed Wikisource copy-text for a poem, or None."""
    best = None
    for title in ws_candidates(fetcher, first_line):
        try:
            t, rev = ws_current_revid(fetcher, title)
            html = ws_parse(fetcher, t, rev)["text"]
        except (ExtractError, FetchError, KeyError):
            continue
        q = [int(x) for x in re.findall(r'data-page-quality="(\d)"', html)]
        idx = sorted(set(re.findall(r'data-page-name="Page:([^"]+?)/\d+"', html)))
        if not q or min(q) < 3 or len(idx) != 1:
            continue
        chunks = [c[0] for c in ws_lines_with_offsets(html)]
        starts = sorted(((_ratio(c, first_line), i) for i, c in enumerate(chunks)), reverse=True)
        if not starts or starts[0][0] < 0.85:
            continue
        s = starts[0][1]
        if last_line:
            ends = sorted(((_ratio(c, last_line), i) for i, c in enumerate(chunks) if i >= s), reverse=True)
            if not ends or ends[0][0] < 0.8:
                continue
            e = ends[0][1]
        else:
            continue
        if e - s > 400:
            continue
        year = ws_index_year(fetcher, idx[0])
        if year is None or year > max_year:
            continue
        if chunks.count(chunks[s]) > 1 or chunks.count(chunks[e]) > 1:
            continue  # an ambiguous anchor; leave for a person
        cand = {"title": t, "revid": rev, "index": idx[0], "year": year, "quality": min(q),
                "start": chunks[s], "end": chunks[e]}
        key = (year, -min(q))
        if best is None or key < best[0]:
            best = (key, cand)
    return best[1] if best else None


def draft(fetcher: Fetcher, work_ids: list[str], out: Path, se_repos: dict[str, list[str]] | None = None) -> None:
    works = {w["work_id"]: w for w in read_csv(CANON / "works.csv")}
    index = {}
    for name in INDEXERS:
        for r in read_csv(SIGNALS / f"{name}.csv"):
            index.setdefault(first_line_key(r["first_line"])[:30], []).append(r)
    editions = load_editions()
    se_repos = se_repos if se_repos is not None else globals()['se_repos'](fetcher)
    se_cache: dict[str, list] = {}
    lines, new_editions = [], []
    for wid in work_ids:
        w = works.get(wid)
        if not w:
            lines.append(f"# {wid}: not in works.csv\n")
            continue
        rows = index.get(first_line_key(w["first_line"])[:30], [])
        last = rows[0]["last_line"] if rows else ""
        wit = [f"gutenberg:{PG_OF[r['anthology']]}#first=" + urllib.parse.quote(r["first_line"]) for r in rows]
        copy = None
        for repo in _se_for(se_repos, w["poet_slug"]):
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
        if copy is None:
            try:
                ws = ws_draft(fetcher, w["first_line"], last, 1930)
            except FetchError as e:
                ws, note = None, f"wikisource search failed: {e}"
            if ws:
                params = urllib.parse.urlencode({"start": ws["start"], "end": ws["end"]}, quote_via=urllib.parse.quote)
                copy = f"wikisource:{ws['title']}@{ws['revid']}#{params}"
                note = f"Wikisource {ws['index']} ({ws['year']}), page quality {ws['quality']}"
                if f"ws:{ws['index']}" not in editions:
                    from .discover import ws_index_entry

                    new_editions.append(ws_index_entry(fetcher, ws["index"]))
                    editions[f"ws:{ws['index']}"] = {}
        poet, _, slug = wid.partition("/")
        lines.append("[[poem]]")
        lines.append(f'poet = "{poet}"')
        lines.append(f'slug = "{slug}"')
        if copy:
            lines.append(f"copy = {_toml_str(copy)}")
        else:
            lines.append('copy = ""  # NO COPY-TEXT FOUND')
        lines.append("witnesses = [" + ", ".join(_toml_str(x) for x in wit) + "]")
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
