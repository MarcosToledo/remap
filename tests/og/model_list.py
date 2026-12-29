from effect import *
m=open_screen(OG); c=m.c; ims=[]; s=lambda n:(print(n,st(m),params(m)),ims.append(rest(m)))
tap(m,400,290); s('edit'); tap(m,320,420); tk(m,4); tap(m,500,170); tk(m,2); s('lista dly')
touch(m,760,385,1); tk(m,1); s('p'); touch(m,760,385,0); tk(m,2); s('p2'); tap(m,500,170); tk(m,4); s('escolheu 16')
tap(m,770,178); tk(m,2); s('+ volta'); tap(m,222,178); tk(m,2); s('-'); tap(m,60,105); tk(m,2); s('fx1'); tap(m,500,170); tk(m,2); s('lista fx1'); tap(m,60,40); tk(m,3); s('back')
tap(m,230,105); tk(m,2); tap(m,500,170); tk(m,2); touch(m,500,170,1); tk(m,1); s('amp dedo'); touch(m,500,170,0); tk(m,3); s('amp 4')
sheet(ims,'c2.png',3); a=Image.open('c2.png'); a.resize((a.width*3//4,a.height*3//4)).save('c2s.png')
