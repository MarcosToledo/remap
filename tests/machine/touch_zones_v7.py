"""Where the finger grabs on the play screen: V6 against V7 (only BPM may change), and the tempo taps."""
import random
from scenes import *
random.seed(5); r={}
pts=[(x,y) for x in (0,14,15,16,99,121,122,123,279,280,300,461,462,463,539,540,644,645,646,671,672,768,783,784,785,799) for y in (0,85,86,87,135,136,225,226,227,329,330,331,339,340,341,479)]+[(random.randrange(800),random.randrange(480)) for _ in range(250)]
for P in ('../out/M6.bin','../out/M7.bin'):
    m=new_machine(P); scene(m,tg=T); c=m.c; c.stubs[0x800aeab0]=lambda c:None; c.stubs[0x1f04c]=lambda c:None; o=[]
    for x,y in pts:
        c.wr(0x800aed84,0,1); c.wr(0x800aed80,0,1); c.wr(MSG,x|(480-y)<<16); c.wr(MSG+4,0,2); c.wr(MSG+6,1,1); c.wr(MSG+7,2<<4,1); m.call(c.rd(0x800000d0)&~1,MSG,0); m.call(0x10074); c.wr(MSG+6,0,1); z=c.rd(0x800aed85,1); m.call(c.rd(0x800000d0)&~1,MSG,0); m.call(0x10074); o.append(z)
    r[P]=o
import collections; print(collections.Counter(r['../out/M7.bin']))
a,b=r.values(); print('pontos',len(pts),'mudaram',sum(p!=q for p,q in zip(a,b)),'fora do BPM',[(k,p,q) for k,p,q in zip(pts,a,b) if p!=q and not(q==10 and 122<=k[0]<280 and 86<=k[1]<136)][:9])
m=new_machine('../out/M7.bin'); scene(m,tg=T); c=m.c; L=[]; c.stubs[0x28ab8]=lambda c:(L.append(c.r[0]),c.r.__setitem__(0,0))
c.wr(0x20008ca4,m.t)
for k in range(6): touch(m,200,112,1,dt=100); tk(m,1); touch(m,200,112,0,dt=400); tk(m,1); print(c.rd(ST),end=' ')
print('ms marcados',L)
