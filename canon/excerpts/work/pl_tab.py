import sys,json,re
sys.path.insert(0,'../../..')
from match import work_lines
spec,MF,BOOKRE=(sys.argv[1:4] if len(sys.argv)>3 else ("pg:26:0:10730","pl_match.jsonl","Book [IVX]+"))
W=work_lines(spec)
# book starts: headings in W matching BOOKRE after the contents; value = verse number of next verse line
bk=[(s,v) for s,v in W if v and re.fullmatch(BOOKRE,s)]
def conv(w):
    b=[x for x in bk if x[1]<=w][-1]; return b[0],w-b[1]
if __name__=="__main__":
    print(bk)
    seen=set()
    rows=[]
    for l in open(MF,encoding='utf-8'):
        if not l.startswith('{'): continue
        r=json.loads(l); k=(r['anth'],r['w0'],r['w1'])
        if k in seen: continue
        seen.add(k)
        b0,l0=conv(r['w0']); b1,l1=conv(r['w1'])
        rows.append((r['w0'],r['anth'],r['hits'],f"{b0} {l0} - {b1} {l1}",r['afirst'][:30],r['above'][-1][:40] if r['above'] else ''))
    for x in sorted(rows):
        if x[2]>=5: print(x[1],x[2],x[3],'|',x[4],'|',x[5])
