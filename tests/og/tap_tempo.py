# V3: tap the tempo on BPM; compares the neighbouring taps with V2
from effect import *
def zone(m,x,y):
    touch(m,x,y,1,0); z=m.c.rd(0x800aed85,1); f=m.c.rd(0x800aed84,1); m.c.wr(0x800aed84,0,1); m.c.wr(0x800aed85,0,1); m.c.wr(0x800aed80,0,1); return z if f else 0
M={}
for P in ('../out/OG2.bin','../out/OG3.bin'):
    m=new_machine(P); scene(m,tg=T); 
    m.c.stubs[0x1f04c]=ret(0)
    M[P]={(x,y):zone(m,x,y) for x in range(4,800,12) for y in range(2,480,6)}
a,b=M.values(); d=[k for k in a if a[k]!=b[k]]
print('mudou',len(d),'x',min(k[0] for k in d),max(k[0] for k in d),'y',min(k[1] for k in d),max(k[1] for k in d),'antes',{a[k] for k in d},'agora',{b[k] for k in d})
m=new_machine('../out/OG3.bin'); scene(m,tg=T); got=[]
m.c.stubs[0x28ab8]=lambda c:(got.append(c.r[0]),c.wr(TEMPO,c.r[0],2))
c=m.c; ims=[]; t0=20000
for i in range(6):
    m.t=t0+500*i; c.wr(0x20008ca4,m.t); touch(m,700,100,1,0); im=rest(m)
    m.t=t0+500*i+90; touch(m,700,100,0,0); tk(m,2); ims+= [im,rest(m)]
print('estado',c.rd(ST),'tempos marcados (ms)',got,'nome',bytes(c.u.mem_read(NAME_AT,8)))
sheet(ims[:2]+ims[-2:],'g5.png',2)
