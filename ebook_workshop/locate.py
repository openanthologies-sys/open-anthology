"""Point copy-text locators in Project Gutenberg collected editions (discovery; reviewed before import).

For works the automatic draft could not place (canon/imports/core-100.toml entries with an empty
``copy``) and works known only from Wikidata, this looks in the poet's own Project Gutenberg
books (from the catalog CSV, never by crawling gutenberg.org) for the poem: by first line where
one is known, else by its title as a heading. It proposes an explicit ``gutenberg:<n>#start=…&end=…``
locator whose anchors are lines copied by code from the text, the line count, and the book's
title page (for the edition record). A person reviews the table before anything is imported.

Nothing here writes verse: every anchor is a line of the source.
"""

from __future__ import annotations

import csv
import difflib
import io
import re
from dataclasses import dataclass, field

from .canon import fold
from .extract import pg_body, pg_find_first_line
from .fetch import PG_CATALOG, FetchError, Fetcher, pg_text
from .normalize import word_chars

VERSE_WORDS = ("poem", "poetical", "poetry", "verse", "ballad", "songs", "lyrics", "sonnets", "odes", "works",
               "leaves of grass", "idylls")


@dataclass
class Found:
    work_id: str
    ebook: str
    book_title: str
    start: int
    end: int
    title_line: str
    first: str
    last: str
    lines: int
    how: str
    loose: bool = False
    params: dict = field(default_factory=dict)


def catalog(fetcher: Fetcher) -> list[dict]:
    return list(csv.DictReader(io.StringIO(fetcher.get_text(PG_CATALOG))))


def catalog_person(entry: str) -> str:
    """'Brooke, Rupert, 1887-1915 [Editor]' -> 'Rupert Brooke'."""
    entry = re.sub(r"\s*\[[^\]]*\]\s*$", "", entry.strip())
    entry = re.sub(r"\s*\([^)]*\)", "", entry)  # 'Skeat, Walter W. (Walter William)'
    parts = [x.strip() for x in entry.split(",")]
    parts = [x for x in parts if x and not re.match(r"^(\d|BCE|active|-|Sir$|Baron|Lord$|Lady$|Dame$|Earl|Viscount)", x)]
    if len(parts) >= 2:
        if parts[1].endswith(" " + parts[0]):  # 'Byron, George Gordon Byron, Baron'
            return parts[1]
        return " ".join(parts[1:] + parts[:1])
    return parts[0] if parts else ""


def edition_citation(row: dict, year: int | str) -> str:
    """A short citation of a PG book's print edition from its catalog record and title-page year:
    'Rupert Brooke, 1914, and Other Poems (1915)'. Used instead of the raw title-page lines."""
    authors = [a for a in row.get("Authors", "").split(";") if a.strip()]
    main = [a for a in authors if not re.search(r"\[(Editor|Translator|Illustrator|Contributor|Commentator)", a)]
    eds = [a for a in authors if "[Editor" in a]
    title = " ".join(row.get("Title", "").split())
    title = re.sub(r"\s*\$[a-z]\s*", ": ", title)
    names = " and ".join(catalog_person(a) for a in main[:2])
    out = f"{names}, {title}" if names else title
    if eds:
        out += ", ed. " + " and ".join(catalog_person(a) for a in eds[:2])
    return f"{out} ({year})" if year else out


def poet_books(cat: list[dict], name: str, born: str, died: str, title: str = "", limit: int = 8) -> list[dict]:
    """The poet's English verse books in the catalog: author entry 'Surname, Forename, born-died'
    as an author (not editor or contributor); collected editions first."""
    parts = name.replace(".", " ").split()
    if not parts:
        return []
    surname = parts[-1]
    out = []
    for r in cat:
        if r["Language"] != "en" or r["Type"] != "Text":
            continue
        for a in r["Authors"].split(";"):
            a = a.strip()
            if "[" in a and not re.search(r"\[(Author|Poet)\]", a):
                continue
            m = re.match(r"([^,]+),\s*([^,]+)(?:,\s*(\d{3,4})\??-(\d{3,4})?)?", a)
            if not m or fold(m.group(1)) != fold(surname):
                continue
            # "Lord Byron", "Sir Walter Scott": a title, not a forename, so no initial to check
            if parts[0].lower() not in ("lord", "lady", "sir", "dame") and                     fold(m.group(2)).split()[0][:1] != fold(parts[0])[:1]:
                continue
            if born and m.group(3) and abs(int(m.group(3)) - int(born)) > 2:
                continue
            t = r["Title"].lower()
            verse = any(v in t for v in VERSE_WORDS)
            own = bool(title) and fold(title)[:20] in fold(t)
            if verse or own:
                big = any(v in t for v in ("complete", "poetical works", "collected", "poems of", "works of"))
                out.append((0 if own else 1 if big else 2, -len(t), r))
            break
    out.sort(key=lambda x: (x[0], int(x[2]["Text#"])))
    return [r for _, _, r in out[:limit]]


