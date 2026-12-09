import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match import anth_lines
n=sys.argv[1]; A=anth_lines(n)
for spec in sys.argv[2:]:
    a,b=map(int,spec.split("-"))
    print("---",n,a,b)
    for i in range(a,min(b,len(A))):
        if A[i].strip(): print(i," ".join(A[i].split())[:100])
