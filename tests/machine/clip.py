"""Clipping: the new routine and the original must paint the same pixels for any visible area."""
import random
from scenes import *
from unicorn import UC_HOOK_CODE
def run(orig):
    m=new_machine('../out/M1.bin'); scene(m,tg=T); c=m.c; R=random.Random(5); fn=c.rd(0x8022f050)&~1; n=[0]
    def f(u,a,s,_):
        n[0]+=1; g=c.rd(0x200083e8); x0,y0,w,h=[c.r[i] for i in range(4)]
        x0-=(x0>>31)<<32; y0-=(y0>>31)<<32
        l=R.randint(max(0,x0-5),min(799,x0+w)); t=R.randint(max(0,y0-5),min(479,y0+h)); r=R.randint(l,min(799,x0+w+5)); b=R.randint(t,min(479,y0+h+5))
        c.u.mem_write(g+8,struct.pack('<4h',l,t,r,b))
        if orig: c.r[15]=0x389d8|1
    c.u.hook_add(UC_HOOK_CODE,f,begin=fn,end=fn); c.u.ctl_flush_tb()
    I=[]
    for k in range(4): m.call(0x3298c,c.rd(0x200053a0)); m.call(0x10074); I.append(m.img())
    return n[0],I
a,b=run(0),run(1); print('recorte: pecas',a[0],b[0],'diferencas',[ImageChops.difference(p,q).getbbox() for p,q in zip(a[1],b[1])]); a[1][3].save('../out/clip.png')
