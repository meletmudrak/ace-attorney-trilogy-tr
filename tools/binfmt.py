import aa,struct,conv
def load(path):
    b=aa.dec(open(path,'rb').read()); out=[];i=0
    while i+2<=len(b):
        id_=struct.unpack_from('<H',b,i)[0]; i+=2; s=''
        while i+2<=len(b):
            c=struct.unpack_from('<H',b,i)[0]; i+=2
            if c==0: break
            s+=chr(c)
        out.append((id_,s))
    return out
def save(path,entries):
    b=b''
    for id_,s in entries:
        b+=struct.pack('<H',id_)+s.encode('utf-16-le')+b'\0\0'
    open(path,'wb').write(aa.enc(b))
