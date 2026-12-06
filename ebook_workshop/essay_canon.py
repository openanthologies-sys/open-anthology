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
    return tomllib.loads(path.read_text(encoding="utf-8")).get("work", [])
