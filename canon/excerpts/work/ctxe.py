"""ctxe.py <m-file> <w0> <w1> [pad]: for each cluster in the m-file overlapping work lines w0..w1, show the anthology lines just outside the cluster."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match import anth_lines
W = os.path.dirname(os.path.abspath(__file__))
mf, w0, w1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); pad = int(sys.argv[4]) if len(sys.argv) > 4 else 5
rows = [json.loads(l) for l in open(os.path.join(W, mf), encoding="utf-8") if l.startswith("{")]
for r in sorted(rows, key=lambda r: r["anth"]):
    if r["w0"] > w1 or r["w1"] < w0: continue
    A = anth_lines(r["anth"]); a0, a1 = r["a0"], r["a1"]
    print(f'=== {r["anth"]} h{r["hits"]} a{a0}-{a1} w{r["w0"]}-{r["w1"]}')
    def show(lo, hi):
        for i in range(max(0, lo), min(hi, len(A))):
            if A[i].strip(): print(f"  {i} {' '.join(A[i].split())[:78]}")
    show(a0 - pad - 3, a0 + 1); print("  ..."); show(a1, a1 + pad + 3)
