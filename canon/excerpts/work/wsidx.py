import sys, collections
from ebook_workshop.fetch import Fetcher, wikisource_api
f=Fetcher()
for t in sys.argv[1:]:
    q=collections.Counter(); n=0; cont={}
    while True:
        p={"action":"query","generator":"proofreadpagesinindex","gprppiititle":t,"prop":"proofread","gprppiiprop":"ids|title"}
        p.update(cont)
        d=f.get_json(wikisource_api(p))
        for pg in d.get("query",{}).get("pages",[]):
            n+=1; q[pg.get("proofread",{}).get("quality","missing")]+=1
        if "continue" in d: cont={k:str(v) for k,v in d["continue"].items()}
        else: break
    print(t, n, dict(q))
