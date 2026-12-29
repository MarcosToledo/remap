"""Random raw taps and drags in EDIT: nothing hangs, and the screen always matches a full paint."""
import edit_v6; from edit_v6 import *
import random
R=random.Random(int(sys.argv[1])); signal.alarm(80); m=new_machine(B); c=m.c; c.stubs[0xd680]=lambda c:None; c.wr(0x20008c46,0,2); scene(m,tg=T,vol=0); screen(m,2); safe_tick(m); m.call(0x10074); diffs=[]; n=0
def release(): safe_tick(m); m.t+=200; c.wr(0x20008ca4,m.t); m.call(0x10074); safe_tick(m); m.call(0x10074)
for i in range(26):
    if c.rd(ST)!=2: print('saiu',c.rd(ST),n); break
    x,y=R.randint(0,799),R.randint(82,479)
    if 284<=x<=640 and y>340 or x>630 and 205<y<346: x=218
    x2,y2=R.randint(0,799),R.randint(82,479); touch(m,x,y,1); safe_tick(m); check_full(m,diffs,(i,x,y))
    if R.random()<.5:
        for q in range(1,5): touch(m,x+(x2-x)*q//4,y+(y2-y)*q//4,1); safe_tick(m)
        check_full(m,diffs,(i,x,y,x2,y2)); x,y=x2,y2
    touch(m,x,y,0); release(); n+=1
    if c.rd(0x20005442,1): touch(m,84,40,1); safe_tick(m); touch(m,84,40,0); release(); m.t+=900; c.wr(0x20008ca4,m.t); release()
    if c.rd(ST)==2 and c.rd(0x80000000)>=0 and not c.rd(0x20005442,1): check_full(m,diffs,(i,'solta',x,y))
print('acoes',n,'diferencas',diffs[:4])
