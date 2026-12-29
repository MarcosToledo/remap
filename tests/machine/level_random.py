"""Level screen: random raw taps. Painting by parts matches a full paint, only level and tempo change, SAVE and back work."""
from effect import *
R=random.Random(int(sys.argv[1])); signal.alarm(110); m=new_machine(B); c=m.c; c.stubs[0xd680]=lambda c:None; tp_=[0]
c.stubs[0x28ab8]=lambda c:(c.wr(0x20008bf2,c.r[0],4),c.r.__setitem__(0,0)); c.stubs[0x1f04c]=lambda c:tp_.__setitem__(0,tp_[0]+1)
def ch(k):
    if c.rd(ST)!=2 or c.rd(0x20005442,1): return
    a=m.img(); m.call(0x3298c,c.rd(0x2000547c)); f=c.rd(0x800affc4); f and m.call(0x3298c,f); m.call(0x10074); z=ImageChops.difference(a,m.img()).getbbox()
    if z: D.append((k,z)); a.save('../out/pa.png'); m.img().save('../out/pb.png')
D=[]; scene(m,tg=T); screen(m,2); safe_tick(m); safe_tick(m); m.call(0x10074); g=lambda:(bytes(c.u.mem_read(0x200089f6,42)),bytes(c.u.mem_read(0x20008a26,370)),bytes(c.u.mem_read(0x20008b8e,9)))
v0=g(); touch(m,710,280,1); safe_tick(m); touch(m,710,280,0); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074); ch('abre'); vi=set()
for i in range(26):
    x,y=R.choice([(R.randint(0,799),R.randint(90,479)),(R.randint(20,780),390),(R.randint(20,780),290)]); x2,y2=R.randint(0,799),R.randint(0,479)
    touch(m,x,y,1); safe_tick(m); m.call(0x10074); ch((i,'d',x,y))
    if R.random()<.5:
        for k in range(1,5): touch(m,x+(x2-x)*k//4,y+(y2-y)*k//4,1); safe_tick(m)
        m.call(0x10074); ch((i,'a',x,y,x2,y2)); x,y=x2,y2
    touch(m,x,y,0); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074); ch((i,'s',x,y)); vi.add((c.rd(0x200089f4,2),c.rd(0x20008bf2,2)))
print('estado',c.rd(ST),'so volume e tempo mudaram',v0==g(),'valores vistos',len(vi),'taps',tp_[0],'pintura',D[:3])
touch(m,80,40,1); safe_tick(m); touch(m,80,40,0); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074); ch('fecha'); x,y=block_xy(3); touch(m,x,y,1); safe_tick(m); touch(m,x,y,0); safe_tick(m); m.call(0x10074); ch('bloco'); print('  escolhido',c.rd(0x20005443,1),D[:3])
