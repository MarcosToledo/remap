import sys
from base import *
from PIL import ImageChops
NAMES=['BIG','BASS','STOMP TWO','GRUNGE','800 L.E.A.D','5150','5150','EMPTY','STOMP','EMPTY 2','CLEAN BASS','LONGER NAME 1','NO NAME','BIG BASS']
def new_machine(P,vis=['EMPTY','EMPTY 2']):
    m=start(P,0); c=m.c; screen(m,1); tick(m,1,1)
    c.u.mem_write(0x81000000,b''.join(n.encode().ljust(18)+b'\0' for n in vis))
    c.stubs[0x800b08b4]=lambda c:(c.wr(c.r[1],3),c.r.__setitem__(0,0x81000000+19*c.r[0]))
    for i in range(14): c.wr(0x800b0c44+i,i,1)
    c.wr(0x800b0c40,14); c.wr(0x800b0c39,0,1); c.stubs[0x800b0166]=lambda c:None
    c.wr(0x800af4bc,158,2); c._sync(); return m
def scene(m,name='STOMP',num=8,uns=0,flash=0,lock=0,fs=(1,1),tg={},on=(1,2,3),z=0,vol=158,bpm=150,mode=None,order=None):
    c=m.c; text(m,NAME_AT,name.ljust(18)); c.stubs[0x13990]=lambda c:c.r.__setitem__(0,num)
    c.wr(0x800aed83,uns,1); c.wr(0x800aed82,flash,1); c.wr(0x800aed81,lock,1)
    c.wr(0x2000a0bc,fs[0]); c.wr(0x2000a0c0,fs[1]); c.wr(0x800af4bc,vol,2); c.wr(TEMPO,(60000//bpm) if bpm else 0,2)
    for n in range(9): c.wr(0x20008bda+2*n,tg.get(n,0),2); c.wr(0x20008b8e+n,int(n in on),1); c.wr(0x200089f6+2*n,(order or range(9))[n],2)
    c.wr(0x800aed84,int(z>0),1); c.wr(0x800aed85,z,1)
    if mode is not None: c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,mode)
    m.call(0x3298c,c.rd(0x200053a0)); m.call(0x10074); return m.img().crop((0,0,800,480))
T={1:1,7:2,8:2}
SCENES=[dict(tg=T,on=(1,2,3)),dict(fs=(0,0),on=(0,1,2,3,4)),dict(tg=T,uns=1,flash=1,name='800 L.E.A.D',vol=255,num=60),
 dict(tg={0:3,1:3,2:2},name='LONGER NAME 1',on=(0,1),vol=0,bpm=0,num=3),dict(lock=1,tg=T),dict(tg=T,mode=0),dict(tg=T,mode=1,order=(8,7,6,5,4,3,2,1,0),name='WWWWWWWWWWWWWWWWWW'),dict(fs=(0,1),tg=T,name='gravy Jpq|_@')]
def sheet(ims,out,col=2):
    W=Image.new('RGB',(col*810,(len(ims)+col-1)//col*490),'#f0f')
    for i,a in enumerate(ims): W.paste(a,(i%col*810,i//col*490))
    W.save(out)
if __name__=='__main__':
    P,O=sys.argv[1:3]; m=new_machine(P); ims=[]
    for k in SCENES:
        if 'mode' not in k: m.c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,2)
        ims.append(scene(m,**k))
    sheet(ims,f'/root/work/out/{O}_cenas.png')
    m.c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,2)
    if O!='v96':
        ims=[scene(m,tg=T,on=(1,2,3),z=z) for z in (1,14,2,3,7,0x11,0x16,4,5)]+[scene(m,fs=(0,0),z=4)]
        sheet(ims,f'/root/work/out/{O}_toque.png')
