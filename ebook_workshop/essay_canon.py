"""Selection data for the essays book (``essays/canon/``): people, longlist, signals, coverage.

- ``people.csv``          hand list of authors and translators to resolve (slug, name, search
                          string, dates as the Project Gutenberg catalog gives them)
- ``people-resolved.csv`` generated: Wikidata QID, birth and death years, description, gender
- ``../authors/<slug>.md`` generated person files for the book (fact line data, from Wikidata)
- ``locators.toml``       every candidate: the lead, its tags, and either a copy-text locator with
                          sourced facts or a status (no-source, fails-rights, over-length) and reason
- ``longlist.csv``        generated from locators.toml (plus import results): status and reason
"""

from __future__ import annotations

import csv
import json
import re
import tomllib
from pathlib import Path

from . import wikidata as W
from .fetch import REPO, Fetcher

ESSAYS = REPO / "essays"
CANON = ESSAYS / "canon"
PEOPLE = CANON / "people.csv"
RESOLVED = CANON / "people-resolved.csv"
SNAPSHOT = CANON / "snapshots" / "wikidata-people.json"
AUTHORS = ESSAYS / "authors"
FEMALE = {"Q6581072", "Q1052281"}  # female, trans woman


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, header: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, header, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _pg_years(dates: str) -> tuple[int | None, int | None]:
    """'428?BCE-348?BCE' -> (-428, -348); '1817-1893' -> (1817, 1893); '-1927' -> (None, 1927)."""
    if not dates:
        return None, None
    a, _, b = dates.partition("-")

    def one(s: str) -> int | None:
        m = re.search(r"\d+", s)
        if not m:
            return None
        return -int(m.group()) if "BCE" in s else int(m.group())

    if not a and b:
        return None, one(b)
    return one(a), one(b)


def _years(e: dict) -> tuple[W.Year, W.Year]:
    return W.year(e, "P569"), W.year(e, "P570")


def _coarse_year(e: dict, prop: str) -> int | None:
    """A century- or decade-precision year (ancient authors), marked circa by the caller."""
    for c in W.statements(e, prop):
        v = c["mainsnak"]["datavalue"]["value"]
        t = v["time"]
        y = int(t[: t.index("-", 1)])
        return y
    return None


def resolve_person(fetcher: Fetcher, row: dict) -> dict:
    hits = W.search(fetcher, row["search"], limit=7)
    ids = [h["id"] for h in hits]
    if not ids:
        return {"slug": row["slug"], "qid": "", "note": "no Wikidata search result"}
    ents = W.entities(fetcher, ids)
    born_pg, died_pg = _pg_years(row.get("pg_dates", ""))
    best = None
    for q in ids:
        e = ents.get(q, {})
        if "Q5" not in W.item_values(e, "P31"):
            continue
        b, d = _years(e)
        by = b.value if b.value is not None else _coarse_year(e, "P569")
        dy = d.value if d.value is not None else _coarse_year(e, "P570")
        ok = True
        if born_pg is not None and by is not None and abs(by - born_pg) > 2:
            ok = False
        if died_pg is not None and dy is not None and abs(dy - died_pg) > 2:
            ok = False
        if ok:
            best = q
            break
    if best is None:
        return {"slug": row["slug"], "qid": "", "note": f"no human among {ids[:5]} matches the catalog dates {row.get('pg_dates')}"}
    return person_row(row["slug"], best, ents[best])


def person_row(slug: str, qid: str, e: dict) -> dict:
    b, d = _years(e)
    by, dy = b.value, d.value
    bc, dc = b.circa, d.circa
    if by is None and (c := _coarse_year(e, "P569")) is not None:
        by, bc = c, True
    if dy is None and (c := _coarse_year(e, "P570")) is not None:
        dy, dc = c, True
    return {
        "slug": slug, "qid": qid, "label": W.label(e), "born": "" if by is None else by,
        "born_circa": "yes" if bc else "", "died": "" if dy is None else dy, "died_circa": "yes" if dc else "",
        "description": W.description(e), "gender": ",".join(W.item_values(e, "P21")),
        "citizenship": ",".join(W.item_values(e, "P27")), "sitelinks": W.sitelink_count(e),
        "enwiki": W.sitelink(e, "enwiki"), "note": "",
    }


RESOLVED_HEADER = ["slug", "qid", "label", "born", "born_circa", "died", "died_circa", "description", "gender",
                   "citizenship", "sitelinks", "enwiki", "note"]


