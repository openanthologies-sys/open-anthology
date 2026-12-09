exec(open('ch2.py',encoding='utf-8').read().split('# ---- General Prologue')[0])
TB='44833'
NT=" Skeat numbers each Book separately."
e0=anth(W,'[Troylus sees Criseyde in the Temple, and loves her at first sight.]',2875,3065); r=M(e0,TB,10000,11468)
r0=r
e1=anth(W,"[Pandarus ... has told her of Troylus' love. She is left alone, and sees him returning from battle.]",3071,3211); r1=M(e1,TB,11468,13764)
e6=anth(W,"[Troylus discovers Criseyde's infidelity, and meets his death, fighting desperately.]",3838,3926); r6=M(e6,TB,18375,20532)
cand('geoffrey-chaucer/troilus-and-criseyde',1,'Book I, ll. %d-%d (Troilus sees Criseyde in the temple)'%(r0['n0'][1],r0['n1'][0]),[e0],TB,r0['first_idx'],r0['last_idx'],r0['n0'][1],r0['n1'][0]-r0['n0'][1]+1,ED2,'',
 "Ward's note: 'Troylus sees Criseyde in the Temple, and loves her at first sight.'"+SKN+NT,'Troilus and Criseyde')
cand('geoffrey-chaucer/troilus-and-criseyde',2,'Book II, ll. %d-%d (Criseyde sees Troilus ride back from battle)'%(r1['n0'][1],r1['n1'][0]),[e1],TB,r1['first_idx'],r1['last_idx'],r1['n0'][1],r1['n1'][0]-r1['n0'][1]+1,ED2,'',
 "Ward's note: 'Pandarus ... has told her of Troylus' love. She is left alone, and sees him returning from battle.' Check whether Ward omits stanzas inside the run (its line count is lower than the span's)."+SKN+NT,'Troilus and Criseyde')
cand('geoffrey-chaucer/troilus-and-criseyde',3,'Book V, ll. %d-%d (Troilus learns of the betrayal, dies; the closing stanzas)'%(r6['n0'][1],r6['n1'][0]),[e6],TB,r6['first_idx'],r6['last_idx'],r6['n0'][1],r6['n1'][0]-r6['n0'][1]+1,ED2,'',
 "Ward's note: 'Troylus discovers Criseyde's infidelity, and meets his death, fighting desperately.' The run overlaps the OBEV piece already in works.csv as geoffrey-chaucer/the-love-unfeigned (decide which to keep). Check whether Ward omits stanzas inside the run."+SKN+NT,'Troilus and Criseyde')
print(r0['verse_lines'],e0['n'],r1['verse_lines'],e1['n'],r6['verse_lines'],e6['n'])
