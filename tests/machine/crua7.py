"""toques e arrastos crus ao acaso na tela de ajuste e na lista de modelos da nova: nada trava, e a tela sempre bate com a pintura inteira"""
import sys; _v=sys.argv; sys.argv=['x','nada']
import me7
src=open('ajt7.py').read().split('exec(compile')[0]; exec(src); src=src and globals()['src']
exec(compile(src.split("if __name__=='__main__':")[0],'a','exec')); sys.argv=_v
R=random.Random(int(sys.argv[1])); signal.alarm(110); j=J(B); j.ini(R.randint(0,8)); c=j.c; n=0; est_=set()
for i in range(28):
    if not(c.rd(ST)==2): print('saiu',c.rd(ST)); break
    if not c.rd(0x20005442,1): x,y=bl(R.randint(0,8)); me.NOVA=1; j.tp(x,y); me.NOVA=0; j.tp(560,420); continue
    x,y=R.randint(0,799),R.randint(0 if R.random()<.1 else 88,479); x2,y2=R.randint(0,799),R.randint(88,479); q=R.choice((0,0,1))
    if R.random()<.3: x,y=470,195
    j.t(x,y,1); cheia(j.m,j.dif,(i,'d',x,y))
    if q:
        for k in range(1,5): j.t(x+(x2-x)*k//4,y+(y2-y)*k//4,1)
        cheia(j.m,j.dif,(i,'a',x,y,x2,y2)); x,y=x2,y2
    j.t(x,y,0); j.m.call(0x10074); per(j.m); j.m.call(0x10074); cheia(j.m,j.dif,(i,'s',x,y)); n+=1
print('acoes',n,'diferencas',j.dif[:4])
