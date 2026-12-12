from lib import *
import json
NAMES['9800']="PG #9800 Pope, The Rape of the Lock and Other Poems (Distributed Proofreaders credit; Canto/line numbers printed)"
W3='ia:englishpoetssele03warduoft'
C='9800'; B=body(C)
def vlines(a,b):  # 1-based inclusive indices of nonblank verse lines in range
    return [i for i in range(a,b+1) if B[i-1].strip() and not re.fullmatch(r'\s*\*[\s*]*',B[i-1])]
def hit(f,anth,w0,tol=2):
    for l in open(f,encoding='utf-8'):
        if l.startswith('{'):
            r=json.loads(l)
            if r['anth']==anth and abs(r['w0']-w0)<=tol: return r
    raise KeyError((anth,w0))
def ev(book,head,r):
    return anth(book,head,r['a0']+1,r['a1']+1)
ED="Pope, in PG #9800 (Distributed Proofreaders; the file prints Pope's line numbers every fifth line)"
# --- Rape of the Lock
ci={m.group(0):i+1 for i,l in enumerate(B[:1800]) if (m:=re.fullmatch(r'CANTO [IVX]+',l.strip())) and i>890}
print(ci)
c2=vlines(ci['CANTO II']+1,ci['CANTO III']-1); c3=vlines(ci['CANTO III']+1,ci['CANTO IV']-1)
c1=vlines(ci['CANTO I']+1,ci['CANTO II']-1); c5=vlines(ci['CANTO V']+1,1790)
print(len(c1),len(c2),len(c3),len(c5))
rb=hit('rape_match.jsonl','10161',150); rw=hit('rape_match.jsonl',W3,150)
evR=[ev('10161','THE RAPE OF THE LOCK / AN HEROI-COMICAL POEM / CANTO II (Cantos II and III)',rb),
     anth(W3,'The Rape of the Lock. CANTO II. (Cantos II and III)',rw['a0']+1,rw['a1']+1)]
s,e=c2[0],c3[-1]
cand('alexander-pope/the-rape-of-the-lock',1,'Cantos II and III',evR,C,s,e,len(c1)+1,len(c2)+len(c3),ED,'',
 f"Bernbaum prints Cantos II and III together as the selection from The Rape of the Lock; Ward vol. 3 prints the same two cantos. Canto II has {len(c2)} lines and Canto III {len(c3)} (counted by code). Canto I has {len(c1)}, so the first line is line {len(c1)+1} of the five-canto poem. Both anthologies print a few lines differently from the 1717 text (spelling/ellipsis), so some of their lines do not match the copy-text.",'The Rape of the Lock')
s,e=c1[0],c5[-1]
whole=len(c1)+len(c2)+len(c3)+len(vlines(ci['CANTO IV']+1,ci['CANTO V']-1))+len(c5)
cand('alexander-pope/the-rape-of-the-lock',2,'Whole poem, Cantos I-V',evR,C,s,e,1,whole,ED,'',
 f"Alternative to rank 1: the whole five-canto poem is {whole} verse lines (counted by code; slightly over the 700-line cap, so the owner must decide). No period anthology in the set prints Canto I, IV or V as a selection (only one-line quotations), so evidence is the same Cantos II-III signal.",'The Rape of the Lock',whole=False)
# --- Essay on Criticism
EC=1914
def numbering(lo,hi):
    m={}; cur=0
    for i in range(lo,hi+1):
        t=B[i-1]
        if not t.strip() or re.fullmatch(r'\s*\*[\s*]*',t): continue
        mm=re.search(r'\s{3,}(\d+)\s*$',t)
        if mm:
            if int(mm.group(1))!=cur+1 and cur: print('  numbering jump at',i,cur+1,mm.group(1))
            cur=int(mm.group(1))
        else: cur+=1
        m[cur]=i
    return m
EC=numbering(1916,2712)
def ec(n): return EC[n]
def big(f,anth,minh,w0=None):
    for l in open(f,encoding='utf-8'):
        if l.startswith('{'):
            r=json.loads(l)
            if r['anth']==anth and r['hits']>=minh and (w0 is None or abs(r['w0']-w0)<=3): return r
    raise KeyError(anth)
