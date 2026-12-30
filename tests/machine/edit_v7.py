"""EDIT: same actions on v0.9.6 and on the new build (each with the taps of its own screen)."""
import json; import edit; from edit import *
B='/root/work/out/M8.bin'; CARD1=json.load(open(B+'.sym'))['card1']
PT={(70,420):(218,410),(590,420):(88,410),(720,420):(712,410),(320,420):(450,410),(590,200):(88,200),(400,222):(400,222)}
for i in range(9): PT[block_xy(i)]=block_xy(i)
def map_tap(t): return PT.get(t,t)
def new_screen(a): return tuple(map_tap(x) if isinstance(x,tuple) else x for x in a)
def check_full(m,ch,k):
    c=m.c
    if c.rd(ST)!=2 or c.rd(0x20005442,1) or not c.rd(0x800affc4): return
    a=m.img()
    for w in (c.rd(0x2000547c),c.rd(0x800affc4),c.rd(CARD1) if getattr(edit,'NEW_SCREEN',1) else 0):
        if w: m.call(0x3298c,w)
    m.call(0x10074); b=m.img(); d=ImageChops.difference(a,b).getbbox()
    if d: ch.append(('PINTURA',k,d)); a.save(f'../out/pa{len(ch)}_{os.getpid()}.png'); b.save(f'../out/pb{len(ch)}_{os.getpid()}.png')
def map_y(y): return y-12 if y<=206 else 194+(y-206)*23//33 if y<239 else y-22
_t=touch
def touch6(m,x,y,p,dt=60):
    if getattr(edit,'NEW_SCREEN',0) and 89<=y<=356: y=map_y(y)
    _t(m,x,y,p,dt)
edit.touch=touch6; edit.check_full=check_full; edit.B=B; S0=dict(S)
def run_build(P,ks):
    for k in ks: edit.S[k]=[new_screen(a) for a in S0[k]] if P==B else S0[k]
    edit.NEW_SCREEN=P==B; return run(P,ks)
if __name__=='__main__':
    p,d=int(sys.argv[1]),int(sys.argv[2]); ks=list(S0)[p::d]; a,b=run_build(A,ks),run_build(B,ks); n=0
    for k in ks:
        ok=a[k][:2]==b[k][:2]; n+=ok
        if not ok:
            for x,y in zip(a[k][0],b[k][0]):
                if x!=y: print('DIFERE',k,'\n ',x,'\n ',y); break
            else: print('DIFERE chamadas',k)
        if b[k][2]: print(k,b[k][2])
        z=b[k][0][-1]
        if isinstance(z,str): print('erro',k,z,a[k][0][-1]==z)
    print('iguais',n,'de',len(ks))
