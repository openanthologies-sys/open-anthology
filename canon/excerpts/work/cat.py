import sys,re
from ebook_workshop.fetch import Fetcher
from ebook_workshop.locate import catalog
f=Fetcher(offline=True)
cat=catalog(f)
pat=re.compile(sys.argv[1],re.I)
for r in cat:
    if r["Language"]=="en" and pat.search(r["Title"]+" | "+r["Authors"]):
        print(r["Text#"],"|",r["Title"][:110].replace("\n"," "),"|",r["Authors"][:80])
