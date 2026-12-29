from base import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
A,Z=0x8022eb75,0x802865e0
import collections
hits=collections.Counter(); cur=['boot']
def h(u,acc,a,s,v,_): hits[(cur[0],acc,hex(u.reg_read(UC_ARM_REG_PC)))]+=1
import emulator
orig=emulator.CPU.__init__
def init(s,p): orig(s,p); s.u.hook_add(UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ,h,begin=A,end=Z)
emulator.CPU.__init__=init
skin,st=int(sys.argv[1]),int(sys.argv[2])
m=start(config.BUILT,skin); cur[0]=f'skin{skin} tela{st}'
screen(m,1); tick(m,1,1)
if st!=1: screen(m,st)
tick(m,st,2); print(cur[0],'desenhada',flush=True)
for x,y in ((60,120),(400,150),(700,120),(100,250),(400,250),(700,250),(100,420),(400,420),(700,420)):
    if m.c.rd(ST)!=st: screen(m,st)
    touch(m,x,y,1); tk(m,1); touch(m,x,y,0); tk(m,1)
print(cur[0],'acessos',dict(hits),flush=True)
