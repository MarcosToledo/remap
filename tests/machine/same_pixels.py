import sys
from ajt import *
def f(P):
    j=J(P); j.n=True; j.ini(7); o=[j.m.img()]; j.tp(470,210); o.append(j.m.img()); m=nova(P); cena(m,tg=T); per(m); m.call(0x10074); o.append(m.img()); screen(m,2); per(m); o.append(m.img()); return o
print([ImageChops.difference(a,b).getbbox() for a,b in zip(f(sys.argv[1]),f(sys.argv[2]))])
