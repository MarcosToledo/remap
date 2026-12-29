import edit_v6; from edit_v6 import *
m=new_machine(B); c=m.c; scene(m,tg=T); screen(m,2); safe_tick(m); L=[]
touch(m,712,410,1); safe_tick(m); n0=c.rd(0x20008ca4)
for k in range(8):
    m.t+=80; c.wr(0x20008ca4,m.t); touch(m,712,410,1,0); safe_tick(m); m.call(0x10074); L.append(m.img().crop((0,340,800,480)))
W=Image.new('RGB',(1610,600)); [W.paste(a,(i%2*810,i//2*150)) for i,a in enumerate(L)]; W.save('../out/seg.png')
