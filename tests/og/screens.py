"""Makes the RemapOGV2 screen sheet:  python3 screens.py FIRMWARE.bin OUT.png"""
from effect import *
P,O=sys.argv[1:3]; ims=[]
def st0(v):
    for b in range(9):
        for i,x in enumerate(v): m.c.wr(0x20008a26+30*b+2*i,x,2)
m=new_machine(P); scene(m,tg=T); ims.append(rest(m))
m=open_screen(P); m.c.wr(0x200089f4,191,2); m.c.wr(0x800af4bc,158,2); st0((60,55,48,70,40,50)); tap(m,400,290); ims.append(rest(m)); tap(m,705,290); tk(m,2); ims.append(rest(m)); tap(m,90,40); tk(m,2); st0((28,35,430,0,1)); tap(m,320,420); tk(m,5); ims.append(rest(m))
tap(m,500,170); tk(m,2); ims.append(rest(m)); tap(m,60,40); tk(m,4)
m=open_screen(P); st0((62,40,55,71,64,80)); m.c.wr(0x20008b8e+5,1,1); tap(m,94,290); tap(m,320,420); tk(m,5); ims.append(rest(m)); 

W=Image.new('RGB',(3*820+20,2*500+20),'#3a3a38')
for i,a in enumerate(ims): W.paste(a,(20+i%3*820,20+i//3*500))
W.save(O)
