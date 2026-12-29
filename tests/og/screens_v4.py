"""New screens of RemapOGV4:  python3 screens_v4.py OUT.png"""
from quick import *
def lv(m): m.c.wr(0x800af4bc,158,2); return m
m=lv(Q()); ims=[rest(m)]; open_quick(m); lv(m); m.c.wr(0x800aed83,0,1); m.call(0x3298c,m.c.rd(0x800a4a84)); m.call(0x10074); ims.append(rest(m))
touch(m,660,440,1); ps(m); touch(m,660,440,0); ps(m,6); ims.append(rest(m))
W=Image.new('RGB',(3*820+20,520),'#3a3a38')
for i,a in enumerate(ims): W.paste(a,(20+i*820,20))
W.save(sys.argv[1])
