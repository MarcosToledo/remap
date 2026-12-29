import edit_v6; from edit_v6 import *
P=sys.argv[1]; x=int(sys.argv[2]); x2=int(sys.argv[3]); edit.NEW_SCREEN=P=='B'; m=new_machine(B if P=='B' else A); c=m.c; c.stubs[0xd680]=lambda c:None; scene(m,tg=T); screen(m,2); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074)
o=[]
for q in range(0,12): edit.touch(m,x+(x2-x)*q//11,415-215*q//11,1); safe_tick(m); o.append((c.rd(0x20005443,1),c.rd(0x800affcc,2)))
print(P,x,x2,o)
