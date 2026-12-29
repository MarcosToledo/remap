from q1 import *
from unicorn import UC_HOOK_CODE
def conta(P):
    m=Q(P); n=[0]; m.c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); m.c.u.ctl_flush_tb(); r={}
    def me(k,f): n[0]=0; f(); r[k]=n[0]
    full=lambda:(m.call(0x3298c,m.c.rd(0x800a4a84)),m.call(0x10074))
    me('tela fechada',full); me('tick parado',lambda:ps(m,1))
    if 'OG4' in P:
        abre_q(m); me('tela aberta',full); ps(m,3); me('tick aberto parado',lambda:ps(m,1)); touch(m,60,372,1); ps(m); touch(m,90,372,1); ps(m,2)
        me('um passo do arrasto',lambda:(touch(m,140,372,1),ps(m,1)))
    return r
for P in ('../out/OG3.bin','../out/OG4.bin'): print(P,conta(P))
