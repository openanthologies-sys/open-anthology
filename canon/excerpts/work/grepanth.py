import os
import sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match import anth_lines
from pathlib import Path
anths = Path(sys.argv[1]).read_text().split()
pats = [re.compile(p, re.I) for p in sys.argv[2:]]
for n in anths:
    try: A = anth_lines(n)
    except Exception: continue
    for i, l in enumerate(A):
        s = " ".join(l.split())
        if any(p.search(s) for p in pats): print(n, i, s[:110])
