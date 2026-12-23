import mdt, re
BRK={1,2,7,8,9,10,13,21,42,45,46,69}
def to_view(s):
    o=''
    for ch in s:
        c=ord(ch)
        if 0xFF01<=c<=0xFF5E: o+=chr(c-0xFEE0)
        elif c==0x3000: o+=' '
        else: o+=ch
    return o.replace('{','｛').replace('}','｝')
def to_game(s):
    o=''
    for ch in s:
        c=ord(ch)
        if ch==' ': o+='\u3000'
        elif 0x21<=c<=0x7E: o+=chr(c+0xFEE0)
        else: o+=ch
    return o
def msg_to_markup(m):
    out=''
    for t in mdt.tokens(m):
        if t[0]=='t': out+=to_view(t[1])
        elif t[1]==1: out+='\n'
        else: out+='{%d%s}'%(t[1], (':'+','.join(map(str,t[2]))) if len(t[2]) else '')
    return out
TAG=re.compile(r'\{(#[0-9a-f]+|\d+)(?::([\d,]+))?\}')
def markup_to_msg(s):
    m=[];pos=0
    for mt in TAG.finditer(s):
        _text(s[pos:mt.start()],m)
        g=mt.group(1)
        if g[0]=='#': m.append(int(g[1:],16)+128); pos=mt.end(); continue
        m.append(int(g))
        if mt.group(2): m+= [int(x) for x in mt.group(2).split(',')]
        pos=mt.end()
    _text(s[pos:],m)
    return m
def _text(t,m):
    for i,ln in enumerate(t.split('\n')):
        if i>0: m.append(1)
        for ch in to_game(ln): m.append(ord(ch)+128)
def has_text(m): return any(v>=128 for v in mdt.tokens and m) if False else any(t[0]=='t' for t in mdt.tokens(m))
NARROW=set("iljı'.,:;!| İ")
SEMI=set('ftrI()[]-"')
WIDE=set('mwMWĞ—―')
def width(s):
    w=0
    for ch in s:
        if ch in NARROW: w+=0.45
        elif ch in SEMI: w+=0.65
        elif ch in WIDE: w+=1.4
        elif ch.isupper(): w+=1.15
        else: w+=1.0
    return w
