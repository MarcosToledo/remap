from effect import *
import random
s=int(sys.argv[1]); R=random.Random(s); m=open_screen('../out/OG2.bin'); c=m.c; tap(m,400,290); tap(m,320,420); tk(m,4); import time
c.stubs[0xd680]=ret(0); t0=time.time(); k=0; seen=set()
while time.time()-t0<40:
    k+=1; o=R.random()
    if c.rd(ST)!=2 : screen(m,2); tk(m,1)
    if c.rd(B+2,1)!=1: tap(m,400,290); tap(m,320,420); tk(m,1)
    if o<.15: m.call(0xc258,2,R.choice((1,2)))
    elif o<.35:
        x,y=R.randrange(800),R.randrange(288,470); touch(m,x,y,1)
        for _ in range(5): x=max(0,min(799,x+R.randrange(-60,60))); touch(m,x,y,1); tk(m,1)
        touch(m,x,y,0)
    else: tap(m,R.randrange(800),R.randrange(480 if o<.5 else 288))
    tk(m,1); p=params(m); seen.add(p[:2])
    b,md,on,pg,v=p; assert b<9 and md<c.rd(0x20005514+2*b,2),p
    n=len(v); assert c.rd(B+2,1)!=1 or pg<=max(0,(n-1)//3),(p,st(m),c.rd(B+14,1))
    h=[b2 for b2 in range(3) if c.rd(0x20008a0e+2*b2,2)>=0x37]; assert len(h)<2,(p,h)
print('semente',s,'acoes',k,'modelos vistos',len(seen),'ok')
