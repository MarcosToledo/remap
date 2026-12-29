from effect import *
# SAVE + warning + knob on the effect screen
import sys
P=sys.argv[1]; ims=[]
m=open_screen(P); c=m.c; tap(m,400,290); tap(m,320,420); tk(m,5)
if 'OG' in P:
    for x in (100,140,180): touch(m,x,420,1); tk(m,1)
    touch(m,180,420,0); tk(m,2)
print(params(m))
print('estado SAVE', tap(m,705,40)); tk(m,3); print(st(m),params(m)); ims.append(rest(m))
print('BACK', tap(m,90,40)); tk(m,4); print(st(m),params(m)); ims.append(rest(m)); print('SAVE de novo',tap(m,705,40)); 
# DSP warning: FX1 with a heavy model, and FX2 too
m=open_screen(P); c=m.c; c.wr(0x20008a0e+2,0x36,2); c.wr(0x20008a0e,0x38,2); print('modelos FX2',c.rd(0x20005514+2,2))
tap(m,247,150); tap(m,320,420); tk(m,5); print(params(m)[:3]); ims.append(rest(m))
if 'OG' in P:
    tap(m,770,153); tk(m,2); print('+',params(m)[:3],c.rd(0x20005454,2)); ims.append(rest(m))
    for i in range(3): tk(m,8); print(c.rd(0x20005454,2))
# Knob
m=open_screen(P); c=m.c; tap(m,400,290); tap(m,320,420); tk(m,5)
for d in (2,2,1): m.call(0xc258,2,d); tk(m,3); print('knob',d,st(m),params(m)); 
ims.append(rest(m))
sheet(ims,'a13%d.png'%('OG' in P),3); a=Image.open('a13%d.png'%('OG' in P)); a.resize((a.width*6//10,a.height*6//10)).save('a13s%d.png'%('OG' in P))
