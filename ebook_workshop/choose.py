"""Choose a tier from scores and coverage floors (expansion plan WP11). Advice for a person.

``ebook canon choose`` writes ``canon/core-selection.csv``: one row per chosen work with the
signals behind it (scores, pageviews, sitelinks, anthologies) and the reason it was chosen:

- ``floor:<cell>``  picked to meet a coverage floor (voice, region, period), best score in that cell;
- ``score``         picked by combined score once the floors are met.

At most ``per_poet`` works per poet keeps the selection broad. The owner overrides by setting
``override`` to ``include`` or ``exclude`` on a row (or adding a row); overrides are kept when
the file is regenerated. Works whose copy-text cannot reach level 2 are dropped at import, and
the report says so.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

from .canon import CANON, coverage, period_of, read_csv, write_csv
from .importer import ANTHOLOGY

OUT = CANON / "core-selection.csv"
HEADER = ["work_id", "title", "first_line", "poet_slug", "chosen_for", "rank", "total", "historical", "present", "pageviews",
          "sitelinks", "anthologies", "period", "regions", "voices", "territory", "forms", "form_evidence", "override"]

# A form named in the work's title (the title as the index prints it). Evidence is recorded;
# line counts (14 lines: sonnet) are added at import, and a person may correct any of it.
TITLE_FORMS = [("sonnet", r"\bsonnets?\b"), ("ode", r"\bode\b"), ("elegy", r"\belegy\b|\belegiac\b"),
               ("ballad", r"\bballad\b"), ("song", r"\bsong\b"), ("hymn", r"\bhymn\b"),
               ("epigram", r"\bepigram\b|\bepitaph\b"), ("dirge", r"\bdirge\b")]


def title_forms(title: str) -> list[str]:
    import re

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


def choose(n: int = 100, per_poet: int = 3, out: Path = OUT) -> list[dict]:
    book = tomllib.loads((ANTHOLOGY / "book.toml").read_text(encoding="utf-8"))
    periods, as_of = book.get("periods", []), int(book["as_of"])
    targets = tomllib.loads((CANON / "coverage-targets.toml").read_text(encoding="utf-8"))
    poets = {r["poet_slug"]: r for r in read_csv(CANON / "poets.csv")}
    works = {r["work_id"]: r for r in read_csv(CANON / "works.csv")}
    scores = [s for s in read_csv(CANON / "scores.csv") if s["work_id"] in works]
    old = {r["work_id"]: r for r in read_csv(out)} if out.exists() else {}
    excluded = {w for w, r in old.items() if r.get("override") == "exclude"}

    def info(wid: str) -> dict:
        w = works[wid]
        slug = w["poet_slug"]
        p = poets.get(slug, {})
        born = int(p["born"]) if p.get("born", "").lstrip("-").isdigit() else None
        died = int(p["died"]) if p.get("died", "").lstrip("-").isdigit() else None
        if slug == "anonymous":
            territory = "both"
        elif died is None:
            territory = "unknown"
        else:
            territory = "both" if died + 70 < as_of else "us-only"
        return {"slug": slug, "title": w["title"], "period": "anonymous" if slug == "anonymous" else period_of(born, periods),
                "regions": ["anonymous and oral"] if slug == "anonymous" else [x for x in p.get("regions", "").split(";") if x],
                "voices": _voices(p), "territory": territory}

    # ties (many works have no present-day signal) go to the poet indexed most often
    appearances: dict[str, int] = {}
    for w in works.values():
        appearances[w["poet_slug"]] = appearances.get(w["poet_slug"], 0) + len(w.get("anthologies", "").split())
    article: dict[str, str] = {}
    for w in works.values():
        if w.get("enwiki"):
            article.setdefault(w["enwiki"], w["work_id"])
    dupes = {w["work_id"] for w in works.values() if w.get("enwiki") and article[w["enwiki"]] != w["work_id"]}
    scores.sort(key=lambda s: (-float(s["total"]), -appearances.get(works[s["work_id"]]["poet_slug"], 0),
                               s["work_id"]))
    ranked = [s for s in scores if s["work_id"] not in excluded | dupes
              and info(s["work_id"])["territory"] != "unknown"]
    rank_of = {s["work_id"]: i + 1 for i, s in enumerate(scores)}
    chosen: dict[str, str] = {}
    per: dict[str, int] = {}

    def take(wid: str, why: str) -> bool:
        if wid in chosen:
            return False
        slug = works[wid]["poet_slug"]
        if per.get(slug, 0) >= per_poet and why == "score":
            return False
        chosen[wid] = why
        per[slug] = per.get(slug, 0) + 1
        return True

    for wid, r in old.items():
        if r.get("override") == "include" and wid in works:
            take(wid, "override")

    def floor(cell: str, test, want_poets: int):
        """Best-scoring work of each of the best-scoring poets in the cell, until the floor is met."""
        have = {works[w]["poet_slug"] for w in chosen if test(info(w))}
        for s in ranked:
            if len(have) >= want_poets:
                return
            i = info(s["work_id"])
            if test(i) and i["slug"] not in have:
                take(s["work_id"], f"floor:{cell}")
                have.add(i["slug"])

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
            if info(s["work_id"])["period"] == p and per.get(works[s["work_id"]]["poet_slug"], 0) < per_poet:
                if take(s["work_id"], f"floor:period={p}"):
                    have += 1
    for s in ranked:
        if len(chosen) >= n:
            break
        take(s["work_id"], "score")

    by_id = {s["work_id"]: s for s in scores}
    rows = []
    for wid, why in chosen.items():
        s, i = by_id.get(wid, {}), info(wid)
        rows.append({"work_id": wid, "title": i["title"], "first_line": works[wid]["first_line"],
                     "poet_slug": i["slug"], "chosen_for": why,
                     "rank": rank_of.get(wid, ""), "total": s.get("total", ""), "historical": s.get("historical", ""),
                     "present": s.get("present", ""), "pageviews": s.get("pageviews", ""),
                     "sitelinks": s.get("sitelinks", ""), "anthologies": s.get("anthologies", ""),
                     "period": i["period"], "regions": ";".join(i["regions"]), "voices": " ".join(i["voices"]),
                     "territory": i["territory"],
                     "forms": old.get(wid, {}).get("forms") or works[wid].get("forms") or " ".join(title_forms(i["title"])),
                     "form_evidence": old.get(wid, {}).get("form_evidence") or ("title" if title_forms(i["title"]) else ""),
                     "override": old.get(wid, {}).get("override", "")})
    for wid in excluded:
        if wid in works and wid not in chosen:
            i = info(wid)
            rows.append({"work_id": wid, "title": i["title"], "poet_slug": i["slug"], "chosen_for": "excluded",
                         "override": "exclude"})
    rows.sort(key=lambda r: (r["chosen_for"] == "excluded", int(r["rank"] or 10**6)))
    write_csv(out, HEADER, rows)
    return rows


def summary(path: Path = OUT) -> dict:
    return coverage(str(path))
