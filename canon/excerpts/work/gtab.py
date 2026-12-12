import sys,json,re
sys.path.insert(0,'../../..'); sys.path.insert(0,'.')
import match
def table(name,spec,pat,minh=5):
    W=match.work_lines(spec)
    bk=[]
    for i,(s,v) in enumerate(W):
        if v is None and re.fullmatch(pat,s):
            j=i
            while j<len(W) and W[j][1] is None: j+=1
            bk.append((s.rstrip('.'),W[j][1]-1))
    def conv(w):
        b=[x for x in bk if x[1]<w][-1]; return b[0],w-b[1]
    out=[];seen=set()
    for l in open(name+'_match.jsonl',encoding='utf-8'):
        if not l.startswith('{'): continue
        r=json.loads(l); k=(r['anth'],r['w0'],r['w1'])
        if k in seen or r['hits']<minh: continue
        seen.add(k); out.append((r,conv(r['w0']),conv(r['w1'])))
    return W,bk,conv,out
if __name__=="__main__":
    W,bk,conv,out=table(*sys.argv[1:4], *( [int(sys.argv[4])] if len(sys.argv)>4 else []))
    print(bk)
    for r,a,b in sorted(out,key=lambda x:x[0]['w0']):
        print(r['anth'][:12],r['hits'],a,b,'|',r['afirst'][:30],'|',(r['above'][-1] if r['above'] else '')[:40])
