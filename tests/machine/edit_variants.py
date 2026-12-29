"""EDIT with values, long models, blocks on both footswitches and a changed order."""
from edit import *
L=[]
def show(sel=0,mod={},**k):
    global m,c; m=new_machine(B); c=m.c; scene(m,**k)
    for n,v in mod.items(): c.wr(0x20008a0e+2*n,v,2)
    c.wr(0x200089e0+0x1ae if 0 else 0x20008c46,90,2); screen(m,2); safe_tick(m)
    x,y=block_xy(sel); touch(m,x,y,1); safe_tick(m); touch(m,x,y,0)
    for _ in range(8): m.t+=40; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074)
    L.append(m.img().crop((0,0,800,480)))
show(7,tg={6:1,7:2},on=(0,1,2,3,4,5,7)); show(8,tg={0:3,7:3,8:3},on=(8,),order=(8,7,6,5,4,3,2,1,0)); show(4,on=(4,),mod={4:1}); show(5,on=(5,))
# Longest name of each block
m=new_machine(B); c=m.c; lon={}
for n in range(9):
    b=(0,-1)
    for q in range(10 if n!=4 else 5):
        try: p=m.call(0x13470,n,q); s=bytes(c.u.mem_read(p,24)).split(b'\0')[0]
        except Exception: break
        b=max(b,(len(s),q))
    lon[n]=b[1]
print(lon); show(2,mod=lon,on=range(9)); show(7,mod=lon,tg={n:3 for n in range(9)},on=())
sheet(L,'../out/var.png')
