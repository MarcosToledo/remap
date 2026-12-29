"""Recorte ao acaso: caminho rapido e caminho de reserva (rotina original) pintam os mesmos pontos."""
import random
from mp import *
from unicorn import UC_HOOK_CODE
def roda(P):
    m=nova(P); c=m.c; n=[0]; modo(m,1); R=random.Random(5)
    def f(u,a,s,_):
        n[0]+=1; g=c.rd(0x200083e8); x0,y0,w,h=[c.r[i] for i in range(4)]
        x0-=(x0>>31)<<32; y0-=(y0>>31)<<32
        l=R.randint(max(0,x0-5),min(799,x0+w)); t=R.randint(max(0,y0-5),min(479,y0+h)); r=R.randint(l,min(799,x0+w+5)); b=R.randint(t,min(479,y0+h+5))
        c.u.mem_write(g+8,struct.pack('<4h',l,t,r,b))
    for a in (0x8022f050,0x8022f050+28): fn=c.rd(a)&~1; c.u.hook_add(UC_HOOK_CODE,f,begin=fn,end=fn)
    c.u.ctl_flush_tb(); I=[]
    for md in (1,2,0): I.append(modo(m,md,z=9 if md==1 else 0x24 if md else 4))
    return n[0],I
a,b=roda('../out/M7.bin'),roda('../out/M7f.bin'); print('recorte: pecas',a[0],b[0],[ImageChops.difference(p,q).getbbox() for p,q in zip(a[1],b[1])]); a[1][0].save('../out/clip.png')
