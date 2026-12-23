# python kayma.py [onek...]  -> dolu segmentler arasi +-1 kaymayi sezgisel olarak bul
import sys,re
from terim import segs
import itertools
NAME=re.compile(r"[A-Z][a-z]{2,}")
def feat(x,tr=False):
    t=x.strip(); f={}
    f['par']=(t[:1]=='(',t[-1:]==')'); f['q']=t[:1]=='"'; f['dash']=t[:1]=='-'
    e=t.rstrip('")*'); f['end']='...' if e.endswith('...') else (re.sub('[^!?]','',e[-2:]) and ('?' if '?' in e[-2:] else '!')) or (e[-1:] if e[-1:] in '.,:;' else 'w')
    f['len']=0 if len(t)<=3 else 1 if len(t)<=14 else 2 if len(t)<=40 else 3
    f['num']=tuple(re.findall(r'\d+',t)); f['dots']=set(t)<=set('.!?- ')
    return f
def sim(a,b,x,y):
    s=0
    s+= 2 if a['par']==b['par'] else -2
    s+= 1.5 if a['end']==b['end'] else -1
    s+= 1-abs(a['len']-b['len'])
    s+= 1.5 if a['dots']==b['dots'] else -2.5
    if a['num'] or b['num']: s+= 1 if set(a['num'])&set(b['num']) else 0
    na={n for n in NAME.findall(x)}; 
    if na: s+= 1.5 if any(n in y for n in na) else 0
    if a['dash']!=b['dash']: s-=1
    return s
def scan(rows,W=7):
    F=[(feat(x),feat(y),x,y) for x,y in rows]; n=len(F); hits=[]
    for st in range(0,n-W):
        z=sum(sim(F[j][0],F[j][1],F[j][2],F[j][3]) for j in range(st,st+W))
        for off in (-1,1):
            if st+off<0 or st+W+off>n: continue
            o=sum(sim(F[j][0],F[j+off][1],F[j][2],F[j+off][3]) for j in range(st,st+W))
            if o-z>=9: hits.append((st,off,round(o-z,1)))
    return hits
if __name__=='__main__':
    tot=0
    for pref in sys.argv[1:] or ['GS']:
        for (nm,i),g in itertools.groupby(segs(pref),key=lambda r:(r[0],r[1])):
            rows=[(r[3],r[4]) for r in g]; keep=[k for k,(x,y) in enumerate(rows) if x.strip() or y.strip()]
            h=scan([rows[k] for k in keep])
            if h:
                tot+=1; ks=[keep[a] for a,_,_ in h]; print(f'{nm} @{i} seg {min(ks)}-{max(ks)+7} kayma {sorted({o for _,o,_ in h})} skor {max(s for *_,s in h)}')
    print('supheli blok:',tot)
