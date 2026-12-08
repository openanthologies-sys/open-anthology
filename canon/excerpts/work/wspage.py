import sys, re, collections
from ebook_workshop.fetch import Fetcher
from ebook_workshop.extract import ws_current_revid, ws_parse
f=Fetcher()
for t in sys.argv[1:]:
    title, rev = ws_current_revid(f, t)
    html = ws_parse(f, title, rev)["text"]
    q = re.findall(r'data-page-quality="(\d)"', html)
    idx = set(re.findall(r'Page:([^/"]+)/\d+', html))
    print(title, rev, "qualities", dict(collections.Counter(q)), list(idx)[:2], len(html))
