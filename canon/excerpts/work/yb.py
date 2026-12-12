import sys,json
sys.path.insert(0,'.')
from lib import *
NAMES.update({'12925':"PG #12925 Carman, The World's Best Poetry vol. 10 (1904)",'ia:englishpoetssele03warduoft':"archive.org englishpoetssele03warduoft Ward, The English Poets vol. 3 (1880; OCR)",'ia:englishpoetssele04warduoft':"archive.org englishpoetssele04warduoft Ward, The English Poets vol. 4 (OCR)",'ia:englishpoetssele02warduoft':"archive.org englishpoetssele02warduoft Ward, The English Poets vol. 2 (1880; OCR)"})
def setup(book,lo,hi,mf,headpat):
    B=body(book); m={};cur=0;head=None
    for i in range(lo-1,hi):
        t=B[i]
        if re.fullmatch(headpat,t.strip()): head=t.strip(); cur=0; continue
        if not t.strip() or re.fullmatch(r'[A-Z .,;\'-]{4,}',t.strip()) or t.strip().startswith('['): continue
        mm=re.search(r'\s{3,}(\d+)\s*$',t)
        cur=int(mm.group(1)) if mm else cur+1
        m[i+1]=(head,cur)
    rev={v:k for k,v in m.items()}
    out=[];seen=set()
    for l in open(mf,encoding='utf-8'):
        if not l.startswith('{'): continue
        r=json.loads(l); k=(r['anth'],r['w0'],r['w1'])
        if k in seen or r['hits']<5: continue
        seen.add(k)
        a=find(book,r['wfirst'],lo-1,hi,0.8,1); b=find(book,r['wlast'],(a[0][1]-1 if a else lo),hi,0.8,1)
        if a and b: out.append((a[0][1],b[0][1],r))
    return B,m,rev,out
def mk(book,lo,hi,mf,headpat,work,wname,ED,items):
    B,m,rev,out=setup(book,lo,hi,mf,headpat)
    for rank,head,n0,n1,label,note in items:
        evl=[]
        for a,b,r in sorted(out,key=lambda x:-x[2]['hits']):
            ma,mb=m.get(a),m.get(b)
            if ma and mb and ma[0]==head==mb[0] and ma[1]>=n0-3 and mb[1]<=n1+3 and mb[1]>=ma[1] and r['hits']>=8:
                evl.append(anth(r['anth'],f"({(head or '')} ll. {ma[1]}-{mb[1]}; {r['hits']} lines matched)",r['a0']+1,r['a1']+1))
        hn=(head or '').title().rstrip('.')
        cand(work,rank,(f'{hn}, ' if head else '')+f'll. {n0}-{n1} ({label})',evl[:8],book,rev[(head,n0)],rev[(head,n1)],n0,n1-n0+1,ED,'',note+" Line numbers are the printed ones in the copy-text.",wname)
