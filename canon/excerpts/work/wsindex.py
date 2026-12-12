"""wsindex.py <Index title>: print the Index page's bibliographic fields and revision id (fetched via Fetcher, cached)."""
import sys, re
from ebook_workshop.fetch import Fetcher, wikisource_api
f = Fetcher()
for t in sys.argv[1:]:
    d = f.get_json(wikisource_api({"action": "query", "prop": "revisions", "rvprop": "content|ids", "rvslots": "main", "titles": t, "formatversion": "2"}))
    pg = d["query"]["pages"][0]; rev = pg["revisions"][0]
    txt = rev["slots"]["main"]["content"]
    print(t, "revid", rev["revid"])
    for m in re.finditer(r"^\|(Title|Author|Translator|Editor|Year|Publisher|Address|Source|Volume|Pages|Progress|Wikidata)=(.*)$", txt, re.M):
        print("  ", m.group(1), "=", m.group(2)[:140])
