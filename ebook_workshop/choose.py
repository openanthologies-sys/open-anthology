"""Choose a tier from scores and coverage floors (expansion plan WP11). Advice for a person.

``ebook canon choose`` writes ``canon/core-selection.csv``: one row per chosen work with the
signals behind it (scores, pageviews, sitelinks, anthologies) and the reason it was chosen:

- ``override``      the owner set ``override = include`` on the row;
- ``floor:<cell>``  picked to meet a coverage floor (voice, region, period): the best-scoring
                    work of the best-scoring poets in that cell;
- ``score``         picked by combined score once the floors are met.

Rules (owner, 2026-12):

- A work is selectable with a sourced first-publication year (``first_published`` and
  ``pub_evidence`` in works.csv), or, if an indexed anthology prints it, with the year still
  to source at import from a title page (owner, 2026-12: ``note`` says "year to source at
  import"). The build refuses a poem whose year has no ``pub_evidence``.
- It must be in the public domain in at least one territory. With no year yet: life+70 from
  the author's death (poets.csv, from Wikidata), US from the imprint of the earliest
  anthology that prints it (``[printed]`` in signal-sources.toml, quoted from the title page).
- Not a book (a collection or epic, ``book_kind``) unless an excerpt is named in ``excerpt``.
- No floor pick without a present-day signal (pageviews, sitelinks, a teaching anthology) or an
  owner ``include``. A floor that cannot be met that way is left unmet and reported.
- At most ``per_poet`` works per poet, ranked within the poet by score; the cap never excludes
  a work in the top quarter of the ranking (``Ode on a Grecian Urn``). The top half let in
  fifteen Shakespeare sonnets.
- A work printed whole in none of the indexed anthologies (known only from Wikidata) needs an
  ``excerpt`` or an owner ``include``: its length and authorship are unchecked.
- Forms are tagged only where checkable: an ode or elegy named in the title (14-line sonnets
  are tagged at import, from the line count).

- Places for present-day readership (planning session, 2026-12): after the floors, the
  ``present_reserve`` best works by present-day score alone (pageviews, sitelinks, teaching)
  are taken, so a poem no period anthology printed (The Raven, The Road Not Taken) can be
  chosen; the rest of the places go by combined score.
- Poems of one sequence (Wikidata P361: Shakespeare's sonnets) count against a cap of
  ``per_sequence``, with no exemption.
- A work known only from Wikidata (no indexed anthology prints it) needs a located copy-text
  (a ``[[poem]]`` with ``work_id`` and ``copy`` in canon/imports/*.toml) of at most
  ``MAX_WHOLE_LINES`` lines, or an ``excerpt``. Its year may come from that entry
  (``published`` with ``pub_evidence``: the copy-text edition's title page).
- ``require_located``: choose only located works (the final run), so nothing is chosen that
  cannot be imported.

Overrides (``include``/``exclude``) are kept when the file is regenerated. They live in a TOML
file beside the selection (``canon/core-overrides.toml`` for the core; ``--overrides`` for
others), so a regeneration that leaves a work out cannot lose them::

    extends = "canon/core-selection.csv"   # every work chosen there is included (the 500 extends the core)
    [[include]]
    work = "gerard-manley-hopkins/pied-beauty"
    why = "..."
    [[exclude]]
    work = "robert-frost/fire-and-ice"
    why = "..."

An ``override`` column set in the CSV itself still counts too.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

from .canon import CANON, SIGNALS, coverage, period_of, read_csv, write_csv
from .importer import ANTHOLOGY

OUT = CANON / "core-selection.csv"
OVERRIDES = CANON / "core-overrides.toml"
IMPORTS = CANON / "imports"
MAX_WHOLE_LINES = 300  # longer, and a work known only from Wikidata needs a named excerpt


def located() -> dict[str, dict]:
    """work_id -> drafted or hand-pointed import entry with a copy-text locator.

    Works on a held list (canon/imports/*-held.txt: "poet/slug (work_id) reason") are left out:
    their copy-text was imported and failed the release gate, so they cannot be chosen until
    the entry is re-pointed."""
    held = set()
    for f in IMPORTS.glob("*-held.txt"):
        held |= set(re.findall(r"\(([^)\s]+)\)", f.read_text(encoding="utf-8")))
    out: dict[str, dict] = {}
    for f in sorted(IMPORTS.glob("*.toml")):
        for e in tomllib.loads(f.read_text(encoding="utf-8")).get("poem", []):
            if e.get("work_id") and e.get("copy") and e["work_id"] not in held:
                out.setdefault(e["work_id"], e)
    return out


def _sequence(w: dict) -> str:
    """The Wikidata item of the book a poem is part of (from pub_evidence), or ''."""
    m = re.match(r"wikidata:(Q\d+) P577 \(P361 of", w.get("pub_evidence", ""))
    return m.group(1) if m else ""
HEADER = ["work_id", "title", "first_line", "poet_slug", "chosen_for", "rank", "total", "historical", "present",
          "pageviews", "sitelinks", "anthologies", "first_published", "pub_evidence", "period", "regions",
          "region_evidence", "voices", "territory", "forms", "form_evidence", "wikidata", "enwiki", "override", "note"]

# Forms checkable from the title alone. A sonnet needs its 14 lines counted (at import).
TITLE_FORMS = [("ode", r"\bode\b"), ("elegy", r"\belegy\b")]


def title_forms(title: str) -> list[str]:
    return [f for f, rx in TITLE_FORMS if re.search(rx, title, re.I)]


def _voices(p: dict) -> list[str]:
    v = []
    if p.get("gender") == "female":
        v.append("women")
    tags = p.get("tags", "").split()
    if any(t.startswith("black:") for t in tags):
        v.append("black")
    if any(t.startswith("labouring-class") for t in tags):
        v.append("labouring-class")
    return v


def _int(v: str) -> int | None:
    v = (v or "").strip()
    return int(v) if v.lstrip("-").isdigit() else None


def territory(died: int | None, published: int | None, as_of: int, anonymous: bool = False) -> str:
    """'both', 'life70-only', 'us-only' or '' (public domain nowhere, or not known).

    life70: the author died more than 70 years before as_of (anonymous: the work is older than
    that). US: published more than 95 years before as_of (in 2026, 1930 or earlier).
    """
    us = published is not None and published <= as_of - 96
    life = (published is not None and published <= as_of - 71) if anonymous else (died is not None and died + 70 < as_of)
    return {(True, True): "both", (True, False): "life70-only", (False, True): "us-only"}.get((life, us), "")


def choose(n: int = 100, per_poet: int = 3, out: Path = OUT, present_reserve: int = 40, per_sequence: int = 2,
           require_located: bool = False, overrides: Path | None = None) -> list[dict]:
    book = tomllib.loads((ANTHOLOGY / "book.toml").read_text(encoding="utf-8"))
    periods, as_of = book.get("periods", []), int(book["as_of"])
    targets = tomllib.loads((CANON / "coverage-targets.toml").read_text(encoding="utf-8"))
    poets = {r["poet_slug"]: r for r in read_csv(CANON / "poets.csv")}
    works = {r["work_id"]: r for r in read_csv(CANON / "works.csv")}
    scores = [s for s in read_csv(CANON / "scores.csv") if s["work_id"] in works]
    old = {r["work_id"]: r for r in read_csv(out)} if out.exists() else {}
    excluded = {w for w, r in old.items() if r.get("override") == "exclude"}
    included = [w for w, r in old.items() if r.get("override") == "include" and w in works]
    ov = read_overrides(overrides if overrides is not None else (OVERRIDES if out == OUT else None))
    excluded |= ov["exclude"]
    included += [w for w in ov["include"] if w in works and w not in included and w not in excluded]
    marks = {**{w: "include" for w in ov["include"]}, **{w: "exclude" for w in ov["exclude"]}}
    loc = located()
    # imported poems are located too (their batch entry may predate work_id)
    from .importer import read_front_matter
    by_qid = {w["wikidata"]: k for k, w in works.items() if w.get("wikidata")}
    for f in (ANTHOLOGY / "poems").glob("*/*.txt"):
        m = read_front_matter(f)
        k = m.get("work_id") or by_qid.get(m.get("wikidata", ""))
        if k:
            e = loc.setdefault(k, {"copy": m.get("copy_text", "")})
            # the imported poem's year (perhaps set at import from its edition) is the one that holds
            if m.get("pub_evidence"):
                e = loc[k] = {**e, "published": m.get("published", ""), "pub_evidence": m["pub_evidence"]}
            e["imported"] = f"{f.parent.name}/{f.stem}"

    def info(wid: str) -> dict:
        w = works[wid]
        slug = w["poet_slug"]
        p = poets.get(slug, {})
        anon = slug == "anonymous"
        pub = _int(w.get("first_published", "")) if w.get("pub_evidence") else None
        e = loc.get(wid, {})
        if pub is None and e.get("pub_evidence") and str(e.get("published", "")).isdigit():
            pub = int(e["published"])  # from the located copy-text's edition (an upper bound)
        bound = None if pub is not None else printed_by(wid)
        return {"slug": slug, "title": w["title"], "published": pub, "bound": bound,
                "period": "anonymous" if anon else period_of(_int(p.get("born", "")), periods),
                "regions": ["anonymous and oral"] if anon else [x for x in p.get("regions", "").split(";") if x],
                "region_evidence": p.get("region_evidence", ""), "voices": _voices(p),
                "territory": territory(_int(p.get("died", "")), pub if pub is not None else (bound or (None,))[0],
                                       as_of, anon)}

    printed = {k: int(v["year"]) for k, v in tomllib.loads(
        (CANON / "signal-sources.toml").read_text(encoding="utf-8")).get("printed", {}).items()}

    def printed_by(wid: str) -> tuple[int, str] | None:
        """(year, index) of the earliest imprint among the anthologies that print the work."""
        return min(((printed[a], a) for a in works[wid].get("anthologies", "").split() if a in printed), default=None)

    # Wikidata items whose language checks as English (canon.wikidata_poems)
    english_items = {r["work"] for r in read_csv(SIGNALS / "wikidata-poems.csv")}
    by_id = {s["work_id"]: s for s in scores}

    def blocked(wid: str) -> str:
        """Why a work cannot be selected ('' if it can)."""
        w, i = works[wid], info(wid)
        if require_located and wid not in loc:
            return "no copy-text located"
        # a candidate run lets a work in whose year (and so territory) is to come from the
        # copy-text it is located in; the final run (require_located) does not
        open_year = i["published"] is None and not require_located
        if i["published"] is None and not w.get("anthologies", "").strip() and not open_year:
            return "no sourced first-publication year"
        if not i["territory"] and not open_year:
            return "not in the public domain in any territory"
        if w.get("book_kind") and not w.get("excerpt"):
            return f"a book ({w['book_kind']}); name an excerpt to make it a candidate"
        if not w.get("anthologies", "").strip() and not w.get("excerpt"):
            # known only from Wikidata: the located copy-text shows whether it is short enough to
            # print whole (Paradise Lost and Confessio Amantis are not), and who wrote it
            if w.get("wikidata") and w["wikidata"] not in english_items:
                return "known only from Wikidata, with no English-language basis (canon wikidata-poems)"
            e = loc.get(wid)
            if not e and require_located:
                return "known only from Wikidata: locate a copy-text to show its length"
            e = e or {}
            if e.get("lines") and int(e["lines"]) > MAX_WHOLE_LINES:
                return f"{e['lines']} lines: name an excerpt"
        return ""

    # a work sharing its Wikipedia article with an earlier one is the same poem
    article: dict[str, str] = {}
    for w in works.values():
        if w.get("enwiki"):
            article.setdefault(w["enwiki"], w["work_id"])
    dupes = {w["work_id"] for w in works.values() if w.get("enwiki") and article[w["enwiki"]] != w["work_id"]}
    # so is a work with the poet and opening of another (one item for the poem, one for its sequence
    # part): the imported one is kept, else the first
    from .canon import first_line_key

    opening: dict[tuple[str, str], str] = {}
    for w in sorted(works.values(), key=lambda w: "imported" not in loc.get(w["work_id"], {})):
        k = first_line_key(w.get("first_line", ""))[:30]
        if len(k) >= 12 and w["poet_slug"] != "anonymous":
            if opening.setdefault((w["poet_slug"], k), w["work_id"]) != w["work_id"]:
                dupes.add(w["work_id"])
    # ties (many works have no present-day signal) go to the poet indexed most often
    appearances: dict[str, int] = {}
    for w in works.values():
        appearances[w["poet_slug"]] = appearances.get(w["poet_slug"], 0) + len(w.get("anthologies", "").split())
    scores.sort(key=lambda s: (-float(s["total"]), -appearances.get(works[s["work_id"]]["poet_slug"], 0),
                               s["work_id"]))
    ranked = [s for s in scores if s["work_id"] not in excluded | dupes and not blocked(s["work_id"])]
    rank_of = {s["work_id"]: i + 1 for i, s in enumerate(ranked)}
    exempt = {s["work_id"] for s in ranked[: n // 4]}  # the cap never cuts these
    present = {s["work_id"] for s in ranked if float(s["present"]) > 0}
    chosen: dict[str, str] = {}
    per: dict[str, int] = {}
    per_seq: dict[str, int] = {}

    def take(wid: str, why: str) -> bool:
        if wid in chosen:
            return False
        slug = works[wid]["poet_slug"]
        seq = _sequence(works[wid])
        if why != "override":
            if per.get(slug, 0) >= per_poet and wid not in exempt and slug != "anonymous":
                return False
            if seq and per_seq.get(seq, 0) >= per_sequence:
                return False
        chosen[wid] = why
        per[slug] = per.get(slug, 0) + 1
        if seq:
            per_seq[seq] = per_seq.get(seq, 0) + 1
        return True

    def locate_note(wid: str) -> str:
        e = loc.get(wid)
        if not e:
            return "no copy-text located yet" + ("" if works[wid].get("anthologies", "").strip()
                                                 else " (known only from Wikidata: length unchecked)")
        return "imported as " + e["imported"] if e.get("imported") else ""

    def pending(wid: str) -> str:
        i = info(wid)
        if i["published"] is not None:
            return ""
        b = i["bound"]
        return "year to source at import" + (f" (printed by {b[0]}: {b[1]})" if b else "")

    for wid in included:
        take(wid, "override")

    unmet: list[str] = []

    def floor(cell: str, test, want_poets: int):
        """Best-scoring work of each of the best-scoring poets in the cell, until the floor is met."""
        have = {works[w]["poet_slug"] for w in chosen if test(info(w))}
        for s in ranked:
            if len(have) >= want_poets:
                return
            i = info(s["work_id"])
            if s["work_id"] in present and test(i) and i["slug"] not in have:
                if take(s["work_id"], f"floor:{cell}"):
                    have.add(i["slug"])
        if len(have) < want_poets:
            unmet.append(f"{cell}: {len(have)} of {want_poets} poets")

    for v, want in targets["voice"].items():
        floor(f"voice={v}", lambda i, v=v: v in i["voices"], want)
    for reg in targets["region"]["regions"]:
        floor(f"region={reg}", lambda i, reg=reg: reg in i["regions"], targets["region"]["min_poets"])
    for p in [p["title"] for p in periods] + ["anonymous"]:
        want = int(targets["period"]["min_share"] * n + 0.999)
        have = sum(1 for w in chosen if info(w)["period"] == p)
        for s in ranked:
            if have >= want:
                break
            if s["work_id"] in present and info(s["work_id"])["period"] == p and take(s["work_id"], f"floor:period={p}"):
                have += 1
        if have < want:
            unmet.append(f"period={p}: {have} of {want} works")
    reserved = 0
    for s in sorted((s for s in ranked if s["work_id"] in present), key=lambda s: -float(s["present"])):
        if reserved >= present_reserve or len(chosen) >= n:
            break
        if take(s["work_id"], "present"):
            reserved += 1
    for s in ranked:
        if len(chosen) >= n:
            break
        take(s["work_id"], "score")

    rows = []
    for wid, why in chosen.items():
        s, i, w = by_id.get(wid, {}), info(wid), works[wid]
        forms = old.get(wid, {}).get("forms") or w.get("forms") or " ".join(title_forms(i["title"]))
        rows.append({"work_id": wid, "title": i["title"], "first_line": w["first_line"],
                     "poet_slug": i["slug"], "chosen_for": why,
                     "rank": rank_of.get(wid, ""), "total": s.get("total", ""), "historical": s.get("historical", ""),
                     "present": s.get("present", ""), "pageviews": s.get("pageviews", ""),
                     "sitelinks": s.get("sitelinks", ""), "anthologies": s.get("anthologies", ""),
                     "first_published": w.get("first_published", ""), "pub_evidence": w.get("pub_evidence", ""),
                     "period": i["period"], "regions": ";".join(i["regions"]),
                     "region_evidence": i["region_evidence"], "voices": " ".join(i["voices"]),
                     "territory": i["territory"], "forms": forms,
                     "form_evidence": old.get(wid, {}).get("form_evidence") or ("title" if title_forms(i["title"]) else ""),
                     "wikidata": w.get("wikidata", ""), "enwiki": w.get("enwiki", ""),
                     "override": marks.get(wid) or old.get(wid, {}).get("override", ""),
                     "note": blocked(wid) if why == "override" else (pending(wid) or locate_note(wid))})
    for wid in sorted(excluded):
        if wid in works and wid not in chosen:
            i = info(wid)
            rows.append({"work_id": wid, "title": i["title"], "poet_slug": i["slug"], "chosen_for": "excluded",
                         "override": "exclude"})
    rows.sort(key=lambda r: (r["chosen_for"] == "excluded", int(r.get("rank") or 10**6)))
    write_csv(out, HEADER, rows)
    write_unmet(unmet, out.with_name(out.stem + "-unmet.txt"))
    return rows


def read_overrides(path: Path | None) -> dict:
    """include (ordered list) and exclude (set) from an overrides TOML; ``extends`` names a selection
    CSV whose chosen works are all included, before the file's own includes."""
    if path is None or not path.exists():
        return {"include": [], "exclude": set()}
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    include: list[str] = []
    if data.get("extends"):
        base = Path(data["extends"]) if Path(data["extends"]).is_absolute() else CANON.parent / data["extends"]
        include += [r["work_id"] for r in read_csv(base) if r.get("chosen_for") != "excluded"]
    include += [x["work"] for x in data.get("include", []) if x["work"] not in include]
    return {"include": include, "exclude": {x["work"] for x in data.get("exclude", [])}}


def write_unmet(unmet: list[str], path: Path) -> None:
    text = "Coverage floors left unmet by the last `ebook canon choose` (no qualifying work with a\n" \
           "present-day signal, a sourced first-publication year and a public-domain territory).\n\n"
    path.write_text(text + "".join(f"- {u}\n" for u in unmet) if unmet else text + "(none)\n", encoding="utf-8",
                    newline="\n")


def summary(path: Path = OUT) -> dict:
    return coverage(str(path))
