"""Generate ``docs/essays-report.md`` from the essays data (plan EW8).

Everything counted here is read from ``essays/canon/longlist.csv``, ``selection.csv``,
``choices.toml`` and the imported works, so the report cannot drift from the data. The
interpretations section lists, in fixed text, each place the plan left a call open and how it was
made; those calls are also visible in the data they describe (locators, evidence lines).
"""

from __future__ import annotations

import json
import tomllib
from collections import Counter
from pathlib import Path

from . import essay_canon as C
from . import essays
from .fetch import REPO

REPORT = REPO / "docs" / "essays-report.md"

INTERPRETATIONS = [
    ("Strand", "Strand records a work's standing in its own tradition, named in `lineage_of`, and not its "
     "distance from the West; region records where it comes from, and the region floor does the promoting. "
     "Lineage: the work is a foundation of a tradition that is mainstream in a major present-day society. "
     "Branch: the work argues a position its tradition set aside, defeated or never took up; a work that "
     "merely fell out of fashion is lineage in its tradition. The work is tagged, not the author; a work "
     "central in one tradition and marginal in another is tagged where it had its main effect, with both "
     "traditions recorded. Only branch has a floor (30); lineage has no ceiling (planning session, 2026-12-07)."),
    ("Traditions", "`lineage_of` tags come from a fixed list of traditions (coverage-targets.toml "
     "[traditions]); a work counts under its first tag. No tradition has more than eight works, and each "
     "living tradition has at least one lineage work. Works that answer each other ship together or not at "
     "all (choices.toml [[pair]])."),
    ("Level 1 sources", "Project Gutenberg texts count as level 1 (proofread by Distributed Proofreaders "
     "or a named producer); Standard Ebooks counts as level 1; a Wikisource page counts only when it is transcluded from a "
     "scan and its pages are proofread or validated (quality 3 or 4), which the importer checks; "
     "Wikisource pages without scans were treated as no source. Plan E4."),
    ("US clearance of English originals", "A work first published before 1931 is taken to be US public "
     "domain; the year is machine-checked against a line of the source (title page, imprint, copyright "
     "line, colophon or dateline) or a Wikidata item."),
    ("\"By YEAR\" dates", "Where only a later edition's title-page or copyright year is available, the "
     "year is recorded as an upper bound (`exact = false`) and the book prints \"published by YEAR\". "
     "For ancient and early works with no printed date in the source, the author's Wikidata death year "
     "is used as the bound and the book prints \"written by YEAR\"."),
    ("Translation dates from the translator's death", "Where a translation's copy-text edition prints no "
     "date, the translator's Wikidata death year bounds it (`basis = \"translator-death\"`); a bound "
     "before 1931 clears the US gate. The fact line prints \"in print by YEAR\"."),
    ("Anonymous early translations", "An early printing that names no translator is allowed when the "
     "printing itself carries a dated line (Erasmus 1533; Tolstoy's Letter to a Hindu, 1909). The "
     "translator is listed as anonymous."),
    ("Authors who translated themselves", "Gandhi's Hind Swaraj is his own English translation (1910, "
     "printed 1922 in the copy-text); he is recorded as his own translator, with the original "
     "language Gujarati."),
    ("Short works", "Works under the 1,500-word target are allowed when they are whole (Bacon's essays, "
     "Lincoln's Second Inaugural, Spectator papers); E8's range is a target, the 20,000-word cap is hard."),
    ("Editorial notes", "Notes added by a later editor are dropped with their references "
     "(`normalize = {drop_refs = true}`); the author's own notes are kept."),
    ("Titles", "A work's printed title is its source heading unless the locator gives one; a given title "
     "comes from the longlist lead and is recorded as editorial in the work's front matter."),
    ("Region", "Region is where the author's tradition originates, read geographically: Augustine "
     "(Roman North Africa, Latin) is tagged europe with the Latin tradition; Zitkala-Ša and the other "
     "Indigenous and African American writers are tagged north america, so they do not count toward the "
     "outside-Europe-and-North-America floor. That floor counts distinct authors, not works, and no "
     "author in those regions has more than two works (`count = \"authors\"` and "
     "`max_works_per_author` in coverage-targets.toml)."),
    ("Additions", "Leads with no source were replaced, where possible, by another whole work by the same "
     "author or in the same tradition, recorded as `addition:` in the lead field."),
    ("Not pursued", "A lead whose author already had three located works (E9's cap), or whose sibling "
     "lead was located, was recorded as not-pursued rather than searched further."),
    ("Joint authors and translators", "A work has one author who owns its folder and an optional list of "
     "coauthors (`coauthors = [...]` in the locator, `coauthors:` in the front matter), and one or "
     "several translators (`translator` as a slug or a list). Each person needs an authors/ file and a "
     "Wikidata item. The author-death bound uses the latest death among the authors, the translator-death "
     "bound the latest among the translators; the per-author cap counts a joint work for each author; a "
     "work is by a woman if any author is; the translators page lists a work under each translator. "
     "Names are joined \"A and B\" or \"A, B and C\"."),
    ("Display titles", "A title taken from a source heading is cleaned by a fixed rule: markup, footnote "
     "marks and trailing full stops are dropped; a heading wholly in capitals is set in title case (small "
     "words lowercase except first and last, Roman numerals kept, letters after an apostrophe lowercase, "
     "hyphenated parts capitalised); a mixed-case heading is left as printed. A heading that is only a "
     "division number (\"CHAPTER XVII.\") takes the short heading that follows it, if any. The raw "
     "heading stays in the provenance record."),
    ("Catalogue evidence", "A year may be read from a line of a library or museum catalogue record "
     "(`source = \"url:https://...\"`); the page is fetched through the cache, tags are stripped, and the "
     "line must contain the year. Such a record is evidence for the year only; the sources page quotes "
     "it as \"catalogue record\"."),
    ("Signals", "The \"Writing\" test (§3.1) is checked from data where a signal exists: a Standard Ebooks "
     "edition, or a listing in the contents page of one of five public-domain essay anthologies indexed "
     "under essays/canon/signals/. Wikipedia sitelink counts for works' own articles were not collected "
     "(most essays have no article of their own). A work with no signal was kept on the plan's lead alone."),
    ("Notes numbered per chapter", "Where a copy-text restarts its note numbers in each chapter (The "
     "Prince XV-XVIII), the normalizer gives notes and references one running number; the notes' text is "
     "unchanged. Excerpts with unique note labels are untouched."),
    ("Headings without a title element", "A Standard Ebooks heading made only of a label and an ordinal "
     "(\"The Crisis I\") is taken as the source heading."),
    ("Pinned Wikidata items", "People the name search could not match reliably were pinned to Wikidata "
     "items chosen by description and dates from Wikidata search results (essays/canon/people.csv, qid "
     "column; the count is in the summary)."),
    ("People with no Wikidata item", "A translator with no Wikidata item (Alfred B. Kuttner, Mohammad "
     "Jamil-ur-Rehman) is allowed when the translation is dated by its own printing rather than by the "
     "translator's death; their authors/ file carries the name as printed and no other facts."),
    ("Identity of a later printing", "Where a catalogue record dates an earlier printing of the same "
     "translation than the copy-text (Pascal, Trotter), the two were taken to be one text only after "
     "the record's own scan matched the copy-text's opening; the record is evidence for the year only."),
    ("Writers in English from outside Europe and North America", "Ku Hung-ming, Wu Ting-fang, Sun Yat-sen, "
     "Nitobe, Okakura, Iqbal, Rihani, Ambedkar, Roy, Plaatje, J. J. Thomas and Nabuco wrote these works in "
     "English; they are recorded with language en and no translator, and count as not translated."),
    ("Owner's region list", "Searches for the owner's list (the Arabic and Persian classical tradition, "
     "the modern Muslim world, Africa, South Asia beyond Gandhi and Tagore, 20th-century China and Latin "
     "America, at most three 20th-century works from each of the last two) are recorded as additions; "
     "leads with no level 1 text are grouped in one no-source entry per region with what was searched."),
    ("Short pieces", "Pieces under 1,000 words that are whole (Mozi's Love One Another, the Fire Sermon, Liang's "
     "Liberty, Nabuco's address) are kept but not counted as essays: the book has 100 essays plus these, and "
     "each counts as half a work toward the coverage floors and ceilings (choices.toml `[[short]]`)."),
    ("Page furniture in older editions", "The normalizer drops page marks with a full stop (\"[Page 9.]\"), "
     "folio sidenotes inside a line or across two (\"[Sidenote: Fol. 291.]\"), and, with `drop_refs`, an "
     "edition's four-digit note references; Gutenberg's `=bold=` run-in headings are set in italic. A "
     "translator's bracketed marginal summaries (Sachau's Al-Biruni) are dropped only where the locator says "
     "`drop_summaries = true`, and the word-count check then leaves them out of the source count too."),
    ("Repeated evidence lines", "Where the year's line recurs on a page (an author page listing several "
     "works of one year), `occurrence` names which match is the evidence, as for copy-text anchors."),
    ("EPUBCheck","Run with EPUBCHECK_JAR set to the installed jar (registry path "
     "C:\\Users\\owner\\AppData\\Local\\Programs\\epubcheck\\epubcheck-5.4.0\\epubcheck.jar)."),
]


