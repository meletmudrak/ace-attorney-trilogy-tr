# python dava.py GS3 sc1 [--dry]  -> bir davayi duzelt + tara + oyuna yaz + yapisini dogrula
import sys,re,glob,os,itertools,subprocess
import duzelt,reinsert,mdt,conv
from terim import segs
from kayma import scan
from extract import R
W=reinsert.__dict__.get('W') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def norm(nm,i,k,x,y):
    y=re.sub(r"\b(\d+)\s+(?:No'lu|Numaralı)\s+Sanık\s+(?:Bekleme\s+)?Odası",r'\1 Numaralı Sanık Bekleme Odası',y)
    if 'Defendant' in x: y=re.sub(r"\b(\d+)\s+(?:No'lu|Numaralı)\s+Bekleme\s+Odası",r'\1 Numaralı Sanık Bekleme Odası',y)
    y=re.sub(r"\b(\d+)\s+(?:No'lu|Numaralı)\s+(?:Mahkeme|Duruşma)\s+Salonu",r'\1 Numaralı Salon',y)
    y=re.sub(r'\bMs\.(\s)',r'Bayan\1',y); y=re.sub(r'\bMr\.(\s)',r'Bay\1',y)
    y=y.replace('Bay Pasaklı Dedektif','Pasaklı Dedektif Bey').replace('küpür','kupür').replace('Küpür','Kupür')
    if x.lstrip('\n').startswith('◆'): y=re.sub(r'^(\n*)[☆*]',r'\1◆',y)
    return y
def main(g,pref,dry):
    print('duzeltme',duzelt.apply(f'{g}_{pref}',norm)); bad=0
    for (nm,i),r in itertools.groupby(segs(f'{g}_{pref}'),key=lambda r:(r[0],r[1])):
        rows=[(q[3],q[4]) for q in r if q[3].strip() or q[4].strip()]
        if scan(rows): print('KAYMA',nm,i); bad+=1
    keys=sorted({'_'.join(os.path.basename(x)[:-5].split('_')[1:-1]) for x in glob.glob(f'{W}/tags/{g}_{pref}*.json')})
    for k in keys:
        n,e=reinsert.build(W,g,k)
        if e: print('SORUN',k,{a:b[:3] for a,b in e.items()}); bad+=1
    if bad or dry: print('yazilmadi, sorun',bad); return
    for k in keys:
        n,_=reinsert.build(W,g,k,write=True)
        _,ms,lab=mdt.load(R+f'{g}/scenario/{k}_u.mdt'); _,m0,l0=mdt.load(f'{W}/backup/{g}/{k}_u.mdt'); ok=len(ms)==len(m0) and len(lab)==len(l0)
        for a,b in zip(m0,ms):
            ca=mdt.commands(a);cb=mdt.commands(b); ok&=[c[1] for c in ca]==[c[1] for c in cb]
            pa={c[0]:q for q,c in enumerate(ca)};pb={c[0]:q for q,c in enumerate(cb)}
            for x,y in zip(ca,cb):
                if x[1]==53 and not a[x[2]]&0x80: ok&=pa[max(q for q in pa if q<=a[x[2]+1]//2)]==pb.get(b[y[2]+1]//2)
        ok&=all(m0[a][b//2]==ms[c][d//2] for (a,b),(c,d) in zip(l0,lab))
        print(k,n,'yazildi','yapi OK' if ok else '*** YAPI HATASI ***')
if __name__=='__main__': main(sys.argv[1],sys.argv[2],'--dry' in sys.argv)
