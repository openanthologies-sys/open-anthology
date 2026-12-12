"""wfind.py <work spec> <w0> [<w1>] | <work spec> text:<substring>: print work verse lines (number + text, copied by code)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match import work_lines, key
W = work_lines(sys.argv[1])
a = sys.argv[2]
if a.startswith("text:"):
    k = key(a[5:])
    for s, v in W:
        if v and k in key(s): print(v, s)
else:
    a = int(a); b = int(sys.argv[3]) if len(sys.argv) > 3 else a
    for s, v in W:
        if v is None and False: print(s)
        if v and a <= v <= b: print(v, s)
