from sc import *
EDM="Scott, Marmion, ed. Bayne (PG #5077; line numbers printed every fifth line; editorial notes follow the text, outside the span)"
mk('5077',1064,7868,'mar_match.jsonl',r'CANTO [A-Z]+\.','walter-scott/marmion','Marmion',EDM,[
 (1,'Canto Fifth.',314,360,'Lochinvar','The ballad of Lochinvar, sung by Lady Heron in Canto V: printed by six anthologies (Lyra Heroica, Fuess, Home Book vol. 2, McGuffey, Metcalf, Burt) from the first line (some start one line later). A short whole poem inside the poem.'),
 (2,'Canto Sixth.',744,1066,'the battle of Flodden','Lyra Heroica prints ll. 744-817 and 993-1066 ("The Attack", "The Last Stand"); World\'s Best Poetry vol. 8 prints 675-992; Patriotic Song prints 993-1066. 323 lines (over the 300 target); the owner may prefer 993-1066 alone.'),
 (3,'Canto Sixth.',380,471,'Marmion and Douglas','Printed by Ontario HSR 1911, McGuffey and Poems Teachers Ask For (a self-contained scene).'),
 (4,'Canto Fourth.',490,658,'Edinburgh seen from Blackford Hill','Ward vol. 3 prints ll. 490-587 and 590-658. Single anthology.')])
EDL="Scott, The Lady of the Lake, ed. Moody (PG #28287, Distributed Proofreaders; line numbers printed every fifth line; Moody's notes follow the text, outside the span)"
mk('28287',1257,7147,'lady_match.jsonl',r'CANTO [A-Z]+','walter-scott/the-lady-of-the-lake','The Lady of the Lake',EDL,[
 (1,'Canto Third',370,393,'Coronach','Printed by Golden Treasury (both series) and World\'s Best Poetry vol. 3.'),
 (2,'Canto First',624,665,'Soldier, rest!','Two anthologies (World\'s Best Poetry-type selection #30559 and McGuffey); the lyric opens at "Soldier, rest! thy warfare o\'er" (624) although the anthologies\' first matched lines come a few lines later.'),
 (3,'Canto Sixth',375,494,'the battle of Beal\' an Duine','World\'s Best Poetry vol. 8 prints 375-494; Ward vol. 3 407-494.'),
 (4,'Canto First',28,181,'The Chase','Lyra Heroica prints ll. 28-181 as "The Chase". Single anthology.'),
 (5,'Canto Fifth',296,436,'Fitz-James and Roderick Dhu','Ontario Fourth Book prints ll. 296-436. Single anthology.'),
 (6,'Canto Fourth',712,798,'the hymn and the shades of eve','Ontario HSR 1911 prints ll. 712-798. Single anthology.')])

# manual: Where shall the lover rest
import json
B=body('5077')
evl=[]
for l in open('mar_match.jsonl',encoding='utf-8'):
    if l.startswith('{'):
        r=json.loads(l)
        if r['anth'] in ('19221','32373') and r['afirst'].startswith('Where shall the lover'):
            evl.append(anth(r['anth'],'Where shall the lover rest (Marmion III, song)',r['a0']+1,r['a1']+1))
nl=sum(1 for k in range(3251,3301) if B[k-1].strip() and not B[k-1].strip().startswith('CHORUS') and not re.fullmatch(r'[IVXL]+\.',B[k-1].strip()))
cand('walter-scott/marmion',5,"Canto Third, the song 'Where shall the lover rest' (ll. 148-183, with the choruses)",evl,'5077',3251,3300,148,nl,EDM,'',
 "Golden Treasury and its second series print this song (the anthology evidence covers the first 33 lines, to the second stanza of 'Where shall the traitor rest'). The copy-text prints the choruses 'Eleu loro' between stanzas; line numbers are Scott's as printed (150 on the third line, so the song starts at 148); the count here is verse lines without the 'CHORUS.' labels.",'Marmion')
