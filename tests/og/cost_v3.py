from effect import *
from unicorn import UC_HOOK_BLOCK
R={}
for P in ('../fw/Ampero_Mini_custom_v0.9.6.bin','../out/OG3.bin'):
    m=open_screen(P); c=m.c; n=[0]; mn=[1<<32]
    c.u.hook_add(UC_HOOK_BLOCK,lambda u,a,s,_:n.__setitem__(0,n[0]+s//2)); 
    def lo(u,a,s,_): mn[0]=min(mn[0],c.r[13])
    c.u.hook_add(UC_HOOK_BLOCK,lo); c.u.ctl_flush_tb()
    def measure(name,f): n[0]=0; f(); print(P[-8:],name,n[0])
    tap(m,400,290); measure('abrir ajuste',lambda:(tap(m,320,420),tk(m,1))); tk(m,4); measure('parado 1 tick',lambda:tk(m,1))
    touch(m,110,420,1); tk(m,1); touch(m,160,420,1);tk(m,1); measure('arrastar um passo',lambda:(touch(m,180,420,1),tk(m,1))); print('pilha usada',hex(0x2002F000-mn[0]))
    measure('tela EDIT', lambda:(screen(m,1),screen(m,2)))