_CAPS_HEAD = re.compile(r"^[A-Z0-9][A-Z0-9 ,.'’:;!?\-—&()]{2,}$")


_NUMBER = re.compile(r"^\s*_?([IVXLC]+|\d{1,3})\._?\s*$|^\s*_?[IVXLC]+_?\s*$")


def _is_heading(line: str) -> bool:
    s = line.strip().strip("_")
    if not s or len(s) > 70 or _NUMBER.match(line):
        return False
    return bool(_CAPS_HEAD.match(s))


def _span(L: list[str], s: int, max_lines: int = 2500) -> tuple[int, bool]:
    """End line of the poem starting at s: before the next heading that follows a gap of two or
    more blank lines, a gap of four blank lines, or notes. Stanza numbers ("II.", "3.") and
    illustration lines are passed over. (end, loose): loose if it ran long."""
    blank, last = 0, s
    for k in range(s, min(len(L), s + max_lines)):
        line = L[k]
        if not line.strip():
            blank += 1
            if blank >= 4:
                return last, False
            continue
        if re.match(r"^\s*\[Illustration", line) or _NUMBER.match(line):
            continue
        if k > s and blank >= 2 and _is_heading(line):
            return last, False
        if k > s and re.match(r"^\s*(FOOTNOTES?:|NOTES?\.?$|\*\s*\*\s*\*|\[Music)", line):
            return last, False
        blank = 0
        last = k
    return last, True


# index, contents and notes lines, and excerpt headings ("FROM THE MAY QUEEN"), are not the poem's heading
_NOT_A_HEADING = re.compile(r"(?i)\b(index|contents|notes?)\b|^from\s|^<")


def _title_hits(L: list[str], title: str) -> list[int]:
    want = word_chars(title).casefold()
    want = re.sub(r"^(the|a|an) ", "", want)
    out = []
    for i, l in enumerate(L):
        s = l.strip().strip("_").rstrip(".")
        if not s or len(s) > 90 or _NOT_A_HEADING.search(s):
            continue
        got = re.sub(r"^(the|a|an) ", "", word_chars(s).casefold())
        if got and difflib.SequenceMatcher(None, want, got).ratio() >= 0.9:
            out.append(i)
    return out


def find_in_book(fetcher: Fetcher, num: str, work_id: str, title: str, first_line: str) -> list[Found]:
    _, text = pg_text(fetcher, num)
    L = pg_body(text)
    book = next((l.strip() for l in L if l.strip() and not re.match(r"(?i)(produced|prepared|e-?text|transcriber)", l.strip())), "")
    found = []
    starts: list[tuple[int, str]] = []
    if first_line:
        for r, i in pg_find_first_line(L, first_line, 0.85)[:4]:
            starts.append((i, f"first line ({r:.2f})"))
    if not starts and title:
        for t in _title_hits(L, title)[:6]:
            k = next((j for j in range(t + 1, min(len(L), t + 12)) if L[j].strip() and not _is_heading(L[j])), None)
            if k is not None:
                starts.append((k, "title heading"))
    seen = set()
    for s, how in starts:
        if s in seen:
            continue
        seen.add(s)
        e, loose = _span(L, s)
        head = next((L[j] for j in range(s - 1, max(0, s - 12), -1) if L[j].strip()), "")
        params = {"start": L[s].strip(), "end": L[e].strip()}
        same = [i for i, l in enumerate(L) if " ".join(l.split()) == " ".join(L[s].split())]
        if len(same) > 1:
            params["occurrence"] = str(same.index(s) + 1)
        ends = [i for i in range(s, e + 1) if " ".join(L[i].split()) == " ".join(L[e].split())]
        if len(ends) > 1:
            params["end_occurrence"] = str(len(ends))
        if head.strip() and _is_heading(head) or (title and _title_hits([head], title)):
            params["title"] = head.strip()
        n = sum(1 for x in L[s: e + 1] if x.strip())
        found.append(Found(work_id, num, book, s, e, head.strip(), L[s].strip(), L[e].strip(), n, how, loose, params))
    return found


