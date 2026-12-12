"""gaps.py <work spec> <anth> <a0> <a1>: work verse numbers matched by anthology lines a0..a1, with gaps (unmatched stretches >=4 work lines)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match import work_lines, anth_lines, key
spec, n, a0, a1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
W = work_lines(spec); A = anth_lines(n)
idx = {}
for s, v in W:
    if v: idx.setdefault(key(s), []).append(v)
hit = []; last = None
for l in A[a0:a1 + 1]:
    k = key(l)
    c = idx.get(k)
    if c:
        if last is None: w = c[0]
        else: w = min(c, key=lambda x: abs(x - last))
        hit.append(w); last = w
hit = sorted(set(hit)); print("matched", len(hit), "range", hit[0], hit[-1])
for x, y in zip(hit, hit[1:]):
    if y - x >= 5: print("  gap after", x, "next", y, "(", y - x - 1, "work lines unmatched)")