def sync_people(fetcher: Fetcher, overrides: dict[str, str] | None = None) -> list[dict]:
    """Resolve every person in people.csv to a Wikidata item (or keep a pinned QID) and write files."""
    old = {r["slug"]: r for r in read_csv(RESOLVED)} if RESOLVED.exists() else {}
    rows = []
    for row in read_csv(PEOPLE):
        pinned = (overrides or {}).get(row["slug"]) or row.get("qid", "")
        if pinned:
            e = W.entities(fetcher, [pinned])[pinned]
            rows.append(person_row(row["slug"], pinned, e))
        elif old.get(row["slug"], {}).get("qid"):
            q = old[row["slug"]]["qid"]
            rows.append(person_row(row["slug"], q, W.entities(fetcher, [q])[q]))
        else:
            rows.append(resolve_person(fetcher, row))
        print(row["slug"], rows[-1].get("qid"), rows[-1].get("born"), rows[-1].get("died"), rows[-1].get("note", ""), flush=True)
    write_csv(RESOLVED, RESOLVED_HEADER, rows)
    write_person_files(rows, {r["slug"]: r for r in read_csv(PEOPLE)})
    return rows


def write_person_files(rows: list[dict], people: dict[str, dict]) -> None:
    from .importer import front_matter

    AUTHORS.mkdir(parents=True, exist_ok=True)
    for r in rows:
        if not r.get("qid"):
            # no Wikidata item: the name as the source prints it, and no other facts
            name = people[r["slug"]]["name"]
            (AUTHORS / f"{r['slug']}.md").write_text(front_matter({"name": name, "facts": "name only (no Wikidata item)"}),
                                                     encoding="utf-8", newline="\n")
            continue
        name = people[r["slug"]]["name"]
        parts = name.split()
        meta = {
            "name": name, "sort_name": (parts[-1] + ", " + " ".join(parts[:-1])) if len(parts) > 1 and not name.startswith(("Al-", "Sei ", "Kamo ", "Yoshida ", "Okakura ")) else name,
            "wikidata": r["qid"], "born": r["born"], "born_circa": r["born_circa"], "died": r["died"],
            "died_circa": r["died_circa"], "description": r["description"], "enwiki": r["enwiki"],
            "facts": f"wikidata:{r['qid']} (P569, P570, description)",
        }
        (AUTHORS / f"{r['slug']}.md").write_text(front_matter({k: str(v) for k, v in meta.items() if v not in ("", None)}),
                                                 encoding="utf-8", newline="\n")


def is_woman(slug: str) -> bool:
    rows = {r["slug"]: r for r in read_csv(RESOLVED)}
    return bool(set(rows.get(slug, {}).get("gender", "").split(",")) & FEMALE)


# ---------------------------------------------------------------- longlist


def load_locators(path: Path = CANON / "locators.toml") -> list[dict]:
    """The [[work]] entries of locators.toml, then of any staging files beside it (locators-*.toml),
    which hold leads being located before they are merged in."""
    files = [path] + (sorted(path.parent.glob("locators-*.toml")) if path.name == "locators.toml" else [])
    return [w for f in files for w in tomllib.loads(f.read_text(encoding="utf-8")).get("work", [])]


# ---------------------------------------------------------------- signals: anthology contents pages

# Public-domain essay anthologies on Project Gutenberg whose contents pages are indexed as a
# "Writing" signal (plan §3.1, §3.2). Descriptions are the catalog titles.
ANTHOLOGIES = {
    "21962": "Harvard Classics Volume 28: Essays English and American",
    "40196": "The Oxford Book of American Essays",
    "32267": "A Century of English Essays",
    "38280": "Modern Essays, ed. Morley",
    "12025": "English Prose: A Series of Related Essays",
}
SIGNALS = CANON / "signals"
_DITTO = re.compile(r'^[\s"“”″\']+\d*\s*$')  # ditto marks, then perhaps a page number


def _contents(lines: list[str]) -> tuple[int, int]:
    """(first, end) line numbers of the contents page: from the CONTENTS heading to the first run
    of six consecutive prose lines (long, no page number)."""
    start = next(i for i, l in enumerate(lines) if l.strip().rstrip(".") in ("CONTENTS", "Contents"))
    run = 0
    for i in range(start + 1, len(lines)):
        s = lines[i].strip()
        prose_line = len(s) > 50 and not re.search(r"\d+\s*$", s) and not s.isupper()
        run = run + 1 if prose_line else 0
        if run == 6:
            return start, i - 5
    return start, len(lines)


