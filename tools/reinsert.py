import mdt,conv,re,json,os,sys,glob,shutil
from extract import R, esc_odd
PAGE=re.compile(r'(\{(?:2|7|8|9|10|13|21|42|45|46|69)(?::[\d,]+)?\})')
LIMIT=28.5
KUCUK={('GS1_sc1_0_text_00',15):(r'\bAnd\b','Ve'),('GS1_sc1_0_text_00',42):(r'\bhuh\.','ha.')}   # onceki yamada kalan Ingilizce kelimeler
def parse_blocks(txt):
    out={};cur=None;buf=[]
    for ln in txt.split('\n'):
        m=re.match(r'^@@ (\d+)\s*$',ln)
        if m:
            if cur is not None: out[cur]='\n'.join(buf)
            cur=int(m.group(1)); buf=[]
        elif cur is not None: buf.append(ln)
    if cur is not None: out[cur]='\n'.join(buf)
    return {k:v.rstrip('\n') for k,v in out.items()}
def page_lines(mk):
    """list of line counts per page segment"""
    segs=PAGE.split(mk)[0::2]
    return [len(s.split('\n')) if re.sub(r'\{[^}]*\}','',s).strip() else 0 for s in segs]
def vis(s): return re.sub(r'\{[^}]*\}','',s)
def wrap_page(seg):
    lines=seg.split('\n')
    if all(conv.width(vis(l).strip())<=LIMIT for l in lines) and len([l for l in lines if vis(l).strip()])<=3: return seg
    # rewrap: collapse newlines into spaces, keep tags glued
    flat=' '.join(l.strip(' ') if vis(l).strip() else l.strip(' ') for l in lines)
    flat=re.sub(r' {2,}',' ',flat)
    words=flat.split(' ')
    out=[];cur=''
    for w in words:
        cand=(cur+' '+w) if cur else w
        if cur and conv.width(vis(cand))>LIMIT:
            out.append(cur); cur=w
        else: cur=cand
    if cur: out.append(cur)
    # move leading tags of a line back to end of previous line is unnecessary
    return '\n'.join(out)
def wrap_msg(mk):
    parts=PAGE.split(mk)
    for k in range(0,len(parts),2): parts[k]=wrap_page(parts[k])
    return ''.join(parts)
def ph_expand(tr,runs):
    found=[int(x) for x in re.findall(r'⟦(\d+)⟧',tr)]
    if found!=list(range(1,len(runs)+1)):
        return None,'placeholders %s expected 1..%d'%(found,len(runs))
    return re.sub(r'⟦(\d+)⟧',lambda m:runs[int(m.group(1))-1],tr),None
def process(W,name):
    src=parse_blocks(open(f'{W}/src/{name}.txt',encoding='utf-8').read())
    tags=json.load(open(f'{W}/tags/{name}.json',encoding='utf-8'))
    p=f'{W}/tr/{name}.txt'
    if not os.path.exists(p): return None,['missing translation file']
    tr=parse_blocks(open(p,encoding='utf-8').read())
    errs=[];res={}
    for i,s in src.items():
        if i not in tr:   # bu depoda olmayan blok: oyundaki metin aynen kalir
            if (name,i) not in KUCUK: continue
            t=re.sub(*KUCUK[(name,i)],s)
        else: t=tr[i]
        if t==s: continue   # unchanged block: keep the original message byte for byte
        for a,b in zip('âîûÂÎÛ','aiuAIU'): t=t.replace(a,b)
        if name.startswith('GS3'):   # thief's name keeps its star, as in the original
            t=re.sub(r'\b(Mask|Phoenix|Fake|Sahte)[ *](DeMasq)',r'\1☆\2',t); t=re.sub(r'\b(Mask|Phoenix|Sahte)\n(DeMasq)',r'\n\1☆\2',t)
        if not name.startswith('GS1'): t=t.replace('―','-')   # GS2/GS3 originals use '-' only
        bad=[c for c in vis(t) if ord(c)>0x7e and c not in 'çğıöşüÇĞİÖŞÜ―’”“…☆♪⟦⟧《》◆' ]
        if bad: errs.append(f'@@ {i}: unsupported chars {set(bad)}')
        mk,e=ph_expand(t,tags[str(i)])
        if e: errs.append(f'@@ {i}: {e}'); continue
        ss=re.split(r'⟦\d+⟧',s); ts=re.split(r'⟦\d+⟧',t)
        mis=[k for k,(a,b) in enumerate(zip(ss,ts)) if bool(a.strip())!=bool(b.strip())]
        if mis: errs.append(f'@@ {i}: segment alignment off after placeholder(s) {mis} (text missing or shifted)')
        mk=mk.replace('…','...').replace('“','"').replace('”','"').replace('’',"'")
        orig,_=ph_expand(s,tags[str(i)])
        mk=wrap_msg(mk)
        ol=page_lines(orig); nl=page_lines(mk)
        for k,(a,b) in enumerate(zip(ol,nl)):
            if b>max(3,a): errs.append(f'@@ {i}: page {k+1} has {b} lines (max {max(3,a)}): '+repr(vis(PAGE.split(mk)[2*k])))
        res[i]=mk
    for i in tr:
        if i not in src: errs.append(f'@@ {i}: extra message')
    return res,errs
