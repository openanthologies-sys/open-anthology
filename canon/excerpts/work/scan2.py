import sys,re
from ebook_workshop.fetch import Fetcher, pg_text
f=Fetcher(offline=True)
BOOKS=sys.argv[1].split(",")
W=r"(prolog|knight|wife of bath|troilus|book of the duch|boke of the duch|house of fame|hous of fame|confessio|piers|plowman|ploughman|layamon|brut\b|troy|thebes|fabil|fable|wallace|launfal|handlyng|amoretti|sonnet|pamphilia|salve deus|polyolbion|poly-olbion|leander|paradise|absalom|achitophel|hudibras|rape of the lock|essay on|night thoughts|night-thoughts|the grave|vanity of human|the task|deserted village|marmion|lady of the lake|don juan|childe harold|mazeppa|christabel)"
for b in BOOKS:
    url,t=pg_text(f,b); L=t.splitlines()
    for i,l in enumerate(L):
        s=l.strip()
        if len(s)>100: continue
        if re.search(r"(^|[\[(_ ])(from|FROM|From)\b",s) and re.search(W,s,re.I) or (re.search(W,s,re.I) and re.fullmatch(r"[^a-z]{4,}",s)) or re.search(r"\(\s*[A-Z][A-Z .]+:\s*_",s) and re.search(W,s,re.I):
            print(f"{b:6} {i+1:6} | {s[:95]}")