def _roman(s: str) -> int | None:
    vals = {"M": 1000, "D": 500, "C": 100, "L": 50, "X": 10, "V": 5, "I": 1}
    if not s or any(c not in vals for c in s):
        return None
    total = 0
    for i, c in enumerate(s):
        v = vals[c]
        total += -v if i + 1 < len(s) and vals[s[i + 1]] > v else v
    return total


def title_page(fetcher: Fetcher, num: str, lines: int = 80) -> dict:
    """The book's title page as printed in the PG text: the lines up to the contents, the years on
    them, and the transcriber credit (for 'proofread')."""
    _, text = pg_text(fetcher, num)
    head = text[: text.find("*** START")] if "*** START" in text else ""
    L = pg_body(text)
    block = []
    for l in L[:lines]:
        if re.match(r"^\s*(CONTENTS|TABLE OF CONTENTS|INDEX)\b", l, re.I) and block:
            break
        if l.strip():
            block.append(" ".join(l.split()))
    years = {int(y) for y in re.findall(r"\b(1[5-9]\d\d)\b", " ".join(block))}
    for tok in re.findall(r"\bM[MDCLXVI.]{3,}", " ".join(block)):  # imprints in roman: M.DCCC.LVI.
        y = _roman(tok.replace(".", ""))
        if y and 1500 <= y <= 1999:
            years.add(y)
    years = sorted(years)
    # the whole credit paragraph, which often wraps ("... and the Online / Distributed Proofreading Team")
    paras = [" ".join(p.split()) for p in re.split(r"\r?\n\s*\r?\n", text[:20000])]
    credit = next((p for p in paras if re.search(r"(?i)distributed proofread|pgdp", p)), "") or next(
        (p for p in paras if re.search(r"(?i)\b(produced|prepared) by\b", p) and "Thousands of Volunteers" not in p), "")
    if not re.search(r"(?i)distributed proofread|pgdp", credit):
        # PG's reissued files (2020s) dropped the producers' credit from the text; the superseded
        # file kept in the mirror's old/ directory still has it
        credit = _old_credit(fetcher, num) or credit
    m = re.search(r"\b(?:[Pp]roduced|[Pp]repared) by\b", credit)
    credit = credit[m.start():][:300] if m else credit[:300]
    return {"lines": block, "years": years, "credit": credit}


def _old_credit(fetcher: Fetcher, num: str) -> str:
    """The Distributed Proofreaders credit in a superseded copy of the ebook (mirror old/), or ''."""
    from .fetch import FetchError, pg_dir

    try:
        if 'href="old/"' not in fetcher.get(pg_dir(num)).decode("utf-8", "replace"):
            return ""
        listing = fetcher.get(pg_dir(num) + "old/").decode("utf-8", "replace")
        for name in re.findall(r'href="([^"?/]+\.txt)"', listing):
            text = fetcher.get(pg_dir(num) + "old/" + name).decode("utf-8", "replace")
            paras = [" ".join(p.split()) for p in re.split(r"\r?\n\s*\r?\n", text[:20000])]
            hit = next((p for p in paras if re.search(r"(?i)distributed proofread|pgdp", p)), "")
            if hit:
                m = re.search(r"\b(?:[Pp]roduced|[Pp]repared) by\b", hit)
                return (hit[m.start():] if m else hit)[:250] + f" [credit in the superseded file old/{name}]"
    except FetchError:
        pass
    return ""


