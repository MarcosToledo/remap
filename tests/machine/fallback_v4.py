from effect import *
def f(P):
    global B; j=J(P); j.n=True; j.begin_test(1); o=[j.m.img()]; j.tp(470,210); o.append(j.m.img()); j.tp(84,40); j.t(196,210,1); o.append(j.m.img()); return o
print([ImageChops.difference(a,b).getbbox() for a,b in zip(f('../out/M4.bin'),f('../out/M4f.bin'))])
