from effect import *
from unicorn import UC_HOOK_CODE
j=J(B); c,m=j.c,j.m; c.stubs[0xd680]=lambda c:None
scene(m,tg=T); screen(m,2); safe_tick(m)
names=[c.s(m.call(0x13470,7,i)) if hasattr(c,'s') else bytes(c.u.mem_read(m.call(0x13470,7,i),16)).split(b'\0')[0].decode() for i in range(17)]; k=names.index('Backmask') if 'Backmask' in names else 3
c.wr(0x20008a0e+14,k,2); [c.wr(0x20008b8e+i,1,1) for i in (0,1,2,3,4,5,7)]
for i,v in enumerate((28,35,450)): c.wr(0x20008a26+30*7+2*i,v,2)
j.tp(*block_xy(7)); j.tp(320,420); safe_tick(m); m.call(0x10074); n=[0]; f=lambda k:m.img().crop((0,0,800,480)).save(f'../out/f4_{k}.png'); f(1); print(names)
c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); c.u.ctl_flush_tb(); j.t(300,370,1); o=[]
for q in range(12): n[0]=0; j.m.t+=60; c.wr(0x20008ca4,m.t); j.t(300+10*q,370,1); m.call(0x10074); o.append(round(n[0]/1e6,2))
print('passos M',o); f(2); j.t(410,370,0); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074)
j.t(748,210,1); m.call(0x10074); f(3); j.t(748,210,0); safe_tick(m); m.call(0x10074); j.tp(470,210); f(4)
W=Image.new('RGB',(1616,976),'#777'); [W.paste(Image.open(f'../out/f4_{i+1}.png'),(i%2*816,i//2*496)) for i in range(4)]; W.save('../out/RemapMachineV4_telas.png')
