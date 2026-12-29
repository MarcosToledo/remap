"""Does the saved record change only in the level and tempo bytes?"""
import edit_v6; from edit_v6 import *
def f(P,x1,x2,v0=0,t0=400):
    m=new_machine(P); c=m.c; g=[]; c.stubs[0xd680]=lambda c:g.append((c.r[1],bytes(c.u.mem_read(c.r[0],c.r[2]))))
    c.stubs[0x28ab8]=lambda c:(c.wr(0x20008bf2,c.r[0],4),c.r.__setitem__(0,0)); c.wr(0x200089f4,v0,2); scene(m,tg=T); c.wr(0x200089f4,v0,2); c.wr(0x20008bf2,t0,4); screen(m,2); safe_tick(m)
    def tp(x,y): touch(m,x,y,1); safe_tick(m); touch(m,x,y,0); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074)
    if x1: tp(710,280); tp(x1,230); tp(x2,424)
    e=(c.rd(0x200089f4,2),c.rd(0x20008bf2,2)); tp(715,40); tp(715,40); return e,g[0][1]
(e1,a),(e2,b)=f(B,160,500),f(B,400,500); print(e1,e2,[(i,a[i],b[i]) for i in range(len(a)) if a[i]!=b[i]])
(e3,d)=f(B,400,630); print(e3,[(i,b[i],d[i]) for i in range(len(a)) if d[i]!=b[i]])
(e4,h)=f(A,0,0,*e3); print('v0.9.6 com os mesmos valores',e4,'registro igual',h==d)
