"""Play screen: after every change, what is left on screen must match a full redraw."""
from scenes import *
P=sys.argv[1]
def clean(m):
    a=m.img().copy(); m.call(0x3298c,m.c.rd(0x200053a0)); m.call(0x10074); b=m.img(); return ImageChops.difference(a,b).getbbox()
m=new_machine(P); m.c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,2); scene(m,tg=T); tk(m,2); c=m.c
print('inicio',clean(m))
c.wr(TEMPO,500,2); tk(m,2); print('tempo mudou',clean(m))
c.wr(0x20008b8e+7,1,1); c.wr(0x20008b8e+8,1,1); tk(m,2); print('fs2 liga',clean(m))
c.wr(0x20008b8e+1,0,1); tk(m,2); print('fs1 desliga',clean(m))
for n,x,y in(('ant',60,150),('prox',740,150),('nome',400,170),('presets',560,40),('menu',710,40),('fs1',200,420),('fs2',600,420),('bloco',145,280)):
    touch(m,x,y,1); tk(m,1); a=clean(m); touch(m,x,300 if y<200 else 100,1); tk(m,1); b=clean(m); touch(m,5,5,0); tk(m,1); print(n,a,b)
