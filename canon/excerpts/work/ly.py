from lib import *
H='26413'; M1='ia:specimensofearly01morruoft'
X=L(H); i0=[k+1 for k,l in enumerate(X) if l.strip()=='THE BRUT'][0]; i1=[k+1 for k in range(i0,len(X)) if X[k].startswith('XV. ORM')][0]
cal=[k+1 for k in range(i0,i1) if re.match(r'^  \S',X[k]) and not X[k].strip().startswith('(')]
a,z=cal[0],cal[-1]
SK=r"^\s*$|^\s{4,}|^\s*\[|^\s*\("
n1=gnum(H,z,i0,i1,SK,False,r"\s{3,}(\d+)\s*(\[f\..*)?$"); print(clean(X[a-1]),'|',clean(X[z-1]),n1)
eH=anth(H,'XIV. LAȜAMON / THE BRUT',a,z)
eM=anth(M1,9323,9330,11296)
eM['s']=f"{NAMES[M1]}: heading 'VI. HENGEST AND HORSA' (OCR 'UENGEST'), Madden's two texts in parallel columns, ending at Morris's line 600 (OCR of the parallel columns is unusable for first/last lines)"
eA=[q+1 for q,l in enumerate(L('32262')) if '(LAYAMON: _Brut_, ll. 13921-13938.' in l][0]
eA=f"{NAMES['32262']}: citation '{clean(L('32262')[eA-1])} 1200.)' — 9 long lines of Hengest naming the gods of the weekdays, inside this episode"
cand('layamon/brut',1,f"Hengest and Horsa come to Vortigern; Rowenne and the wassail (Hall's extract, Caligula text, his ll. 1-{n1})",[eH,eM,eA],H,a,z,1,n1,
 "Hall (ed.), Selections from Early Middle English 1130-1250, Part 1: Texts (Oxford: Clarendon Press), PG #26413 (credits the Online Distributed Proofreading Team)",'',
 "Hall prints the Caligula and Otho texts alternately in blocks (Otho indented), with linenotes; the locator span holds both, so the importer must keep only the Caligula blocks (2-space indent) and drop the Otho blocks, linenotes, folio refs [f. ..] and the {;} caesura marks need a rule. Line numbers here are Hall's, not Madden's. Morris prints the same episode further (to the marriage). PG #14305 is Mason's prose translation, not usable as verse.",'Brut')
