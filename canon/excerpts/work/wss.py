import sys
from ebook_workshop.fetch import Fetcher, wikisource_api
f=Fetcher()
ns=sys.argv[1]
for q in sys.argv[2:]:
    d=f.get_json(wikisource_api({"action":"query","list":"search","srsearch":q,"srlimit":"20","srnamespace":ns}))
    for p in d["query"]["search"]: print(q,"=>",p["title"])