def locate(fetcher: Fetcher, todo: list[dict], cat: list[dict] | None = None) -> list[Found]:
    """todo: dicts with work_id, title, first_line, poet name, born, died."""
    cat = cat if cat is not None else catalog(fetcher)
    out = []
    for w in todo:
        books = poet_books(cat, w["name"], w.get("born", ""), w.get("died", ""), w["title"])
        # the indexed anthologies that print the poem (several are Distributed Proofreaders texts:
        # the Oxford Book of English Verse, the Oxford Book of Ballads, Georgian Poetry, The New Poetry)
        from .canon import pg_number

        books += [{"Text#": n} for a in w.get("anthologies", "").split()
                  if (n := pg_number(a)) and n not in {b["Text#"] for b in books}]
        hits = []
        for b in books:
            try:
                hits += find_in_book(fetcher, b["Text#"], w["work_id"], w["title"], w.get("first_line", ""))
            except FetchError as e:
                print(f"  {w['work_id']}: PG #{b['Text#']}: {e}", flush=True)
        if hits:
            out += hits
            best = min(hits, key=lambda h: (h.loose, h.how != "first line", -h.lines if h.lines < 400 else h.lines))
            print(f"ok   {w['work_id']}  #{best.ebook} {best.how} {best.lines} lines  {best.first[:40]!r} .. {best.last[:40]!r}",
                  flush=True)
        else:
            print(f"NONE {w['work_id']}  books: {[b['Text#'] for b in books]}", flush=True)
    return out


# --- batch writer: `ebook locate` -------------------------------------------------------------

OBEV = "pg66619-obev"


def title_proposal(work: dict, obev: dict[str, dict], wd_labels: dict[str, str]) -> tuple[str, str] | None:
    """The familiar title and its source, for a copy-text that prints no heading or only a number:
    the Oxford Book of English Verse heading (entry number), else the work's Wikidata label."""
    from .canon import first_line_key

    r = obev.get(first_line_key(work.get("first_line", ""))[:30]) if work.get("first_line") else None
    if r and r.get("title"):
        return r["title"], (f"the Oxford Book of English Verse (1900), no. {r['n']} "
                            f"(PG #66619; canon/signals/{OBEV}.csv)")
    q = work.get("wikidata", "")
    if q and wd_labels.get(q):
        return wd_labels[q], f"Wikidata {q} label"
    return None


def _numeral_heading(h: str) -> bool:
    s = re.sub(r"[\s._*\[\]0-9]+$", "", h.strip().strip("_")).strip()
    return not s or bool(re.fullmatch(r"(?i)(sonnet\s+)?[IVXLC]+\.?", s))


def _dp(tp: dict) -> bool:
    """The PG file credits Distributed Proofreaders (so the copy-text counts as proofread, level 1)."""
    c = tp.get("credit", "").lower()
    return "distributed proofread" in c or "pgdp" in c


def _hit_rank(h: Found, pages: dict) -> tuple:
    tp = pages.get(h.ebook, {})
    dp = _dp(tp)
    return (h.loose, not h.how.startswith("first line"), h.lines > 400, not dp, not tp.get("years"), int(h.ebook))


