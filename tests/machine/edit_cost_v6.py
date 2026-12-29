import edit_v6; from edit_v6 import *
from unicorn import UC_HOOK_CODE
for P in (B,):
    m=new_machine(P); c=m.c; scene(m,tg=T); screen(m,2); safe_tick(m); m.call(0x10074); n=[0]; h=c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); c.u.ctl_flush_tb()
    m.call(0x3298c,c.rd(0x2000547c)); n[0]=0; m.call(0x10074); print(P[-8:],'tela inteira %.1f M'%(n[0]/1e6),flush=True)
    n[0]=0; touch(m,400,150,1); print('  dedo num bloco %.1f M'%(n[0]/1e6),flush=True); safe_tick(m); m.call(0x10074); n[0]=0; c.wr(0x20008c46,200,2); m.t+=400; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074); print('  volume %.1f M'%(n[0]/1e6),flush=True)
    touch(m,400,150,0); safe_tick(m); 
    touch(m,400,150,1); safe_tick(m)
    for _ in range(12): m.t+=60; c.wr(0x20008ca4,m.t); touch(m,400,150,1); safe_tick(m)
    touch(m,430,160,1); safe_tick(m); touch(m,440,160,1); safe_tick(m); n[0]=0; touch(m,450,165,1); safe_tick(m); print('  arrasto, por passo %.1f M'%(n[0]/1e6),flush=True)
