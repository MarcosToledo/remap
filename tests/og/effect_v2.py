from edit_random_v2 import *
# Effect screen: overload warning, painting by parts, ruler, SAVE same as V1, leaving from the middle of the list
def ab(P):
    m=new_test(P); tap(m,400,290); tap(m,320,420); step(m,5); return m
m=ab(OG); c=m.c; R=random.Random(5)
for i in range(60):
    x,y=R.randrange(800),R.randrange(84,480); touch(m,x,y,1); step(m); check_paint(m,(i,'d',x,y)); touch(m,x,y,0); step(m,3); check_paint(m,(i,'s',x,y))
    if c.rd(ST)!=2 or c.rd(B+2,1)!=1: m=ab(OG); c=m.c
print('pintura ajuste',D[:3])
m=new_test(OG); c=m.c; c.wr(0x20008a0e+2,0x36,2); c.wr(0x20008a0e,0x38,2); tap(m,247,150); tap(m,320,420); step(m,5); tap(m,770,178); step(m,2); print('aviso',params(m)[:2],c.rd(0x20005454,2)); ims=[rest(m)]
tap(m,500,170); step(m,2); ims.append(rest(m)); tap(m,60,40); step(m,3); ims.append(rest(m)); sheet(ims,'c5.png',3)
G=[]
for P in ('../out/OG1.bin',OG):
    m=ab(P); c=m.c; W=[]; c.stubs[0xd680]=lambda c:(W.append((c.r[1],bytes(c.u.mem_read(c.r[0],c.r[2])))),c.r.__setitem__(0,0))
    for x in (100,140,180): touch(m,x,420,1); step(m)
    touch(m,180,420,0); step(m,2); tap(m,705,40); step(m,2); tap(m,705,40); step(m,3); G.append(W)
print('registros gravados iguais aos da V1',G[0]==G[1],len(G[0]))
# SAVE and BACK on return: the screen is created clean again
m=ab(OG); tap(m,500,170); step(m,2); m.call(0xc258,2,2); step(m,3); print('botao com a lista aberta',st(m),params(m)[:2])
