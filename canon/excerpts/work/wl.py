from lib import *
G='9667'; S='ia:specimensofengli00skearich'; B='49580'
SK=r"^\s*$|^\s*\[|^\s*_"
P=r"\s{3,}(\d+)\s*(Fol\..*)?$"
ED="Jamieson (ed.), The Bruce; and Wallace, new ed., vol. II: Wallace ... by Henry the Minstrel (Glasgow: Maurice Ogle, 1869), PG #49580 (credits the Online Distributed Proofreading Team)"
NT=" Jamieson numbers lines per Book and prints folio refs ('Fol. 123 b') in the right margin of some lines; the normalizer must drop them."
X=L(B); bk=[(i+1,l.strip()) for i,l in enumerate(X) if re.fullmatch(r'\s*BUKE [A-Z]+\.\s*',l)]
def bkof(i): return [b for b in bk if b[0]<i][-1]
def nxt(i): 
    n=[b[0] for b in bk if b[0]>i]; return n[0] if n else len(X)
def doit(e,rank,label,notes,cut=0.5):
    fs=find(B,e['first'],0,None,cut,4); ls=find(B,e['last'],0,None,cut,4)
    best=min(((l[1]-f[1]),f[1],l[1]) for f in fs for l in ls if 0<l[1]-f[1]<3*e['n']+50)
    a,z=best[1],best[2]; b0=bkof(a)
    n0=gnum(B,a,b0[0],nxt(a),SK,True,P); n1=gnum(B,z,b0[0],nxt(a),SK,False,P)
    cand('blind-harry/the-actes-and-deidis-of-the-illustre-and',rank,f"{b0[1].title()} ll. {n0}-{n1} ({label})",[e],B,a,z,n0,n1-n0+1,ED,'',notes+NT,'The Wallace')
#g=sel2(G,3516); e=anth(G,3516,g[0],g[1]); doit(e,1,'the death of Wallace','Gilfillan heads it "The Death of Wallace" (his text is respelt).')
#g=sel2(G,3309); e=anth(G,3309,g[0],g[1]); doit(e,2,'Fawdoun slain, the fight at Black-Earnside and the flight','Gilfillan heads it "Battle of Black-Earnside".')
Y=L(S); s0=[i+1 for i,l in enumerate(Y) if clean(l)=='Wallace. Book I.'][0]
s1=[i+1 for i in range(s0,len(Y)) if re.match(r'^\s*VII\.',Y[i]) or 'CHEVY' in Y[i].upper()][0]
e=anth(S,s0,s0+1,s1-1); print(e)
e=anth(S,s0,s0+1,4540); doit(e,3,'Wallace kills the Englishmen at the fishing; leaves his uncle (to the end of Book I)','Skeat prints the end of Book I under the heading "Wallace. Book I." (OCR lines).',cut=0.45)
