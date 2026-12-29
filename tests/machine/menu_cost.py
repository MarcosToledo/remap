import sys
from menu_scenes import *
from unicorn import UC_HOOK_CODE
for P in ('../fw/Ampero_Mini_custom_v0.9.6.bin','../out/M2.bin','../out/M2f.bin'):
    m=new_machine(P); n=[0]; m.c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); m.c.u.ctl_flush_tb()
    for md in (0,1,2):
        mode(m,md); m.call(0x3298c,m.c.rd(0x200053a0)); n[0]=0; m.call(0x10074); print(P[-8:],'modo',md,'instrucoes %.1f M'%(n[0]/1e6),flush=True)
