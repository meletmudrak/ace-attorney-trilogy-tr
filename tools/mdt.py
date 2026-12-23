import struct, aa
ARGC=[0,0,0,1,1,2,2,0,2,3,1,1,1,0,1,2,1,0,3,1,0,0,0,1,1,2,4,1,1,1,3,0,1,0,2,2,0,1,1,2,1,1,3,0,1,0,0,2,1,2,2,5,1,2,1,2,1,1,3,2,1,1,1,0,0,0,1,1,1,0,1,2,2,0,1,1,0,2,1,7,1,2,1,0,2,1,2,1,0,1,1,2,3,0,0,3,4,3,0,0,1,2,3,0,0,4,1,3,0,1,1,1,3,3,0,0,2,4,2,2,1,0,1,2,0,1,1,1,0]
ARGC[105]=2
def load(path, encrypted=True):
    """returns (dummy, msgs, labels); labels = list of [msg_no, byte_offset] stored after messages"""
    b=open(path,'rb').read()
    if encrypted: b=aa.dec(b)
    n,dummy=struct.unpack_from('<HH',b,0)
    offs=list(struct.unpack_from('<%dI'%n,b,4))
    base=4+4*n
    data=list(struct.unpack_from('<%dH'%((len(b)-base)//2),b,base))
    nm=n
    for i in range(n):
        if (offs[i]-base)//2>=len(data): nm=i; break
    assert all((o-base)//2>=len(data) for o in offs[nm:]), 'labels not at end'
    msgs=[]
    for i in range(nm):
        s=(offs[i]-base)//2; e=(offs[i+1]-base)//2 if i+1<nm else len(data)
        msgs.append(data[s:e])
    labels=[[o>>16,o&0xFFFF] for o in offs[nm:]]
    return dummy,msgs,labels
def save(path,dummy,msgs,labels,encrypt=True):
    n=len(msgs)+len(labels); base=4+4*n; offs=[]; data=[]
    for m in msgs: offs.append(base+2*len(data)); data+=m
    for mn,bo in labels:
        o=(mn<<16)|bo
        offs.append(o)
    b=struct.pack('<HH',n,dummy)+struct.pack('<%dI'%n,*offs)+struct.pack('<%dH'%len(data),*data)
    open(path,'wb').write(aa.enc(b) if encrypt else b)
    return b
def commands(m):
    """non-newline commands: list of (pos, code, args_start, nargs)"""
    i=0;out=[]
    while i<len(m):
        v=m[i]
        if v>=128: i+=1; continue
        a=ARGC[v]
        if v!=1: out.append((i,v,i+1,a))
        i+=1+a
    return out
def tokens(m):
    """yield ('t',str) or ('c',code,args)"""
    i=0;out=[];buf=''
    while i<len(m):
        v=m[i]
        if v>=128: buf+=chr(v-128); i+=1
        else:
            if buf: out.append(('t',buf)); buf=''
            a=ARGC[v]; out.append(('c',v,m[i+1:i+1+a])); i+=1+a
    if buf: out.append(('t',buf))
    return out
