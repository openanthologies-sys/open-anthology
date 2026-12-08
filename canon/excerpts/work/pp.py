from lib import *
from ebook_workshop.locate import title_page
W='ia:englishpoetssele01warduoft'; M='ia:specimensofearly02morruoft'; G='9667'
SK=r"^\s*$|^\s*\{\d+\}|^\s*\*|^\s*_|^\s*\["
P=r"\s{3,}(\d+)\s*$"
ED1="Wright (ed.), The Vision and Creed of Piers Ploughman, 2nd and revised ed. (London: Reeves and Turner, 1887), vol. I, PG #43660"
ED2="Wright (ed.), The Vision and Creed of Piers Ploughman, 2nd and revised ed. (London: Reeves and Turner, 1887), vol. II, PG #43661"
NOTE=" Wright prints each long line as two half-lines and numbers half-lines continuously through the poem (lines marked '=' were printed and counted as two); so the line count here is half-lines, about twice the number of long lines. B-text (Trinity MS)."
def nums(b,i,lo,hi): return gnum(b,i,lo,hi,SK,True,P), gnum(b,i,lo,hi,SK,False,P)
# 1 Prologue whole
X=L('43660'); a=[i+1 for i in range(894,1427) if X[i].strip().startswith('In a somer seson')][0]
z=[i+1 for i in range(894,1427) if re.search(r'459\s*$',X[i])][0]
eM=f"{NAMES[M]}: contents list '{clean(L(M)[237])}' / '{clean(L(M)[239])}' (the A-text Prologue printed whole; body lines not quoted here: OCR)"
eG=anth(G,1440,1442,1453)
n0=nums('43660',a,894,1427); n1=nums('43660',z,894,1427)
cand('william-langland/piers-plowman',1,'Prologue, whole (Wright half-lines 1-459)',[eM,eG],'43660',a,z,1,459,ED1,'',
 'Morris & Skeat print the whole Prologue (A-text); Gilfillan prints its opening dream as "Human Life". The B Prologue is ~230 long lines.'+NOTE,'Piers Plowman')
# 2 Passus XVIII opening
X2=L('43661'); s=[i+1 for i,l in enumerate(X2) if 'Passus Decimus Octavus' in l][0]; e=[i+1 for i,l in enumerate(X2) if 'Passus Decimus Nonus' in l][0]
eW=anth(W,"From 'The Vision of Piers the Plowman.' Passus XXI. (Latest Version.)",7310,7445)
a=s+2; z=[i+1 for i in range(s,e) if X2[i].strip().startswith('And sank with that til erthe')][0]
na=nums('43661',a,s,e); nz=nums('43661',z,s,e); print(na,nz)
cand('william-langland/piers-plowman',2,f'Passus XVIII (Passus Decimus Octavus), opening to the death of Christ (Wright {na[0]}-{nz[1]})',[eW],'43661',a,z,na[0],nz[1]-na[0]+1,ED2,'',
 "Ward (text modernised by Skeat from the C-text, where it is Passus XXI) prints this run continuously, then breaks with a row of asterisks."+NOTE,'Piers Plowman')
# 3 Passus XVIII from Mercy and Truth to end
eG2=anth(G,1908,1910,1920)
a=find('43661',clean(L(G)[1909]).split(',')[0],s,e,0.5,1)[0][1]
z=[i+1 for i in range(s,e) if X2[i].strip().startswith('Glide there it walketh')][0]
eW3=anth(W,"(same extract, last section after '*******')",7611,7664)
na=nums('43661',a,s,e); nz=nums('43661',z,s,e); print(na,nz)
cand('william-langland/piers-plowman',3,f'Passus XVIII, the four daughters of God, the harrowing of hell, Easter morning: to the end of the passus (Wright {na[0]}-{nz[1]})',[eG2,eW3],'43661',a,z,na[0],nz[1]-na[0]+1,ED2,'',
 "Gilfillan prints its first lines as 'Mercy and Truth'; Ward ends his extract with the passus's last lines. Long: check the half-line count against the 700 ceiling (it is counted in half-lines here)."+NOTE,'Piers Plowman')
