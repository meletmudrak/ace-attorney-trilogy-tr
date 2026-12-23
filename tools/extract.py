import mdt,conv,re,json,os,sys
# Oyun klasoru: PWAAT_DIR ortam degiskeni ya da varsayilan Steam yolu
R=os.path.join(os.environ.get('PWAAT_DIR') or 'C:/Program Files (x86)/Steam/steamapps/common/Phoenix Wright Ace Attorney Trilogy','PWAAT_Data/StreamingAssets/').replace('\\','/')
OKCH=set('―’”“☆♪‥《》◆∈∀α｛｝')
TAGRUN=re.compile(r'(?:\{[^}]*\})+')
def esc_odd(mk):
    # protect control-ish chars (misparsed args) as tags
    out='';intag=False
    for c in mk:
        if c=='{': intag=True
        out+=c if (intag or c=='\n' or 0x20<=ord(c)<=0x7e or c in OKCH) else '{#%x}'%ord(c)
        if c=='}': intag=False
    return out
def to_ph(mk):
    runs=[];
    def rep(m):
        runs.append(m.group(0)); return '⟦%d⟧'%len(runs)
    return TAGRUN.sub(rep,mk),runs
def extract(game,key,outdir,chunk_chars=33000):
    f=R+game+'/scenario/'+key+'_u.mdt'
    bk=os.path.join(outdir,'backup',game,key+'_u.mdt')
    if os.path.exists(bk): f=bk   # ceviriden onceki hal
    d,ms,_=mdt.load(f)
    items=[]
    for i,m in enumerate(ms):
        mk=esc_odd(conv.msg_to_markup(m))
        if not re.sub(r'\{[^}]*\}','',mk).strip(): continue
        ph,runs=to_ph(mk)
        items.append((i,ph,runs))
    chunks=[[]];size=0
    for it in items:
        L=len(re.sub(r'⟦\d+⟧','',it[1]))
        if size+L>chunk_chars and chunks[-1]: chunks.append([]); size=0
        chunks[-1].append(it); size+=L
    names=[]
    for ci,ch in enumerate(chunks):
        name='%s_%s_%02d'%(game,key,ci)
        open(os.path.join(outdir,'src',name+'.txt'),'w',encoding='utf-8').write(''.join('@@ %d\n%s\n'%(i,ph) for i,ph,_ in ch))
        json.dump({str(i):runs for i,_,runs in ch},open(os.path.join(outdir,'tags',name+'.json'),'w',encoding='utf-8'),ensure_ascii=False)
        names.append((name,sum(len(re.sub(r'⟦\d+⟧','',p)) for _,p,_ in ch)))
    return names
if __name__=='__main__':
    out=sys.argv[1]; game=sys.argv[2]
    for d in ['src','tags','tr']: os.makedirs(os.path.join(out,d),exist_ok=True)
    for key in sys.argv[3:]:
        for n,c in extract(game,key,out): print(n,c)
