import os
import re, difflib, functools, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../..")))
from ebook_workshop.fetch import Fetcher, pg_text
F = Fetcher()

@functools.lru_cache(None)
def L(book):
    url, t = pg_text(F, book)
    return t.splitlines()

def norm(s):
    s = re.sub(r"\[\d+\]|\{\d+\}|\[[A-Z]\]", "", s)
    s = re.sub(r"\s+\d+\s*$", "", s)  # trailing line numbers
    return "".join(c for c in s.lower() if c.isalnum())

def show(book, a, b):
    for i in range(a - 1, min(b, len(L(book)))):
        print(i + 1, "|", L(book)[i])

def isverse(s):
    t = s.strip()
    if not t or t.startswith("[Footnote") or t.startswith("[") and t.endswith("]"):
        return False
    if re.fullmatch(r"[^a-z]{3,}", t) and not re.search(r"[a-z]", t):  # caps heading
        return False
    if re.fullmatch(r"\(.*\)", t) or re.fullmatch(r"_.*_", t):
        return False
    return True

def selection(book, h, maxblank=2, stop=None):
    """From heading line h (1-based) take verse lines until a run of >maxblank blank lines,
    a footnote, or a caps heading after verse began. Returns (start, end, first, last, n)."""
    X = L(book); i = h; started = False; blanks = 0; vs = []
    while i < len(X):
        s = X[i]; t = s.strip()
        if stop and re.search(stop, t): break
        if not t:
            blanks += 1
            if started and blanks > maxblank: break
        else:
            blanks = 0
            if t.startswith("[Footnote") or (started and re.fullmatch(r"[^a-z]{4,}", t) and re.search(r"[A-Z]{3}", t)) or (started and re.match(r"^\(.*:.*\)$", t)):
                break
            if isverse(s):
                started = True; vs.append(i + 1)
        i += 1
    if not vs: return None
    return vs[0], vs[-1], X[vs[0] - 1].strip(), X[vs[-1] - 1].strip(), len(vs)

def find(book, text, lo=0, hi=None, cut=0.8, n=3):
    X = L(book); hi = hi or len(X); q = norm(text); out = []
    for i in range(lo, hi):
        z = norm(X[i])
        if not z: continue
        if z == q: out.append((1.0, i + 1)); continue
        if abs(len(z) - len(q)) > 0.4 * len(q): continue
        r = difflib.SequenceMatcher(None, z, q).ratio()
        if r >= cut: out.append((r, i + 1))
    out.sort(reverse=True)
    return out[:n]

def verse_count(book, a, b):
    return sum(1 for i in range(a - 1, b) if isverse(L(book)[i]))

def sel2(book, h, stop=r"^\[\d+\]|^\[Footnote|^\{\d+\}|^Footnote"):
    return selection(book, h, stop=stop)

def skeat_isverse(s):
    return bool(re.match(r"^  ? ?\S", s)) and not re.match(r"^\s*\[", s) and not re.match(r"^\s{4}", s)

def skeat_num(book, idx, isv=skeat_isverse):
    """line number of 1-based line idx, from the nearest printed number at or before it (counting verse lines)."""
    X = L(book); k = 0; i = idx - 1
    while i >= 0:
        s = X[i]
        if isv(s):
            m = re.search(r"\s{3,}(\d+)\s*$", s)
            if m: return int(m.group(1)) + k
            k += 1
        i -= 1
    return None

def skeat_num_fwd(book, idx, isv=skeat_isverse):
    X = L(book); k = 0; i = idx - 1
    while i < len(X):
        s = X[i]
        if isv(s):
            m = re.search(r"\s{3,}(\d+)\s*$", s)
            if m: return int(m.group(1)) - k
            k += 1
        i += 1

