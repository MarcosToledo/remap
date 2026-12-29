from quick import *
m=Q(); c=m.c; open_quick(m); touch(m,660,440,1); ps(m); touch(m,660,440,0); ps(m,8); print('CHOOSE',c.rd(ST),bytes(c.u.mem_read(0x20005b44,20)).hex()); ims=[rest(m)]
n=new_machine(P); scene(n,tg=T,on=(1,2,3,7)); tap(n,710,40); tap(n,600,155); ps(n,5); tap(n,200,172); ps(n,5); ims.append(rest(n)); print('pelo menu',bytes(n.c.u.mem_read(0x20005b44,20)).hex())
from PIL import ImageChops
print('igual ao caminho original',ImageChops.difference(*ims).getbbox())
# Picks another parameter for Para 1 in both ways, and returns
for k in (m,n): tap(k,560,170); ps(k,3); tap(k,600,440); ps(k,3)
ims+= [rest(m),rest(n)]; print('para 2',ImageChops.difference(*ims[2:]).getbbox(),[[c.rd(0x20008bf6+2*i,2) for i in range(9)] for c in (m.c,n.c)])
# Opening again from the menu must land on Current Settings
tap(m,80,40); ps(m,4); print('volta',c.rd(ST)); ims.append(rest(m)); tap(m,710,40); tap(m,600,155); ps(m,5); print(c.rd(ST)); ims.append(rest(m))
sheet(ims,'q2.png',2)
