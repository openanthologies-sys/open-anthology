import os
"""Enrich chosen passages: section labels, line counts, sub-locators (anchors copied from the source), verification."""
import sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from match import key, HEAD, f, anth_lines, drop_illus
from ebook_workshop.fetch import pg_text, parse_locator, Locator
from ebook_workshop.extract import pg_body, extract, ws_lines_with_offsets, _plain, ws_parse, ws_pages_url
from ebook_workshop.normalize import normalize
from ebook_workshop.collate import verse_lines
from ebook_workshop.sources import split_front_matter

def wlines(spec):
    """[(text, verse_no|None, raw_idx)] and the raw line list"""
    if spec.startswith("pg:"):
        _, n, a, b = spec.split(":"); _, t = pg_text(f, n); R = pg_body(t); rng = range(int(a), int(b) + 1)
    elif spec.startswith("body:"):
        R = Path(spec[5:]).read_text(encoding="utf-8").split("\n"); rng = range(len(R))
    else:
        p = Path(spec); _, body = split_front_matter(p.read_text(encoding="utf-8"), p); R = body.split("\n"); rng = range(len(R))
    R = drop_illus(R) if "illus" in spec or spec.startswith("pg:54414") else R
    out = []; v = 0
    for i in rng:
        s = R[i].strip()
        if not s: continue
        if HEAD.match(s.replace("_", "")) and len(s) < 60: out.append((s, None, i)); continue
        v += 1; out.append((s, v, i))
    return out, R

def chunks_for(loc):
    if loc.kind == "wikisource": html = ws_parse(f, loc.source, loc.place)["text"]
    else: html = f.get_json(ws_pages_url(loc.source, loc.place))["parse"]["text"]
    return ws_lines_with_offsets(html)

def sub_ws(base, first, last, focc, locc):
    """first/last: work-line texts; focc/locc: their occurrence (by key) counted from the base span start"""
    loc = parse_locator(base); ch = chunks_for(loc)
    s0 = 0
    if loc.params.get("start"):
        st = [c for c in ch if c[0] == _plain(loc.params["start"])]
        s0 = st[int(loc.params.get("occurrence", "1")) - 1][1]
    span = [c for c in ch if c[1] >= s0]
    a = [c for c in span if key(c[0]) == key(first)][focc - 1]
    b = [c for c in span if key(c[0]) == key(last)][locc - 1]
    p = {"start": a[0], "end": b[0]}
    same = [c for c in ch if c[0] == a[0]]
    if len(same) > 1: p["occurrence"] = str(same.index(a) + 1)
    after = [c for c in ch if c[0] == b[0] and c[1] >= a[1]]
    if after.index(b) > 0: p["end_occurrence"] = str(after.index(b) + 1)
    i = ch.index(a)
    labels = [c[0] for c in ch[:i] if HEAD.match(c[0].replace("_", "")) and len(c[0]) < 60 and not c[0].isdigit() or c[0].strip().isdigit()]
    j = ch.index(b)
    inl = [c[0] for c in ch[i:j + 1] if (HEAD.match(c[0].replace("_", "")) and len(c[0]) < 60) or c[0].strip().isdigit()]
    after = [c[0] for c in ch[j + 1:j + 6] if (HEAD.match(c[0].replace("_", "")) and len(c[0]) < 60) or c[0].strip().isdigit()][:1]
    sub_ws.extra = (inl, after)
    return str(Locator(loc.kind, loc.source, loc.place, p)), labels[-3:]

def sub_pg(num, si, ei):
    _, t = pg_text(f, num); L = pg_body(t)
    norm = lambda x: " ".join(x.split())
    p = {"start": L[si].strip(), "end": L[ei].strip()}
    starts = [i for i, l in enumerate(L) if norm(l) == norm(L[si])]
    if len(starts) > 1: p["occurrence"] = str(starts.index(si) + 1)
    ends = [i for i, l in enumerate(L) if norm(l) == norm(L[ei]) and i >= si]
    if ends.index(ei) > 0: p["end_occurrence"] = str(ends.index(ei) + 1)
    return str(Locator("gutenberg", str(num), "", p))

