import sys,json,re
sys.path.insert(0,'../../..'); sys.path.insert(0,'.')
import match
def tab(c,minh=5):
    W=match.work_lines('body:by_%s.txt'%c)
    # stanza index per verse number
    st={}; k=0
    for s,v in W:
        if v is None and re.fullmatch(r'[IVXLC]+\.?',s): k+=1
        elif v: st[v]=k
    print(c,'stanzas',k,'verse lines',max(st))
    seen=set(); rows=[]
    for l in open('by_%s_match.jsonl'%c,encoding='utf-8'):
        if not l.startswith('{'): continue
        r=json.loads(l); key=(r['anth'],r['w0'],r['w1'])
        if key in seen or r['hits']<minh: continue
        seen.add(key); rows.append(r)
    for r in sorted(rows,key=lambda r:r['w0']):
        print(' ',r['anth'][:12],r['hits'],'st',st[r['w0']],'-',st[r['w1']],'v',r['w0'],r['w1'],'|',r['afirst'][:34],'|',(r['above'][-1] if r['above'] else '')[:40])
for c in sys.argv[1:]: tab(c)
