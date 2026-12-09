"""A local page for adjudicating differences: the scan page beside the copy-text line and each
witness's line; the owner picks the reading the page prints.

    python -m ebook_workshop.review_ui [--by NAME] [--port 8765]      (or: ebook adjudicate ui)

Stdlib only; serves on 127.0.0.1. Rows are grouped by poem, copy-text line and copy-text words, so
one pick settles every witness that differs there.

- Copy-text: the drafted rows are accepted with decision "copy" (the proposal field is untouched:
  `check-scan` and `version` drafts never carry one).
- A witness reading: an emendation of the copy-text is recorded with the scan page as evidence. The
  new reading is copied from the witness record by code; nobody types it. The poem file is rewritten
  as normalize(excerpt) + emendations, and the poem's adjudications are redrafted.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from . import adjudicate as A
from .fetch import REPO, Fetcher, wikisource_api
from .importer import ANTHOLOGY, Paths, read_front_matter, rederive
from .normalize import apply_emendations, word_occurrences

FIRSTPASS = REPO / "build" / "adjudications-firstpass.json"


class DecisionError(Exception):
    pass


def _poem_path(poem: str) -> Path:
    poet, slug = poem.split("/")
    return ANTHOLOGY / "poems" / poet / f"{slug}.txt"


def _gid(poem: str, line: str, copy: str) -> str:
    return f"{poem}|{line}|{copy}"


def _label(w: dict) -> str:
    ed = w.get("edition") or w.get("source") or w["locator"]
    return re.sub(r"\s+", " ", ed)[:90]


TIERS = ("core", "core-pending")


def items() -> list[dict]:
    """Open difference groups, in poem and line order."""
    fp: dict[tuple, dict] = {}
    if FIRSTPASS.exists():
        for r in json.loads(FIRSTPASS.read_text(encoding="utf-8")):
            fp[(r["poem"], r["witness"], r["difference"])] = r
    out: dict[str, dict] = {}
    for f in sorted((ANTHOLOGY / "poems").glob("*/*.txt")):
        if read_front_matter(f).get("tier") not in TIERS:
            continue  # standard-tier poems (swapped out of the core) wait; the edition does not use them
        poem = f"{f.parent.name}/{f.stem}"
        prov = json.loads(Paths(f.parent.name, f.stem).provenance.read_text(encoding="utf-8"))
        wits = {w["locator"]: w for w in prov["witnesses"]}
        ct = prov["copy_text"]
        for a in prov.get("adjudications", []):
            if a.get("accepted"):
                continue
            line = a["difference"].split(":", 1)[0]
            gid = _gid(poem, line, a.get("copy", ""))
            g = out.setdefault(gid, {
                "id": gid, "poem": poem, "title": ct.get("title", ""), "level": prov["level"], "line": line,
                "copy": a.get("copy", ""), "copy_text": a.get("copy_text", ""), "scan": a.get("scan", ""),
                "edition": ct.get("edition", ""), "source_url": ct.get("page_url") or ct.get("url", ""),
                "scan_check": None, "readings": []})
            if a.get("scan_check"):
                g["scan_check"] = a["scan_check"]
            r = next((r for r in g["readings"] if r["reading"] == a.get("witness_reading", "")), None)
            if r is None:
                r = {"reading": a.get("witness_reading", ""), "witness_text": a.get("witness_text", ""), "rows": []}
                g["readings"].append(r)
            first = fp.get((poem, a["witness"], a["difference"]), {})
            r["rows"].append({"witness": a["witness"], "label": _label(wits.get(a["witness"], {"locator": a["witness"]})),
                              "difference": a["difference"], "category": a.get("category", ""),
                              "first_pass": first.get("recommendation", ""), "first_pass_reason": first.get("reason", "")})
    def order(g):
        return (g["poem"], int(g["line"]) if g["line"].isdigit() else 10**6)
    return sorted(out.values(), key=order)


VERSION_ALL = "*version"  # group id suffix: every open `version` row of the poem (keep the copy-text's version)


def _group_rows(prov: dict, poem: str, gid: str) -> list[dict]:
    if gid == f"{poem}|{VERSION_ALL}":
        rows = [a for a in prov.get("adjudications", []) if not a.get("accepted") and a.get("category") == "version"]
    else:
        rows = [a for a in prov.get("adjudications", []) if not a.get("accepted")
                and _gid(poem, a["difference"].split(":", 1)[0], a.get("copy", "")) == gid]
    if not rows:
        raise DecisionError("nothing open for this difference (already decided?)")
    return rows


def _punct_split(s: str) -> tuple[str, str, str]:
    """(leading punctuation, words, trailing punctuation) of a reading."""
    m = re.match(r"^(\W*)(.*?)(\W*)$", s, re.S)
    return m.group(1), m.group(2), m.group(3)


def decide(gid: str, choice: str, by: str, evidence: str = "", today: str | None = None) -> dict:
    """choice: "copy", or the witness reading to adopt. Returns {"level": n, ...}."""
    today = today or dt.date.today().isoformat()
    if not by:
        raise DecisionError("no name to record the decision under")
    poem = gid.split("|", 1)[0]
    path = _poem_path(poem)
    paths = Paths(path.parent.name, path.stem)
    prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
    rows = _group_rows(prov, poem, gid)
    scan = next((a["scan"] for a in rows if "/Page%3A" in a.get("scan", "") or "/Page:" in a.get("scan", "")), "")
    if gid.endswith("|" + VERSION_ALL) and choice != "copy":
        raise DecisionError("only the copy-text's version can be kept wholesale")
    if choice == "copy":
        for a in rows:
            a.update(accepted=True, accepted_by=by, accepted_on=today, decision="copy",
                     decision_basis=("owner kept the copy-text's version of the poem against the witnesses' version"
                                     if gid.endswith("|" + VERSION_ALL) else
                                     "owner compared the readings in the adjudication page"
                                     + (f" with the scan {scan}" if scan else "")))
        level = A._relevel(path, prov)
        A.review_sheet()
        return {"level": level, "accepted": len(rows)}
    picked = [a for a in rows if a.get("witness_reading", "") == choice]
    if not picked:
        raise DecisionError("that reading is not one of the witnesses' readings")
    evidence = evidence.strip() or scan
    if not evidence:
        raise DecisionError("adopting a witness reading needs scan evidence: give the URL of the page image")
    a0 = picked[0]
    line, before = a0["difference"].split(":", 1)[0], a0.get("copy", "")
    if not line.isdigit() or not before:
        raise DecisionError("the witness adds or drops words here; an emendation must be written by hand")
    body, derived = rederive(path)
    if body != derived:
        raise DecisionError("the poem file does not match its excerpt and emendations; re-import it first")
    verse = [l for l in body.split("\n") if l.strip()]
    n = int(line)
    if not 1 <= n <= len(verse) or verse[n - 1].strip() != a0.get("copy_text", "").strip():
        raise DecisionError(f"copy-text line {n} has changed since the draft; redraft first")
    # The emendation corrects words; the copy-text's own punctuation stands (rule 2), so
    # "mom." against the witness's "morn" emends "mom" to "morn" and keeps the full stop.
    after = choice
    pb, pc = _punct_split(before), _punct_split(choice)
    if pb[1] and pc[1] and (pb[0], pb[2]) != (pc[0], pc[2]) and len(word_occurrences(verse[n - 1], pb[1])) == 1:
        before, after = pb[1], pc[1]
    if len(word_occurrences(verse[n - 1], before)) != 1:
        raise DecisionError(f"{before!r} does not occur exactly once in line {n}; an emendation must be written by hand")
    em = {"line": n, "before": before, "after": after,
          "reason": "the copy-text transcription differs from the printed page; the owner read the page and "
                    "adopted the reading of " + "; ".join(_short_label(prov, a["witness"]) for a in picked),
          "evidence": evidence, "by": by, "on": today}
    new_body = apply_emendations(body, [em])
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    head = text[: len(text) - len(body)]
    if not text.endswith(body):
        raise DecisionError("could not locate the poem body in the file")
    prov.setdefault("emendations", []).append(em)
    for a in rows:
        a.update(accepted=True, accepted_by=by, accepted_on=today, decision="witness",
                 decision_basis=f"emendation {len(prov['emendations'])}: {before!r} -> {after!r}")
    path.write_bytes((head + new_body).encode("utf-8"))
    paths.provenance.write_bytes((json.dumps(prov, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    A.draft_poem(path, today=today)  # re-collates with the emended text; drafts what is new
    A.review_sheet()
    prov = json.loads(paths.provenance.read_text(encoding="utf-8"))
    return {"level": prov["level"], "accepted": len(rows), "emendation": em}


def _short_label(prov: dict, locator: str) -> str:
    w = next((w for w in prov["witnesses"] if w["locator"] == locator), {"locator": locator})
    return f"{_label(w)} ({w.get('source') or locator})"


_SCAN_CACHE: dict[str, dict] = {}


def scan_image(fetcher: Fetcher, page_url: str, delta: int = 0, width: int = 1100) -> dict:
    """Thumbnail URL of a Wikisource Page: (shifted by delta pages), from the API (cached, polite)."""
    title = urllib.parse.unquote(page_url.split("/wiki/", 1)[-1]).replace("_", " ")
    m = re.match(r"Page:(.+)/(\d+)$", title)
    if not m:
        raise DecisionError("not a scan page")
    file, n = m.group(1), int(m.group(2)) + delta
    key = f"{file}/{n}/{width}"
    if key not in _SCAN_CACHE:
        j = fetcher.get_json(wikisource_api({"action": "query", "titles": f"File:{file}", "prop": "imageinfo",
                                             "iiprop": "url", "iiurlwidth": str(width),
                                             "iiurlparam": f"page{n}-{width}px"}))
        info = (j["query"]["pages"][0].get("imageinfo") or [{}])[0]
        _SCAN_CACHE[key] = {"thumb": info.get("thumburl", ""), "page": n,
                            "page_url": "https://en.wikisource.org/wiki/" + urllib.parse.quote(f"Page:{file}/{n}".replace(" ", "_"))}
    return _SCAN_CACHE[key]


PAGE = (Path(__file__).with_name("review_ui.html"))


def serve(by: str, port: int = 8765, open_browser: bool = True) -> None:
    fetcher = Fetcher()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            q = dict(urllib.parse.parse_qsl(u.query))
            try:
                if u.path == "/":
                    self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
                elif u.path == "/api/items":
                    self._json({"by": by, "items": items()})
                elif u.path == "/api/scan":
                    self._json(scan_image(fetcher, q["page"], int(q.get("delta", "0"))))
                else:
                    self._send(404, b"{}")
            except Exception as e:  # shown in the page
                self._json({"error": f"{type(e).__name__}: {e}"}, 400)

        def do_POST(self):
            if self.headers.get("Origin") not in (None, f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
                return self._json({"error": "cross-origin request refused"}, 403)
            try:
                req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))) or b"{}")
                if self.path == "/api/decide":
                    self._json(decide(req["id"], req["choice"], req.get("by") or by, req.get("evidence", "")))
                else:
                    self._send(404, b"{}")
            except Exception as e:
                self._json({"error": f"{type(e).__name__}: {e}"}, 400)

    srv = HTTPServer(("127.0.0.1", port), H)
    url = f"http://127.0.0.1:{port}/"
    print(f"Adjudication page: {url}  (decisions recorded as {by!r}; Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def default_by() -> str:
    import subprocess

    try:
        name = subprocess.run(["git", "config", "user.name"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    except OSError:
        name = ""
    return f"{name} (owner)" if name else ""


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--by", default=default_by(), help="name recorded with each decision (default: git user.name)")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args(argv)
    serve(a.by, a.port, not a.no_browser)


if __name__ == "__main__":
    main()