def mapit(src, a_first, a_last, cbook, lo=0, hi=None, cut=0.6, isv=skeat_isverse):
    f = find(cbook, a_first, lo, hi, cut, 2); 
    if not f: return ("first not found", a_first)
    fi = f[0][1]
    l = find(cbook, a_last, fi - 1, min(len(L(cbook)), fi + 20000) if hi is None else hi, cut, 3)
    if not l: return ("last not found", fi, a_last)
    li = min(x[1] for x in l if x[0] >= l[0][0] - 0.05)
    X = L(cbook)
    return dict(first_idx=fi, last_idx=li, first=X[fi-1].rstrip(), last=X[li-1].rstrip(), r=(f[0][0], l[0][0]),
                n0=skeat_num(cbook, fi, isv), n0f=skeat_num_fwd(cbook, fi, isv), n1=skeat_num(cbook, li, isv), n1f=skeat_num_fwd(cbook, li, isv))

@functools.lru_cache(None)
def skeat_mask(book):
    X = L(book); mask = [False] * len(X); i = 0
    while i < len(X):
        if not X[i].strip(): i += 1; continue
        j = i
        while j < len(X) and X[j].strip(): j += 1
        app = bool(re.match(r"^\s{3,}(HEADING|[A-Z]?\d{1,4}\.\s|\d{1,4}[-–]\d+\.|Rubric|RUBRIC|Colophon|COLOPHON)", X[i])) or bool(re.match(r"^\s{3,}[A-Z][a-z]?\. ", X[i]))
        for k in range(i, j):
            s = X[k]
            if app or re.match(r"^\s*\[(\d+:|Footnote|Illustration)", s) or re.fullmatch(r"\s*\[.*\]\s*", s) or not re.match(r"^\s{1,6}\S", s): continue
            mask[k] = True
        i = j
    return mask

def sk_isv_factory(book):
    m = skeat_mask(book)
    return lambda idx: m[idx]

def sknum(book, idx):
    X = L(book); m = skeat_mask(book); k = 0; i = idx - 1
    while i >= 0:
        if m[i]:
            mm = re.search(r"\s{3,}(\d+)\s*$", X[i])
            if mm: return int(mm.group(1)) + k
            k += 1
        i -= 1

def sknum_f(book, idx):
    X = L(book); m = skeat_mask(book); k = 0; i = idx - 1
    while i < len(X):
        if m[i]:
            mm = re.search(r"\s{3,}(\d+)\s*$", X[i])
            if mm: return int(mm.group(1)) - k
            k += 1
        i += 1

def skmap(a_first, a_last, cbook, lo=0, hi=None, cut=0.6):
    f = find(cbook, a_first, lo, hi, cut, 2)
    if not f: return ("first not found", a_first)
    fi = f[0][1]
    l = find(cbook, a_last, fi - 1, hi or len(L(cbook)), cut, 3)
    if not l: return ("last not found", fi, a_last)
    li = min(x[1] for x in l if x[0] >= l[0][0] - 0.05)
    X = L(cbook); m = skeat_mask(cbook)
    nv = sum(1 for i in range(fi - 1, li) if m[i])
    return dict(first_idx=fi, last_idx=li, first=X[fi-1].strip(), last=X[li-1].strip(), r=(round(f[0][0],2), round(l[0][0],2)),
                n0=(sknum(cbook, fi), sknum_f(cbook, fi)), n1=(sknum(cbook, li), sknum_f(cbook, li)), verse_lines=nv)

import json as _json
@functools.lru_cache(None)
def IA(ident):
    meta = _json.loads(F.get(f"https://archive.org/metadata/{ident}"))
    names = [f["name"] for f in meta.get("files", []) if f["name"].endswith("_djvu.txt")]
    if not names: raise RuntimeError(f"no djvu.txt for {ident}")
    url = f"https://archive.org/download/{ident}/{names[0]}"
    return url, F.get(url).decode("utf-8", "replace").splitlines()

_L = L
@functools.lru_cache(None)
def L(book):
    if str(book).startswith("ia:"):
        return IA(book[3:])[1]
    return _L(book)

