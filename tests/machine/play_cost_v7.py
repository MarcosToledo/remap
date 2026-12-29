from v import *
from unicorn import UC_HOOK_CODE
import json
for P in ('../out/M7.bin',):
    m=nova(P); cena(m,tg=T); tk(m,1); c=m.c; n=[0]; c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); c.u.ctl_flush_tb()
    def med(k,f): n[0]=0; f(); print(P[-8:],k,'%.2f M'%(n[0]/1e6),flush=True)
    med('tela inteira',lambda:(m.call(0x3298c,c.rd(0x200053a0)),m.call(0x10074))); med('parada',lambda:tk(m,1)); 
    c.wr(TEMPO,500,2); med('tempo muda',lambda:tk(m,1)); c.wr(0x20008b8e+7,1,1); med('efeito liga',lambda:tk(m,1))
    if P[-6:]=='M7.bin':
        touch(m,400,180,1); m.t+=300; c.wr(0x20008ca4,m.t); med('segurando',lambda:tk(m,1)); m.t+=400; c.wr(0x20008ca4,m.t); med('abre',lambda:tk(m,1)); touch(m,400,180,0); med('parada, aberta',lambda:tk(m,1))
        touch(m,100,400,1); tk(m,1); touch(m,150,400,1); med('passo do arraste',lambda:tk(m,1))
