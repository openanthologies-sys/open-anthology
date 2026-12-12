from lib import *
import json
NAMES['42058']="PG #42058 Fuess & Sanborn, English Narrative Poems (1909)"
r=[json.loads(l) for l in open('by_maz_match.jsonl',encoding='utf-8') if l.startswith('{')]
r=[x for x in r if x['anth']=='42058' and x['hits']>500][0]
e=anth('42058','MAZEPPA (printed whole, 20 numbered divisions)',r['a0']+1,r['a1']+1)
B=body('20158')
cand('lord-byron/mazeppa',1,'Whole poem (Mazeppa, divisions I-XX)',[e],'20158',8923,9851,1,869,
 "Coleridge/Prothero Works of Lord Byron vol. 4 (PG #20158, Distributed Proofreading; Byron's line numbers printed every tenth line; footnote markers such as [248], [br] inside lines)",'',
 "PRINT WHOLE: the poem is 869 verse lines (counted by code; the copy-text prints 860 nine lines before its end, which agrees), over the 700-line target but a single narrative that a school anthology (Fuess & Sanborn) prints entire, so the owner should decide between whole and an excerpt. The anthology matches 740 of the 869 lines exactly; the rest differ only in spelling or punctuation. If an excerpt is wanted, no anthology evidence for a sub-span was searched.",'Mazeppa',whole=True)
