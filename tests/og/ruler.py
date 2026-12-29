from effect import *
m=open_screen('../out/OG1.bin'); c=m.c; p=lambda n:print(n,params(m))
tap(m,400,290); tap(m,320,420); tk(m,5); p('abriu')
for x in (40,120,140,230,260,356,376,470,500,590,615,700): tap(m,x,400); p(x)
tap(m,756,324); p('p2'); tap(m,60,400); p('sync'); tap(m,60,400); p('sync'); tap(m,300,400);p('trail')
def drag(xs,y):
    for x in xs: touch(m,x,y,1); tk(m,1); print('  x',x,params(m)[4])
    touch(m,xs[-1],y,0); tk(m,2)
tap(m,756,440); drag(range(100,220,8),420); drag(range(200,20,-12),330); p('fim')
