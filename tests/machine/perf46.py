import sys; sys.argv=['x','nada']
exec(open('ajt6.py').read().split('exec(compile')[0])
exec(compile(src.split("if __name__=='__main__':")[0],'a','exec'))
from unicorn import UC_HOOK_CODE
for P in (B,):
    j=J(P); j.ini(1); c,m=j.c,j.m; n=[0]; c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); c.u.ctl_flush_tb()
    def med(k,f): n[0]=0; f(); print(P[-8:],k,'%.2f M'%(n[0]/1e6),flush=True)
    d=c.rd(0x20005480)
    def tudo():
        m.call(0x3298c,d); [m.call(0x3298c,m.call(0x322c0,d,0x821+i)) for i in range(3)]; m.call(0x10074)
    med('tela inteira',tudo); x0,y=(103,440) if P==A else (56,410)
    for q in range(5): j.t(x0+40+12*q,y,1); m.call(0x10074)
    med('arrasto por passo',lambda:(j.t(x0+110,y,1),per(m),m.call(0x10074))); j.t(x0+110,y,0); per(m); m.call(0x10074); per(m); m.call(0x10074); med('parada, por volta',lambda:(per(m),m.call(0x10074)))
    if P==B:
        j.t(470,195,1); med('soltar e abrir lista',lambda:(j.t(470,195,0),per(m),m.call(0x10074))); per(m); m.call(0x10074)