def ocr_verse(s):
    t = re.sub(r"\s+", " ", s.strip())
    if len(t) < 12 or len(t) > 75: return False
    if re.match(r"^\d+\s", t) or re.match(r"^[\d*'^]+\s*[a-z]", t) and len(t) < 40: return False  # footnotes
    if re.fullmatch(r"[^a-z]+", t): return False  # headers
    if t.startswith("["): return False
    if re.match(r"^(VOL|CHAUCER|GEOFFREY)", t): return False
    return True

def segments(book, a, b, quiet=False):
    X = L(book); segs = []; cur = None; skip = -1
    for i in range(a - 1, b):
        if i <= skip: continue
        t = re.sub(r"\s+", " ", X[i].strip())
        if t.startswith("["):
            note = t
            j = i
            while not note.rstrip().endswith("]") and j + 1 < b:
                j += 1; note += " " + re.sub(r"\s+", " ", X[j].strip())
            skip = j
            cur = {"note": note[:160], "lines": []}; segs.append(cur); continue
        if cur is not None and ocr_verse(X[i]):
            cur["lines"].append((i + 1, t))
    if quiet: return segs
    for s in segs:
        if s["lines"]:
            print(s["note"]); print("   first", s["lines"][0], "\n   last ", s["lines"][-1], " n~", len(s["lines"]))

NAMES = {
 "11618": "PG #11618 Beers, From Chaucer to Tennyson (1890)",
 "10161": "PG #10161 Bernbaum, English Poets of the Eighteenth Century (1918)",
 "32262": "PG #32262 Alden, English Verse (1903)",
 "13535": "PG #13535 Litchfield, Selections from Five English Poets (1902)",
 "19316": "PG #19316 Henley, Lyra Heroica (1891)",
 "2619": "PG #2619 Stevenson, Home Book of Verse vol. 1 (1912)",
 "2620": "PG #2620 Stevenson, Home Book of Verse vol. 2 (1912)",
 "2621": "PG #2621 Stevenson, Home Book of Verse vol. 3 (1912)",
 "2622": "PG #2622 Stevenson, Home Book of Verse vol. 4 (1912)",
 "66619": "PG #66619 Quiller-Couch, Oxford Book of English Verse",
 "9667": "PG #9667 Gilfillan, Specimens of the Less-known British Poets vol. 1 (1860)",
 "9668": "PG #9668 Gilfillan, Specimens of the Less-known British Poets vol. 2 (1860)",
 "9669": "PG #9669 Gilfillan, Specimens of the Less-known British Poets vol. 3 (1860)",
 "30235": "PG #30235 Baldwin, Six Centuries of English Poetry (1892)",
 "55496": "PG #55496 Trench, A Household Book of English Poetry (1868)",
 "6652": "PG #6652 Parton, Humorous Poetry of the English Language",
 "49790": "PG #49790 Eyre-Todd, Scottish Poetry of the Sixteenth Century (1892)",
 "52133": "PG #52133 Stanley, Patriotic Song (1901)",
 "26413": "PG #26413 Hall, Selections from Early Middle English 1130-1250",
 "30851": "PG #30851 Pollard, Fifteenth Century Prose and Verse (1903)",
 "42058": "PG #42058 Fuess & Sanborn, English Narrative Poems (1909)",
 "19923": "PG #19923 Ontario High School Reader (1886)",
 "22795": "PG #22795 Marty, Ontario High School Reader (1911)",
 "12759": "PG #12759 Carman, The World's Best Poetry vol. 4 (1904)",
 "12924": "PG #12924 Carman, The World's Best Poetry vol. 8 (1904)",
 "16786": "PG #16786 Carman, The World's Best Poetry vol. 3 (1904)",
 "43223": "PG #43223 Carman, The World's Best Poetry vol. 9 (1904)",
 "ia:englishpoetssele01warduoft": "archive.org englishpoetssele01warduoft Ward, The English Poets vol. 1 (1880; OCR)",
 "ia:englishpoetssele02warduoft": "archive.org englishpoetssele02warduoft Ward, The English Poets vol. 2 (1880; OCR)",
 "ia:englishpoetssele03warduoft": "archive.org englishpoetssele03warduoft Ward, The English Poets vol. 3 (1880; OCR)",
 "ia:englishpoetssele04warduoft": "archive.org englishpoetssele04warduoft Ward, The English Poets vol. 4 (OCR)",
 "ia:specimensofearly02morruoft": "archive.org specimensofearly02morruoft Morris & Skeat, Specimens of Early English pt. 2 (OCR)",
 "ia:specimensofearly01morruoft": "archive.org specimensofearly01morruoft Morris, Specimens of Early English pt. 1 (OCR)",
 "ia:specimensofengli00skearich": "archive.org specimensofengli00skearich Skeat, Specimens of English Literature 1394-1579 (OCR)",
}

