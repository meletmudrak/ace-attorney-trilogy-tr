# python terim.py GS2_sc3 "english regex" "turkish regex" ...  -> ayni segmentteki karsiliklari say
import sys,re,glob,os,collections,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
import reinsert
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def segs(pref):
    for p in sorted(glob.glob(f'{W}/src/{pref}*.txt')):
        nm=os.path.basename(p)[:-4]; q=f'{W}/tr/{nm}.txt'
        if not os.path.exists(q): continue
        s=reinsert.parse_blocks(open(p,encoding='utf-8').read()); t=reinsert.parse_blocks(open(q,encoding='utf-8').read())
        for i in s:
            if i in t:
                a=re.split(r'⟦\d+⟧',s[i]);b=re.split(r'⟦\d+⟧',t[i])
                for k,(x,y) in enumerate(zip(a,b)): yield nm,i,k,x.replace('\n',' '),y.replace('\n',' ')
if __name__=='__main__':
    S=list(segs(sys.argv[1]))
    for e in sys.argv[2:]:
        c=collections.Counter(); ex={}
        for nm,i,k,x,y in S:
            if re.search(e,x): 
                c[y.strip()[:70]]+=1; ex.setdefault(y.strip()[:70],f'{nm[4:]}@{i}')
        print('##',e,sum(c.values())); [print('   ',v,y,'<',ex[y]) for y,v in c.most_common(9)]
