"""Adjudications for substantive witness differences (expansion plan §3.4).

``ebook adjudicate draft`` writes, into each poem's provenance file, one drafted adjudication per
open substantive difference: which reading the draft proposes, a category, the evidence for it,
and the scan page that holds the copy-text line. Drafts are never accepted here: a person reads
them and runs ``ebook adjudicate accept``, which records who accepted and when, re-collates
offline and recomputes the level (and the core / core-pending tier).

Categories, decided mechanically from the collation results only:

- ``supported``: another independent witness reads exactly as the copy-text on that line, so
  the difference is this witness's own reading. Copy-text stands. **Accepted by rule.**
- ``spelling``: the same word spelled differently: the words agree once vowels, doubled
  letters, a final "e" and s/z are set aside ("som"/"some", "chaunt"/"chant", "wisard"/
  "wizard"). A different consonant is a different form, not a spelling: "shall"/"shalt",
  "hath"/"has" are ``variant``. Copy-text stands. **Accepted by rule.**
- ``check-scan``: every independent witness reads otherwise at this point. Possibly a
  transcription error in the copy-text, possibly an edition variant. No proposal: a person
  compares the scan page; if it is an error, the fix is an emendation with scan evidence.
- ``version``: the witness differs in more than a quarter of the poem's lines. It prints
  another version; the choice of version (and so of copy-text) is the owner's.
- ``variant``: anything else: one witness, one reading. Proposed: copy-text stands, citing
  its edition.

Rule acceptance (owner, 2026-12, through the planning session): ``supported`` and ``spelling``
drafts are accepted when drafted, recorded as ``accepted_by: "rule"`` with the rule's name and
the date. ``variant``, ``check-scan`` and ``version`` wait for the owner.

The tool writes no poem text: readings are copied from the collation, scan URLs from the
copy-text excerpt's own page markers.
"""

from __future__ import annotations

import datetime as dt
import difflib
import json
import re
import tomllib
import urllib.parse
from html import unescape
from pathlib import Path

from . import collate as C
from .extract import ws_lines_with_offsets
from .fetch import REPO
from .importer import ANTHOLOGY, Paths, compute_level, read_front_matter, rederive
from .normalize import normalize, word_chars

DRAFTER = "Claude (agent draft)"
RULES = {"supported": "independent-witness-agrees", "spelling": "same-word-spelling"}  # accepted by rule
REVIEW = REPO / "canon" / "adjudications-review.md"
RUNGS = REPO / "canon" / "copy-text-rungs.toml"  # plan §3.4 rule 1: each poem's copy-text rung
SCAN_CHECKS = REPO / "canon" / "scan-checks.toml"  # plan §3.4 rule 4: check-scan rows sorted against the scan
COPY_STANDS = "copy-text-stands"  # plan §3.4 rule 2
RUNG_ORDER = "abcde"


def rung_entry(poem: str, prov: dict) -> dict | None:
    """The poem's recorded rung if it is for the current copy-text and the highest rung was searched
    (rule 2 applies only then)."""
    if not RUNGS.exists():
        return None
    e = tomllib.loads(RUNGS.read_text(encoding="utf-8")).get("poem", {}).get(poem)
    if not e or e.get("source") != prov["copy_text"].get("source") or e.get("rung") not in RUNG_ORDER:
        return None
    return e if e.get("highest_available") else None


def scan_checks(poem: str) -> dict[str, dict]:
    """Sorted check-scan rows for a poem, keyed by "<copy line>:<copy words>"."""
    if not SCAN_CHECKS.exists():
        return {}
    rows = tomllib.loads(SCAN_CHECKS.read_text(encoding="utf-8")).get("check", [])
    return {f"{r['line']}:{r['copy']}": r for r in rows if r["poem"] == poem}


def _letters(s: str) -> str:
    return word_chars(s).casefold().replace(" ", "")


# Short grammatical words that differ from each other by a vowel or a final e: "the"/"thy",
# "his"/"has", "on"/"one" are different words, never spellings of one another.
FORMS = frozenset("""a an and are art as be been did do does doth dost had has hast hath he her here
hers his i in is it me mine my no nor not now o of oh on one or our so than that the thee their them
then there these they thine this those thou thus thy to too two was wast we were where wert ye yet
you your""".split())


