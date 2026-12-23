# segment bazli toplu duzeltme yardimcisi
import re,glob,os,reinsert
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def apply(pref,fn):
    """fn(name,block,k,eng,tr)->new tr; dosyalari yerinde gunceller, degisen segment sayisini dondurur"""
    n=0
    for q in sorted(glob.glob(f'{W}/tr/{pref}*.txt')):
        nm=os.path.basename(q)[:-4]
        s=reinsert.parse_blocks(open(f'{W}/src/{nm}.txt',encoding='utf-8').read()); t=reinsert.parse_blocks(open(q,encoding='utf-8').read())
        out='';ch=0
        for i in t:
            b=re.split(r'(⟦\d+⟧)',t[i]); a=re.split(r'⟦\d+⟧',s.get(i,''))
            for k in range(0,len(b),2):
                e=a[k//2] if k//2<len(a) else ''
                y=fn(nm,i,k//2,e,b[k])
                if y!=b[k]: b[k]=y; ch+=1
            out+=f'@@ {i}\n{"".join(b)}\n'
        if ch: open(q,'w',encoding='utf-8').write(out); n+=ch
    return n
