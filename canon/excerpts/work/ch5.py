exec(open('ch2.py',encoding='utf-8').read().split('# ---- General Prologue')[0])
TB='44833'
books=[(i+1,l.strip()) for i,l in enumerate(L(TB)) if 10000<=i+1<=20532 and re.match(r'^\s*BOOK [IVX]+\.\s*$',l)]
print(books)
segs=segments(W,2871,3937,quiet=True)
for k,s in enumerate(segs):
    if not s['lines']: continue
    a=s['lines'][0][0]; b=s['lines'][-1][0]
    e=anth(W,s['note'][:100],a,b)
    try:
        r=M(e,TB,10000,20532)
        bk=[x for x in books if x[0]<r['first_idx']][-1][1]
        print(k,bk,s['note'][:80],'|',r['n0'],r['n1'],r['verse_lines'])
    except Exception as ex: print(k,'ERR',ex)