def index_anthology(fetcher: Fetcher, num: str) -> list[dict]:
    """The contents page of an anthology, one row per nonblank line; ditto marks are replaced by
    the line they repeat."""
    from .extract import pg_body
    from .fetch import pg_text

    url, text = pg_text(fetcher, num)
    lines = pg_body(text)
    a, b = _contents(lines)
    rows, last = [], {}
    for i in range(a + 1, b):
        s = lines[i].rstrip()
        if not s.strip():
            continue
        indent = len(s) - len(s.lstrip())
        if _DITTO.match(s):
            s = last.get(indent, s)
        else:
            last[indent] = s
        rows.append({"anthology": f"pg{num}", "line": i, "text": re.sub(r"\s{2,}", "  ", s.strip())})
    return rows


def write_anthology_signals(fetcher: Fetcher) -> dict[str, int]:
    out = {}
    for num in ANTHOLOGIES:
        rows = index_anthology(fetcher, num)
        write_csv(SIGNALS / f"pg{num}-contents.csv", ["anthology", "line", "text"], rows)
        out[num] = len(rows)
    return out


_STOP = {"of", "on", "the", "a", "an", "and", "in", "to", "its", "for", "i", "ii", "iii", "iv", "v",
         "chapter", "book", "part", "essay", "letter"}


def _key_words(title: str) -> list[str]:
    from .canon import fold

    return [w for w in re.findall(r"[a-z]+", fold(title)) if w not in _STOP and len(w) > 2]


def anthology_hits(work: dict, title: str, surname: str) -> list[str]:
    """Anthologies whose contents page lists this work: every key word of its title on one line,
    and the author's surname on that line or within the next four."""
    from .canon import fold

    keys = _key_words(title)
    sur = fold(surname)
    hits = []
    for num in ANTHOLOGIES:
        path = SIGNALS / f"pg{num}-contents.csv"
        if not keys or not path.exists():
            continue
        rows = read_csv(path)
        for j, r in enumerate(rows):
            t = fold(r["text"])
            if all(re.search(rf"\b{k}\b", t) for k in keys) and any(sur in fold(x["text"]) for x in rows[j:j + 5]):
                hits.append(f"pg{num}:{r['line']}")
                break
    return hits


# ---------------------------------------------------------------- longlist and coverage

LONGLIST = CANON / "longlist.csv"
TARGETS = CANON / "coverage-targets.toml"
SELECTION = CANON / "selection.csv"
CHOICES = CANON / "choices.toml"
MAX_WORDS = 20_000
LONGLIST_HEADER = ["id", "status", "reason", "author", "coauthors", "strand", "lineage_of", "themes", "form", "language", "region",
                   "translated", "woman", "published", "period", "words", "level", "translator",
                   "translation_published", "copy_text", "signals", "lead"]


def period(year: int | None) -> str:
    if year is None:
        return ""
    return "before 1600" if year < 1600 else "1600-1799" if year < 1800 else "1800-1899" if year < 1900 else "1900-1930"


def row_authors(row: dict) -> list[str]:
    """The authors of a longlist or selection row: the owner, then the coauthors (list or comma string)."""
    co = row.get("coauthors") or []
    if isinstance(co, str):
        co = [x.strip() for x in co.split(",") if x.strip()]
    return [row["author"]] + list(co)


