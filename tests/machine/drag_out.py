import me6; from me6 import *
P=sys.argv[1]; x=int(sys.argv[2]); x2=int(sys.argv[3]); me.NOVA=P=='B'; m=nova(B if P=='B' else A); c=m.c; c.stubs[0xd680]=lambda c:None; cena(m,tg=T); screen(m,2); per(m); m.call(0x10074); per(m); m.call(0x10074)
o=[]
for q in range(0,12): me.touch(m,x+(x2-x)*q//11,415-215*q//11,1); per(m); o.append((c.rd(0x20005443,1),c.rd(0x800affcc,2)))
print(P,x,x2,o)
