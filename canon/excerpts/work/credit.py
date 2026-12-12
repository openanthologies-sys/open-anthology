"""credit.py <PG nums>: print producer credit / edition lines from the cached PG header (fetches via Fetcher if absent)."""
import sys, re
from ebook_workshop.fetch import Fetcher, pg_text
f = Fetcher()
for n in sys.argv[1:]:
    try: _, t = pg_text(f, n)
    except Exception as e: print(n, "ERR", repr(e)[:100]); continue
    head = t[:6000]
    c = re.findall(r"(?:Produced by|Transcribed|Transcriber|Credits?:|Updated editions|Online Distributed|Distributed Proofread)[^\n]*(?:\n[^\n]+){0,2}", t[:9000] + t[-3000:])
    print(n, "|", " ".join(" ".join(x.split()) for x in c)[:300])
