from lib import *
W='ia:englishpoetssele01warduoft'; CT='22120'
ED4="Skeat (ed.), The Complete Works of Geoffrey Chaucer, vol. IV: The Canterbury Tales: Text, 2nd ed. (Oxford: Clarendon Press, M DCCCC), PG #22120 (credits the Online Distributed Proofreading Team)"
ED2="Skeat (ed.), The Complete Works of Geoffrey Chaucer, vol. II: Boethius and Troilus, 2nd ed. (Oxford: Clarendon Press, M DCCCC), PG #44833"
ED3="Skeat (ed.), The Complete Works of Geoffrey Chaucer, vol. III: The House of Fame ..., 2nd ed. (Oxford: Clarendon Press, M DCCCC), PG #45027"
ED1="Skeat (ed.), The Complete Works of Geoffrey Chaucer, vol. I: Romaunt of the Rose, Minor Poems, 2nd ed. (Oxford: Clarendon Press, MDCCCXCIX), PG #43089"
SKN=" Skeat prints textual notes (indented variant blocks) and side-notes (=Name.=, [n: T. ...]) between and beside the verse lines; the importer must drop them (normalizer or extractor rule), and his line numbers ride at line ends."
def M(e, cb, lo, hi):
    r = skmap(e["first"], e["last"], cb, lo, hi); print(r); return r
def X(b,pat,lo=0):
    for i,l in enumerate(L(b)[lo:],lo):
        if pat in l: return i+1
# ---- General Prologue
hb=X('30235','FROM THE "PROLOGUE TO THE CANTERBURY TALES."'); sb=sel2('30235',hb)
eB=anth('30235',hb,sb[0],sb[1]); eW=anth(W,4543,4545,5049)
r=M(eB,CT,1353,2470)
cand('geoffrey-chaucer/general-prologue',1,'Group A, The Prologue, ll. 1-308 (opening and portraits through the Clerk)',[eB,eW],CT,r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED4,'',
  'Baldwin and Ward both print exactly this run (Ward then adds the Parson).'+SKN,'The Canterbury Tales')
eW2=anth(W,'The Prologue to the Canterbury Tales. (after ******)',5051,5110)
eA=[e for e in [None]]
hA=X('32262','(CHAUCER: Prologue to _Canterbury Tales_, ll. 477-484, 525-528.')
eAl=f"{NAMES['32262']}: citation '{clean(L('32262')[hA-1])}' (a metrical specimen of 12 lines from this portrait)"
r=M(eW2,CT,1353,2470)
cand('geoffrey-chaucer/general-prologue',2,'Group A, The Prologue, ll. 477-528 (the Parson)',[eW2,eAl],CT,r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED4,'',
  'Self-contained portrait.'+SKN,'The Canterbury Tales')
hp=[i+1 for i,l in enumerate(L('11618')) if l.strip()=='THE PRIORESS.'][0]; sp=sel2('11618',hp)
eP=anth('11618',hp,sp[0],sp[1]); r=M(eP,CT,1353,2470)
cand('geoffrey-chaucer/general-prologue',3,'Group A, The Prologue, ll. 118-150 (the Prioress)',[eP],CT,r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED4,'',
  'Beers heads it "[From the general prologue to the Canterbury Tales.]". Inside rank 1.'+SKN,'The Canterbury Tales')
