from effect import *
m=open_screen(OG); c=m.c; c.stubs[0x28ab8]=lambda c:(c.wr(0x20008bf2,c.r[0],2),c.r.__setitem__(0,0)); tp=[0]; c.stubs[0x1f04c]=lambda c:tp.__setitem__(0,tp[0]+1)
ims=[]; s=lambda n:(print(n,st(m),lvl(m),params(m)),ims.append(rest(m)))
tap(m,400,290); s('edit'); tap(m,705,290); tk(m,1); s('vol')
for x in (100,140,180,250): touch(m,x,280,1); tk(m,1)
touch(m,250,280,0); tk(m,2); tap(m,600,370); tk(m,1); tap(m,295,370); tk(m,1); s('muda')
touch(m,725,370,1); tk(m,1); s('tap'); touch(m,725,370,0); tk(m,1); print('taps',tp)
tap(m,90,40); tk(m,2); s('volta')
tap(m,320,420); tk(m,4); s('ajuste'); tap(m,310,105); tk(m,2); s('cadeia'); tap(m,500,170); tk(m,2); s('lista')
touch(m,760,385,1); tk(m,1); s('p'); touch(m,760,385,0); tk(m,2); s('p2'); tap(m,500,220); tk(m,4); s('escolheu')
tap(m,770,178); tk(m,2); s('+'); 
sheet(ims,'c1.png',3); a=Image.open('c1.png'); a.resize((a.width*3//4,a.height*3//4)).save('c1s.png')
