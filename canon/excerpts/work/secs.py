import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from passage import wlines
W, R = wlines(sys.argv[1])
cur = None; out = []
for s, v, i in W:
    if v is None:
        out.append([s, None, None])
    else:
        if out and out[-1][1] is None: out[-1][1] = v
        if out: out[-1][2] = v
print(" | ".join(f"{h}:{a}-{b}" for h, a, b in out))
