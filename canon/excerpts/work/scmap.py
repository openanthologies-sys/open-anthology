import sys,json,re
sys.path.insert(0,'../../..'); sys.path.insert(0,'.')
from lib import *
def build(book,lo,hi,canto_pat):
    B=body(book); m={}; cur=0; canto=None; cantos=[]
    for i in range(lo,hi):
        t=B[i]
        if re.fullmatch(canto_pat,t.strip()): canto=t.strip().title(); cur=0; cantos.append((canto,i+1)); continue
        if not t.strip() or re.fullmatch(r'\s*[IVXLC]+\.?\s*',t) or re.fullmatch(r'[A-Z .,;\'-]{4,}',t.strip()) or t.strip().startswith('['): continue
        mm=re.search(r'\s{3,}(\d+)\s*$',t)
        cur=int(mm.group(1)) if mm else cur+1
        m[i+1]=(canto,cur)
    return B,m,cantos
def table(book,lo,hi,mf,canto_pat,minh=8):
    B,m,cantos=build(book,lo,hi,canto_pat)
    seen=set(); out=[]
    for l in open(mf,encoding='utf-8'):
        if not l.startswith('{'): continue
        r=json.loads(l); k=(r['anth'],r['w0'],r['w1'])
        if k in seen or r['hits']<minh: continue
        seen.add(k)
        a=find(book,r['wfirst'],lo,hi,0.8,1); 
        b=find(book,r['wlast'],(a[0][1]-1 if a else lo),hi,0.8,1)
        if a and b: out.append((a[0][1],b[0][1],r))
    for a,b,r in sorted(out,key=lambda x:x[0]):
        print(r['anth'][:12],r['hits'],m.get(a),m.get(b),'|',r['afirst'][:32],'|',(r['above'][-1] if r['above'] else '')[:40])
    return B,m,cantos,out
if __name__=="__main__":
    book,lo,hi,mf,pat=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]
    B,m,c,o=table(book,lo,hi,mf,pat)
    print(c)
