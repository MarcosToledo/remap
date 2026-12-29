import os
from scenes import *
B=0x20005440
PARAMS_AT=0x200089e0+0x60
def open_screen(P,block=7,sel=9):
    m=new_machine(P); c=m.c; scene(m,tg=T,on=(1,2,3,7)); screen(m,2) if c.rd(ST)!=2 else None; tk(m,2)
    for i,v in enumerate((28,35,450)): c.wr(0x20008a26+30*7+2*i,v,2)
    return m
def params(m):
    c=m.c; b=c.rd(B+6,1); md=c.rd(0x20008a0e+2*b,2); n=m.call(0x164f0,b,md)&0xff; r=[]
    r=[c.rd(0x20008a26+30*b+2*i,2) for i in range(n)]
    return b,md,c.rd(0x20008b8e+b,1),c.rd(B+13,1),r
OG=os.environ.get('OG','../out/OG2.bin')
def lvl(m): return m.c.rd(0x200089f4,2),m.c.rd(0x20008bf2,2)
def st(m): return m.c.rd(ST),m.c.rd(B+2,1),m.c.rd(B+3,1)
def rest(m): return m.img().crop((0,0,800,480))
