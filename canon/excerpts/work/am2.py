from lib import *
import json
d=json.load(open('amoretti.json')); C='10602'; X=L(C)
NAMES["1304"]="PG #1304 Quiller-Couch, Oxford Book of English Verse (1900 text, earlier PG etext; same anthology as #66619)"
son={s[0]:s for s in d['son']}
order=['LXX','LXXV','XXXIV','XXXVII','XXXIX','XXIV']
for rk,num in enumerate(order,1):
    n,a,z=son[num]
    if num=='LXX': z-=2
    if num=='XXXIV': z-=1
    evs=[]
    for b,i in d['hits'][num]:
        if b=='ia:englishpoetssele01warduoft': ev=anth(b,'Amoretti (Ward vol. 1 selection)',i,i+(19 if num=='XXXIV' else 13))
        else: ev=anth(b,'Amoretti',i,i+13)
        evs.append(ev)
    print(num,a,z,z-a+1,[e['s'][:60]+'|'+e['last'] for e in evs])
    cand('edmund-spenser/amoretti',rk,f'Amoretti, Sonnet {num} (whole sonnet)',evs,C,a,z,None,z-a+1,
     "Child, Spenser (PG #10602, Distributed Proofreaders)","",
     "Each sonnet is a short whole poem in the sequence; evidence count is by exact match of the first line (normalised) so spelling-modernised anthologies are missed: a lower bound. Sonnet numbering as printed by the copy-text.","Amoretti")
