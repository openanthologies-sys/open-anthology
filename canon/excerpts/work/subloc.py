"""Sub-span locators of an existing copy-text locator, anchors copied by code from the source; verified by extract()."""
import sys, json, urllib.parse
from pathlib import Path
from ebook_workshop.fetch import Fetcher, parse_locator, Locator
from ebook_workshop.extract import extract, ws_parse, ws_pages_url, ws_lines_with_offsets, _plain, pg_body
from ebook_workshop.fetch import pg_text
from ebook_workshop.normalize import normalize, word_chars
from ebook_workshop.collate import verse_lines

f = Fetcher(offline=True)
def key(s): return word_chars(s.replace("_", "")).casefold()

def source_chunks(loc):
    if loc.kind == "wikisource":
        html = ws_parse(f, loc.source, loc.place)["text"]
    else:
        html = f.get_json(ws_pages_url(loc.source, loc.place))["parse"]["text"]
    return ws_lines_with_offsets(html)

def sub_ws(locstr, first_text, last_text, first_occ_in_body=1, last_occ_in_body=1):
    """first_text/last_text: body lines (as in the whole normalized body); occ: which occurrence in the body."""
    loc = parse_locator(locstr)
    ch = source_chunks(loc)
    # restrict to the original span
    st = [c for c in ch if c[0] == _plain(loc.params["start"])]
    s0 = st[int(loc.params.get("occurrence", "1")) - 1][1]
    span = [c for c in ch if c[1] >= s0]
    def pick(text, occ):
        k = key(text); hits = [c for c in span if key(c[0]) == k]
        return hits[occ - 1]
    a = pick(first_text, first_occ_in_body); b = pick(last_text, last_occ_in_body)
    p = {"start": a[0], "end": b[0]}
    same = [c for c in ch if c[0] == a[0]]
    if len(same) > 1: p["occurrence"] = str(same.index(a) + 1)
    after = [c for c in ch if c[0] == b[0] and c[1] >= a[1]]
    if after.index(b) > 0: p["end_occurrence"] = str(after.index(b) + 1)
    for k in ("title",):
        pass
    new = Locator(loc.kind, loc.source, loc.place, p)
    return str(new)

def sub_pg(num, first_text, last_text, occ=1, eocc=1):
    _, t = pg_text(f, num); L = pg_body(t)
    k1 = key(first_text); k2 = key(last_text)
    s = [i for i, l in enumerate(L) if key(l) == k1][occ - 1]
    e = [i for i, l in enumerate(L) if key(l) == k2 and i >= s][eocc - 1]
    p = {"start": L[s].strip(), "end": L[e].strip()}
    starts = [i for i, l in enumerate(L) if " ".join(l.split()) == " ".join(L[s].split())]
    if len(starts) > 1: p["occurrence"] = str(starts.index(s) + 1)
    ends = [i for i, l in enumerate(L) if " ".join(l.split()) == " ".join(L[e].split()) and i >= s]
    if ends.index(e) > 0: p["end_occurrence"] = str(ends.index(e) + 1)
    return str(Locator("gutenberg", str(num), "", p))

def verify(locstr):
    ex = extract(locstr, f)
    body = normalize(ex.text, ex.fmt)
    lines, _ = verse_lines(body)
    q = ex.meta.get("page_qualities")
    return lines, (min(q) if q else None), ex

if __name__ == "__main__":
    lines, q, ex = verify(sys.argv[1])
    print(len(lines), q); print(lines[0]); print(lines[-1])