def sub_pg_other(num, W, k0, k1):
    """locator in another PG text (num) for work lines W[k0]..W[k1] (numbered in a different text): anchors found by key, occurrence-matched"""
    _, t = pg_text(f, num); L = pg_body(t)
    keys = [key(l) for l in L]
    fk, lk = key(W[k0][0]), key(W[k1][0])
    focc = sum(1 for s, v, i in W[:k0 + 1] if key(s) == fk)
    locc = sum(1 for s, v, i in W[k0:k1 + 1] if key(s) == lk)
    fs = [i for i, k in enumerate(keys) if k == fk]; si = fs[focc - 1]
    es = [i for i, k in enumerate(keys) if k == lk and i >= si]; ei = es[locc - 1]
    return sub_pg(num, si, ei)

def verify(locstr):
    ex = extract(locstr, f); body = normalize(ex.text, ex.fmt); lines, _ = verse_lines(body)
    if "54414" in locstr:
        lines = [l for l in drop_illus(lines) if l.strip()]
    q = ex.meta.get("page_qualities")
    return lines, (min(q) if q else None), ex.meta.get("scan_pages")

def run(p):
    W, R = wlines(p["spec"])
    byv = {v: k for k, (s, v, i) in enumerate(W) if v}
    k0, k1 = byv[p["w0"]], byv[p["w1"]]
    heads_before = [s for s, v, i in W[:k0] if v is None]
    heads_in = [s for s, v, i in W[k0:k1 + 1] if v is None]
    # verse number within the current section (since the last heading)
    lastsec = max([k for k in range(k0) if W[k][1] is None], default=-1)
    first_in_section = sum(1 for s, v, i in W[lastsec + 1:k0 + 1] if v)
    r = dict(p)
    r.update(lines=p["w1"] - p["w0"] + 1, first=W[k0][0], last=W[k1][0], heads_before=heads_before[-3:],
             heads_in=heads_in, first_in_section=first_in_section, work_total=max(v for _, v, _ in W if v))
    rom = [k for k in range(k0) if W[k][1] is None and re.fullmatch(r"[IVXLC]+\.?", W[k][0])]
    if rom: r["numeral"] = W[rom[-1]][0]; r["numeral_title"] = (W[rom[-1] + 1][0] if W[rom[-1] + 1][1] is None else "")
    cb = p.get("copy_base", "")
    loc = ""
    try:
        if p.get("copy_pg"):
            loc = sub_pg_other(p["copy_pg"], W, k0, k1)
        elif cb.startswith("pg:"):
            loc = sub_pg(cb[3:], W[k0][2], W[k1][2])
        elif cb:
            # occurrence of the first/last line's key, counted from the copy span start (work order = source order)
            ks = p.get("copy_from_k", 0)  # work-line index where the copy base starts
            focc = sum(1 for s, v, i in W[ks:k0 + 1] if key(s) == key(W[k0][0]))
            locc = sum(1 for s, v, i in W[ks:k1 + 1] if key(s) == key(W[k1][0]))
            loc, labels = sub_ws(cb, p.get('start_text', W[k0][0]), W[k1][0], focc, locc)
            r["source_labels"] = labels; r["labels_in"], r["label_after"] = sub_ws.extra
        if loc:
            lines, q, pages = verify(loc)
            exp = [key(s) for s, v, i in W[k0:k1 + 1] if v]
            if p.get("strip_nums"): lines = [re.sub(r"\s+\d{1,4}$", "", s) for s in lines]
            got = [key(s) for s in lines]
            r.update(copy=loc, verified_lines=len(lines), verified_match=(got == exp), quality=q, scan_pages=pages)
            if got != exp:
                import difflib
                r["diff"] = [d for d in difflib.unified_diff(exp, got, lineterm="", n=0)][:12]
    except Exception as e:
        r.update(copy="", copy_error=repr(e)[:300])
    return r

if __name__ == "__main__":
    ps = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = [run(p) for p in ps]
    Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in out:
        print(r["work_id"], r["rank"], r["w0"], r["w1"], r["lines"], "|", r["heads_before"], r["heads_in"], "| sec#", r["first_in_section"],
              "| copy ok" if r.get("verified_match") else "| COPY " + str(r.get("copy_error") or r.get("diff")), r.get("quality"), r.get("scan_pages") and (min(r["scan_pages"]), max(r["scan_pages"])))
