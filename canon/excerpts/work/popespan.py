import sys,json
sys.path.insert(0,'../../..'); sys.path.insert(0,'.')
from lib import *
B9=body('9800')
def numof(i):  # i 0-based index in B9; printed number via nearest trailing number
    f=gnum('9800',i+1,max(1,i-60),min(len(B9),i+60),r"^\s*$|^\s*\*|^\s*[A-Z ]{6,}$",True)
    b=gnum('9800',i+1,max(1,i-60),min(len(B9),i+60),r"^\s*$|^\s*\*|^\s*[A-Z ]{6,}$",False)
    return b,f
def locate(r,lo,hi):
    a=find('9800',r['wfirst'],lo,hi,0.8,1); b=find('9800',r['wlast'],(a[0][1]-1 if a else lo),hi,0.8,1)
    return (a[0][1] if a else None),(b[0][1] if b else None)
if __name__=="__main__":
    f,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    seen=set()
    for l in open(f,encoding='utf-8'):
        if not l.startswith('{'): continue
        r=json.loads(l); k=(r['anth'],r['w0'],r['w1'])
        if k in seen or r['hits']<5: continue
        seen.add(k)
        a,b=locate(r,lo,hi)
        print(r['anth'][:14],r['hits'],a,b,numof(a-1) if a else None,numof(b-1) if b else None,'|',r['afirst'][:30],'|',(r['above'][-1] if r['above'] else '')[:40])
