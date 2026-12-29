import sys; sys.dont_write_bytecode=True
import e1
from e1 import *
MSG=0x82700000; ST=0x20008c38
def _r(v): return lambda c:c.r.__setitem__(0,v)
def _bs(c):
    b_,mo,o_=c.r[0],c.r[1],c.r[2]; c.wr(0x20008700+0x30e+2*b_,mo,2); c.wr(0x200089e0+0x1ae+b_,o_,1)
c.stubs[0x3054]=_bs
c.stubs[0x267c8]=_r(0); c.stubs[0x2319c]=_r(0); c.stubs[0x232c0]=_r(0)
for a in (0x213a8,): c.stubs[a]=lambda c:None
for a in (0x2480,0x2364,0x23f0): c.stubs[a]=_r(1)
for a in (0x28ab8,0x23ec4,0x23dc4,0x23bb8): c.stubs[a]=_r(0)
t=[20000]
def touch(x,y,p):
    c.wr(0x20008ca4,t[0],4); t[0]+=60
    c.wr(MSG,x|(480-y)<<16,4); c.wr(MSG+4,0,2); c.wr(MSG+6,int(p),1); c.wr(MSG+7,2<<4,1)
    s=c.rd(ST,4); m.call(c.rd(0x800000cc+4*s,4)&~1,MSG,0,name='touch%d'%s,limit=40000000); m.call(0x10074,name='exec',limit=40000000)
def tap(x,y):
    touch(x,y,1); tick(m,c.rd(ST,4),1); touch(x,y,0); tick(m,c.rd(ST,4),2)
    print('STATE',c.rd(ST,4))