def _table(header: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return out


def year_basis(w: essays.Work) -> str:
    """"exact", or what the date is a bound on, read from the work's front matter."""
    if w.get("published_exact", "yes") == "no":
        return "bound: author death" if "author's death" in w.get("pub_evidence", "") else "bound: edition"
    if w.get("translation_exact") == "no":
        return "bound: translator death" if "translator's death" in w.get("translation_evidence", "") else "bound: edition"
    return "exact"


def witness_text(witnesses: list[dict]) -> str:
    """"none", or how many witnesses were collated and the differences found (provenance record)."""
    if not witnesses:
        return "none"
    done = [x for x in witnesses if "differences" in x]
    text = f"{len(done)} collated, {sum(x['differences'] for x in done)} differences"
    failed = sum(1 for x in witnesses if "error" in x)
    return text + (f"; {failed} failed" if failed else "")


def _people(slugs: str, names: dict[str, str]) -> str:
    parts = [names.get(x.strip(), x.strip()) for x in slugs.split(",") if x.strip()]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1] if parts else ""


def build_report() -> str:
    rows = C.read_csv(C.LONGLIST)
    sel = C.read_csv(C.SELECTION) if C.SELECTION.exists() else []
    choices = tomllib.loads(C.CHOICES.read_text(encoding="utf-8")) if C.CHOICES.exists() else {}
    drops = {d["id"]: d["reason"] for d in choices.get("drop", [])}
    names = {r["slug"]: r["name"] for r in C.read_csv(C.PEOPLE)}
    titles = {}
    levels = {}
    basis = {}
    witness = {}
    for p in sorted((essays.ESSAYS / "works").glob("*/*.txt")) if (essays.ESSAYS / "works").exists() else []:
        w = essays.load_work(p)
        titles[f"{w.author}/{w.slug}"] = w.title
        rel = p.relative_to(essays.ESSAYS / "works").with_suffix(".json")
        prov = json.loads((essays.ESSAYS / "provenance" / rel).read_text(encoding="utf-8"))
        levels[f"{w.author}/{w.slug}"] = prov["level"]
        basis[f"{w.author}/{w.slug}"] = year_basis(w)
        witness[f"{w.author}/{w.slug}"] = witness_text(prov.get("witnesses", []))

    words = sum(int(r["words"]) for r in sel)
    status = Counter(r["status"] for r in rows)
    L = ["# Essays book: report", "",
         "Generated by `python -m ebook_workshop essays report` from `essays/canon/` and `essays/works/`. "
         "Do not edit by hand.", "",
         "## Summary", ""]
    n_short = len(C.short_pieces())
    L += [f"- Short pieces: {n_short}, kept in the book but not counted as essays; they count as "
          f"{C.SHORT_WEIGHT} of a work toward the floors and ceilings (marked * below)."] if n_short else []
    L += [f"- Shipped: {len(sel)} works by {len({r['author'] for r in sel})} authors, {words:,} words "
          f"(target {C.BOOK_WORDS[0]:,} to {C.BOOK_WORDS[1]:,}).",
          f"- Levels: " + ", ".join(f"level {k}: {v}" for k, v in sorted(Counter(levels.values()).items())) + ".",
          f"- Longlist: {len(rows)} leads and additions: " + ", ".join(f"{n} {s}" for s, n in sorted(status.items())) + ".",
          f"- Located but not chosen: {len(drops)} (reasons below).",
          f"- People pinned to a Wikidata item by hand: {sum(1 for r in C.read_csv(C.PEOPLE) if r.get('qid'))}.", ""]

    L += ["## Coverage against the floors", ""]
    short = C.short_pieces()
    cov = C.coverage(sel, set(short))
    spec = C._targets()
    label = lambda n: n + (" (distinct authors)" if spec[n].get("count") == "authors" else "")
    L += _table(["Axis", "Count", "Floor", "Ceiling", "Met"],
                [[label(n), c, "" if lo is None else lo, "" if hi is None else hi,
                  "yes" if (lo is None or c >= lo) and (hi is None or c <= hi) else "**no**"] for n, c, lo, hi in cov])
    per = Counter(a for r in sel for a in C.row_authors(r))
    L += ["", f"Authors: {len(per)} (floor {C.MIN_AUTHORS}); most works by one author: {max(per.values()) if per else 0} "
          f"(cap {C.MAX_PER_AUTHOR}).", ""]
    unmet = C.check_selection(sel) if sel else []
    if unmet:
        L += ["Unmet:", ""] + [f"- {p}" for p in unmet] + [""]

    L += ["### Outside Europe and North America, by region", ""]
    outside = [r for r in sel if r["region"] not in ("europe", "north america")]
    by_region = {}
    for r in outside:
        by_region.setdefault(r["region"], []).append(r)
    L += _table(["Region", "Authors", "Works", "Who"],
                [[reg, len({r["author"] for r in rs}), len(rs),
                  ", ".join(sorted({names.get(r["author"], r["author"]) for r in rs}))]
                 for reg, rs in sorted(by_region.items(), key=lambda kv: (-len(kv[1]), kv[0]))])
    L += [""]

    L += ["### Traditions", ""]
    tspec = C.traditions_spec()
    tc = C.tradition_counts(sel, set(short))
    living = set(tspec.get("living", []))
    L += _table(["Tradition", "Works", "Lineage", "Branch", "Living", "Who"],
                [[t, tc.get(t, {}).get("works", 0), tc.get(t, {}).get("lineage", 0), tc.get(t, {}).get("branch", 0),
                  "yes" if t in living else "",
                  ", ".join(sorted({names.get(r["author"], r["author"]) for r in sel if C.tradition_tags(r)[:1] == [t]}))]
                 for t in tspec.get("list", [])])
    L += ["", f"Cap: {tspec.get('max_works')} works per tradition. Pairs kept together: "
          + "; ".join(" and ".join(titles.get(i, i) for i in p["ids"]) for p in C.pairs()) + ".", ""]

    L += ["### Strand by region", ""]
    regions = sorted({r["region"] for r in sel}, key=lambda g: (g not in ("europe", "north america"), g))
    w = lambda r: C.SHORT_WEIGHT if r["id"] in short else 1
    num = lambda x: int(x) if x == int(x) else x
    cells = {(g, st): num(sum(w(r) for r in sel if r["region"] == g and r["strand"] == st))
             for g in regions for st in ("lineage", "branch")}
    L += _table(["Region", "Lineage", "Branch", "Traditions (lineage_of)"],
                [[g, cells[g, "lineage"], cells[g, "branch"],
                  ", ".join(sorted({t.strip() for r in sel if r["region"] == g for t in r["lineage_of"].split(",") if t.strip()}))]
                 for g in regions])
    L += ["", "Counts are weighted (a short piece counts half). Close calls, decided by the test and open to review:", ""]
    calls = {c["id"]: c["reason"] for c in choices.get("strand_call", [])}
    by_id = {r["id"]: r for r in rows}
    L += _table(["Work", "In book", "Strand", "lineage_of", "Call"],
                [[titles.get(i, i), "yes" if i in {r["id"] for r in sel} else "", by_id.get(i, {}).get("strand", ""),
                  by_id.get(i, {}).get("lineage_of", ""), why] for i, why in calls.items()])
    L += [""]

    L += ["## What shipped", ""]
    L += _table(["#", "Work", "Author", "Year", "Year basis", "Strand", "lineage_of", "Words", "Level", "Witness", "Translator", "Signals"],
                [[i, titles.get(r["id"], r["id"]) + (" *" if r["id"] in short else ""), _people(", ".join(C.row_authors(r)), names), r["published"],
                  basis.get(r["id"], ""), r["strand"], r["lineage_of"], r["words"], levels.get(r["id"], ""), witness.get(r["id"], ""),
                  _people(r["translator"], names), r["signals"]]
                 for i, r in enumerate(sel, 1)])
    L += [""]

    L += ["## Located but not chosen", ""]
    L += _table(["Work", "Words", "Reason"],
                [[d, next((r["words"] for r in rows if r["id"] == d), ""), why] for d, why in drops.items()])
    L += [""]

    L += ["## Leads that did not reach the pool", ""]
    for st in ("no-source", "fails-rights", "over-length", "not-standalone", "not-prose", "not-pursued", "error"):
        group = [r for r in rows if r["status"] == st]
        if not group:
            continue
        L += [f"### {st} ({len(group)})", ""]
        L += [f"- `{r['id']}`: {r['reason']}" for r in group] + [""]

    L += ["## Rules interpreted", "",
          "Each place the plan left a call open, and the call made. No rule in plan §9 was bent: where a "
          "rule blocked a work, the work was dropped and the reason recorded above.", ""]
    L += [f"- **{k}.** {v}" for k, v in INTERPRETATIONS] + [""]

    L += ["## Gaps hunted", "",
          "Plan §4 \"Gaps to hunt\": what the catalog searches found is recorded in the longlist reasons "
          "above (searches in `pg_catalog.csv` and the Standard Ebooks catalog). Additions that came from "
          "the hunt are the rows whose lead starts with `addition:`.", ""]
    adds = [r for r in rows if r["lead"].startswith("addition:")]
    L += [f"- `{r['id']}` ({r['status']}): {r['lead'][len('addition:'):].strip()}" for r in adds] + [""]
    return "\n".join(L)


def write_report() -> Path:
    REPORT.write_text(build_report(), encoding="utf-8", newline="\n")
    return REPORT
