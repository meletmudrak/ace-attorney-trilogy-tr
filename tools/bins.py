# python bins.py extract | check | write
import sys,os,io,re,shutil
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
sys.path.insert(0,os.path.dirname(__file__))
import binfmt,conv
from extract import R
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME=sys.argv[2] if len(sys.argv)>2 else 'GS1'
g=GAME.lower()
FILES=[f'{g}_u.cho',f'{g}_sel_u.bin',f'{g}_nolb_u.bin',f'{g}_note_u.bin']+([f'{g}_ba_u.bin'] if GAME!='GS1' else [])
TR=set('çğıöşüÇĞİÖŞÜ')
LIM={f'{g}_u.cho':30,f'{g}_sel_u.bin':26,f'{g}_nolb_u.bin':28 if GAME=='GS1' else 31,f'{g}_note_u.bin':32,f'{g}_ba_u.bin':26}
def view(s,note):
    if note: s=s.replace(',','|')   # raw ',' (U+002C) = line separator; fullwidth comma = real comma
    return conv.to_view(s)
def game(v,note):
    if note:
        parts=v.split('|'); return ','.join(conv.to_game(p) for p in parts)
    return conv.to_game(v)
def src_path(f): return f'{W}/bins/src_{f}.txt'
def tr_path(f): return f'{W}/bins/tr_{f}.txt'
def parse(t):
    out={};cur=None
    for ln in t.split('\n'):
        m=re.match(r'^@@ (\d+)$',ln)
        if m: cur=int(m.group(1)); out[cur]=''
        elif cur is not None: out[cur]+=(('\n' if out[cur] else '')+ln)
    return {k:v.rstrip('\n') for k,v in out.items()}
OVERRIDES={('gs1_nolb_u.bin',44):'Karavan Anahtarı',('gs1_nolb_u.bin',35):'Yönetmen (Yaşı: 32)',('gs1_nolb_u.bin',34):'Asistan (Yaşı: 18)'}  # fix old patch mistranslation (trailer key)
cmd=sys.argv[1]
os.makedirs(f'{W}/bins',exist_ok=True); os.makedirs(f'{W}/backup/{GAME}',exist_ok=True)
for f in FILES:
    p=R+GAME+'/scenario/'+f; bk=f'{W}/backup/{GAME}/{f}'
    if not os.path.exists(bk): shutil.copy2(p,bk)
    ents=binfmt.load(bk); note='note' in f
    if cmd=='extract':
        sel=[(i,view(s,note)) for i,s in ents if re.search('[A-Za-z]',conv.to_view(s)) and not set(s)&TR]
        open(src_path(f),'w',encoding='utf-8').write(''.join(f'@@ {i}\n{v}\n' for i,v in sel))
        print(f,len(sel))
        continue
    src=parse(open(src_path(f),encoding='utf-8').read())
    tr=parse(open(tr_path(f),encoding='utf-8').read()) if os.path.exists(tr_path(f)) else {}
    errs=[]
    for i in src:
        if i not in tr: errs.append(f'@@ {i} missing'); continue
        t=tr[i]
        if '\n' in t: errs.append(f'@@ {i}: newline not allowed (use | in notes)')
        bad=[c for c in t if ord(c)>0x7e and c not in 'çğıöşüÇĞİÖŞÜ―☆♪']
        if bad: errs.append(f'@@ {i}: unsupported chars {set(bad)}')
        if note:
            if t.count('|')!=src[i].count('|'): errs.append(f'@@ {i}: must keep {src[i].count("|")} "|" separators')
        for ln in (t.split('|') if note else [t]):
            if len(ln)>LIM[f]: errs.append(f'@@ {i}: line too long ({len(ln)}>{LIM[f]}): {ln}')
    print(f,len(src),'entries,',len(errs),'issues')
    for e in errs: print('  ',e)
    if cmd=='write':
        d=dict((i,s) for i,s in ents)
        new=[(i,game(OVERRIDES[(f,i)],note) if (f,i) in OVERRIDES else game(tr[i],note) if i in tr and i in src else s) for i,s in ents]
        binfmt.save(p,new)
