from effect import *
from scenes import sheet
ims=[]
def go(b,md,vals=None,on=1):
    m=open_screen('../out/OG1.bin'); c=m.c; n=m.call(0x164f0,b,md)&0xff
    c.wr(0x20008a0e+2*b,md,2); c.wr(0x20008b8e+b,on,1)
    for i in range(n): lo=m.call(0x141d0,b,md,i)&0xffff; hi=m.call(0x14300,b,md,i)&0xffff; c.wr(0x20008a26+30*b+2*i,(lo+hi*(i+1)//(n+1)) if vals is None else vals[i],2)
    pos=[(94,150),(247,150),(400,150),(553,150),(706,150),(94,290),(247,290),(400,290),(553,290)][b]
    tap(m,*pos); tap(m,320,420); tk(m,5); return m,n
for b,md in ((5,0),(5,1),(3,0),(4,0),(2,0)):
    m,n=go(b,md); print(b,md,n,st(m),params(m)); ims.append(rest(m))
    for p in range((n+2)//3-1): tap(m,756,324); tk(m,2); ims.append(rest(m)); print(' pag',params(m)[3])
sheet(ims,'a10.png',4)
from PIL import Image; a=Image.open('a10.png'); a.resize((a.width*6//10,a.height*6//10)).save('a10s.png')
# Longest name and all value texts
m=open_screen('../out/OG1.bin'); c=m.c
def s(p): return bytes(c.u.mem_read(p,40)).split(b'\0')[0].decode('latin1') if p else ''
import collections
names=set(); vals=collections.defaultdict(set); P=set()
for b in range(9):
    for md in range(c.rd(0x20005514+2*b,2)):
        names.add((b,s(m.call(0x13470,b,md)))); n=m.call(0x164f0,b,md)&0xff
        for i in range(n):
            nm=s(m.call(0x14fa0,b,md,i)); P.add(nm); lo=m.call(0x141d0,b,md,i)&0xffff; hi=m.call(0x14300,b,md,i)&0xffff
            for v in {lo,hi,(lo+hi)//2,lo+1} | (set(range(lo,hi+1)) if hi-lo<40 else set()): vals[nm].add(s(m.call(0x150f4,b,md,i,v)))
from PIL import ImageFont
F=lambda w,cap:ImageFont.truetype(f'/root/work/../../fonts/Jost-{w}.ttf',cap/.7)
f=F(600,47); print(len(names),sorted(names,key=lambda x:-f.getlength(x[1]))[:10],[round(f.getlength(x[1])) for x in sorted(names,key=lambda x:-f.getlength(x[1]))[:10]])
g=F(500,17.8); print([(p,round(g.getlength(p.upper()))) for p in sorted(P,key=lambda p:-g.getlength(p.upper()))[:8]])
U={v for x in vals.values() for v in x}; print(sorted((round(f.getlength(v)),v) for v in U)[-25:]); print(sorted({v for v in U if not v.replace('-','').isdigit()})[:150])
