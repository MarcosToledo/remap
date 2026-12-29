"""Tela de tocar: depois de cada mudanca, o que ficou na tela tem de ser igual a redesenhar tudo."""
from v import *
P=sys.argv[1]
def limpo(m):
    a=m.img().copy(); m.call(0x3298c,m.c.rd(0x200053a0)); m.call(0x10074); b=m.img(); return ImageChops.difference(a,b).getbbox()
m=nova(P); m.c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,2); cena(m,tg=T); tk(m,2); c=m.c
print('inicio',limpo(m))
c.wr(TEMPO,500,2); tk(m,2); print('tempo mudou',limpo(m))
c.wr(0x20008b8e+7,1,1); c.wr(0x20008b8e+8,1,1); tk(m,2); print('fs2 liga',limpo(m))
c.wr(0x20008b8e+1,0,1); tk(m,2); print('fs1 desliga',limpo(m))
for n,x,y in(('ant',60,150),('prox',740,150),('nome',400,170),('presets',560,40),('menu',710,40),('fs1',200,420),('fs2',600,420),('bloco',145,280)):
    touch(m,x,y,1); tk(m,1); a=limpo(m); touch(m,x,300 if y<200 else 100,1); tk(m,1); b=limpo(m); touch(m,5,5,0); tk(m,1); print(n,a,b)
