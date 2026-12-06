"""Poet notes without writing prose (expansion plan, "Poet notes without writing prose").

Each poet file in ``anthology/poets/`` is generated:

- front matter from Wikidata by QID (name, years, places, short description, links), with the
  values that were read kept in ``canon/snapshots/wikidata-poets.json`` so changes show in review;
- an optional body: the opening sentences (at most about 80 words) of the poet's entry in
  J. W. Cousin, *A Short Biographical Dictionary of English Literature* (1910; PG #13240),
  extracted by locator and cut by :func:`note_text`, printed as an attributed quotation.

The project writes no sentence of its own. A test re-derives every note from its excerpt.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .canon import CANON, fold, read_csv
from .extract import extract, pg_body
from .fetch import REPO, Fetcher, Locator, pg_text
from .importer import ANTHOLOGY, front_matter
from .normalize import typography

COUSIN = "13240"
COUSIN_AUTHOR = "J. W. Cousin"
COUSIN_YEAR = "1910"
NOTE_EXCERPTS = REPO / "sources" / "excerpts" / "poets"
SNAPSHOT = CANON / "snapshots" / "wikidata-poets.json"
OPT_OUT = CANON / "notes-opt-out.csv"  # poet_slug, reason: period source wrong or demeaning
MAX_WORDS = 80

# Abbreviations Cousin uses; a period after these does not end a sentence.
_ABBR = {"st", "mr", "mrs", "dr", "rev", "oxf", "camb", "sec", "ed", "eds", "vol", "vols", "co", "jun",
         "sen", "esq", "gen", "col", "capt", "prof", "univ", "coll", "abp", "bp", "ch", "c", "p", "pp",
         "no", "viz", "cf", "etc", "i.e", "e.g", "jr", "sir", "lit", "hist", "eng", "scot", "fr"}


def _sentences(text: str) -> list[str]:
    out, start = [], 0
    for m in re.finditer(r"[.!?](?:[\"”’)]*)\s+(?=[\"“(]?[A-Z])", text):
        before = text[start:m.start() + 1]
        w = before.rstrip(".").rsplit(" ", 1)[-1]
        if w.endswith("_") or w.strip("_").lower() in _ABBR or re.fullmatch(r"[A-Z]", w.strip("_")):
            continue  # _b._, Oxf., an initial
        out.append(text[start:m.end()].strip())
        start = m.end()
    if text[start:].strip():
        out.append(text[start:].strip())
    return out


def note_text(excerpt: str) -> str:
    """Excerpt (a whole Cousin entry) -> the quoted opening: whole sentences, at most 80 words."""
    text = " ".join(excerpt.split())
    _, sep, body = text.partition(".--")
    if not sep:
        raise ValueError("not a Cousin entry (no '.--' after the heading)")
    sents = _sentences(body.strip())
    out, words = [], 0
    for s in sents:
        n = len(s.split())
        if out and words + n > MAX_WORDS:
            break
        out.append(s)
        words += n
    return typography(" ".join(out))


def find_cousin_entry(fetcher: Fetcher, name: str, born: int | None, died: int | None) -> Locator | None:
    """Locate a poet's entry by heading 'SURNAME, FORENAMES (born-died).--' with matching years."""
    _, text = pg_text(fetcher, COUSIN)
    L = pg_body(text)
    parts = fold(name).replace(".", " ").split()
    if not parts:
        return None
    surname = parts[-1].upper()
    hits = []
    for i, line in enumerate(L):
        if not fold(line).upper().startswith(surname + ","):
            continue
        m = re.match(r"^([^()]+)\((?:c\.\s*)?(\d{4})\??-(?:c\.\s*)?(\d{4})", line)
        if not m:
            continue
        b, d = int(m.group(2)), int(m.group(3))
        if born and abs(b - born) > 2 or died and abs(d - died) > 2:
            continue
        first = fold(m.group(1)).split(",", 1)[1].split() if "," in m.group(1) else []
        if first and parts[0] not in first[0].lower() and first[0].lower()[0] != parts[0][0]:
            continue
        hits.append(i)
    if len(hits) != 1:
        return None
    i = hits[0]
    j = i
    while j + 1 < len(L) and L[j + 1].strip():
        j += 1
    starts = [k for k, l in enumerate(L) if " ".join(l.split()) == " ".join(L[i].split())]
    params = {"start": L[i].strip(), "end": L[j].strip()}
    if len(starts) > 1:
        params["occurrence"] = str(starts.index(i) + 1)
    return Locator("gutenberg", COUSIN, "", params)


