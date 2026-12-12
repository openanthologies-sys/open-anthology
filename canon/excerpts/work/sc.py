from scmap import *
import io,contextlib
NAMES.update({'15040':"PG #15040 (selection of English verse; title to be confirmed)",'30559':"PG #30559 (anthology; title to be confirmed)",'32373':"PG #32373 Palgrave, Golden Treasury, 2nd series (1897; title to be confirmed)",'19221':"PG #19221 Palgrave, Golden Treasury (1861)",'18702':"PG #18702 The Ontario Readers: Fourth Book",'22795':"PG #22795 Marty, Ontario High School Reader (1911)",'19469':"PG #19469 Poems Teachers Ask For, Book Two",'16436':"PG #16436 Burt, Poems Every Child Should Know",'19721':"PG #19721 Metcalf, The Literary World Seventh Reader",'16751':"PG #16751 McGuffey's Sixth Eclectic Reader",'42058':"PG #42058 Fuess & Sanborn, English Narrative Poems (1909)",'19316':"PG #19316 Henley, Lyra Heroica (1891)",'52133':"PG #52133 Stanley, Patriotic Song (1901)",'ia:englishpoetssele03warduoft':"archive.org englishpoetssele03warduoft Ward, The English Poets vol. 3 (1880; OCR)",'ia:englishpoetssele04warduoft':"archive.org englishpoetssele04warduoft Ward, The English Poets vol. 4 (OCR)",'12924':"PG #12924 Carman, The World's Best Poetry vol. 8 (1904)",'16786':"PG #16786 Carman, The World's Best Poetry vol. 3 (1904)"})
def setup(book,lo,hi,mf,pat):
    with contextlib.redirect_stdout(io.StringIO()):
        B,m,cantos,out=table(book,lo,hi,mf,pat,5)
    rev={v:k for k,v in m.items()}
    return B,m,rev,out
def mk(book,lo,hi,mf,pat,work,wname,ED,items):
    B,m,rev,out=setup(book,lo,hi,mf,pat)
    for rank,canto,n0,n1,label,note in items:
        evl=[]
        for a,b,r in sorted(out,key=lambda x:-x[2]['hits']):
            if r['anth']=='12925': continue
            ma,mb=m.get(a),m.get(b)
            if ma and mb and ma[0]==canto==mb[0] and ma[1]>=n0-3 and mb[1]<=n1+3 and mb[1]>=ma[1] and r['hits']>=8:
                evl.append(anth(r['anth'],f"({canto} ll. {ma[1]}-{mb[1]}; {r['hits']} lines matched)",r['a0']+1,r['a1']+1))
        evl=evl[:8]
        cn=canto.replace('.','')
        cand(work,rank,f'{cn}, ll. {n0}-{n1} ({label})',evl,book,rev[(canto,n0)],rev[(canto,n1)],n0,n1-n0+1,ED,'',note+" Line numbers are Scott's, as printed in the copy-text.",wname)
