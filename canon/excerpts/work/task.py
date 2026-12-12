from lib import *
import json
W2='ia:englishpoetssele03warduoft'
C='3698'; B=body(C)
heads={}
for i,l in enumerate(B):
    if re.fullmatch(r'BOOK [IVX]+\.',l.strip()) and i>140: heads[l.strip().rstrip('.')]=i+1
order=list(heads)
def book_lines(bk):
    s=heads[bk]; e=heads[order[order.index(bk)+1]] if bk!=order[-1] else len(B)
    out=[]; inote=False
    for i in range(s,e-1+0):
        t=B[i].strip()
        if inote:
            if t.endswith(']') or t.endswith(']”'): inote=False
            continue
        if not t: continue
        if t.startswith('['): 
            if not (t.endswith(']') ): inote=True
            continue
        if re.fullmatch(r'[A-Z .,;:\'’-]{4,}',t): continue
        if re.fullmatch(r'BOOK [IVX]+\.?',t): continue
        out.append(i+1)
    return out
BL={b:book_lines(b) for b in order}
print({b:len(v) for b,v in BL.items()})
def ln(bk,n): return BL[bk][n-1]
for bk,n in (('BOOK II',1),('BOOK II',206),('BOOK I',534),('BOOK IV',1),('BOOK VI',57)): print(bk,n,B[ln(bk,n)-1].strip()[:60])
def cl(anth,w0,tol=5):
    for l in open('task_match.jsonl',encoding='utf-8'):
        if l.startswith('{'):
            r=json.loads(l)
            if r['anth']==anth and r['hits']>=8 and abs(r['w0']-w0)<=tol: return r
    raise KeyError((anth,w0))
off={'BOOK I':0,'BOOK II':781,'BOOK III':1613,'BOOK IV':2460,'BOOK V':3261,'BOOK VI':4167}
def ev(a,h,bk,n):
    r=cl(a,off[bk]+n+ (7 if bk=='BOOK I' else 0)+0 ,6)
    return anth(a,h,r['a0']+1,r['a1']+1)
ED="Cowper, The Task, in PG #3698 (produced by Les Bowler, not Distributed-Proofreaders-credited; prints no line numbers, so numbers are counted by code from the book heading, skipping the book's bracketed headnote)"
def P(rank,bk,a,b,evs,notes,label):
    cand('william-cowper/the-task',rank,f'Book {bk.split()[1]}, ll. {a}-{b} ({label})',evs,C,ln(bk,a),ln(bk,b),a,b-a+1,ED,'',notes,'The Task')
if __name__=="__main__":
    pass
    R=lambda a: a
    P(1,'BOOK II',206,254,[ev('10161','[LOVE OF ENGLAND]','BOOK II',206),ev(W2,'England.','BOOK II',206),ev('12924','FROM "THE TIMEPIECE": "THE TASK," BK. II. (ll. 206-238)','BOOK II',206)],
      "'England, with all thy faults, I love thee still': Bernbaum and Ward print ll. 206-254; World's Best Poetry vol. 8 prints ll. 206-238.",'England')
    P(2,'BOOK II',1,47,[ev('10161',"[MAN'S INHUMANITY]",'BOOK II',1),ev('12924','(Task, Bk. II, ll. 2-47)','BOOK II',1),ev('11618','(ll. 2-11)','BOOK II',1)],
      "'Oh for a lodge in some vast wilderness'. Bernbaum prints ll. 1-47; World's Best Poetry vol. 8 ll. 2-47 (the first line is the heading's line there); Beers ll. 2-11.",'The lodge in the wilderness; slavery')
    P(3,'BOOK IV',1,41,[ev('10161','[THE ARRIVAL OF THE POST]','BOOK IV',1),ev(W2,'The Post. The Fireside in Winter.','BOOK IV',1)],
      "The post-boy and the news (the opening of 'The Winter Evening'). Bernbaum and Ward print exactly ll. 1-41.",'the post-boy')
    P(4,'BOOK IV',120,166,[(lambda r: anth('11618','O Winter, ruler of the inverted year',r['a0'],r['a1']+1))(cl('11618',2460+121)),ev(W2,'(Ward, Winter)','BOOK IV',122)],
      "'O Winter, ruler of the inverted year'. Beers prints ll. 120-143, Ward ll. 122-166.",'Winter')
    P(5,'BOOK VI',57,117,[ev('10161','[MEDITATION IN WINTER]','BOOK VI',57),ev(W2,'Meditation in Winter.','BOOK VI',57)],
      "Bernbaum and Ward both print ll. 57-117 ('The night was winter in his roughest mood').",'winter walk')
    P(6,'BOOK III',108,132,[ev('10161','[COWPER, THE RELIGIOUS RECLUSE]','BOOK III',108),ev(W2,'Autobiographical.','BOOK III',108)],
      "'I was a stricken deer': Bernbaum and Ward print ll. 108-132. Short.",'the stricken deer')
    P(7,'BOOK VI',295,320,[ev(W2,'The Poet in the Woods.','BOOK VI',295),ev('32262','(cited specimen of blank verse)','BOOK VI',295)],
      "Ward and Alden print ll. 295-320.",'the poet in the woods')
    P(8,'BOOK V',379,445,[ev('10161','[THE BASTILE]','BOOK V',379)],"Bernbaum only.",'the Bastille')
    P(9,'BOOK I',534,590,[ev(W2,'Crazy Kate. The Gipsies.','BOOK I',534)],"Ward only (prints from 'There often wanders one, whom better days').",'Crazy Kate')
