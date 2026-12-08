import sys
from ebook_workshop.fetch import Fetcher
from ebook_workshop.extract import extract
from ebook_workshop.normalize import normalize
f=Fetcher(offline=len(sys.argv)>3)
ex=extract(sys.argv[1],f)
open(sys.argv[2],"w",encoding="utf-8").write(normalize(ex.text,ex.fmt))
print(ex.meta.get("page_qualities") and sorted(set(ex.meta["page_qualities"])), ex.url[:120])
