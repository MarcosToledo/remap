from emulator import *
from boot import *
from demo import *
MSG=0x82700000 if False else 0x82600000; ST=0x20008c38; PRE=0x200089e0
def ret(v): return lambda c:c.r.__setitem__(0,v)
def start(path,skin=0,**k):
    m=boot(path,skin); c=m.c; k={**dict(name='STOMP',quick=((1,0,0),(2,0,0),(2,0,1)),values={(1,0):64,(2,0):72,(2,1):45},bpm=88),**k}
    preset(m,**k)
    def bs(c):
        b,mo,o=c.r[0],c.r[1],c.r[2]; c.wr(0x20008700+0x30e+2*b,mo,2); c.wr(PRE+0x1ae+b,o,1)
    c.stubs[0x3054]=bs
    for a in (0x267c8,0x2319c,0x232c0,0x28ab8,0x23ec4,0x23dc4,0x23bb8): c.stubs[a]=ret(0)
    c.stubs[0x213a8]=lambda c:None
    for a in (0x2480,0x2364,0x23f0): c.stubs[a]=ret(1)
    m.t=20000
    return m
def touch(m,x,y,p,dt=60):
    c=m.c; c.wr(0x20008ca4,m.t); m.t+=dt
    c.wr(MSG,x|(480-y)<<16); c.wr(MSG+4,0,2); c.wr(MSG+6,int(p),1); c.wr(MSG+7,2<<4,1)
    s=c.rd(ST); m.call(c.rd(0x800000cc+4*s)&~1,MSG,0,name='touch'); m.call(0x10074,name='exec')
def tk(m,n=1):
    for _ in range(n): tick(m,m.c.rd(ST),1)
def tap(m,x,y): touch(m,x,y,1); tk(m,1); touch(m,x,y,0); tk(m,2); return m.c.rd(ST)
