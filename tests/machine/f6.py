"""Screenshots of V6:  python3 f6.py  -> ../out/f6.png"""
import sys
from me import *
B='/root/work/out/M6.bin'; m=nova(B); c=m.c; c.stubs[0xd680]=lambda c:None; ims=[]
def ph(): m.call(0x10074); per(m); m.call(0x10074); ims.append(m.img().crop((0,0,800,480)))
def dn(x,y): touch(m,x,y,1); per(m)
def tp(x,y): dn(x,y); touch(m,x,y,0); per(m); m.t+=900; c.wr(0x20008ca4,m.t); m.call(0x10074); per(m)
cena(m,tg=T); screen(m,2); per(m); ph()
tp(554,270); ph()                                  # DLY
dn(247,140)
for q in range(1,8): touch(m,247+40*q,140+15*q,1); per(m)
ph(); touch(m,527,245,0); per(m); m.t+=900; c.wr(0x20008ca4,m.t); ph()
dn(80,410); ph(); touch(m,80,410,0); per(m); 
tp(400,410); ph()
dn(340,430)
for q in range(1,6): touch(m,340+6*q,430,1); per(m)
ph(); touch(m,370,430,0); per(m)
tp(450,195); ph(); tp(88,40); tp(88,40); ph(); tp(706,270); ph()
if __name__=='__main__': folha(ims,'../out/f6.png')
