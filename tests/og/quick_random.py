"""Random actions on the play screen. A: V3 and V4 with the controls closed advance equally. B: with them open, the footswitch acts as
when closed, only the three parameters change with the finger, and painting by parts matches a full paint."""
from quick import *
import random,time
from PIL import ImageChops
R=random.Random(int(sys.argv[1])); mode=sys.argv[2]
def key_event(m,i,p):
    c=m.c; c.wr(0x20008ca4,m.t); m.t+=30; c.wr(MSG,0); c.wr(MSG+4,0,2); c.wr(MSG+6,i>>4 if p else (4 if i&16 else 0),1); c.wr(MSG+7,0x40|(i&15),1); m.call(c.rd(0x800000cc+4*c.rd(ST))&~1,MSG); m.call(0x10074)
def mem(m,with_params=True):
    c=m.c; g=lambda a,n:bytes(c.u.mem_read(a,n)); return [c.rd(ST),c.rd(0x800aed80,1),c.rd(0x800aed81,1),g(0x200089f6,42),g(0x20008b8e,9),g(0x20008bda,18),g(0x20008bf6,18),c.rd(TEMPO,2),c.rd(0x200089f4,2)]+([g(0x20008a26,270)] if with_params else [])
def check_paint(m,k):
    if m.c.rd(ST)!=1: return
    a=m.img(); m.call(0x3298c,m.c.rd(0x800a4a84)); m.call(0x10074); z=ImageChops.difference(a,m.img()).getbbox()
    if z: E.append((k,z)); a.save('/tmp/qa.png'); m.img().save('/tmp/qb.png')
E=[]; n=0; t0=time.time(); diffs=0
if mode=='teclas':                                         # Which keys do something
    for i in [e<<4|k for e in (1,2,3,4) for k in range(4)]:
        m=Q(); a=mem(m); 
        try: key_event(m,i,1); ps(m,1); key_event(m,i,0); ps(m,3)
        except Exception as e: print(i,'erro',e); continue
        b=mem(m); print(i,[j for j,(u,v) in enumerate(zip(a,b)) if u!=v],b[4].hex())
    sys.exit()
A=Q('../out/OG3.bin' if mode=='A' else P); Bm=Q(P)
if mode=='B': open_quick(Bm)
V=0x81f10000
while time.time()-t0<45:
    n+=1; o=R.random(); k=None
    if o<.25:
        i=R.choice([18,19,-1,-2,16,17] if mode=='B' else [18,19,18,19,16,17]); k=('tecla',i)
        if i<0:
            for m in (A,Bm): m.call({-1:0xd1e2,-2:0xd240}[i]); ps(m,3)
            check_paint(Bm,(n,k)); i=18
        for m in (A,Bm): key_event(m,i,1); ps(m,R.choice((1,)) ); key_event(m,i,0); ps(m,2)
    elif mode=='A':
        x,y,x2,y2=[R.randrange(800),R.randrange(480),R.randrange(800),R.randrange(480)]; dr=R.random()<.3; k=(x,y,dr,x2,y2)
        for m in (A,Bm):
            touch(m,x,y,1); ps(m)
            if dr:
                for j in range(1,5): touch(m,x+(x2-x)*j//4,y+(y2-y)*j//4,1); ps(m)
            touch(m,x2 if dr else x,y2 if dr else y,0); ps(m,3)
    else:
        x,y,x2,y2=R.randrange(800),R.randrange(212,480),R.randrange(800),R.randrange(480); dr=R.random()<.5; k=(x,y,dr,x2,y2); m=Bm
        touch(m,x,y,1); ps(m); check_paint(m,(n,'d',k))
        if dr:
            for j in range(1,5): touch(m,x+(x2-x)*j//4,y+(y2-y)*j//4,1); ps(m)
            check_paint(m,(n,'a',k))
        touch(m,x2 if dr else x,y2 if dr else y,0); ps(m,2)
        if m.c.rd(ST)!=1: assert m.c.rd(ST)==7,k; ps(m,6); tap(m,80,40); ps(m,4); tap(A,710,40); ps(A,1); tap(A,600,155); ps(A,6); tap(A,80,40); ps(A,4)
        check_paint(m,(n,'s',k))
        if m.img().getpixel((60,470))==(0,0,0) or y>=404: 
            im=m.img().crop((0,212,800,480))
            if ('CLOSE' if x<270 and y>=404 and (not dr or (x2<270 and y2>=404)) else ''): open_quick(m)
    if mode=='A':
        a,b=mem(A),mem(Bm)
        if a!=b: diffs+=1; print('DIFERE',n,k,[j for j,(u,v) in enumerate(zip(a,b)) if u!=v]); break
        if a[0]!=1 or a[1]: A,Bm=Q('../out/OG3.bin'),Q(P)
    else:
        a,b=mem(A,False),mem(Bm,False)
        if a!=b: diffs+=1; print('DIFERE',n,k,[(j,u,v) for j,(u,v) in enumerate(zip(a,b)) if u!=v]); break
print('modo',mode,'acoes',n,'diferencas',diffs,'pintura',len(E),E[:3])
if mode=='B':
    g=lambda m:bytes(m.c.u.mem_read(0x20008a26,270)); d=[(i//30,i%30//2) for i in range(0,270,2) if g(A)[i:i+2]!=g(Bm)[i:i+2]]; print('parametros que mudaram',d,vals(Bm))