def fact_line(meta: dict) -> str:
    """Template, not prose: 'Name (born–died). Description. Born X; died Y.'"""
    bits = []
    dates = f"{meta.get('born', '')}–{meta.get('died', '')}" if meta.get("born") or meta.get("died") else ""
    bits.append(f"{meta['name']}" + (f" ({dates})" if dates else "") + ".")
    if meta.get("description"):
        d = re.sub(r"\s*\(\s*c?\.?\s*\d{3,4}.*?\)\s*", " ", meta["description"]).strip()
        if d:
            bits.append(d[0].upper() + d[1:] + ".")
    places = []
    if meta.get("birthplace"):
        places.append(f"Born {meta['birthplace']}")
    if meta.get("deathplace"):
        places.append(f"died {meta['deathplace']}")
    if places:
        bits.append("; ".join(places) + ".")
    return " ".join(bits)


def write_poet_files(fetcher: Fetcher, slugs: list[str] | None = None) -> list[str]:
    """(Re)generate anthology/poets/<slug>.md for every poet with poems, from canon/poets.csv."""
    from . import wikidata as W

    poets = {r["poet_slug"]: r for r in read_csv(CANON / "poets.csv")}
    opt_out = {r["poet_slug"]: r.get("reason", "") for r in read_csv(OPT_OUT)}
    wanted = slugs or sorted(p.name for p in (ANTHOLOGY / "poems").iterdir() if p.is_dir())
    qids = [poets[s]["wikidata"] for s in wanted if s in poets and poets[s]["wikidata"]]
    ents = W.entities(fetcher, qids)
    place_ids = []
    for q in qids:
        place_ids += W.item_values(ents[q], "P19")[:1] + W.item_values(ents[q], "P20")[:1]
    places = W.entities(fetcher, place_ids, "labels") if place_ids else {}
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8")) if SNAPSHOT.exists() else {}
    written, problems = [], []
    for slug in wanted:
        row = poets.get(slug)
        path = ANTHOLOGY / "poets" / f"{slug}.md"
        if row is None or not row.get("wikidata"):
            if row and row.get("anonymous"):
                continue
            problems.append(f"{slug}: no Wikidata QID in canon/poets.csv")
            continue
        e = ents[row["wikidata"]]
        born, died = W.year(e, "P569"), W.year(e, "P570")
        bp = W.item_values(e, "P19")[:1]
        dp = W.item_values(e, "P20")[:1]
        name = W.label(e)
        parts = name.rsplit(" ", 1)
        meta = {
            "name": name,
            "sort_name": row.get("sort_name") or (f"{parts[1]}, {parts[0]}" if len(parts) == 2 else name),
            "born": born.value or "",
            "died": died.value or "",
            "wikidata": row["wikidata"],
            "description": W.description(e),
            "birthplace": W.label(places.get(bp[0], {})) if bp else "",
            "deathplace": W.label(places.get(dp[0], {})) if dp else "",
            "enwiki": W.sitelink(e, "enwiki"),
            "wikisource": W.sitelink(e, "enwikisource"),
        }
        if born.value is None:
            # ordering only, never printed: the earliest of the item's own conflicting years
            meta["sort_year"] = row.get("born") or (str(min(born.candidates)) if born.candidates else "")
            if born.candidates:
                meta["sort_year_evidence"] = f"wikidata:{row['wikidata']} P569 earliest of {born.candidates}"
            problems.append(f"{slug}: birth year not usable ({born.note})")
        snapshot[slug] = {k: meta[k] for k in meta}
        body = ""
        if slug not in opt_out:
            loc = find_cousin_entry(fetcher, name, born.value, died.value)
            if loc:
                ex = extract(loc, fetcher)
                xp = NOTE_EXCERPTS / f"{slug}.cousin.pg.txt"
                xp.parent.mkdir(parents=True, exist_ok=True)
                xp.write_bytes(ex.text.encode("utf-8"))
                body = note_text(ex.text) + "\n"
                meta.update(note_locator=str(loc), note_author=COUSIN_AUTHOR, note_year=COUSIN_YEAR,
                            note_excerpt=xp.relative_to(REPO).as_posix())
        path.write_bytes((front_matter(meta) + body).encode("utf-8"))
        written.append(slug)
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT.write_text(json.dumps(dict(sorted(snapshot.items())), indent=1, ensure_ascii=False) + "\n",
                        encoding="utf-8", newline="\n")
    for p in problems:
        print("  note:", p)
    return written
