"""Find which spans of a long work the cached anthologies print. Code copies every line it shows."""
import sys, re, json
from pathlib import Path
from ebook_workshop.fetch import Fetcher, pg_text
from ebook_workshop.extract import pg_body
from ebook_workshop.normalize import word_chars
from ebook_workshop.sources import split_front_matter

f = Fetcher(offline=True)
HEAD = re.compile(r"^(?:[IVXLC]+\.?|\d+\.?|(PART|BOOK|CANTO|SECTION|PROEM|PRELUDE|EPILOGUE|PROLOGUE|INTRODUCTION)\b.*|[^a-z]{1,60})$")

def key(s):
    s = re.sub(r"\[\d+\]|\s{2,}\d{1,4}\s*$|\*", "", s.replace("_", ""))
    return word_chars(s).casefold()

def drop_illus(L):
    """blank out '[Illustration ...]' blocks (possibly several lines, closing at a line ending in ']')"""
    out = []; inb = False
    for l in L:
        s = l.strip()
        if not inb and s.startswith("[Illustration"):
            inb = not s.endswith("]"); out.append(""); continue
        if inb:
            if s.endswith("]"): inb = False
            out.append(""); continue
        out.append(l)
    return out

def work_lines(spec):
    """spec: poem file path, or pg:<n>:<start-line-index>:<end-line-index> (body indices)"""
    if spec.startswith("pg:"):
        _, n, a, b = spec.split(":")
        _, t = pg_text(f, n); L = pg_body(t)[int(a):int(b) + 1]
    elif spec.startswith("body:"):
        L = Path(spec[5:]).read_text(encoding="utf-8").split(chr(10))
    else:
        p = Path(spec); _, body = split_front_matter(p.read_text(encoding="utf-8"), p); L = body.split("\n")
    L = drop_illus(L)
    out = []; v = 0
    for l in L:
        s = l.strip()
        if not s: continue
        if HEAD.match(s.replace("_", "")) and len(s) < 60: out.append((s, None)); continue
        v += 1; out.append((s, v))
    return out

def anth_lines(n):
    if n.startswith("ia:"):
        i = n[3:]; return f.get(f"https://archive.org/download/{i}/{i}_djvu.txt").decode("utf-8", "replace").split(chr(10))
    _, t = pg_text(f, n); return pg_body(t)

def run(spec, anths, minhits=3):
    W = work_lines(spec)
    idx = {}; pre = {}
    for i, (s, v) in enumerate(W):
        k = key(s)
        if v and len(k) >= 18: idx.setdefault(k, []).append(i)
        if v and len(k) >= 30: pre.setdefault(k[:28], []).append(i)
    res = []
    for n in anths:
        try: A = anth_lines(n)
        except Exception as e: continue
        hits = []
        for ai, l in enumerate(A):
            k = key(l)
            cands = idx.get(k) or (pre.get(k[:28]) if len(k) >= 28 else None)
            if cands:
                if hits:
                    w = min(cands, key=lambda c: abs(c - hits[-1][1]))
                else: w = cands[0]
                hits.append((ai, w))
        cl = []
        for h in hits:
            if cl and 0 < h[0] - cl[-1][-1][0] <= 12 and 0 < h[1] - cl[-1][-1][1] <= 40: cl[-1].append(h)
            else: cl.append([h])
        for c in cl:
            if len(c) < minhits: continue
            a0, w0 = c[0]; a1, w1 = c[-1]
            # heading: nearest non-blank lines above the first hit
            above = [A[i].strip() for i in range(max(0, a0 - 8), a0) if A[i].strip()][-4:]
            res.append(dict(anth=n, hits=len(c), a0=a0, a1=a1, w0=W[w0][1], w1=W[w1][1],
                            wfirst=W[w0][0], wlast=W[w1][0], afirst=A[a0].strip(), alast=A[a1].strip(), above=above))
    return W, res

if __name__ == "__main__":
    spec = sys.argv[1]; anths = Path(sys.argv[2]).read_text().split()
    W, res = run(spec, anths)
    total = max((v for _, v in W if v), default=0)
    print("WORK", spec, "verse lines", total)
    for r in sorted(res, key=lambda r: r["w0"]):
        print(json.dumps(r, ensure_ascii=False))
