exec(open('ch2.py',encoding='utf-8').read().split('# ---- General Prologue')[0])
# Book of the Duchess
e=anth(W,2805,2810,2868); r=M(e,'43089',17386,18728)
cand('geoffrey-chaucer/the-book-of-the-duchess',1,'The Book of the Duchesse, the May-morning dream (range as Ward prints it)',[e],'43089',r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED1,'',
 "Ward's only extract, introduced as 'a specimen of Chaucer's earliest or French period'. The whole poem is about 1334 lines, too long to print whole."+SKN,'The Book of the Duchess')
# House of Fame
e=anth(W,4145,4151,4252); r=M(e,'45027',2956,5456)
cand('geoffrey-chaucer/the-house-of-fame',1,'The Hous of Fame, Book II: the eagle explains why Jove sends him (range as Ward prints it)',[e],'45027',r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED3,'',
 "Ward's note: 'Chaucer dreams that he is carried up by an eagle to the House of Fame ... The eagle thus explains why Jove does him this honour.'"+SKN,'The House of Fame')
hA=X('32262','(CHAUCER: _House of Fame_, ll. 1091-1108.'); 
# Alden prints the lines above the citation; take the block
a=hA-1
while L('32262')[a-1].strip()=='' : a-=1
b=a
while L('32262')[b-2].strip()!='': b-=1
eA=anth('32262',f"(citation) {clean(L('32262')[hA-1])}",b,a)
r=M(eA,'45027',2956,5456)
cand('geoffrey-chaucer/the-house-of-fame',2,'The Hous of Fame, Book III, the invocation to Apollo (as Alden cites it, ll. 1091-1108)',[eA],'45027',r['first_idx'],r['last_idx'],r['n0'][1],r['n1'][0]-r['n0'][1]+1,ED3,'',
 "Alden prints it as a metrical specimen. Short; self-contained as the proem of Book III."+SKN,'The House of Fame')
