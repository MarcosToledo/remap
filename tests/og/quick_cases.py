# Cases: level, tempo, empty, on/off, texts, unit; locked; menu on top
from quick import *
ims=[]
def cfg(m,L):
    for i,(b,p) in enumerate(L): m.c.wr(0x20008bf6+2*i,b,2); m.c.wr(0x20008c02+2*i,p,2); m.c.wr(0x20008bfc+2*i,m.c.rd(0x20008a0e+2*b,2) if b<9 else 0,2)
m=Q(); c=m.c; c.wr(0x200089f4,191,2); cfg(m,((0xc,0),(0xd,0),(0xff,0))); open_quick(m); ims.append(rest(m))
S=[]; c.stubs[0x28984]=lambda c:(S.append(c.r[0]),c.wr(0x200089f4,c.r[0],2))
tap(m,60,300); ps(m,2); tap(m,60,300); ps(m,2); tap(m,460,300); ps(m,2); tap(m,600,300); tap(m,700,372); ps(m,3); print('volume',S,'tempo',c.rd(TEMPO,2)); ims.append(rest(m))
nm=lambda k,b,p: bytes(k.c.u.mem_read(k.call(0x14fa0,b,k.c.rd(0x20008a0e+2*b,2),p),16)).split(b'\0')[0]
m=Q(); c=m.c
P2=[]
for b in range(9):
    md=c.rd(0x20008a0e+2*b,2)
    for p in range(m.call(0x164f0,b,md)&255):
        lo,hi=m.call(0x141d0,b,md,p),m.call(0x14300,b,md,p); P2.append((b,p,nm(m,b,p),lo,hi))
print(P2)
tog=[x for x in P2 if x[4]-x[3]==1][:1]; lon=sorted(P2,key=lambda x:-len(x[2]))[:2]
cfg(m,[x[:2] for x in lon+tog] if tog else [x[:2] for x in lon]+[(7,2)]); open_quick(m); ims.append(rest(m)); a=vals(m); tap(m,560,300); ps(m,2); b=vals(m); tap(m,560,300); ps(m,2); print('toggle',a,b,vals(m))
m=Q(); c=m.c; cfg(m,((7,0),(7,2),(5,1))); c.wr(0x20008a26+30*7+4,450,2); open_quick(m); ims.append(rest(m))
c.wr(0x800aed81,1,1); m.call(0x3298c,c.rd(0x800a4a84)); m.call(0x10074); ims.append(rest(m)); v=vals(m); tap(m,60,300); tap(m,60,440); ps(m,2); print('travada: nada muda',v==vals(m)); c.wr(0x800aed81,0,1)
tap(m,710,40); ps(m,2); ims.append(rest(m)); tap(m,80,40); ps(m,2); ims.append(rest(m))
sheet(ims,'q4.png',2)
