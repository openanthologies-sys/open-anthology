import sys
from ebook_workshop.fetch import Fetcher, pg_text
f=Fetcher()
for n in sys.argv[1:]:
    try:
        url,t=pg_text(f,n); print(n,"ok",len(t),url,flush=True)
    except Exception as e: print(n,"ERR",e,flush=True)