def _parts(word: str) -> tuple[str, list[str]]:
    """(consonants, vowel groups): the consonant skeleton (doubled letters collapsed, z as s, w
    after a vowel and y after the first letter counted as vowels) and the vowels before, between and
    after its letters."""
    w = _letters(word).replace("æ", "ae").replace("œ", "oe").replace("z", "s")
    w = re.sub(r"(?<=[aeiouy])w", "u", w)
    w = re.sub(r"(?<=.)y", "i", w)
    w = re.sub(r"([^aeiou])\1+", r"\1", w)
    groups = re.split(r"[^aeiou]", w)
    return re.sub(r"[aeiou]", "", w), groups


def _same_vowels(x: str, y: str) -> bool:
    """One vowel group is a spelling of the other: equal, one adds letters to the other
    ("chaunt"/"chant", "som"/"some", "lov'd"/"loved"), or the same letters reordered
    ("Langour"/"Languor"). A different vowel ("sing"/"sang", "the"/"thy") is a different form."""
    if x == y or not x or not y:
        return True
    short, long_ = sorted((x, y), key=len)
    it = iter(long_)
    return all(c in it for c in short) or sorted(x) == sorted(y)


def _spelling_only(a: str, b: str) -> bool:
    """Same words, spelled differently ('som'/'some'); not other forms ('shall'/'shalt',
    'sing'/'sang', 'the'/'thy')."""
    wa, wb = a.split(), b.split()
    if not wa or len(wa) != len(wb):
        return False
    for x, y in zip(wa, wb):
        lx, ly = _letters(x), _letters(y)
        if lx == ly:
            continue
        if not lx or not ly or lx[0] != ly[0] or (lx in FORMS and ly in FORMS):
            return False
        (cx, gx), (cy, gy) = _parts(x), _parts(y)
        if not cx or cx != cy or not all(_same_vowels(p, q) for p, q in zip(gx, gy)):
            return False
    return True