def clean(s):
    return re.sub(r"\s+", " ", s.strip())

def fl(book, a, b, ocr=None):
    """first and last verse line (index, text) in [a, b]."""
    X = L(book); ocr = book.startswith("ia:") if ocr is None else ocr
    test = ocr_verse if ocr else isverse
    vs = [i for i in range(a - 1, b) if test(X[i]) and not re.match(r"^\[\d+\]|^\{\d+\}", X[i].strip())]
    return vs[0] + 1, clean(X[vs[0]]), vs[-1] + 1, clean(X[vs[-1]]), len(vs)

def evid(book, h, a, b, ocr=None):
    fi, f, li, l, n = fl(book, a, b, ocr)
    head = clean(L(book)[h - 1]) if h else ""
    return f"{NAMES[book]}: heading '{head}'; first '{f}'; last '{l}' (lines {fi}-{li} of the file, {n} verse lines)", f, l

import json as _j
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.jsonl")
def rec(**kw):
    with open(RES, "a", encoding="utf-8") as fh:
        fh.write(_j.dumps(kw, ensure_ascii=False) + "\n")

from ebook_workshop.extract import pg_body
from ebook_workshop.fetch import Locator
@functools.lru_cache(None)
def body(book):
    url, t = pg_text(F, book)
    return pg_body(t)

def pgloc(book, si, ei):
    """locator from 1-based indices in L(book); anchors are those source lines; occurrence computed on pg_body."""
    X = L(book); B = body(book)
    a = " ".join(X[si - 1].split()); e = " ".join(X[ei - 1].split())
    # map index into body
    off = None
    for k in range(len(X)):
        if X[k:k + 3] == B[0:3] if len(B) > 2 else False:
            off = k; break
    bi = si - 1 - off
    hits = [i for i in range(len(B)) if " ".join(B[i].split()) == a]
    params = {"start": a, "end": e}
    if len(hits) > 1: params["occurrence"] = str(hits.index(bi) + 1)
    ehits = [i for i in range(bi, len(B)) if " ".join(B[i].split()) == e]
    if ehits[0] != ei - 1 - off: params["end_occurrence"] = str(ehits.index(ei - 1 - off) + 1)
    return str(Locator("gutenberg", str(book), "", params))

@functools.lru_cache(None)
def L(book):
    if str(book).startswith("ia:"):
        return IA(book[3:])[1]
    return body(book)

def pgloc(book, si, ei):
    B = body(book)
    a = " ".join(B[si - 1].split()); e = " ".join(B[ei - 1].split())
    hits = [i for i in range(len(B)) if " ".join(B[i].split()) == a]
    params = {"start": a, "end": e}
    if len(hits) > 1: params["occurrence"] = str(hits.index(si - 1) + 1)
    ehits = [i for i in range(si - 1, len(B)) if " ".join(B[i].split()) == e]
    if ehits[0] != ei - 1: params["end_occurrence"] = str(ehits.index(ei - 1) + 1)
    return str(Locator("gutenberg", str(book), "", params))

