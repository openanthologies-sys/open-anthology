import sys, json
from ebook_workshop.fetch import Fetcher, wikisource_api
f=Fetcher()
for q in sys.argv[1:]:
    d=f.get_json(wikisource_api({"action":"query","list":"prefixsearch","pssearch":q,"pslimit":"30"}))
    for p in d["query"]["prefixsearch"]: print(q,"=>",p["title"])
