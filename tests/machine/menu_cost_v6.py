from menu_scenes import *
from unicorn import UC_HOOK_CODE
m=new_machine('../out/M6.bin'); c=m.c; n=[0]; c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); c.u.ctl_flush_tb()
ims=[]
for md in (1,2):
    n[0]=0; ims.append(mode(m,md)); print(md,n[0]/1e6)
ims.append(mode(m,2,n=40)); ims.append(mode(m,2,z=0x25)); sheet(ims,'../out/men6.png')
