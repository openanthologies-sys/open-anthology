import sys,re
from lib import *
W=r"(prolog|knight|wife of bath|wyf|troilus|troylus|duchess|duchesse|fame|confessio|piers|plowman|ploughman|layamon|brut\b|troy|thebes|fabil|fable|wallace|launfal|handlyng|amoretti|pamphilia|salve deus|polyolbion|poly-olbion|leander|paradise|absalom|achitophel|hudibras|rape of the lock|essay on|night thoughts|night-thoughts|the grave|vanity of human|the task|deserted village|marmion|lady of the lake|don juan|childe harold|mazeppa|christabel|passus|sestiad)"
for b in sys.argv[1].split(","):
    X=L(b)
    for i,l in enumerate(X):
        s=l.strip()
        if 3<len(s)<100 and re.search(W,s,re.I) and (re.fullmatch(r"[^a-z]{4,}",s) or re.search(r"(^|[\[(_ ])(from|FROM|From)\b",s)):
            print(f"{b[3:20]:18} {i+1:6} | {s[:90]}")
