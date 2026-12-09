"""``ebook verify``: re-collate every poem and report what needs a human."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

from .fetch import Fetcher
from .importer import ANTHOLOGY, Paths, load_editions, verify_poem


def poem_files(ids: list[str] | None = None) -> list[Path]:
    files = sorted((ANTHOLOGY / "poems").glob("*/*.txt"))
    files = [f for f in files if Paths(f.parent.name, f.stem).provenance.exists()]
    if ids:
        files = [f for f in files if f"{f.parent.name}/{f.stem}" in ids or f.parent.name in ids]
    return files


def needs_human(prov: dict) -> list[str]:
    out = []
    if prov["level"] < 2:
        out += [r for r in prov["level_reasons"] if r.startswith("not") or "not from" in r]
    if not prov["witnesses"]:
        out.append("only one source")
    for w in prov.get("failed_witnesses", []):
        out.append(f"witness locator failed: {w['locator']}: {w['error']}")
    for w in prov["witnesses"]:
        for d in w["substantive"]:
            if d["status"] != "accepted":
                out.append(f"{w['source']}: line {d['copy_line']}: {d['copy']!r} vs {d['witness']!r} ({d['status']})")
    return out


def verify_all(fetcher: Fetcher, ids: list[str] | None, out_dir: Path) -> int:
    editions = load_editions()
    rows = []
    failed = 0
    for f in poem_files(ids):
        ident = f"{f.parent.name}/{f.stem}"
        try:
            prov = verify_poem(f, fetcher, editions)
        except Exception as e:
            failed += 1
            print(f"FAILED {ident}: {type(e).__name__}: {e}")
            rows.append((ident, None, [f"locator failed: {e}"]))
            continue
        issues = needs_human(prov)
        rows.append((ident, prov, issues))
    levels = {}
    for _, prov, _ in rows:
        if prov:
            levels[prov["level"]] = levels.get(prov["level"], 0) + 1
    print(f"Verified {len(rows)} poems; levels: " + ", ".join(f"{k}: {v}" for k, v in sorted(levels.items())))
    for ident, prov, issues in rows:
        if issues:
            print(f"  {ident} (level {prov['level'] if prov else '-'})")
            for i in issues:
                print(f"      {i}")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "verification.html").write_text(render_html(rows), encoding="utf-8")
    print(f"Report: {out_dir / 'verification.html'}")
    return 1 if failed else 0


def render_html(rows) -> str:
    body = ["<h1>Verification report</h1>", "<p>Poems that need a human are listed first.</p>", "<table>",
            "<tr><th>Poem</th><th>Level</th><th>Copy-text</th><th>Witnesses</th><th>Needs</th></tr>"]
    for ident, prov, issues in sorted(rows, key=lambda r: (not r[2], r[0])):
        if prov is None:
            body.append(f"<tr><td>{escape(ident)}</td><td>-</td><td></td><td></td><td>{escape('; '.join(issues))}</td></tr>")
            continue
        ct = prov["copy_text"]
        wit = "<br/>".join(
            f"{escape(w['source'])} ({'independent' if w['independent'] else 'same family'}; "
            f"{w['identical_lines']} identical, {w['accidental_lines']} accidental, "
            f"{len(w['substantive'])} substantive)" for w in prov["witnesses"])
        body.append(
            f"<tr><td>{escape(ident)}</td><td>{prov['level']}</td><td>{escape(ct.get('edition') or ct['source'])}</td>"
            f"<td>{wit}</td><td>{'<br/>'.join(escape(i) for i in issues)}</td></tr>")
    body.append("</table>")
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'/><title>Verification report</title>"
            "<style>td,th{border:1px solid #ccc;padding:4px;vertical-align:top;font:13px sans-serif}"
            "table{border-collapse:collapse}</style></head><body>" + "\n".join(body) + "</body></html>\n")
