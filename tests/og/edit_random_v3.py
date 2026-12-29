"""EDIT: the same random taps on two builds (outside VOL) must give the same result, and painting by parts must match a full paint."""
from effect import *
import random,time
def step(m,n=1):
    for _ in range(n): m.t+=30; m.c.wr(0x20008ca4,m.t); tk(m,1)
def new_test(P):
    m=open_screen(P); c=m.c; c.stubs[0x28ab8]=lambda c:(c.wr(0x20008bf2,c.r[0],2),c.r.__setitem__(0,0)); c.stubs[0xd680]=ret(0); return m
def mem(m): c=m.c; return (c.rd(ST),c.rd(B+2,1),c.rd(B+3,1),c.rd(B+6,1),bytes(c.u.mem_read(0x200089f6,42)).hex(),bytes(c.u.mem_read(0x20008a26,270)).hex(),bytes(c.u.mem_read(0x20008b8e,9)).hex(),bytes(c.u.mem_read(0x20008bda,18)).hex())
def check_paint(m,k):
    c=m.c
    if c.rd(ST)!=2 or c.rd(B+2,1)>1: return
    a=m.img(); d=c.rd(0x2000547c if not c.rd(B+2,1) else 0x20005480); m.call(0x32992,d); f=c.rd(0x800affc4)
    if not c.rd(B+2,1) and f: m.call(0x3298c,f)
    m.call(0x10074); z=ImageChops.difference(a,m.img()).getbbox()
    if z: D.append((k,z)); a.save('/tmp/pa.png'); m.img().save('/tmp/pb.png')
D=[]
if __name__=='__main__':
    s=int(sys.argv[1]); R=random.Random(s); a,b=new_test('../out/OG2.bin'),new_test('../out/OG3.bin'); t0=time.time(); n=0; diffs=0
    while time.time()-t0<45:
        n+=1; left=0; x,y=R.randrange(800),R.randrange(82,480); hold=R.random()<.3; dr=R.random()<.35; x2,y2=R.randrange(800),R.randrange(82,480)
        if x>=622 and 226<=y<356: continue
        for m in (a,b):
            if m.c.rd(ST)==2 and m.c.rd(B+2,1)==1: step(m,3); tap(m,80,40); step(m,3)
            if m.c.rd(ST)!=2 or m.c.rd(B+2,1): left=1
            touch(m,x,y,1); step(m)
            if hold: step(m,30)
            if dr:
                for k in range(1,6): touch(m,x+(x2-x)*k//5,y+(y2-y)*k//5,1); step(m)
            X,Y=(x2,y2) if dr else (x,y); touch(m,X,Y,0); step(m,4)
        if left:
            assert mem(a)==mem(b); a,b=new_test('../out/OG2.bin'),new_test('../out/OG3.bin'); continue
        if mem(a)!=mem(b): diffs+=1; print('DIFERE',n,(x,y,hold,dr,x2,y2),[ (i,u,v) for i,(u,v) in enumerate(zip(mem(a),mem(b))) if u!=v][:3]); break
        check_paint(b,(n,x,y,hold,dr,x2,y2))
    print('semente',s,'acoes',n,'diferencas',diffs,'pintura',D[:3])
