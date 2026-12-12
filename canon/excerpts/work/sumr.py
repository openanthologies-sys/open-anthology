import sys,json,re
sys.path.insert(0,'../../..'); sys.path.insert(0,'.')
import match
def summ(name,spec,pat,minh=5):
    W=match.work_lines(spec)
    tot=max(v for _,v in W if v)
    heads=[(s,v) for i,(s,v) in enumerate(W) if re.fullmatch(pat,s)]
    print(name,'verse lines',tot,heads[:8])
    seen=set()
    for l in open(name+'_match.jsonl',encoding='utf-8'):
        if not l.startswith('{'): continue
        r=json.loads(l); k=(r['anth'],r['w0'],r['w1'])
        if k in seen or r['hits']<minh: continue
        seen.add(k); print(' ',r['anth'],r['hits'],r['w0'],r['w1'],'|',r['afirst'][:34],'|',(r['above'][-1] if r['above'] else '')[:40])
if __name__=="__main__":
    summ(*sys.argv[1:4], *( [int(sys.argv[4])] if len(sys.argv)>4 else []))