def posmap(old,new):
    """map old word index -> new word index, aligned on non-newline commands"""
    co=mdt.commands(old); cn=mdt.commands(new)
    if [c[1] for c in co]!=[c[1] for c in cn]:
        raise ValueError('command sequence differs')
    starts={c[0]:cn[k][0] for k,c in enumerate(co)}
    starts[len(old)]=len(new)
    def f(idx):
        if idx in starts: return starts[idx],True
        prv=max(x for x in starts if x<=idx)   # mid-text target (bug in the original): go to the command before that text
        return starts[prv],False
    return f
def build(W,game,key,write=False,log=print,out=None):
    names=sorted(os.path.basename(x)[:-5] for x in glob.glob(f'{W}/tags/{game}_{key}_*.json'))
    f=R+game+'/scenario/'+key+'_u.mdt'
    bk=f'{W}/backup/{game}/{key}_u.mdt'
    os.makedirs(os.path.dirname(bk),exist_ok=True)
    if not os.path.exists(bk): shutil.copy2(f,bk)
    d,ms,labels=mdt.load(bk)
    orig=[list(m) for m in ms]
    allerr={};n=0;maps={}
    for nm in names:
        res,errs=process(W,nm)
        if errs: allerr[nm]=errs
        if res:
            for i,mk in res.items():
                m=conv.markup_to_msg(mk)
                try: maps[i]=posmap(orig[i],m)
                except ValueError as e:
                    allerr.setdefault(nm,[]).append(f'@@ {i}: {e}'); continue
                ms[i]=m; n+=1
    # labels: [msg_no, byte offset inside message]
    for L in labels:
        mn,bo=L
        if mn in maps:
            ni,exact=maps[mn](bo//2)
            if not exact: log(f'  WARN label -> msg {mn} word {bo//2} not at a command, snapped')
            L[1]=ni*2
    # code 0x35 (53) conditional jumps (arg0 without 0x80 -> arg1 = byte offset from message top)
    for i,m in enumerate(ms):
        if i not in maps: continue
        oc=[c for c in mdt.commands(orig[i])]; nc=mdt.commands(m)
        for (op,code,oa,na),(np_,_,nA,_) in zip(oc,nc):
            if code==53 and na==2 and not (orig[i][oa]&0x80):
                ni,exact=maps[i](orig[i][oa+1]//2)
                if not exact: log(f'  WARN jump in msg {i} target {orig[i][oa+1]//2} not at a command, snapped')
                m[nA+1]=ni*2
    if write or out: mdt.save(out or f,d,ms,labels)
    return n,allerr
if __name__=='__main__':
    W=sys.argv[1]; write='--write' in sys.argv
    for a in [x for x in sys.argv[2:] if not x.startswith('--')]:
        game,key=a.split('/')
        n,errs=build(W,game,key,write)
        print(f'{a}: {n} messages {"WRITTEN" if write else "checked"}, {sum(len(v) for v in errs.values())} issues')
        for nm,es in errs.items():
            for e in es[:40]: print('  ',nm,e)
