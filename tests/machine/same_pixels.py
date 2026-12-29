import sys
from effect import *
def f(P):
    j=J(P); j.n=True; j.begin_test(7); o=[j.m.img()]; j.tp(470,210); o.append(j.m.img()); m=new_machine(P); scene(m,tg=T); safe_tick(m); m.call(0x10074); o.append(m.img()); screen(m,2); safe_tick(m); o.append(m.img()); return o
print([ImageChops.difference(a,b).getbbox() for a,b in zip(f(sys.argv[1]),f(sys.argv[2]))])