def longlist_rows(entries: list[dict], results: dict[str, dict], people: dict[str, dict]) -> list[dict]:
    """One row per lead. A located entry's status comes from its dry run (results, by id)."""
    names = {r["slug"]: r for r in read_csv(PEOPLE)}
    rows = []
    for e in entries:
        row = {k: e.get(k, "") for k in ("id", "author", "strand", "form", "language", "region", "lead")}
        row["themes"] = "; ".join(e.get("themes", []))
        row["lineage_of"] = ", ".join(e.get("lineage_of", []))
        row["translated"] = "yes" if e.get("translator") else ""
        authors = row_authors({"author": e.get("author", ""), "coauthors": e.get("coauthors", "")})
        row["coauthors"] = ", ".join(authors[1:])
        row["woman"] = "yes" if any(set(people.get(a, {}).get("gender", "").split(",")) & FEMALE for a in authors) else ""
        if e.get("status"):
            row.update(status=e["status"], reason=e.get("reason", ""))
            rows.append(row)
            continue
        r = results.get(e["id"], {})
        f = r.get("facts", {})
        row.update(copy_text=locator_text(e["copy_text"]), words=r.get("words", ""), level=r.get("level", ""),
                   published=f.get("published", ""), period=period(f.get("published")),
                   translator=f.get("translator", ""), translation_published=f.get("translation_published", ""))
        if "error" in r:
            row.update(status="error", reason=r["error"])
        elif r.get("problems"):
            row.update(status="error", reason="; ".join(r["problems"]))
        elif r.get("words", 0) > MAX_WORDS:
            row.update(status="over-length", reason=f"{r['words']} words, over the {MAX_WORDS} cap (E8)")
        else:
            row.update(status="located", reason="")
        title = r.get("heading") or e.get("title", "")
        sig = (["se"] if locator_text(e["copy_text"]).startswith("se:") else [])
        sur = names.get(e["author"], {}).get("name", e["author"]).split()[-1]
        sig += anthology_hits(e, e.get("title") or title, sur)
        row["signals"] = " ".join(sig)
        rows.append(row)
    return rows


def locator_text(spec) -> str:
    from .essay_import import locator_string

    return locator_string(spec)


def write_longlist(rows: list[dict]) -> None:
    write_csv(LONGLIST, LONGLIST_HEADER, rows)


def _targets() -> dict:
    return tomllib.loads(TARGETS.read_text(encoding="utf-8"))["target"]


def _matches(spec: dict, r: dict) -> bool:
    field_, value = spec["field"], spec.get("value", "yes")
    if field_ == "themes":
        return value in [x.strip() for x in r["themes"].split(";")]
    if field_ == "region":
        return r["region"] not in spec["not_in"]
    return r[field_] == value


SHORT_WEIGHT = 0.5  # a short piece counts as half an essay toward the floors and ceilings


def traditions_spec() -> dict:
    """coverage-targets.toml [traditions]: the fixed list, the cap per tradition and the living traditions."""
    return tomllib.loads(TARGETS.read_text(encoding="utf-8")).get("traditions", {})


def tradition_tags(r: dict) -> list[str]:
    v = r.get("lineage_of", "")
    return [t.strip() for t in (v.split(",") if isinstance(v, str) else v) if t.strip()]


def tradition_counts(rows: list[dict], short: set[str] = frozenset()) -> dict[str, dict[str, int | float]]:
    """Per tradition: works and lineage works, weighted as in coverage(). A work counts once, under its
    first lineage_of tag (the tradition where it had its main effect)."""
    out: dict[str, dict[str, float]] = {}
    for r in rows:
        tags = tradition_tags(r)
        if not tags:
            continue
        c = out.setdefault(tags[0], {"works": 0, "lineage": 0, "branch": 0})
        w = SHORT_WEIGHT if r["id"] in short else 1
        c["works"] += w
        c[r["strand"]] = c.get(r["strand"], 0) + w
    return {t: {k: _num(v) for k, v in c.items()} for t, c in sorted(out.items())}


def check_traditions(rows: list[dict], short: set[str] = frozenset()) -> list[str]:
    spec = traditions_spec()
    if not spec:
        return []
    known = set(spec["list"])
    problems = sorted({f"{r['id']}: tradition {t!r} is not in the fixed list" for r in rows for t in tradition_tags(r) if t not in known})
    problems += [f"{r['id']}: no lineage_of" for r in rows if not tradition_tags(r)]
    counts = tradition_counts(rows, short)
    cap = spec.get("max_works")
    problems += [f"tradition {t}: {c['works']} works (cap {cap})" for t, c in counts.items() if cap and c["works"] > cap]
    problems += [f"tradition {t}: no lineage work (a living tradition needs one)" for t in spec.get("living", [])
                 if not counts.get(t, {}).get("lineage")]
    return problems


def pairs() -> list[dict]:
    """Argument pairs (choices.toml [[pair]]): works that answer each other ship together or not at all."""
    choices = tomllib.loads(CHOICES.read_text(encoding="utf-8")) if CHOICES.exists() else {}
    return choices.get("pair", [])


def _num(x: float) -> int | float:
    return int(x) if x == int(x) else x


