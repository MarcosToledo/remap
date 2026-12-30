"""Quick controls: values, limits, special types, preset change midway, lock, leaving and returning. The screen stays clean."""
import json,random
from scenes import *
B='../out/M8.bin'; QK=json.load(open(B+'.sym'))['quick']&~1
def clean(m):
    a=m.img().copy(); m.call(0x3298c,m.c.rd(0x200053a0)); m.call(0x10074); return ImageChops.difference(a,m.img()).getbbox()
def new_test(q=((1,0,0),(2,0,0),(2,0,1)),**k):
    m=new_machine(B); m.c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,2); scene(m,tg=T,**k); tk(m,1); quick(m,q); return m
def quick(m,q):
    for i,(a,b,d) in enumerate(q):
        for o,v in ((0x4f6,a),(0x4fc,b),(0x502,d)): m.c.wr(0x20008700+o+2*i,v,2)
def open_quick(m):
    touch(m,400,180,1); m.t+=600; m.c.wr(0x20008ca4,m.t); tk(m,1); touch(m,400,180,0); tk(m,1); assert m.c.rd(QK,1)==1
def v(m,a,b): return m.c.rd(PARAMS+30*a+2*b,2)
def drag(m,i,x0,x1,n=4):
    b=24+254*i
    for k in range(n+1): touch(m,b+x0+(x1-x0)*k//n,400,1); tk(m,1)
    touch(m,b+x1,400,0); tk(m,1)
p=sys.argv[1]
if p=='0':
    m=new_test(); open_quick(m); drag(m,0,60,-40 if 0 else 0); print('min',v(m,1,0)); drag(m,0,60,243); print('max',v(m,1,0)); drag(m,1,40,122); print('meio',v(m,2,0))
    a=v(m,2,1)
    for x in (30,30,200): touch(m,532+x,400,1); tk(m,1); touch(m,532+x,400,0); tk(m,1)
    print('toques -2 +1:',a,v(m,2,1)); drag(m,0,60,243); touch(m,24+200,400,1); touch(m,24+200,400,0); tk(m,1); print('+1 no maximo',v(m,1,0),'limpo',clean(m))
    touch(m,600,115,1); tk(m,1); print('close apertado',clean(m)); touch(m,600,115,0); tk(m,1); print('fechou',m.c.rd(QK,1)==0,clean(m),m.c.rd(ST))
    touch(m,600,115,1); m.t+=700; m.c.wr(0x20008ca4,m.t); tk(m,1); print('segurar EDIT nao abre',m.c.rd(QK,1)==0); touch(m,600,115,0); tk(m,1); print('e solta abre EDIT',m.c.rd(ST))
    m=new_test(); touch(m,400,180,1); m.t+=300; m.c.wr(0x20008ca4,m.t); tk(m,1); print('barra',clean(m)); touch(m,400,180,0); tk(m,1); print('toque curto abre',m.c.rd(ST))
if p=='1':
    m=new_test(((12,0,0),(13,0,0),(255,0,0))); L=[]; m.c.stubs[0x28ab8]=lambda c:(L.append(c.r[0]),c.wr(TEMPO,c.r[0],2),c.r.__setitem__(0,0)); open_quick(m); a=m.img().copy()
    drag(m,0,60,122); drag(m,1,60,122); drag(m,2,60,122); touch(m,560,400,1); tk(m,1); touch(m,560,400,0); tk(m,1); print('nivel',m.c.rd(0x200089f4,2),'ms',L[-1],'limpo',clean(m)); b=m.img().copy()
    quick(m,((1,3,2),(2,9,1),(8,0,2))); tk(m,2); print('modelo guardado diferente do atual',[m.c.rd(0x20008700+o+2*i,2) for o in (0x4f6,0x4fc,0x502) for i in range(3)],clean(m)); c1=m.img().copy()
    quick(m,((5,0,3),(3,0,0),(7,0,1))); tk(m,2); print('eq',clean(m)); sheet([a,b,c1,m.img()],'../out/qk1.png')
if p=='2':
    m=new_test(); open_quick(m); n=[8]; m.c.stubs[0x13990]=lambda c:c.r.__setitem__(0,n[0])
    touch(m,100,400,1); tk(m,1); touch(m,160,400,1); tk(m,1); g=v(m,1,0); n[0]=3; m.c.wr(PARAMS+30,20,2); tk(m,1); touch(m,220,400,1); tk(m,1); touch(m,220,400,0); tk(m,2); print('preset trocou no arraste: valor do novo fica',v(m,1,0),clean(m))
    print('prox aberto',end=' '); L=[]; m.c.stubs[0x800a39f0]=lambda c:L.append(c.r[0]); touch(m,740,150,1); tk(m,1); touch(m,740,150,0); tk(m,1); print(L,m.c.rd(QK,1),clean(m))
    touch(m,715,40,1); tk(m,1); touch(m,715,40,0); tk(m,1); print('menu',m.c.rd(0x800aed80,1),clean(m)); touch(m,60,40,1); tk(m,1); touch(m,60,40,0); tk(m,1); print('volta fechado',m.c.rd(QK,1),clean(m))
    open_quick(m); m.c.wr(0x800aed81,1,1); tk(m,1); print('trava fecha',m.c.rd(QK,1),clean(m)); touch(m,400,180,1); m.t+=900; m.c.wr(0x20008ca4,m.t); tk(m,1); touch(m,400,180,0); tk(m,1); print('travado nao abre',m.c.rd(QK,1),m.c.rd(ST)); m.c.wr(0x800aed81,0,1); tk(m,1)
    open_quick(m); m.c.wr(0x20008c46,200,2); tk(m,1); m.t+=60; m.c.wr(0x20008ca4,m.t); tk(m,3); print('volume girando',clean(m))
if p=='3':
    random.seed(int(sys.argv[2])); m=new_test(); open_quick(m); c=m.c; bad=0
    c.stubs[0x28ab8]=lambda c:(c.wr(TEMPO,c.r[0],2),c.r.__setitem__(0,0))
    for k in range(45):
        x,y=random.randrange(800),random.choice((random.randrange(230,480),random.randrange(86,230)))
        if y<86 or x>540 and y<146: continue
        for _ in range(random.randrange(1,5)): touch(m,x,y,1); tk(m,1); x=max(0,min(799,x+random.randrange(-60,60)))
        touch(m,x,y,0); tk(m,1)
        if c.rd(ST)!=1: print('saiu',x,y,c.rd(ST)); screen(m,1); tk(m,1)
        if not c.rd(QK,1): open_quick(m)
        for a,b in ((1,0),(2,0),(2,1)): assert v(m,a,b)<=100
        if k%5==0 and clean(m): bad+=1
    print('sorteio',sys.argv[2],'pinturas erradas',bad)