rbe=big('eoc2_match.jsonl','10161',200); rwe=big('eoc2_match.jsonl',W3,100); rba=big('eoc2_match.jsonl','30235',100)
ra=big('eoc2_match.jsonl','32262',15)
EDC=ED
cand('alexander-pope/an-essay-on-criticism',1,'Part II, ll. 289-423 (the errors of critics: conceit, language, numbers, "true ease in writing")',
 [anth(W3,"From the 'Essay on Criticism.'",rwe['a0']+1,rwe['a1']+1),
  anth('30235','Essay on Criticism (Part II extract)',rba['a0']+1,rba['a1']+1),
  anth('10161','FROM AN ESSAY ON CRITICISM (ll. 1-423 in full; this passage is its last third)',rbe['a0']+1,rbe['a1']+1),
  anth('32262','Essay on Criticism II (cited specimen, ll. 337-361)',ra['a0']+1,ra['a1']+1)],
 C,ec(289),ec(423),289,423-289+1,EDC,'',
 "Ward vol. 3 and Baldwin both print exactly ll. 289-423 (Ward from 'Some to Conceit alone their taste confine'); Bernbaum prints ll. 1-423 continuously (Parts I and II); Alden cites ll. 337-361 as a specimen of sound and sense. Line numbers are Pope's, as printed in the copy-text. Anthologies differ from the copy-text in punctuation and spelling, so a few anthology lines do not match exactly.",'An Essay on Criticism')
cand('alexander-pope/an-essay-on-criticism',2,'Part I, ll. 1-200 (the critic\'s office; Nature the best guide)',
 [anth('10161','FROM AN ESSAY ON CRITICISM (prints ll. 1-423)',rbe['a0']+1,rbe['a1']+1)],
 C,ec(1),ec(200),1,200,EDC,'',"Bernbaum is the only anthology in the set to print Part I at length. 200 lines = the whole of Part I as printed in the copy-text (the next paragraph, 'Of all the Causes which conspire to blind', opens Part II).",'An Essay on Criticism')
rb3=big('eoc2_match.jsonl','10161',30,2510-2300) if False else None
for l in open('eoc2_match.jsonl',encoding='utf-8'):
    if l.startswith('{'):
        r=json.loads(l)
        if r['anth']=='10161' and r['hits']<100 and r['hits']>=30: rb3=r
cand('alexander-pope/an-essay-on-criticism',3,'Part III, ll. 560-642 (the critic\'s morals; Bernbaum abridges with asterisks)',
 [anth('10161','FROM AN ESSAY ON CRITICISM (second extract)',rb3['a0']+1,rb3['a1']+1)],
 C,ec(560),ec(642),560,83,EDC,'',"Single anthology; Bernbaum omits some lines inside the span, so check against its text before choosing. Low priority.",'An Essay on Criticism')
# --- Essay on Man, Epistle I
r1=big('eom2_match.jsonl','10161',200); rw=big('eom2_match.jsonl',W3,150); ro=big('eom2_match.jsonl','19923',30,2941-2856+0 if False else None)
for l in open('eom2_match.jsonl',encoding='utf-8'):
    if l.startswith('{'):
        r=json.loads(l)
        if r['anth']=='19923' and r['hits']>=30 and r['w0']<100: ro=r
        if r['anth']=='12759' and r['hits']>=20 and r['w0']<150: rwp=r
for k in range(2853,2862): print(k,repr(B[k-1][:70]))
EM=numbering(2856,3176)
for n in (1,79,100,260,294): print(n,B[EM[n]-1].strip()[:60])
print(max(EM))
cand('alexander-pope/an-essay-on-man',1,'Epistle I, whole (ll. 1-294)',
 [anth('10161','OF THE NATURE AND STATE OF MAN, WITH RESPECT TO THE UNIVERSE (Epistle I, with the opening of Epistle II)',r1['a0']+1,r1['a1']+1),
  anth(W3,"Essay on Man, Epistle I (ll. 79-294)",rw['a0']+1,rw['a1']+1),
  anth('12759','FROM THE "ESSAY ON MAN," EPISTLES I AND II (extracts, ll. 99-130 and 267-294)',rwp['a0']+1,rwp['a1']+1),
  anth('19923','Essay on Man (Epistle I, ll. 79-112)',ro['a0']+1,ro['a1']+1)],
 C,EM[1],EM[294],1,294,ED,'',
 "Bernbaum prints Epistle I whole and the opening of Epistle II (first cluster ends at Epistle I line 294); Ward vol. 3 prints ll. 79-294; World's Best Poetry vol. 4 and the Ontario reader print sub-spans (ll. 99-130, 267-294; ll. 79-112, 260-294). The copy-text contains Epistle I only (the epistle's argument and the Design precede it and are excluded). Epistles II-IV: Bernbaum, Ward and McGuffey print Epistle IV ll. 73-204/326 ('Oh sons of earth'; 'Oh blind to truth'), but no DP copy-text with numbering was found for them (PG #2428 Morley prints them unnumbered, not DP-credited): worth a later pass.",'An Essay on Man')
