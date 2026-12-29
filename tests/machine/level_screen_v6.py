import edit_v6; from edit_v6 import *
from unicorn import UC_HOOK_CODE
m=new_machine(B); c=m.c; g=[]; c.stubs[0xd680]=lambda c:g.append(bytes(c.u.mem_read(c.r[0],c.r[2])))
c.stubs[0x28ab8]=lambda c:(c.wr(0x20008bf2,c.r[0],4),c.r.__setitem__(0,0)); T_=[]; c.stubs[0x1f04c]=lambda c:T_.append(m.t)
c.wr(0x200089f4,191,2); scene(m,tg=T); screen(m,2); safe_tick(m); safe_tick(m); m.call(0x10074)
f=lambda k:(m.call(0x10074),m.img().crop((0,0,800,480)).save(f'../out/v6v_{k}.png')); S=lambda:(c.rd(0x200089f4,2),round((c.rd(0x200089f4,2)*100)/255,1),c.rd(0x20008bf2,2),c.rd(ST))
def tp(x,y): touch(m,x,y,1); safe_tick(m); touch(m,x,y,0); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074)
f('edit'); touch(m,710,270,1); f('editdn'); touch(m,710,270,0); safe_tick(m); m.call(0x10074); f('vol'); print(S())
tp(66,220); print('v-',S()); tp(734,220); tp(734,220); print('v+',S()); tp(66,420); print('t-',S()); tp(734,420); tp(734,420); print('t+',S())
tp(688,316); print('tap',T_)
n=[0]; h=c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); c.u.ctl_flush_tb(); o=[]
touch(m,170,230,1)
for x in (170,200,300,400,640,720): n[0]=0; touch(m,x,230,1); safe_tick(m); m.call(0x10074); o.append((S()[1],round(n[0]/1e6,1)))
f('arr'); touch(m,720,230,0); safe_tick(m); print('arrasto',o); n[0]=0; touch(m,66,420,1); m.call(0x10074); print('tecla M',n[0]/1e6); f('dn'); touch(m,66,420,0); safe_tick(m); m.call(0x10074)
for x in (160,640,400): touch(m,x,424,1); safe_tick(m); touch(m,x,424,0); safe_tick(m); print('tempo',x,S())
bad=[b for b in range(40,250) if (lambda ms:(60000+ms//2)//ms)((60000+(b+1)//2)//(b+1))!=b+1]; print('bpm sem volta',bad)
tp(80,40); f('volta'); tp(710,270); 
b4=len(g); tp(715,40); print('save',S(),len(g)-b4); f('save')
