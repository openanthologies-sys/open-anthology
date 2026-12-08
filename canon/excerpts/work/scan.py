import sys,re
from ebook_workshop.fetch import Fetcher, pg_text
f=Fetcher(offline=True)
BOOKS="11618 10161 32262 13535 19316 2619 2620 2621 2622 66619 19221 9667 9668 9669 30235 55496 6652 49790 52133 26413 30851 42058 19923 22795 12759 12924 16786 43223 16436 43984 1304 12925".split()
PAT={
'prologue':r'prolog',
'knight':r"knight.?s tale|palamon",
'wife':r"wife of bath",
'troilus':r"troilus",
'duchess':r"duchess|duchesse|blanche",
'fame':r"hous(e)? of fame",
'gower':r"confessio|gower",
'piers':r"piers|langland",
'brut':r"layamon|la[3ȝ]amon|\bbrut\b",
'lydgate':r"lydgate|troy.?book|thebes",
'henryson':r"henryson|fabil|fable",
'wallace':r"wallace|harry|hary",
'launfal':r"launfal",
'mannyng':r"mannyng|brunne|handlyng",
'amoretti':r"amoretti",
'wroth':r"wroth|pamphilia",
'lanier':r"lanier|lanyer|salve deus",
'drayton':r"poly.?olbion|drayton",
'hero':r"hero and leander|leander",
'pl':r"paradise lost",
'pr':r"paradise regain",
'absalom':r"absalom|achitophel",
'hudibras':r"hudibras",
'rape':r"rape of the lock",
'man':r"essay on man",
'crit':r"essay on criticism",
'night':r"night.?thoughts|young, edward|edward young",
'grave':r"the grave|blair",
'vanity':r"vanity of human",
'task':r"the task",
'village':r"deserted village",
'marmion':r"marmion",
'lady':r"lady of the lake",
'donjuan':r"don juan",
'childe':r"childe harold",
'mazeppa':r"mazeppa",
'christabel':r"christabel",
}
keys=sys.argv[1].split(",")
for b in BOOKS:
    url,t=pg_text(f,b); L=t.splitlines()
    for i,l in enumerate(L):
        for k in keys:
            if re.search(PAT[k],l,re.I) and len(l.strip())<90:
                print(f"{k:9} {b:6} {i+1:6} | {l.strip()[:85]}")
