from lib import *
import json,sys
sys.path.insert(0,'.')
import pl_tab
NAMES['29477']="PG #29477 The Universal Reciter: 81 Choice Pieces of Rare Poetical Gems"
NAMES['13220']="PG #13220 Warner & Mabie, Library of the World's Best Literature vol. 4"
NAMES['19923']="PG #19923 Ontario High School Reader (1886)"
NAMES['16751']="PG #16751 McGuffey's Sixth Eclectic Reader"
C='26'; B=body(C)
# raw 1-based body index of verse line n of Book roman
bi={}
for i,l in enumerate(B):
    if re.fullmatch(r'Book [IVX]+',l.strip()) and i>40: bi[l.strip()]=i
def idx(book,n):
    k=0
    for i in range(bi[book]+1,len(B)):
        if B[i].strip():
            k+=1
            if k==n: return i+1
rows=[json.loads(l) for l in open('pl_match.jsonl',encoding='utf-8') if l.startswith('{')]
def conv(w): return pl_tab.conv(w)
def hit(anth,book,l0,tol=3):
    for r in rows:
        if r['anth']==anth and conv(r['w0'])[0]==book and abs(conv(r['w0'])[1]-l0)<=tol: return r
    raise KeyError((anth,book,l0))
def ev(anth,book,l0,head,ward=False):
    r=hit(anth,book,l0)
    e=anth_(anth,head,r['a0']+1,r['a1']+1)
    return e
def anth_(a,h,x,y):
    e=anth(a,h,x,y)
    return e
ED="PG #26 Paradise Lost (12-book 1674 text, Project Gutenberg; not Distributed-Proofreaders-credited, so the importer should compare it with a scan-backed Wikisource copy)"
def P(rank,book,l0,l1,evs,notes,passage=None):
    s,e=idx(book,l0),idx(book,l1)
    first=B[s-1].strip(); last=B[e-1].strip()
    cand('john-milton/paradise-lost',rank,passage or f'{book} (as printed in the copy-text), ll. {l0}-{l1}',evs,C,s,e,l0,l1-l0+1,ED,'',
      notes+" First-line number computed by code: the copy-text prints no line numbers, so lines are counted from the book heading (Book I counts 798 lines, as expected; the cited first lines are checked against anthology line positions).",'Paradise Lost')
    print(' copy first:',first,'| last:',last)

W2='ia:englishpoetssele02warduoft'
def WD(book,l0):
    r=hit(W2,book,l0,3); return r
# 1
w=WD('Book I',1)
P(1,'Book I',1,330,[
 anth(W2,'BOOK I. (Paradise Lost; Ward prints the whole book)',w['a0']+1,w['a1']+1),
 anth('12759','BOOK I. THE POET\'S THEME.',9700,9726),
 anth('32262','Paradise Lost (scansion specimen, ll. 1-10)',439,466),
 anth('11618','SATAN. [From Paradise Lost.]',8213,8243)],
 "Book I from the invocation to the end of Satan's rousing speech (330 = 'Awake, arise, or be for ever fallen!'). Anthology evidence is by sub-span: Ward vol. 2 prints Book I whole; World's Best Poetry vol. 4 prints ll. 1-26 as 'The Poet's Theme'; Beers prints ll. 283-313; Alden prints ll. 1-10 as a scansion specimen. Contains the lines most quoted from the poem (the invocation and Satan's speeches).")
# 2
P(2,'Book III',1,55,[
 anth('66619','322. Light',13431,13485),
 anth('11618','INVOCATION TO LIGHT. [From Paradise Lost.]',8168,8202)],
 "Invocation to Light ('Hail, holy Light'). OBEV prints ll. 1-55; Beers prints ll. 21-55 (starting 'Thee I revisit safe'). Self-contained.")
# 3
P(3,'Book IX',489,792,[
 anth('12759','BOOK IX. THE TEMPTATION. (first extract)',hit('12759','Book IX',48)['a0']+1,hit('12759','Book IX',48)['a1']+1),
 anth('12759','BOOK IX. THE TEMPTATION. (Satan and Eve, extract)',hit('12759','Book IX',489)['a0']+1,hit('12759','Book IX',489)['a1']+1),
 anth('12759','BOOK IX. (the Tempter praises the Tree; Eve eats)',9845,9964)],
 "The Temptation and the Fall. World's Best Poetry vol. 4 prints four extracts from Book IX (ll. 48-96, 412-426, 489-550, 673-792), stitched with asterisks; the proposed span covers the last two and the span between them. Over the 300-line target (304 lines; the copy-text's last line continues the sentence a little past where the anthology stops); the owner may prefer 673-792 alone (120 lines, one printed extract).")
# 4
P(4,'Book IV',32,113,[
 anth('29477','(untitled recitation piece; Satan to the Sun)',1207,1288),
 anth(W2,'BOOK IV. (Ward prints ll. 1-356; Satan\'s address to the Sun is within)',WD('Book IV',1)['a0']+1,WD('Book IV',1)['a1']+1)],
 "Satan's address to the Sun and his resolve ('Evil, be thou my good'). The Universal Reciter prints exactly ll. 32-113 as a recitation piece; Ward vol. 2 prints ll. 1-356 of Book IV. Several short quotation-dictionary hits (World's Best Poetry vol. 10, ll. 74-78) fall inside.")
# 5
P(5,'Book I',544,585,[
 anth('32262','Paradise Lost, I (cited specimen, scansion/diction)',hit('32262','Book I',544)['a0']+1,hit('32262','Book I',544)['a1']+1),
 anth(W2,'BOOK I. (Ward prints the whole book)',w['a0']+1,w['a1']+1)],
 "Pandemonium and the muster of the host ('All in a moment through the gloom were seen'). Alden's specimen stops at 585 (mid-sentence: 'Or whom Biserta sent from Afric shore'); the owner can extend the span to a full sentence.")
# 6
P(6,'Book XII',613,649,[
 anth('12759','EVE TO ADAM. (end of Paradise Lost)',10063,10092)],
 "The close of the poem (Eve's last words and the expulsion). World's Best Poetry vol. 4 prints ll. 613-649 as 'Eve to Adam'. Single anthology; natural ending for any Milton excerpt.")
# 7
P(7,'Book VI',825,866,[
 anth('12924','THE VICTOR.',6678,6720)],
 "The Messiah drives out the rebel angels. World's Best Poetry vol. 8 prints ll. 825-866 as 'The Victor' (and four other Book VI extracts, ll. 13-18, 100-110, 203-244, 637-668, as 'The Array', 'The Conflict'). Single anthology; draft-quality evidence only.")
# 8
w10=WD('Book X',845)
P(8,'Book X',845,1104,[
 anth(W2,'BOOK X. (Ward prints ll. 845-1104: Adam\'s lament and the reconciliation)',w10['a0']+1,w10['a1']+1)],
 "Adam's lament, Eve's plea and their repentance to the end of Book X. Evidence is Ward vol. 2 (OCR) only.")