def scan_page(prov: dict, copy_text_line: str) -> str:
    """URL of the Wikisource scan page holding a copy-text line ('' if not scan-backed)."""
    ct = prov["copy_text"]
    if ct["format"] != "ws-html" or not copy_text_line:
        return ct.get("page_url", "")
    html = (REPO / ct["excerpt"]).read_bytes().decode("utf-8")
    want = _letters(copy_text_line)[:40]
    marks = [(m.start(), unescape(n.group(1))) for m in re.finditer(r"<span[^>]*data-page-name[^>]*>", html)
             if (n := re.search(r'data-page-name="(Page:[^"]+)"', m.group()))]
    for text, start, _ in ws_lines_with_offsets(html):
        if want and _letters(text).startswith(want[: max(10, len(want) // 2)]):
            before = [name for pos, name in marks if pos <= start]
            if before:
                return "https://en.wikisource.org/wiki/" + urllib.parse.quote(before[-1].replace(" ", "_"))
            break
    return ct.get("page_url", "")


def draft_poem(poem_path: Path, today: str | None = None) -> list[dict]:
    """Add drafted adjudications for every open difference of one poem. Returns the new drafts."""
    today = today or dt.date.today().isoformat()
    paths = Paths(poem_path.parent.name, poem_path.stem)
    prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
    # a re-draft replaces earlier unaccepted agent drafts; accepted ones and a person's stay
    prov["adjudications"] = [a for a in prov.get("adjudications", [])
                             if a.get("accepted") or a.get("drafted_by") != DRAFTER]
    for w in prov["witnesses"]:
        for d in w["substantive"]:
            if d["status"] == "drafted":
                d["status"] = "open"
    have = {(a["witness"], a["difference"]) for a in prov["adjudications"]}
    indep = [w for w in prov["witnesses"] if w.get("independent")]
    keys_by_witness = {w["locator"]: {d["key"] for d in w["substantive"]} for w in indep}
    # copy-text lines on which a witness differs at all (a witness agrees on a line only if it
    # has no difference there)
    lines_by_witness = {w["locator"]: {d["copy_line"] for d in w["substantive"]} for w in indep}
    n_lines = max(1, prov["witnesses"][0]["lines"][0] if prov["witnesses"] else 1)
    ct = prov["copy_text"]
    poem = f"{poem_path.parent.name}/{poem_path.stem}"
    rung = rung_entry(poem, prov)
    checks = scan_checks(poem)
    new = []
    for w in prov["witnesses"]:
        open_diffs = [d for d in w["substantive"] if d["status"] == "open"]
        if not open_diffs:
            continue
        # another version: many lines differ in wording, not only in spelling
        lines_hit = {d["copy_line"] for d in w["substantive"]
                     if d["copy_line"] is not None and not _spelling_only(d["copy"], d["witness"])}
        version = len(lines_hit) > n_lines / 4
        for d in open_diffs:
            if (w["locator"], d["key"]) in have:
                continue
            others = [loc for loc in keys_by_witness if loc != w["locator"]]
            agreeing = [loc for loc in others if d["key"] not in keys_by_witness[loc]
                        and d["copy_line"] is not None and d["copy_line"] not in lines_by_witness[loc]]
            if version:
                cat, proposal = "version", None
                why = (f"this witness differs in {len(lines_hit)} of {n_lines} lines: another version of the poem. "
                       "Choosing the version (and so the copy-text) is the owner's decision.")
            elif agreeing:
                cat, proposal = "supported", "copy"
                why = f"the copy-text reading is also the reading of {', '.join(_short(x) for x in agreeing)}"
            elif _spelling_only(d["copy"], d["witness"]):
                cat, proposal = "spelling", "copy"
                why = f"spelling only: {d['copy']!r} in the copy-text edition, {d['witness']!r} in the witness"
            elif others and all(d["key"] in keys_by_witness[x] for x in others) and w.get("independent"):
                cat, proposal = "check-scan", None
                why = ("every independent witness reads otherwise here; compare the scan page: if the copy-text "
                       "transcription is wrong, record an emendation with the scan as evidence")
            else:
                cat, proposal = "variant", "copy"
                why = f"the witness's own reading; the copy-text follows {ct.get('edition', 'its edition')}"
            rec = {"witness": w["locator"], "difference": d["key"], "category": cat,
                   "copy": d["copy"], "witness_reading": d["witness"],
                   "copy_text": d["copy_text"], "witness_text": d["witness_text"],
                   "proposal": proposal, "reason": why, "scan": scan_page(prov, d["copy_text"]),
                   "drafted_by": DRAFTER, "drafted": today, "accepted": False}
            if cat in RULES:
                rec.update(accepted=True, accepted_by="rule", rule=RULES[cat], accepted_on=today)
            elif cat in ("check-scan", "variant") and (sc := checks.get(f"{d['copy_line']}:{d['copy']}")):
                # rule 4; also a lone witness's "variant" the agent suspected and checked against the page
                if sc["verdict"] == "agrees" and rung:
                    rec.update(accepted=True, accepted_by="rule", rule=COPY_STANDS, accepted_on=today,
                               rung=rung["rung"], scan_checked=sc["page"])
                elif sc["verdict"] in ("disagrees", "unclear"):
                    rec["scan_check"] = {k: sc[k] for k in ("verdict", "page", "matches", "note", "checked_by",
                                                            "checked") if k in sc}
            elif cat in ("variant", "version") and rung:
                rec.update(accepted=True, accepted_by="rule", rule=COPY_STANDS, accepted_on=today,
                           rung=rung["rung"])
            new.append(rec)
    prov["adjudications"].extend(new)
    for w in prov["witnesses"]:
        drafted = {a["difference"] for a in prov["adjudications"] if a["witness"] == w["locator"]}
        for d in w["substantive"]:
            if d["status"] == "open" and d["key"] in drafted:
                d["status"] = "drafted"
    _relevel(poem_path, prov)
    return new


def _short(locator: str) -> str:
    m = re.match(r"(\w+):([^#@]+)", locator)
    return f"{m.group(1)}:{m.group(2)}" if m else locator


def accept(poem_path: Path, by: str, categories: list[str] | None = None, keys: list[str] | None = None,
           today: str | None = None) -> tuple[int, int]:
    """Accept drafted adjudications that propose a reading (optionally only some categories or
    keys), then re-collate offline and rewrite level and tier. Returns (accepted, new level)."""
    today = today or dt.date.today().isoformat()
    paths = Paths(poem_path.parent.name, poem_path.stem)
    prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
    n = 0
    for a in prov.get("adjudications", []):
        if a.get("accepted") or not a.get("proposal"):
            continue
        if categories and a.get("category") not in categories:
            continue
        if keys and a["difference"] not in keys:
            continue
        a.update(accepted=True, accepted_by=by, accepted_on=today)
        n += 1
    return n, _relevel(poem_path, prov)


def _relevel(poem_path: Path, prov: dict) -> int:
    """Re-collate offline with the accepted adjudications; write provenance, level and tier."""
    paths = Paths(poem_path.parent.name, poem_path.stem)
    _, body = rederive(poem_path)
    accepted = {(a["witness"], a["difference"]) for a in prov["adjudications"] if a.get("accepted")}
    for w in prov["witnesses"]:
        wtext = (REPO / w["excerpt"]).read_bytes().decode("utf-8")
        col = C.collate(body, normalize(wtext, w["format"]))
        for d in w["substantive"]:
            if (w["locator"], d["key"]) in accepted:
                d["status"] = "accepted"
        w["agrees"] = all((w["locator"], d.key()) in accepted for d in col.substantive) and not w.get("span_cut")
    level, why = compute_level(prov)
    prov["level"], prov["level_reasons"] = level, why
    paths.provenance.write_bytes((json.dumps(prov, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    text = poem_path.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^verified: \d+$", f"verified: {level}", text, count=1)
    if re.search(r"(?m)^tier: core(-pending)?$", text):
        text = re.sub(r"(?m)^tier: core(-pending)?$", "tier: " + ("core" if level >= 2 else "core-pending"), text, count=1)
    poem_path.write_bytes(text.encode("utf-8"))
    return level


def review_sheet(out: Path = REVIEW) -> int:
    """canon/adjudications-review.md: every drafted, unaccepted adjudication, by poem."""
    L = ["# Adjudications to review\n",
         "Generated by `ebook adjudicate draft`. Each row is a substantive difference between the copy-text and a",
         "witness, with a drafted ruling. Nothing here is accepted until the owner runs, for example:\n",
         "    python -m ebook_workshop adjudicate accept john-milton/lycidas --by NAME --category spelling\n",
         "`version` and `check-scan` rows carry no proposal and cannot be accepted wholesale: a version is a choice of",
         "copy-text; a copy-text error is fixed by an emendation with scan evidence.\n"]
    total = 0
    for f in sorted((ANTHOLOGY / "poems").glob("*/*.txt")):
        prov = json.loads(Paths(f.parent.name, f.stem).provenance.read_text(encoding="utf-8"))
        rows = [a for a in prov.get("adjudications", []) if not a.get("accepted")]
        if not rows:
            continue
        meta = read_front_matter(f)
        cats: dict[str, int] = {}
        for a in rows:
            cats[a["category"]] = cats.get(a["category"], 0) + 1
        L.append(f"## {f.parent.name}/{f.stem} (level {prov['level']}, tier {meta.get('tier', '')})\n")
        L.append(f"Copy-text: {prov['copy_text'].get('edition', '')}  ")
        L.append("Drafts: " + ", ".join(f"{k} {v}" for k, v in sorted(cats.items())) + "\n")
        L.append("| Category | Line | Copy-text | Witness | Witness source | Scan |")
        L.append("|---|---|---|---|---|---|")
        for a in rows:
            line = a["difference"].split(":", 1)[0]
            cell = lambda s: (s or "—").replace("|", "\\|")[:80]  # noqa: E731
            scan = f"[page]({a['scan']})" if a.get("scan") else ""
            L.append(f"| {a['category']} | {line} | {cell(a['copy'])} | {cell(a['witness_reading'])} | "
                     f"{_short(a['witness'])} | {scan} |")
        L.append("")
        total += len(rows)
    out.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return total
