from edit import *
m=new_machine(B); c=m.c; scene(m,tg=T); screen(m,2); safe_tick(m); L=[]
for v in (0,40,128,255,90,3):
    c.wr(0x20008c46,v,2)
    for _ in range(30): m.t+=40; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074)
    d=[]; check_full(m,d,v); print(v,c.rd(0x800af4bc,2),d); L.append(m.img().crop((560,230,800,356)))
W=Image.new('RGB',(1460,130)); [W.paste(a,(i*243,0)) for i,a in enumerate(L)]; W.save('../out/vo.png')
# Outside
m2=new_machine(B); print(run_case(m2,B,'fora')[2])
a=Image.open('../out/pa.png').crop((0,0,800,480)); b=Image.open('../out/pb.png').crop((0,0,800,480)); W=Image.new('RGB',(1610,480)); W.paste(a,(0,0)); W.paste(b,(810,0)); W.save('../out/pab.png')
