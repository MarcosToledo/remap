import json
from scenes import *
R=[]
for P in ('../out/M8.bin','../out/M8f.bin'):
    m=new_machine(P); m.c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,2); c=m.c; c.wr(0x20008c46,158,2); o=[scene(m,tg=T,on=(1,2,3,7,8))]; tk(m,2); c.wr(0x800af4bc,158,2)
    touch(m,400,180,1); m.t+=300; c.wr(0x20008ca4,m.t); tk(m,1); o.append(m.img().copy()); m.t+=400; c.wr(0x20008ca4,m.t); tk(m,2); touch(m,400,180,0); tk(m,1); o.append(m.img().copy())
    touch(m,650,400,1); tk(m,1); touch(m,680,400,1); tk(m,1); o.append(m.img().copy()); touch(m,680,400,0); tk(m,1); R.append(o)
print([ImageChops.difference(a,b).getbbox() for a,b in zip(*R)])
sheet(R[0],'../out/RemapMachineV7_telas.png')
