from lib import *
W='ia:englishpoetssele01warduoft'
CT='22120'
def show_map(fbook,fi,lbook,li,cbook,lo,hi):
    f=clean(L(fbook)[fi-1]); l=clean(L(lbook)[li-1])
    r=skmap(f,l,cbook,lo,hi); print(r); return r
# General Prologue (Group A 1353..2470)
print("GP Baldwin")
X=L('30235')
h=[i+1 for i,l in enumerate(X) if 'FROM THE "PROLOGUE TO THE CANTERBURY TALES."' in l][0]
s=sel2('30235',h); print(h,s)
show_map('30235',s[0],'30235',s[1],CT,1353,2470)
print("GP Ward 4543-5050"); fw=fl(W,4545,5049); print(fw)
show_map(W,fw[0],W,fw[2],CT,1353,2470)
print("Parson Ward 5053-5110"); fw=fl(W,5051,5110); print(fw)
show_map(W,fw[0],W,fw[2],CT,1353,2470)
X=L('11618'); h=[i+1 for i,l in enumerate(X) if l.strip()=='THE PRIORESS.'][0]; s=sel2('11618',h); print("Beers prioress",h,s)
show_map('11618',s[0],'11618',s[1],CT,1353,2470)