def check_loc(loc):
    from ebook_workshop.extract import extract
    ex = extract(loc, F)
    return ex.text.count("\n")

def anth(book, h, a, b, ocr=None):
    """evidence string for an anthology passage: heading line h (or text), verse lines within [a, b]."""
    fi, f, li, l, n = fl(book, a, b, ocr)
    head = h if isinstance(h, str) else clean(L(book)[h - 1])
    return dict(s=f"{NAMES[book]}: heading '{head}'; first '{f}'; last '{l}' ({n} verse lines)", first=f, last=l, fi=fi, li=li, n=n, book=book)

def cand(work_id, rank, passage, evs, cbook=None, ci0=None, ci1=None, first_no=None, nlines=None, edition="",
         level="", notes="", excerpt_of="", leads=(), copy=None, whole=False):
    loc = copy
    cf = cl = ""
    if cbook and ci0:
        loc = pgloc(cbook, ci0, ci1)
        raw = check_loc(loc)
        cf, cl = clean(L(cbook)[ci0 - 1]), clean(L(cbook)[ci1 - 1])
        notes = (notes + f" Locator extracts {raw} raw lines (checked by ebook_workshop.extract).").strip()
    ev_s = [e["s"] if isinstance(e, dict) else e for e in evs]
    srcs = sorted({(e["book"] if isinstance(e, dict) else "") for e in evs} - {""})
    exev = "; ".join(NAMES[b].split(" (")[0] for b in srcs)
    rec(work_id=work_id, rank=rank, passage=passage, lines=nlines, first_line_number=first_no, evidence=ev_s,
        leads=list(leads), copy=loc or "", copy_first=cf, copy_last=cl, edition=edition, level_estimate=level,
        notes=notes, excerpt_of=excerpt_of, excerpt_evidence=exev, whole=whole)
    print("REC", work_id, rank, passage, nlines, first_no, loc[:90] if loc else "")
NAMES["12925"] = "PG #12925 Carman, The World's Best Poetry vol. 10 (1904)"

def gen_mask(book, lo, hi, skip=r"^\s*_|^\s*\[|^\s*$"):
    X = L(book); return {i: not re.search(skip, X[i]) for i in range(lo - 1, hi)}

def gnum(book, idx, lo, hi, skip=r"^\s*_|^\s*\[|^\s*$", fwd=True, pat=r"\s{3,}(\d+)\s*$"):
    X = L(book); k = 0
    rng = range(idx - 1, hi) if fwd else range(idx - 1, lo - 2, -1)
    for i in rng:
        if re.search(skip, X[i]): continue
        m = re.search(pat, X[i])
        if m: return int(m.group(1)) - k if fwd else int(m.group(1)) + k
        k += 1

def gmap(e, cb, lo, hi, cut=0.6, skip=r"^\s*_|^\s*\[|^\s*$", pat=r"\s{3,}(\d+)\s*$"):
    f = find(cb, e["first"], lo - 1, hi, cut, 2)
    if not f: return None
    fi = f[0][1]
    l = find(cb, e["last"], fi - 1, hi, cut, 3)
    if not l: return ("nolast", fi)
    li = min(x[1] for x in l if x[0] >= l[0][0] - 0.05)
    X = L(cb)
    n0 = gnum(cb, fi, lo, hi, skip, True, pat); n0b = gnum(cb, fi, lo, hi, skip, False, pat)
    n1 = gnum(cb, li, lo, hi, skip, False, pat); n1f = gnum(cb, li, lo, hi, skip, True, pat)
    nv = sum(1 for i in range(fi - 1, li) if not re.search(skip, X[i]))
    d = dict(first_idx=fi, last_idx=li, first=X[fi - 1].strip(), last=X[li - 1].strip(), r=(round(f[0][0], 2), round(l[0][0], 2)), n0=(n0b, n0), n1=(n1, n1f), verse_lines=nv)
    print(d); return d
