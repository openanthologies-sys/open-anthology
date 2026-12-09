exec(open('ch2.py',encoding='utf-8').read().split('# ---- General Prologue')[0])
Xc=L(CT); m=skeat_mask(CT)
vs=[i+1 for i in range(16447,16993) if m[i]]
a,b=vs[0],vs[-1]; print(Xc[a-1],Xc[b-1],sknum_f(CT,a),sknum(CT,b))
n0=sknum_f(CT,a); n1=sknum(CT,b)
q=[i+1 for i,l in enumerate(L('12925')) if 'Wyf of Bathes Tale' in l][0]
eq=f"{NAMES['12925']} (Poetical Quotations), under 'GENTLEMAN': quotes '{clean(L('12925')[q-2])}' credited '{clean(L('12925')[q-1])}' (one line; D 1170 in Skeat)"
cand('geoffrey-chaucer/the-wife-of-baths-tale',1,f'Group D, The Tale of the Wyf of Bathe, whole (ll. {n0}-{n1})',[eq],CT,a,b,n0,n1-n0+1,ED4,'',
 "PRINT WHOLE: the tale proper (without the long Prologue) is under 700 lines. No period anthology in the set prints a passage from it; the only signal found is the one-line quotation. The run starts after the colophon line =Here biginneth...= and ends before =Here endeth...=."+SKN,'',whole=True)
g0=[i+1 for i in range(16443,16994) if Xc[i].strip().startswith('But for ye speken of swich gentillesse')][0]
g1=[i+1 for i in range(g0,16994) if m[i] and sknum(CT,i+1)==1176][0]
cand('geoffrey-chaucer/the-wife-of-baths-tale',2,f'Group D, The Tale of the Wyf of Bathe, ll. {sknum(CT,g0)}-1176 (the hag on gentillesse)',[eq],CT,g0,g1,sknum(CT,g0),1176-sknum(CT,g0)+1,ED4,'',
 "Only if the whole tale is not wanted. Boundaries chosen at Skeat's paragraph breaks (next paragraph begins at 1177 on poverty); no anthology evidence for the range, only the one-line quotation inside it."+SKN,'The Canterbury Tales')
