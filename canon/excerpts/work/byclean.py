from lib import *
import sys
def clean_marks(s): return re.sub(r'\[[^\[\]]{1,8}\]','',s)
def dump(book,lo,hi,out):
    B=body(book)
    with open(out,'w',encoding='utf-8',newline='\n') as f:
        f.write('\n'.join(clean_marks(l) for l in B[lo:hi])+'\n')
dump('25340',1066,3880,'by_ch1.txt'); dump('25340',4358,6756,'by_ch2.txt'); dump('25340',8900,10400,'by_ch3.txt'); dump('25340',12907,15145,'by_ch4.txt')
dump('18762',7272,9282,'by_dj3.txt')
