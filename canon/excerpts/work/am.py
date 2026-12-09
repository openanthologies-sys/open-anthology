from lib import *
import collections
C='10602'; X=L(C)
st=7602; en=[i+1 for i in range(st,len(X)) if re.match(r'^\s*EPITHALAMION',X[i])][0]
son=[]
for i in range(st,en):
    m=re.fullmatch(r'\s*([IVXLC]+)\.\s*',X[i])
    if m:
        j=i+1
        while not X[j].strip(): j+=1
        k=j
        while k<en and X[k].strip(): k+=1
        son.append((m.group(1),j+1,k))  # first idx, last idx (1-based)
print(len(son))
ANTH='11618 10161 32262 13535 19316 2619 2620 2621 2622 66619 19221 9667 9668 9669 30235 55496 1304 12925 ia:englishpoetssele01warduoft 12759 16786 43223'.split()
idx={}
for b in ANTH:
    idx[b]={}
    for i,l in enumerate(L(b)):
        z=norm(l)
        if len(z)>12: idx[b].setdefault(z[:28],[]).append(i+1)
hits=collections.defaultdict(list)
for num,a,z in son:
    key=norm(X[a-1])[:28]
    for b in ANTH:
        cands=[(k,v) for k,v in idx[b].items() if k[:20]==key[:20] or difflib.SequenceMatcher(None,k,key).ratio()>0.85] if True else []
        for k,v in cands:
            hits[num].append((b,v[0]))
import json
json.dump({'son':son,'hits':hits},open('amoretti.json','w'))
for num,a,z in son:
    if hits[num]: print(num, len({h[0] for h in hits[num]}), hits[num][:8], clean(X[a-1])[:50])
