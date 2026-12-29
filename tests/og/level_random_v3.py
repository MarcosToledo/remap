"""Level screen: random raw taps. Only level and tempo change, and painting by parts matches a full paint."""
from edit_random_v3 import *
s=int(sys.argv[1]); R=random.Random(s); m=new_test('../out/OG3.bin'); c=m.c; g=lambda:mem(m)[4:]; v0=g(); w=m.call(0x322c0,c.rd(0x2000547c),0x80c)
E=[]
def pv(k):
    if c.rd(ST)!=2: print('SAIU: soltou em SAVE',st(m),k); sys.exit(0)
    if not m.call(0x322c0,c.rd(0x2000547c),0x80c): print('sem janela',st(m),k); sys.exit(0)
    a=m.img(); m.call(0x3298c,w); m.call(0x10074); z=ImageChops.difference(a,m.img()).getbbox()
    if z: E.append((k,z)); a.save('/tmp/pa.png'); m.img().save('/tmp/pb.png')
tap(m,705,290); step(m,2); vi=set(); t0=time.time(); n=0
while time.time()-t0<40:
    n+=1; x,y=R.choice([(R.randrange(800),R.randrange(82,480)),(R.randrange(800),370),(R.randrange(800),280)]); x2,y2=R.randrange(800),R.randrange(480)
    touch(m,x,y,1); step(m); pv((n,'d',x,y))
    if R.random()<.5:
        for k in range(1,5): touch(m,x+(x2-x)*k//4,y+(y2-y)*k//4,1); step(m)
        pv((n,'a',x,y)); x,y=x2,y2
    touch(m,x,y,0); step(m,2); pv((n,'s',x,y)); vi.add(lvl(m)); assert c.rd(ST)==2 and lvl(m)[0]<=255 and 240<=lvl(m)[1]<=1500,(st(m),lvl(m))
print('acoes',n,'so volume e tempo',v0==g(),'valores',len(vi),'pintura',E[:3])
tap(m,90,40); step(m,3); D.clear(); check_paint(m,'fecha'); tap(m,400,290); step(m); print('escolhido',st(m),D)
tap(m,705,290); step(m,2); print('SAVE',tap(m,705,40)); step(m,2); print(st(m)); W=[]; c.stubs[0xd680]=lambda c:(W.append((c.r[1],bytes(c.u.mem_read(c.r[0],c.r[2])))),c.r.__setitem__(0,0)); tap(m,705,40); step(m,3); d=W[0][1]; print(st(m),lvl(m),'gravado',d[20],int.from_bytes(d[530:532],'little'))
