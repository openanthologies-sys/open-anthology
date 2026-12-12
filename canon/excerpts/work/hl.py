import sys,json
sys.path.insert(0,'.')
from lib import *
NAMES['ia:englishpoetssele01warduoft']="archive.org englishpoetssele01warduoft Ward, The English Poets vol. 1 (1880; OCR)"
B=body('21262')
def num(lo,hi):
    m={};cur=0
    for i in range(lo,hi):
        t=B[i]
        if not t.strip() or t.strip().startswith('_') or t.strip().startswith('[') or re.fullmatch(r'[A-Z .,;-]{4,}',t.strip()): continue
        mm=re.search(r'\s{3,}(\d+)\s*$',t)
        cur=int(mm.group(1)) if mm else cur+1
        m[i+1]=cur
    return m
m=num(200,769)   # first sestiad verse (after the argument)
rev={v:k for k,v in m.items()}
rows=[json.loads(l) for l in open('hl_match.jsonl',encoding='utf-8') if l.startswith('{')]
W1='ia:englishpoetssele01warduoft'
ward=[r for r in rows if r['anth']==W1]
ED="Marlowe, Hero and Leander, first Sestiad (Marlowe's part), in PG #21262 (Distributed Proofreaders; Marlowe's line numbers printed every tenth line; the volume continues with Chapman's sestiads, outside the span)"
def ev(r,h): return anth(r['anth'],h,r['a0']+1,r['a1']+1)
items=[]
for r in ward:
    a=find('21262',r['wfirst'],200,769,0.8,1); b=find('21262',r['wlast'],a[0][1]-1,769,0.8,1)
    items.append((r,m[a[0][1]],m[b[0][1]]))
for k,(r,n0,n1) in enumerate(items,1): print(k,n0,n1,B[rev[n0]-1][:40],'|',B[rev[n1]-1][:40])
al=[r for r in rows if r['anth']=='32262'][0]
labels=[("Hero's description","Ward vol. 1 prints ll. 1-43 ('From the First Sestiad of Hero and Leander'); Alden cites ll. 18-26 as a specimen."),
 ("the festival day and the meeting","Ward vol. 1 prints ll. 132-196."),
 ("Leander's arguments to Hero","Ward vol. 1 prints ll. 329-376.")]
for k,((r,n0,n1),(lab,note)) in enumerate(zip(items,labels),1):
    evl=[ev(r,'From the First Sestiad of Hero and Leander')]
    if k==1: evl.append(ev(al,'(cited specimen)'))
    cand('christopher-marlowe/hero-and-leander',k,f'First Sestiad, ll. {n0}-{n1} ({lab})',evl,'21262',rev[n0],rev[n1],n0,n1-n0+1,ED,'',note+" Single anthology (Ward, OCR) apart from Alden; Chapman's sestiads are not Marlowe's and are not proposed.",'Hero and Leander')
