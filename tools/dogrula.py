# python dogrula.py [klasor]  -> oyundaki (ya da verilen) metin dosyalarini Steam orijinalleriyle karsilastirir.
# Atlamalar oyunun okudugu gibi denetlenir: 0x35 (53) mesaj ici adres, etiket tablosu mesaj+adres.
import sys,os,glob,re,difflib
sys.stdout.reconfigure(encoding='utf-8')
import mdt,conv,binfmt
from extract import R
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=W+('/orijinal' if os.path.isdir(W+'/orijinal') else '/yedek')+'/PWAAT_Data/StreamingAssets/'; G=sys.argv[1] if len(sys.argv)>1 else R
EN=re.compile(r"\b(the|and|you|your|is|was|this|that|with|what|have|not|are|did|my|but|I'm|don't|it's)\b",re.I)
top=0
for g in ('GS1','GS2','GS3'):
    f=j=e=n=arg=0; left=[]; kf=[]
    for p in sorted(glob.glob(O+g+'/scenario/*_u.mdt')):
        k=os.path.basename(p)[:-6]; _,a,la=mdt.load(p); _,b,lb=mdt.load(f'{G}{g}/scenario/{k}_u.mdt'); f+=1; H=[]
        if len(a)!=len(b) or len(la)!=len(lb): H.append('mesaj/etiket sayisi'); 
        M=[]
        for i,(x,y) in enumerate(zip(a,b)):
            cx,cy=mdt.commands(x),mdt.commands(y); n+=1; sx,sy=[c[1] for c in cx],[c[1] for c in cy]
            if sx==sy: mp={q:q for q in range(len(cx))}
            else:
                mp={}; kf.append((k,i))
                for u,v,l in difflib.SequenceMatcher(None,sx,sy,autojunk=False).get_matching_blocks():
                    for d in range(l): mp[u+d]=v+d
            px={c[0]:q for q,c in enumerate(cx)}; py={c[0]:q for q,c in enumerate(cy)}; M.append((px,py,mp,x,y))
            for q,c in enumerate(cx):
                if q not in mp: continue
                A=x[c[2]:c[2]+c[3]]; d=cy[mp[q]]; B=y[d[2]:d[2]+d[3]]
                if c[1]==53 and not A[0]&0x80:
                    j+=1; t=px.get(A[1]//2)
                    if t is None: ok=B[1]//2 in py and py[B[1]//2]==mp[max(v for o,v in px.items() if o<=A[1]//2)]
                    else: ok=py.get(B[1]//2)==mp.get(t) and mp.get(t) is not None
                    if A[0]!=B[0] or not ok: H.append(('atlama',i,q))
                elif A!=B: arg+=1; H.append(('arguman',i,q,c[1],A,B)) if c[1] not in (12,) else None
            for s in re.sub(r'{[^}]*}','|',conv.msg_to_markup(y)).split('|'):
                if len(EN.findall(s))>=2: left.append((k,i,s.replace('\n',' ')[:50]))
        for (m,o),(m2,o2) in zip(la,lb):
            px,py,mp,x,y=M[m]; t=px.get(o//2)
            if m!=m2 or (t is not None and py.get(o2//2)!=mp.get(t)) or (t is None and o//2!=o2//2): H.append(('etiket',m,o,o2))
        if H: e+=len(H); print('*** ',g,k,len(H),H[:4])
    top+=e; print(f'{g}: dosya {f}, mesaj {n}, atlama {j}, HATA {e} | komut dizisi farkli mesaj {kf} | Ingilizce {len(left)} {left[:5]}')
print('SONUC','TEMIZ' if not top else f'{top} HATA'); sys.exit(bool(top))
