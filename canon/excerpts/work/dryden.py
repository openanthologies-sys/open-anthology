from lib import *
import json
NAMES['32308']="PG #32308 Warner & Mabie, Library of the World's Best Literature vol. 12"
NAMES['11488']="PG #11488 Dryden, Poetical Works vol. 1 (Gilfillan ed.)"
W2='ia:englishpoetssele02warduoft'
C='11488'; B=body(C)
def numbering(lo,hi):
    m={}; cur=0
    for i in range(lo,hi+1):
        t=B[i-1]
        if not t.strip() or re.fullmatch(r'\s*\*[\s*]*',t) or t.strip().startswith('['): continue
        mm=re.search(r'\s{3,}(\d+)\s*$',t)
        if mm:
            if int(mm.group(1))!=cur+1 and cur: print('  jump',i,cur+1,mm.group(1))
            cur=int(mm.group(1))
        else: cur+=1
        m[cur]=i
    return m
N=numbering(4284,5334)
print(max(N)); 
for n in (1,150,219,491,544,568,1031): print(n,B[N[n]-1].strip()[:70])
def cl(anth,w0,tol=6):
    for l in open('abs_match.jsonl',encoding='utf-8'):
        if l.startswith('{'):
            r=json.loads(l)
            if r['anth']==anth and abs(r['w0']-w0)<=tol: return r
    raise KeyError((anth,w0))
def ev(a,h,w0):
    r=cl(a,w0); return anth(a,h,r['a0']+1,r['a1']+1)
ED="Dryden, Poetical Works vol. 1 (PG #11488; the file prints Dryden's line numbers every tenth line; not Distributed-Proofreaders-credited)"
if __name__=="__main__":
    cand('john-dryden/absalom-and-achitophel',1,'Part I, ll. 150-219 (Achitophel)',
     [ev(W2,'[From Absalom and Achitophel, Part I.]',152),ev(W2,'(continues, Ward p. 456)',194),ev('32262','(cited specimen; From Shakespeare to Pope p. 201)',152),ev('32308','(Achitophel and the plot)',137)],
     C,N[150],N[219],150,70,ED,'',
     "Achitophel's portrait and the first part of the plot. Ward vol. 2 prints ll. 150-219 across two page clusters; Alden cites ll. 150-178 as a specimen; World's Best Literature vol. 12 prints ll. 135-213 with its own commentary. Line numbers are Dryden's, as printed.",'Absalom and Achitophel')
    cand('john-dryden/absalom-and-achitophel',2,'Part I, ll. 491-568 (the malcontents; Zimri and the factions)',
     [ev(W2,'[From Absalom and Achitophel, Part I.] (ll. 491-527)',493),ev(W2,'(continues, Ward p. 458; ll. 529-568, incl. Zimri)',531),ev('11618','[From Absalom and Achitophel.] (Zimri, ll. 544-568)',546),ev('32308','(Zimri; ll. 543-562)',545),ev('32262','(cited specimen; ll. 491-500)',493)],
     C,N[491],N[568],491,78,ED,'',
     "Contains the Zimri portrait (ll. 544-568: Beers prints it as the Absalom and Achitophel selection; Ward vol. 2 and World's Best Literature vol. 12 also print it). Ward prints the whole run 491-568 in two clusters.",'Absalom and Achitophel')
