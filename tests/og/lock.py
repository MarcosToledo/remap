# travado: tocar no BPM nao faz nada; no menu, TAP TEMPO segue funcionando
from adj import *
for lock,l,(x,y) in ((1,0,(700,100)),(0,1,(200,230)),(0,0,(700,100)),(0,0,(740,160))):
    m=nova('../out/OG3.bin'); c=m.c; n=[]; c.stubs[0x1f04c]=lambda c:n.append(1); c.wr(0x800aed80,l,1); cena(m,tg=T,lock=lock); touch(m,x,y,1,0); touch(m,x,y,0); tk(m,1); print('travada' if lock else 'livre','menu' if l else 'tocar',(x,y),'marcou',len(n))
