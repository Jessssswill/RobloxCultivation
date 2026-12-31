"""rbx_sumber.py masuk.rbxl keluar.rbxl Nama=file.lua ... : ganti Source ModuleScript di file place biner (Studio harus ketutup)."""
import sys, struct
from compression import zstd
def lz4(d, n):
    o=bytearray(); i=0
    while i<len(d):
        t=d[i]; i+=1; L=t>>4
        if L==15:
            while True:
                b=d[i]; i+=1; L+=b
                if b!=255: break
        o+=d[i:i+L]; i+=L
        if i>=len(d): break
        off=d[i]|d[i+1]<<8; i+=2; M=(t&15)
        if M==15:
            while True:
                b=d[i]; i+=1; M+=b
                if b!=255: break
        M+=4; s=len(o)-off
        for k in range(M): o.append(o[s+k])
    assert len(o)==n; return bytes(o)
def strs(b):
    r=[]; i=0
    while i<len(b): n=struct.unpack_from("<I",b,i)[0]; r.append(b[i+4:i+4+n]); i+=4+n
    return r
a,out=sys.argv[1:3]; ganti={k:open(v,"rb").read().replace(b"\r\n",b"\n") for k,v in (x.split("=",1) for x in sys.argv[3:])}
D=open(a,"rb").read(); assert D[:8]==b"<roblox!"; i=32; C=[]
while i<len(D):
    nm=D[i:i+4]; c,u,r=struct.unpack_from("<III",D,i+4); raw=D[i+16:i+16+(c or u)]; i+=16+(c or u); C.append([nm,c,u,r,raw])
def buka(ch): return ch[4] if ch[1]==0 else zstd.decompress(ch[4]) if ch[4][:4]==b"\x28\xb5\x2f\xfd" else lz4(ch[4],ch[2])
kelas={}
for ch in C:
    if ch[0]==b"INST": p=buka(ch); t,n=struct.unpack_from("<II",p); kelas[t]=p[8:8+n].decode()
prop={}
for ch in C:
    if ch[0]==b"PROP":
        p=buka(ch); t,n=struct.unpack_from("<II",p); nm=p[8:8+n].decode()
        if kelas[t]=="ModuleScript" and nm in("Name","Source"): assert p[8+n]==1; prop[nm]=(ch,p[:9+n],strs(p[9+n:]))
N=[x.decode() for x in prop["Name"][2]]; print("ModuleScript:",dict(zip(N,map(len,prop["Source"][2]))))
ch,kepala,S=prop["Source"]
for k,v in ganti.items(): j=N.index(k); assert N.count(k)==1; S[j]=v
b=kepala+b"".join(struct.pack("<I",len(x))+x for x in S); ch[1]=0; ch[2]=len(b); ch[4]=b
open(out,"wb").write(D[:32]+b"".join(nm+struct.pack("<III",c,u,r)+raw for nm,c,u,r,raw in C)); print("jadi:",dict(zip(N,map(len,S))))
