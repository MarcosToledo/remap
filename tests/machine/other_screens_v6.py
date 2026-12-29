"""Screens not redrawn yet: pixel for pixel the same as v0.9.6."""
from scenes import *
import os,signal,hashlib
R={}
for P in ('../fw/Ampero_Mini_custom_v0.9.6.bin','../out/M6.bin'):
    m=new_machine(P); scene(m,tg=T)
    for st in (2,3,5,6,7,8,9,10,13):
        r,w=os.pipe()
        if not os.fork():
            signal.alarm(25); screen(m,st)
            try: tk(m,1)
            except Exception: pass
            os.write(w,hashlib.sha256(m.img().tobytes()).digest()); os._exit(0)
        os.close(w); R[P,st]=os.read(r,99); os.wait()
a,b=[[R[p,s] for s in (2,3,5,6,7,8,9,10,13)] for p in sorted({k[0] for k in R})]
print('iguais',[bool(x) and x==y for x,y in zip(a,b)])
