from effect import *
from unicorn import UC_HOOK_MEM_WRITE
import struct
for P in (A,B):
    j=J(P); c=j.c; f=lambda k: print(P[-8:],k,struct.unpack('<4h',bytes(c.u.mem_read(0x2000549e,8))))
    if P==A: c.u.hook_add(UC_HOOK_MEM_WRITE,lambda u,t,ad,sz,v,_: print('w',hex(ad),v,hex(c.r[15]),hex(c.r[14])),begin=0x2000549e,end=0x200054a5)
    scene(j.m,tg=T); screen(j.m,2); safe_tick(j.m); f('cadeia'); j.tp(*block_xy(1)); j.tp(320,420); f('ajuste'); j.tp(84,40); f('de volta'); j.tp(320,420); f('ajuste')
