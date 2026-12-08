from lib import *
W='ia:englishpoetssele01warduoft'; M='ia:specimensofearly02morruoft'; G='266'
from ebook_workshop.locate import title_page
ED="Macaulay's text of Confessio Amantis (from The Works of John Gower, ed. G. C. Macaulay, as the e-text states), PG #266 ("+title_page(F,G)['credit']+"; not credited to Distributed Proofreaders)"
NOTE=" PG #266 prints Latin verses and glosses in italics between the English lines; the line numbers (every 10th, at line end) count only the English verse, numbered per Book."
bk=[(i+1,l.strip()) for i,l in enumerate(L(G)) if re.fullmatch(r'\s*Incipit Liber \w+\.?\s*',l)]
def book_of(i): return [b for b in bk if b[0]<i][-1][1] if [b for b in bk if b[0]<i] else 'Prologus'
e=anth(W,8006,8009,8078); r=gmap(e,G,8398,11288)
cand('john-gower/confessio-amantis',1,f"{book_of(r['first_idx'])}, ll. {r['n0'][1]}-{r['n1'][0]} (Alexander and the pirate)",[e],G,r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED,'',
 "Ward heads it 'Alexander and the Robber' [Confessio Amantis, lib. iii.]; a whole short exemplum. Ward's text is from another edition."+NOTE,'Confessio Amantis')
lo=[b for b in bk if 'Quintus' in b[1]][0][0]; hi=[b for b in bk if 'Sextus' in b[1]][0][0]
e2=anth(M,16396,16399,16647); r=gmap(e2,G,lo,hi,cut=0.45)
cand('john-gower/confessio-amantis',2,f"Liber Quintus, ll. {r['n0'][1]}-{r['n1'][0]} (the tale of the two coffers)",[e2],G,r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED,'',
 "Morris & Skeat print it whole from Harl. MS. 3869 (their lines 1-ca. 118). OCR of the specimen is poor (thorn and yogh), so its quoted lines are noisy."+NOTE,'Confessio Amantis')
e3=anth(M,16649,16652,17098); r=gmap(e3,G,lo,hi,cut=0.45)
if isinstance(r,dict):
    cand('john-gower/confessio-amantis',3,f"Liber Quintus, ll. {r['n0'][1]}-{r['n1'][0]} (Medea restores Aeson's youth)",[e3],G,r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED,'',
     "Morris & Skeat heading (OCR) 'Aeson regains his Youth at the Hands of Medea'."+NOTE,'Confessio Amantis')
