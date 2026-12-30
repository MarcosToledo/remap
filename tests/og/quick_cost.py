from quick import *
from unicorn import UC_HOOK_CODE
def count(P):
    m=Q(P); n=[0]; m.c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); m.c.u.ctl_flush_tb(); r={}
    def measure(k,f): n[0]=0; f(); r[k]=n[0]
    full=lambda:(m.call(0x3298c,m.c.rd(0x800a4a84)),m.call(0x10074))
    measure('tela fechada',full); measure('tick parado',lambda:ps(m,1))
    if 'OG5' in P:
        open_quick(m); measure('tela aberta',full); ps(m,3); measure('tick aberto parado',lambda:ps(m,1)); touch(m,60,372,1); ps(m); touch(m,90,372,1); ps(m,2)
        measure('um passo do arrasto',lambda:(touch(m,140,372,1),ps(m,1)))
    return r
for P in ('../out/OG3.bin','../out/OG5.bin'): print(P,count(P))
