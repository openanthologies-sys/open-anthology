import sys
from ebook_workshop.fetch import Fetcher,pg_text
from ebook_workshop.extract import pg_body
f=Fetcher(offline=True)
n=sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3])
L=pg_body(pg_text(f,n)[1])
print("len",len(L))
for i in range(max(0,a),min(len(L),b)):
    if L[i].strip(): print(i, L[i][:100])
