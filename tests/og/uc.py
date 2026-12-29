"""Fast emulator (Unicorn) with the same interface as the v0.1 emulator."""
import sys,struct,time
sys.dont_write_bytecode=True
sys.path[:0]=['/root/work/og','/root/work/tools']
import config, lib, dtcm
from unicorn import *
from unicorn.arm_const import *
from PIL import Image
import numpy as np
RN=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC]
VRAM=0x81d00000; RET=0x00200000
class Regs:
    def __init__(s,u): s.u=u
    def __getitem__(s,i): return s.u.reg_read(RN[i])
    def __setitem__(s,i,v): s.u.reg_write(RN[i],v&0xffffffff)
class CPU:
    def __init__(s,path):
        lib.fw['x']=open(path,'rb').read(); lib.ROM['x'],lib.RAM['x']=lib.parts('x')
        s.tag='x'; u=s.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.ctl_set_cpu_model(UC_CPU_ARM_MAX)
        u.mem_map(0,0x100000); u.mem_map(RET,0x1000); u.mem_map(0x20000000,0x100000); u.mem_map(0x20200000,0x100000); u.mem_map(0x80000000,0x2800000); u.mem_map(0x40000000,0x2000000); u.mem_map(0xe0000000,0x100000)
        u.mem_write(0,lib.ROM['x']); u.mem_write(0x80000000,lib.RAM['x'])
        u.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20); u.reg_write(UC_ARM_REG_FPEXC,1<<30)   # The M7 has double precision; Unicorn's M7 model does not
        u.mem_write(0xe000ed88,b'\xff\xff\xff\xff')
        for d,b in dtcm.tables('x'): u.mem_write(d,bytes(b))
        s.r=Regs(u); s.stubs={}; s.h={}
    def rd(s,a,n=4): return int.from_bytes(s.u.mem_read(a&0xffffffff,n),'little')
    def wr(s,a,v,n=4): s.u.mem_write(a&0xffffffff,(v&((1<<8*n)-1)).to_bytes(n,'little'))
    def _sync(s):
        if any(a not in s.h for a in s.stubs): s.u.ctl_flush_tb()
        for a in s.stubs:
            if a not in s.h:
                def f(u,ad,sz,_,a=a):
                    s.stubs[a](s); u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR)|1)
                s.h[a]=s.u.hook_add(UC_HOOK_CODE,f,begin=a,end=a)
    def call(s,addr,*args,sp=0x2002F000,limit=0,**k):
        s._sync()
        for i,v in enumerate(args[:4]): s.r[i]=v
        for i,v in enumerate(args[4:]): s.wr(sp+4*i,v)
        s.r[13]=sp; s.r[14]=RET|1
        s.u.emu_start(addr|1,RET,timeout=120*UC_SECOND_SCALE if False else 0,count=limit*0)
        return s.r[0]
class Machine:
    def __init__(m,path):
        c=m.c=CPU(path); m.shown=[]; m.flash={}; m.reads=[]; m.n=0
        c.stubs[0x19370]=lambda c:(m.shown.append(c.rd(c.r[2])) if c.r[1]==0xe else None, c.r.__setitem__(0,0))
        def fr(c):
            off,size,dst=c.r[0],c.r[1],c.r[2]
            c.u.mem_write(dst,bytes(m.flash.get(off+i,0xff) for i in range(min(size,0x20000)))); c.r[0]=0
        c.stubs[0x204a0]=fr; c.stubs[0x17db4]=lambda c:None
    def call(m,addr,*a,limit=0,name=''):
        try: return m.c.call(addr,*a)
        except UcError as e:
            print('PAROU',name or hex(addr),e,'pc',hex(m.c.r[15]),'lr',hex(m.c.r[14]),[hex(m.c.r[i]) for i in range(8)]); raise
    def img(m,buf=None):
        if buf is None: buf=m.shown[-1] if m.shown else 0
        v=np.frombuffer(bytes(m.c.u.mem_read(VRAM+buf*0xBB800,768000)),'<u2').reshape(800,480).astype(np.uint32)
        r,g,b=v>>11,(v>>5)&63,v&31
        a=np.stack([(r*527+23)>>6,(g*259+33)>>6,(b*527+23)>>6],-1).astype(np.uint8)
        return Image.fromarray(a).rotate(90,expand=True)
import types
scr=types.ModuleType('scr')
scr.Machine=Machine; scr.VRAM=VRAM
import subprocess
scr.subprocess=subprocess; scr.sys=sys; scr.struct=struct; scr.time=time
sys.modules['scr']=scr