def write_batch(fetcher: Fetcher, work_ids: list[str], out, tier: str = "", skip_located: bool = True) -> dict:
    """Locate each work in its poet's PG books and write a batch TOML (``out``), an editions file
    beside it (``<stem>-editions.toml``, read by the importer with sources/editions.toml) and a review
    table (``<stem>-review.md``). Only safe hits are written as entries: found by first line, not
    loose, at most 400 lines, in a book whose title page prints a year and whose file credits
    Distributed Proofreaders (any other PG text would import at level 0). The rest go to the review
    table only. Every book is fetched once (cached) however many of the poet's works it holds."""
    import json
    import urllib.parse as up
    from pathlib import Path

    from .canon import CANON, SIGNALS, first_line_key, read_csv
    from .importer import load_editions

    out = Path(out)
    works = {r["work_id"]: r for r in read_csv(CANON / "works.csv")}
    poets = {r["poet_slug"]: r for r in read_csv(CANON / "poets.csv")}
    wdp = {r["work"]: r for r in read_csv(SIGNALS / "wikidata-poems.csv")}
    obev = {first_line_key(r["first_line"])[:30]: r for r in read_csv(SIGNALS / f"{OBEV}.csv")}
    labels = {q: r["label"] for q, r in wdp.items() if r.get("label")}
    from .canon import INDEXERS
    lasts: dict[str, list[str]] = {}
    for name in INDEXERS:
        for r in read_csv(SIGNALS / f"{name}.csv"):
            if r.get("last_line"):
                lasts.setdefault(first_line_key(r["first_line"])[:30], []).append(r["last_line"])
    have = set()
    if skip_located:
        from .choose import located
        have = set(located())
    todo, skipped = [], []
    for wid in work_ids:
        w = works.get(wid)
        if not w or wid in have or (w["poet_slug"] == "anonymous" and not w.get("anthologies", "").strip()):
            skipped.append(wid)
            continue
        p = poets.get(w["poet_slug"], {})
        fl = w["first_line"] or wdp.get(w.get("wikidata", ""), {}).get("first_line", "")
        todo.append({"work_id": wid, "title": w["title"], "first_line": fl, "name": p.get("name", ""),
                     "born": p.get("born", ""), "died": p.get("died", ""),
                     "anthologies": w.get("anthologies", "")})
    cat = catalog(fetcher)
    cat_by_id = {r["Text#"]: r for r in cat}
    found = locate(fetcher, todo, cat)
    pages = {b: title_page(fetcher, b) for b in sorted({h.ebook for h in found})}
    by: dict[str, list[Found]] = {}
    for h in found:
        by.setdefault(h.work_id, []).append(h)
    known = load_editions()
    E = [f"# Copy-texts pointed in poets' Project Gutenberg books by `ebook locate` ({len(todo)} works searched).",
         "# Anchors are source lines copied by code. Review table: " + out.with_name(out.stem + "-review.md").name, ""]
    ED, eds, rows, taken = [], set(), [], 0
    for wid in [t["work_id"] for t in todo]:
        hs = sorted(by.get(wid, []), key=lambda h: _hit_rank(h, pages))
        if not hs:
            rows.append(f"| {wid} | none | | | | | | | |")
            continue
        h, tp = hs[0], pages.get(hs[0].ebook, {})
        # where an indexed anthology prints the poem, its last line shows whether the span ran on
        # into prose or the next poem (or stopped short)
        want = lasts.get(first_line_key(h.first)[:30], [])
        fits = not want or any(difflib.SequenceMatcher(None, word_chars(h.last).casefold(),
                                                       word_chars(x).casefold()).ratio() >= 0.8 for x in want)
        ok = (not h.loose and h.how.startswith("first line") and h.lines <= 400 and fits and bool(tp.get("years"))
              and _dp(tp))
        rows.append(f"| {wid} | #{h.ebook} {h.book_title[:40]} | {h.how} | {h.lines} | {tp.get('years', [])[-3:]} | "
                    f"{h.title_line[:30]!r}{'' if fits else ' (last line differs from the anthologies)'} | {h.first[:35]!r} .. {h.last[:35]!r} | {'DP' if _dp(tp) else 'no DP credit'} | "
                    f"{'written' if ok else 'review'} |")
        if not ok:
            continue
        taken += 1
        w = works[wid]
        params = dict(h.params)
        E += ["[[poem]]", f'poet = "{w["poet_slug"]}"', f'work_id = "{wid}"']
        if "title" not in params or _numeral_heading(params["title"]):
            prop = title_proposal({**w, "first_line": w["first_line"] or h.first}, obev, labels)
            if prop:
                E += [f"title = {json.dumps(prop[0], ensure_ascii=False)}",
                      f"title_evidence = {json.dumps(prop[1] + ('; the copy-text heads it ' + params['title'] if params.get('title') else '; the copy-text prints no heading'), ensure_ascii=False)}"]
            elif "title" not in params:
                E.append('title_from = "first-line"  # no heading found above the poem')
        frag = "&".join(f"{k}={up.quote(v, safe='')}" for k, v in params.items())
        E.append(f'copy = "gutenberg:{h.ebook}#{frag}"')
        wits = [f"gutenberg:{m.group(1)}#first={up.quote(h.first, safe='')}"
                for a in w.get("anthologies", "").split() if (m := re.match(r"pg(\d+)-", a)) and m.group(1) != h.ebook]
        wits += [f"gutenberg:{o.ebook}#first={up.quote(o.first, safe='')}" for o in hs[1:]
                 if o.ebook != h.ebook and not o.loose and o.how.startswith("first line")]
        E.append("witnesses = [" + ", ".join(json.dumps(x) for x in list(dict.fromkeys(wits))[:3]) + "]")
        if w.get("wikidata"):
            E.append(f'wikidata = "{w["wikidata"]}"')
        if w.get("first_published") and w.get("pub_evidence"):
            E += [f"published = {int(w['first_published'])}", f"pub_evidence = {json.dumps(w['pub_evidence'], ensure_ascii=False)}"]
        else:
            y = tp["years"][-1]
            E += [f"published = {y}",
                  f"pub_evidence = {json.dumps(f'by {y}: title page of the copy-text edition, PG #{h.ebook}', ensure_ascii=False)}"]
        E.append(f"lines = {h.lines}")
        if tier:
            E.append(f'tier = "{tier}"')
        E.append("")
        n = h.ebook
        if n not in eds and f"pg:{n}" not in known:
            eds.add(n)
            head = tp.get("lines", [])
            y = tp["years"][-1]
            yl = [l for l in head if str(y) in l][:1]
            row = cat_by_id.get(str(n))
            ed = edition_citation(row, y) if row else ' '.join(head[:8])[:200]
            ED += [f'[source."pg:{n}"]',
                   f"edition = {json.dumps(ed, ensure_ascii=False)}",
                   f"edition_year = {y}",
                   f"evidence = {json.dumps(f'PG #{n} transcribed title page (lines copied): ' + ' / '.join(head[:1] + yl), ensure_ascii=False)}",
                   f'family = "pg:{n}"']
            ED.append(f"proofread = {json.dumps('Distributed Proofreaders (PG file credits: ' + repr(tp['credit']) + ')', ensure_ascii=False)}")
            ED.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(E) + "\n", encoding="utf-8", newline="\n")
    if ED:
        out.with_name(out.stem + "-editions.toml").write_text(
            f"# Edition records for {out.name}: title-page lines copied from the PG files.\n\n" + "\n".join(ED),
            encoding="utf-8", newline="\n")
    table = ["| Work | Book | Found by | Lines | Title-page years | Heading | First .. last | Proofread | |",
             "|---|---|---|---|---|---|---|---|---|"] + rows
    out.with_name(out.stem + "-review.md").write_text("\n".join(table) + "\n", encoding="utf-8", newline="\n")
    return {"searched": len(todo), "found": len(by), "written": taken, "skipped": len(skipped)}