def coverage(rows: list[dict], short: set[str] = frozenset()) -> list[tuple[str, int | float, int | None, int | None]]:
    """(axis, count, floor, ceiling) for each target in coverage-targets.toml. A short piece (``short``,
    by id) counts as SHORT_WEIGHT of a work. A target with ``count = "authors"`` counts the distinct
    authors of the matching works, not the works; an author with only short pieces there counts as
    SHORT_WEIGHT."""
    out = []
    for name, spec in _targets().items():
        hits = [r for r in rows if _matches(spec, r)]
        weight = lambda r: SHORT_WEIGHT if r["id"] in short else 1
        if spec.get("count") == "authors":
            best: dict[str, float] = {}
            for r in hits:
                for a in row_authors(r):
                    best[a] = max(best.get(a, 0), weight(r))
            n = sum(best.values())
        else:
            n = sum(weight(r) for r in hits)
        out.append((name, _num(n), spec.get("min"), spec.get("max")))
    return out


# ---------------------------------------------------------------- selection (EW6)

MAX_PER_AUTHOR = 3   # E9
MIN_AUTHORS = 70     # E9
BOOK_WORDS = (450_000, 650_000)  # E8
SIZE = 100


def select(rows: list[dict]) -> tuple[list[dict], list[str]]:
    """The hundred: every located work at level 1 or better, minus the drops in choices.toml (each
    with a reason). Returns (selection rows, problems found by the checks)."""
    choices = tomllib.loads(CHOICES.read_text(encoding="utf-8")) if CHOICES.exists() else {}
    drops = {d["id"]: d["reason"] for d in choices.get("drop", [])}
    pool = {r["id"]: r for r in rows if r["status"] == "located" and str(r["level"]) not in ("", "0")}
    problems = [f"drop {i} is not a located work" for i in drops if i not in pool]
    sel = [r for i, r in pool.items() if i not in drops]
    problems += [f"short piece {i} is not in the selection" for i in sorted(set(short_pieces()) - {r["id"] for r in sel})]
    problems += check_selection(sel)
    return sel, problems


def short_pieces() -> dict[str, str]:
    """Short pieces kept in the book but not counted as essays (choices.toml ``[[short]]``, id and reason):
    they do not count toward the hundred or toward any floor."""
    choices = tomllib.loads(CHOICES.read_text(encoding="utf-8")) if CHOICES.exists() else {}
    return {s["id"]: s["reason"] for s in choices.get("short", [])}


def check_selection(sel: list[dict], short: set[str] | None = None) -> list[str]:
    problems = []
    short = set(short_pieces()) if short is None else short
    full = [r for r in sel if r["id"] not in short]
    if len(full) != SIZE:
        problems.append(f"{len(full)} essays (and {len(sel) - len(full)} short pieces), not {SIZE} essays")
    per = {}
    for r in sel:
        for a in row_authors(r):  # a joint work counts against each of its authors
            per[a] = per.get(a, 0) + 1
    problems += [f"{a} has {n} works (cap {MAX_PER_AUTHOR})" for a, n in per.items() if n > MAX_PER_AUTHOR]
    if len(per) < MIN_AUTHORS:
        problems.append(f"{len(per)} authors (floor {MIN_AUTHORS})")
    words = sum(int(r["words"]) for r in sel)
    if not BOOK_WORDS[0] <= words <= BOOK_WORDS[1]:
        problems.append(f"{words} words in all (target {BOOK_WORDS[0]}-{BOOK_WORDS[1]})")
    for name, n, lo, hi in coverage(sel, short):
        if lo is not None and n < lo:
            problems.append(f"{name}: {n} (floor {lo})")
        if hi is not None and n > hi:
            problems.append(f"{name}: {n} (ceiling {hi})")
    problems += check_traditions(sel, short)
    ids = {r["id"] for r in sel}
    for p in pairs():
        missing = [i for i in p["ids"] if i not in ids]
        if missing and len(missing) < len(p["ids"]):
            problems.append(f"pair {' + '.join(p['ids'])}: {', '.join(missing)} not in the selection")
    for name, spec in _targets().items():
        cap = spec.get("max_works_per_author")
        if cap is None:
            continue
        works = {}
        for r in sel:
            if _matches(spec, r):
                for a in row_authors(r):
                    works[a] = works.get(a, 0) + 1
        problems += [f"{name}: {a} has {n} works (cap {cap} per author)" for a, n in works.items() if n > cap]
    return problems


def write_selection(sel: list[dict]) -> None:
    write_csv(SELECTION, LONGLIST_HEADER, sorted(sel, key=lambda r: (int(r["published"]), r["id"])))
