# Quick controls: opens by holding the name, drags, taps, CLOSE, CHOOSE
from effect import *
P='../out/OG5.bin'
def Q(P=P,**k):
    m=new_machine(P); c=m.c; scene(m,tg=T,on=(1,2,3,7),**k); c.stubs[0x800b0166]=lambda c:None
    c.stubs[0x28ab8]=lambda c:(c.wr(0x20008bf2,c.r[0],2),c.r.__setitem__(0,0)); return m
def ps(m,n=1,dt=30):
    for _ in range(n): m.t+=dt; m.c.wr(0x20008ca4,m.t); tk(m,1)
def open_quick(m,x=400,y=165):
    m.c.wr(0x20008ca4,m.t); touch(m,x,y,1,0); ps(m,25); touch(m,x,y,0); ps(m,2)
def vals(m):
    c=m.c; o=[]
    for i in range(3):
        a=0x81f00000; m.call(0x13ed4,i,a,a+4,a+8); b,p=c.rd(a,2),c.rd(a+8,2); o.append(c.rd(0x20008a26+30*b+2*p,2) if b<9 else -1)
    return o
if __name__=='__main__':
    ims=[]; m=Q(); c=m.c; ims.append(rest(m)); open_quick(m); ims.append(rest(m)); print('aberto',c.rd(ST),vals(m))
    def drag(x,y,x2):
        touch(m,x,y,1); ps(m)
        for k in range(1,6): touch(m,x+(x2-x)*k//5,y,1); ps(m)
        touch(m,x2,y,0); ps(m,2)
    drag(100,372,20); print('arrasta 1 p/ 0',vals(m)); drag(300,300,519); print('arrasta 2 p/ 100',vals(m)); tap(m,600,300); ps(m,2); print('toque -1 no 3',vals(m)); tap(m,750,300); tap(m,750,300); ps(m,2); print('toques +2 no 3',vals(m)); ims.append(rest(m))
    print('nao salvo',c.rd(0x800aed83,1))
    touch(m,100,440,1); ps(m); ims.append(rest(m)); touch(m,100,440,0); ps(m,2); ims.append(rest(m))
    open_quick(m); touch(m,660,440,1); ps(m); touch(m,660,440,0); ps(m,6); print('CHOOSE',c.rd(ST)); ims.append(rest(m))
    tap(m,80,40); ps(m,5); print('volta',c.rd(ST)); ims.append(rest(m))
    open_quick(m); print('fecha segurando'); 
    tap(m,400,165); ps(m,3); print('toque curto no nome',c.rd(ST))
    sheet(ims,'q1.png',2)