# --- the indexed anthologies as copy-texts -----------------------------------------------------

def anthology_batch(fetcher: Fetcher, work_ids: list[str], out, tier: str = "") -> dict:
    """Point each work at its place in an indexed anthology whose PG file credits Distributed
    Proofreaders, from the anthology's own index (canon/signals/<anthology>.csv): the start anchor is
    the file's line at the indexed position, the end anchor the index's last line (both copied by
    code), and the span must stop before the next indexed poem. Writes a batch TOML and a review
    table like ``write_batch``; the edition records must already exist (sources/editions.toml or
    canon/imports/*-editions.toml) and carry ``proofread``."""
    import json
    import tomllib
    import urllib.parse as up
    from pathlib import Path

    from .canon import CANON, INDEXERS, SIGNALS, first_line_key, pg_number, read_csv
    from .extract import _find, pg_body
    from .fetch import pg_text
    from .importer import load_editions

    out = Path(out)
    works = {r["work_id"]: r for r in read_csv(CANON / "works.csv")}
    editions = load_editions()
    printed = tomllib.loads((CANON / "signal-sources.toml").read_text(encoding="utf-8")).get("printed", {})
    index = {name: read_csv(SIGNALS / f"{name}.csv") for name in INDEXERS}
    bodies: dict[str, list[str]] = {}
    E = [f"# Copy-texts pointed in indexed anthologies by `locate.anthology_batch` ({len(work_ids)} works).",
         "# Anchors are source lines copied by code. Review table: " + out.with_name(out.stem + "-review.md").name, ""]
    rows, taken = [], 0
    for wid in work_ids:
        w = works.get(wid)
        if not w:
            continue
        key = first_line_key(w["first_line"])[:30]
        cands = []
        for a in w.get("anthologies", "").split():
            n = pg_number(a)
            ed = editions.get(f"pg:{n}", {})
            if a not in index or not ed.get("proofread"):
                continue
            rs = sorted(index[a], key=lambda r: int(r["line"] or 0))
            for i, r in enumerate(rs):
                if key and first_line_key(r["first_line"])[:30] == key and r.get("last_line"):
                    cands.append((a, n, r, rs[i + 1] if i + 1 < len(rs) else None))
        if not cands:
            rows.append(f"| {wid} | none in a proofread indexed anthology | | | |")
            continue
        a, n, r, nxt = cands[0]
        if n not in bodies:
            _, text = pg_text(fetcher, n)
            bodies[n] = pg_body(text)
        L = bodies[n]
        starts = _find(L, r["first_line"])
        ends_all = _find(L, r["last_line"])
        # the indexed position (file line numbers include the header; body lines do not)
        guess = int(r["line"] or 0)
        s = min(starts, key=lambda i: abs(i - guess), default=None) if starts else None
        stop = None
        if s is not None and nxt is not None:
            nx = _find(L, nxt["first_line"], s + 1)
            stop = nx[0] if nx else None
        # the last line may be a refrain: its last occurrence before the next indexed poem
        e = max((i for i in ends_all if s is not None and s <= i < (stop if stop is not None else s + 400)),
                default=None)
        if s is None or e is None or e - s > 400:
            rows.append(f"| {wid} | {a} no. {r['n']} | anchors not found or span too long | | |")
            continue
        start, end = " ".join(L[s].split()), " ".join(L[e].split())
        occ = [i for i in _find(L, start)].index(s) + 1
        eocc = [i for i in _find(L, end, s)].index(e) + 1
        frag = f"start={up.quote(start, safe='')}&end={up.quote(end, safe='')}"
        if len(_find(L, start)) > 1:
            frag += f"&occurrence={occ}"
        if eocc > 1:
            frag += f"&end_occurrence={eocc}"
        taken += 1
        rows.append(f"| {wid} | {a} no. {r['n']} | {e - s + 1} | {start[:35]!r} .. {end[:35]!r} | written |")
        E += ["[[poem]]", f'poet = "{w["poet_slug"]}"', f'work_id = "{wid}"',
              f"title = {json.dumps(r['title'], ensure_ascii=False)}",
              f"title_evidence = {json.dumps('the heading of no. ' + r['n'] + f' in PG #{n} (canon/signals/{a}.csv)', ensure_ascii=False)}",
              f'copy = "gutenberg:{n}#{frag}"']
        wits = [f"gutenberg:{pg_number(o)}#first={up.quote(r2['first_line'], safe='')}"
                for o in w.get("anthologies", "").split() if o != a and o in index
                for r2 in index[o] if first_line_key(r2["first_line"])[:30] == key][:3]
        E.append("witnesses = [" + ", ".join(json.dumps(x) for x in dict.fromkeys(wits)) + "]")
        if w.get("wikidata"):
            E.append(f'wikidata = "{w["wikidata"]}"')
        if w.get("first_published") and w.get("pub_evidence"):
            E += [f"published = {int(w['first_published'])}", f"pub_evidence = {json.dumps(w['pub_evidence'], ensure_ascii=False)}"]
        elif a in printed:
            y = int(printed[a]["year"])
            E += [f"published = {y}", f"pub_evidence = {json.dumps(f'by {y}: printed in ' + printed[a]['evidence'], ensure_ascii=False)}"]
        else:
            E.append("# YEAR TO SOURCE")
        if tier:
            E.append(f'tier = "{tier}"')
        E.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(E) + "\n", encoding="utf-8", newline="\n")
    out.with_name(out.stem + "-review.md").write_text(
        "| Work | Anthology | Lines | First .. last | |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n",
        encoding="utf-8", newline="\n")
    return {"works": len(work_ids), "written": taken}
