"""Random taps in EDIT: both builds advance together."""
from edit import *
import random
R=random.Random(int(sys.argv[1])); ev=[]
for _ in range(45):
    x,y=R.choice([(R.randint(0,799),R.randint(90,479)),block_xy(R.randint(0,8)),(590,420),(720,420),(70,420)]); k=R.choice(['toca','toca','leva','segura'])
    if 140<=x<=512 and y>=362: x=70     # Does not open the effect screen
    if x>=600 and 200<=y<=350: x=560    # Does not open the level screen
    ev.append((k,x,y,R.randint(20,780),R.randint(95,460)))
def run(P):
    m=new_machine(P); c=m.c; c.stubs[0xd680]=lambda c:None; scene(m,tg=T); screen(m,2); o=[]
    for k,x,y,x2,y2 in ev:
        try:
            touch(m,x,y,1); safe_tick(m)
            if k=='segura':
                for _ in range(8): m.t+=100; c.wr(0x20008ca4,m.t); touch(m,x,y,1); safe_tick(m)
            if k=='leva':
                for q in range(1,7): touch(m,x+(x2-x)*q//6,y+(y2-y)*q//6,1); safe_tick(m)
                x,y=x2,y2
            touch(m,x,y,0); safe_tick(m); m.t+=200; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074)
            if c.rd(ST)==2 and c.rd(0x20005442,1): touch(m,84,40,1); safe_tick(m); touch(m,84,40,0); safe_tick(m); m.t+=900; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074)
            e=state(m); o.append((e[0],e[1][:32])+e[2:])
            if P==B and c.rd(ST)==2: d=[]; check_full(m,d,len(o)); o[-1]=o[-1]; [print(z,k,x,y) for z in d]
        except Exception as e: o.append(repr(e)); break
    return o
a,b=run(A),run(B); print('passos',len(a),len(b),'iguais',a==b, a[-1] if isinstance(a[-1],str) else a[-1][0])
if a!=b:
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y: print(i,ev[i],'\n',x,'\n',y); break
