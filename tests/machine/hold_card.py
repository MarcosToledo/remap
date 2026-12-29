import me6; from me6 import *
m=nova(B); c=m.c; cena(m,tg=T); screen(m,2); per(m); L=[]
touch(m,712,410,1); per(m); n0=c.rd(0x20008ca4)
for k in range(8):
    m.t+=80; c.wr(0x20008ca4,m.t); touch(m,712,410,1,0); per(m); m.call(0x10074); L.append(m.img().crop((0,340,800,480)))
W=Image.new('RGB',(1610,600)); [W.paste(a,(i%2*810,i//2*150)) for i,a in enumerate(L)]; W.save('../out/seg.png')
