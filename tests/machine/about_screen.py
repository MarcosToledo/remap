from scenes import *
m=new_machine('../out/M1.bin'); scene(m,tg=T); 
touch(m,570,40,1); tk(m); a=m.img().crop((0,0,800,480)); touch(m,570,200,1); tk(m); b=m.img().crop((0,0,800,480)); touch(m,570,200,0); tk(m); c1=m.img().crop((0,0,800,480))
L=[a,b,c1]
screen(m,8)
for st in (8,):
    screen(m,st); tk(m,1); 
    try: tap(m,400,280)
    except Exception as e: print(e)
    L.append(m.img().crop((0,0,800,480)))
sheet(L,'../out/sobre.png')
