"""Random taps in EDIT: both builds advance together."""
import edit_v7; from edit_v7 import *
import random
R=random.Random(int(sys.argv[1])); ev=[]
AL=['B%d'%i for i in range(9)]+['F1','F2','L']; 
for _ in range(32):
    k=R.choice(['toca','toca','leva','segura']); a=R.choice(AL if k!='leva' else AL[:9]); ev.append((k,a,(R.randint(-45,45),R.randint(-30,30)),R.randint(20,780),R.randint(95,356)))
def where(a,d,P):
    x,y=block_xy(int(a[1])) if a[0]=='B' else {'F1':(590,420),'F2':(720,420),'L':(70,420)}[a]
    if P==B: x,y=map_tap((x,y))
    return x+d[0],y+d[1]
def run(P):
    m=new_machine(P); c=m.c; c.stubs[0xd680]=lambda c:None; scene(m,tg=T); screen(m,2); o=[]
    edit.NEW_SCREEN=P==B
    for k,al,d_,x2,y2 in ev:
        x,y=where(al,d_,P)
        try:
            edit.touch(m,x,y,1); safe_tick(m)
            if k=='segura':
                for _ in range(8): m.t+=100; c.wr(0x20008ca4,m.t); edit.touch(m,x,y,1); safe_tick(m)
            if k=='leva':
                for q in range(1,7): edit.touch(m,x+(x2-x)*q//6,y+(y2-y)*q//6,1); safe_tick(m)
                x,y=x2,y2
            edit.touch(m,x,y,0); safe_tick(m); m.t+=200; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074); safe_tick(m); m.call(0x10074)
            if c.rd(ST)==2 and c.rd(0x20005442,1): edit.touch(m,84,40,1); safe_tick(m); edit.touch(m,84,40,0); safe_tick(m); m.t+=900; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074)
            e=state(m); o.append((e[0],e[1][:32])+e[2:])
            if P==B and c.rd(ST)==2: d=[]; check_full(m,d,len(o)); o[-1]=o[-1]; [print(z,k,x,y) for z in d]
        except Exception as e: o.append(repr(e)); break
    return o
a,b=run(A),run(B); print('passos',len(a),len(b),'iguais',a==b, a[-1] if isinstance(a[-1],str) else a[-1][0])
if a!=b:
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y: print(i,ev[i],'\n',x,'\n',y); break
