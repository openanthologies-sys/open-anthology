from lib import *
import json,sys
sys.path.insert(0,'.')
NAMES.update({'28684':"PG #28684 Warner & Mabie, Library of the World's Best Literature vol. 7",
 '17378':"PG #17378 Miles, Successful Recitations",'16436':"PG #16436 Burt, Poems Every Child Should Know",
 '19469':"PG #19469 Poems Teachers Ask For, Book Two",'18702':"PG #18702 The Ontario Readers: Fourth Book",
 '19721':"PG #19721 Metcalf, The Literary World Seventh Reader",'16751':"PG #16751 McGuffey's Sixth Eclectic Reader",
 'ia:englishpoetssele03warduoft':"archive.org englishpoetssele03warduoft Ward, The English Poets vol. 3 (1880; OCR)",
 '19923':"PG #19923 Ontario High School Reader (1886)"})
def marks(s): return re.sub(r'\[[^\[\]]{1,8}\]','',s)
def stanzas(book,lo,hi,pat=r'\s*[IVXLC]+\.\s*'):
    B=body(book); heads=[i for i in range(lo,hi) if re.fullmatch(pat,B[i])]
    out=[]
    def rv(t):
        t=t.strip().rstrip('.')
        if t.isdigit(): return int(t)
        v={'I':1,'V':5,'X':10,'L':50,'C':100}; n=0
        for a,b in zip(t,t[1:]+' '):
            n+= -v[a] if b in v and v[b]>v[a] else v[a]
        return n
    for h in heads:
        j=h+1
        while j<hi and not B[j].strip(): j+=1
        k=j
        while k<hi and B[k].strip(): k+=1
        out.append((h+1,j+1,k,rv(B[h])))
    D={x[3]:x for x in out}
    missing=[n for n in range(1,max(D)+1) if n not in D]
    if missing: print('  missing stanza numerals',book,lo,missing)
    return D
CH={'ch3':('25340',8900,10400),'ch4':('25340',12907,15145),'ch2':('25340',4358,6756)}
def clusters(c):
    fn=f'by_{c}_match.jsonl'
    W=match.work_lines(f'body:by_{c}.txt'); st={}; k=0
    for s,v in W:
        if v is None and re.fullmatch(r'[IVXLC]+\.?',s): k+=1
        elif v: st[v]=k
    rows=[];seen=set()
    for l in open(fn,encoding='utf-8'):
        if l.startswith('{'):
            r=json.loads(l); key=(r['anth'],r['w0'],r['w1'])
            if key in seen: continue
            seen.add(key); r['s0']=st[r['w0']]; r['s1']=st[r['w1']]; rows.append(r)
    return rows
import match
def evs(c,s0,s1,minh=8,skip=('12925',),cap=9):
    out=[]
    for r in sorted(clusters(c),key=lambda r:-r['hits']):
        if r['anth'] in skip or r['hits']<minh: continue
        if r['s0']>=s0-1 and r['s1']<=s1+1 and r['s1']>=r['s0']:
            out.append(anth(r['anth'],f"stanzas {r['s0']}-{r['s1']} ({r['hits']} lines matched)",r['a0']+1,r['a1']+1))
    return out[:cap]
ED="Coleridge/Prothero Works of Lord Byron vol. 2 (PG #25340, produced by the Online Distributed Proofreading Team; footnote markers such as [412], [1.H.] and [la] sit inside lines and need stripping by the importer; editorial footnotes are in the notes at the end of the volume, outside the span)"
ED6="Coleridge/Prothero Works of Lord Byron vol. 6 (PG #18762, Distributed Proofreading; inline footnote markers such as [196] need stripping)"
def CHP(rank,c,s0,s1,label,notes,work='lord-byron/childe-harolds-pilgrimage',evl=None):
    book,lo,hi=CH[c]; S=stanzas(book,lo,hi)
    a=S[s0]; b=S[s1]
    nl=sum(1 for i in range(a[1],b[2]+1) if body(book)[i-1].strip() and not re.fullmatch(r'\s*[IVXLC]+\.\s*',body(book)[i-1]))
    pre=9*(s0-1); assert nl==9*(s1-s0+1),(nl,s0,s1)
    cantoname={'ch2':'Canto II','ch3':'Canto III','ch4':'Canto IV'}[c]
    cand(work,rank,f'{cantoname}, stanzas {s0}-{s1} ({label})',evl if evl is not None else evs(c,s0,s1),book,a[1],b[2],pre+1,nl,ED,'',notes+f" Line numbers are within the canto, counted by code from the stanza numerals (line {pre+1} is the first of the span; Spenserian stanzas of nine lines, the count agrees with the span length).",'Childe Harold\'s Pilgrimage')
if __name__=="__main__":
    CHP(1,'ch3',21,28,'the Eve of Waterloo',"Most widely printed passage of the poem: nine period anthologies (World's Best Poetry vol. 8 prints stanzas 21-33; Beers 21-27; Successful Recitations 17-28). Self-contained; stanzas 21-28 are a natural unit.")
    CHP(2,'ch4',178,184,'Ocean',"The 'Roll on, thou deep and dark blue Ocean' passage; the span begins at 'There is a pleasure in the pathless woods' (178) as Ward and Home Book print it; Ontario Fourth Book starts at 179.")
    CHP(3,'ch3',85,97,'Lake Leman and the thunderstorm',"Ward prints stanzas 85-97; McGuffey 85-95; World's Best Literature 92-96.")
    CHP(4,'ch2',73,76,'Greece',"'Fair Greece! sad relic of departed worth': World's Best Poetry vol. 8 and Library of the World's Best Literature print stanzas 73-76; 84-88 are a second printed passage (not recorded).")
    CHP(5,'ch4',139,144,"the Coliseum ('Arches on arches' is stanza 128)","Library of the World's Best Literature vol. 7 prints stanzas 139-144 (plus 128-129, 175-184); single anthology.")
    # Don Juan
    B=body('18762'); i0=8222
    lines=[]
    j=i0
    # song: stanzas numbered "N." for N in 1..16 beginning at 8220
    S=stanzas('18762',8210,8480,r'\s*\d{1,2}\.\s*')
    first=S[1][1]; last=S[16][2]
    print(B[first-1],'|',B[last-1])
    evl=[]
    for r in sorted(clusters('dj3'),key=lambda r:-r['hits']):
        if r['s0']==86 and r['s1']==86 and r['hits']>=60: evl.append(anth(r['anth'],"The Isles of Greece (Don Juan III, song after st. 86)",r['a0']+1,r['a1']+1))
    cand('lord-byron/don-juan',1,'Canto III, "The Isles of Greece" (the song of the poet, 16 six-line stanzas inserted after stanza 86)',evl,'18762',first,last,689,96,ED6,'',
      "Printed in eight period anthologies (Ward vol. 3, World's Best Poetry vol. 8, Lyra Heroica, Ontario HSR, OBEV, Patriotic Song, McGuffey, World's Best Literature): the strongest evidence of any long-poem excerpt in this batch. The anthologies' stanza count (96 lines) agrees with the copy-text. Footnote marker [200] etc. sit inside lines. Self-contained lyric.",'Don Juan')
