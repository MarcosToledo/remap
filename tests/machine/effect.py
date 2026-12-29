"""Effect screen: same sequence of actions on v0.9.6 and on the new build (each with the taps of its own screen). State and
values must match, and painting by parts must match a full paint.   effect.py PART OF   |   effect.py acaso SEED"""
from edit import *
import random,struct
N=9
def effect_state(m): c=m.c; g=lambda a,n:bytes(c.u.mem_read(a,n)).hex(); return (c.rd(ST),g(0x20005442,2),g(0x20005446,2),g(0x2000544d,1),g(0x200089f6,18),g(0x20008a0e,18),g(0x20008a26,300),g(0x20008b8e,9),g(0x20008bda,18),c.rd(0x20005480)>0)
def check_effect(m,ch,k):
    c=m.c
    if c.rd(ST)!=2 or not c.rd(0x20005442,1): return
    a=m.img(); d=c.rd(0x20005480); m.call(0x3298c,d)
    for i in range(3): m.call(0x3298c,m.call(0x322c0,d,0x821+i))
    m.call(0x10074); b=m.img(); z=ImageChops.difference(a,b).getbbox()
    if z: ch.append(('PINTURA',k,z)); a.save('../out/pa.png'); b.save('../out/pb.png')
class J:
    def __init__(s,P): s.P=P; s.n=P==B; s.m=new_machine(P); s.c=s.m.c; s.x0=400; s.diffs=[]; s.tr=[]; s.g=[]
    def begin_test(s,block):
        s.c.stubs[0xd680]=lambda c:s.g.append(bytes(c.u.mem_read(c.r[0],c.r[2])).hex())
        scene(s.m,tg=T); screen(s.m,2); safe_tick(s.m); s.tp(*block_xy(block)); v=bytes(s.c.u.mem_read(0x20008a26,300)); s.tp(s.x0,420)
        if s.n: assert v==bytes(s.c.u.mem_read(0x20008a26,300)),'abrir mexeu num valor'
        elif v!=bytes(s.c.u.mem_read(0x20008a26,300)): print('  v0.9.6: abrir mexeu num valor'); s.c.u.mem_write(0x20008a26,v); s.tp(400,40)
        s.end_step('abre')
    def t(s,x,y,p): touch(s.m,x,y,p); safe_tick(s.m)
    def tp(s,x,y,k=None):
        s.t(x,y,1)
        if k is not None and s.n: check_effect(s.m,s.diffs,(k,'dedo'))
        s.t(x,y,0); s.m.call(0x10074); safe_tick(s.m); s.m.t+=700; s.c.wr(0x20008ca4,s.m.t); safe_tick(s.m); s.m.call(0x10074)
    def end_step(s,k):
        s.tr.append((k,)+effect_state(s.m))
        if s.n: check_effect(s.m,s.diffs,k)
    def do(s,a):
        c,m=s.c,s.m; b=c.rd(0x20005446,1); q=a[0]; in_effect=c.rd(ST)==2 and c.rd(0x20005442,1)
        if not in_effect: s.end_step(a); return
        if q=='bloco':
            if s.n: s.tp(20+int(86.5*a[1])+34,124,a)
            else:
                for _ in range(9):
                    if c.rd(0x200089f6+2*c.rd(0x20005446,1),2)==a[1]: break
                    s.tp(725,225)
        elif q=='liga': s.tp(*((84,210) if s.n else (250,320)),a)
        elif q=='modelo':
            k=a[1]%c.rd(0x20005514+2*b,2)
            if s.n:
                pg=c.rd(0x20008a0e+2*b,2)//10; s.tp(470,210,a)
                while pg!=k//10: s.tp(759,180 if pg>k//10 else 390); pg+=-1 if pg>k//10 else 1
                k%=10; s.tp(180 if k%2==0 else 540,135+73*(k//2),a); s.end_step(('lista',)+a); s.tr.pop(); s.tp(84,40,a)
            else:
                l=m.call(0x322c0,c.rd(0x20005480),0x831); c.wr(m.call(0xefcc,l)+0x98,k); M=0x82640000
                for i,v in enumerate((0x26,c.rd(0x20005480),l,2)): c.wr(M+4*i,v)
                m.call(0x4779c,M); s.tp(400,40)
        elif q=='passo':
            k=c.rd(0x20008a0e+2*b,2)+a[1]
            if s.n: s.tp(748 if a[1]>0 else 196,210,a)
            elif 0<=k<c.rd(0x20005514+2*b,2):
                l=m.call(0x322c0,c.rd(0x20005480),0x831); c.wr(m.call(0xefcc,l)+0x98,k); M=0x82640000
                for i,v in enumerate((0x26,c.rd(0x20005480),l,2)): c.wr(M+4*i,v)
                m.call(0x4779c,M); s.tp(400,40)
            else: s.tp(400,40)
        elif q=='pagina':
            pg=(m.call(0x164f0,b,c.rd(0x20008a0e+2*b,2))+2)//3; p=c.rd(0x2000544d,1)
            if s.n:
                if pg==2:
                    if (p==0)==(a[1]>0): s.tp(750,350,a)
                    else: s.tp(400,40)
                else: s.tp(750,315 if a[1]>0 else 385,a)
            else: s.tp(745 if a[1]>0 else 50,420)
        elif q in('arrasta','um'):
            x=(lambda f:22+234*a[1]-(-round(100*f)*213//100)) if s.n else (lambda f:(103,304,505)[a[1]]-(-round(100*f)*192//100)); y=370 if s.n else 440
            if q=='um': s.tp(x(a[2]),y,a)
            else:
                f0,f1=a[2:]; s.t(x(f0),y,1)
                for i in range(1,9):
                    s.m.t+=60; c.wr(0x20008ca4,s.m.t); s.t(x(f0+(f1-f0)*i/8),y,1)
                    if s.n and i in(4,8): check_effect(m,s.diffs,(a,i))
                s.t(x(f1),y,0); m.call(0x10074); safe_tick(m); m.t+=700; c.wr(0x20008ca4,m.t); safe_tick(m); m.call(0x10074)
        elif q=='volta': s.tp(84,40)
        elif q=='saida':                                          # SAVE, go back, and EDIT again
            s.tp(715,40); s.tr.append(('no save',c.rd(ST))); s.tp(84,40)
            for _ in range(3): safe_tick(m); m.call(0x10074)
            s.tr.append(('voltou',c.rd(ST),c.rd(0x20005442,1)))
        elif q=='preset':
            c.wr(0x2000546a,0xffff,2); c.u.mem_write(0x200089f6,struct.pack('<9H',8,7,6,5,4,3,2,1,0)); c.wr(0x20008a0e+2*a[1],1,2); c.wr(0x20008b8e+a[1],1,1); c.u.mem_write(0x200089e0,b'OUTRO PRESET\0')
            for _ in range(3): safe_tick(m); m.call(0x10074)
        elif q=='save': s.tp(715,40)
        s.end_step(a)
def run_one(P,block,seq):
    r,w=os.pipe(); pid=os.fork()
    if not pid:
        os.close(r); signal.alarm(55); j=J(P)
        try:
            j.begin_test(block)
            for a in seq: j.do(a)
        except Exception as e: j.tr.append(repr(e))
        with os.fdopen(w,'wb') as f: pickle.dump((j.tr,j.g,j.diffs,j.m.img().tobytes()),f)
        os._exit(0)
    os.close(w); d=os.fdopen(r,'rb').read(); os.waitpid(pid,0); return pickle.loads(d) if d else (['TRAVOU'],[],[],b'')
def pair(name,block,seq):
    a,b=run_one(A,block,seq),run_one(B,block,seq); ok=a[0]==b[0] and a[1]==b[1]
    if not ok:
        for x,y in zip(a[0],b[0]):
            if x!=y: print('DIFERE',name); [print('   ',i,u,'|',v) for i,(u,v) in enumerate(zip(x,y)) if u!=v] if not isinstance(x,str) and not isinstance(y,str) else print(x,y); break
        else: print('DIFERE tamanho/gravacao',name,len(a[0]),len(b[0]),a[0][-1],b[0][-1])
    if b[2]: print('PINTURA',name,b[2][:3])
    if isinstance(b[0][-1],str): print('erro',b[0][-1],a[0][-1])
    print(name,'ok' if ok and not b[2] else 'X',len(b[0]),flush=True); return ok
if __name__=='__main__':
    c=[(f'b{b}',b,[('liga',),('arrasta',0,.1,.8),('um',0,.2),('um',0,.8),('arrasta',1,.9,.3),('arrasta',2,.2,1.0),('um',2,.9),('pagina',1),('arrasta',0,.3,.6),('pagina',-1),('passo',1),('passo',-1),('passo',-1),('modelo',7),('liga',),('volta',)]) for b in range(9)]
    c+=[('cadeia',3,[('bloco',i) for i in(0,8,4,4,2)]+[('volta',)]),('save',7,[('arrasta',0,.1,.8),('save',)]),('ir',0,[('modelo',57),('bloco',1),('modelo',58),('bloco',2),('modelo',56),('modelo',3)]),
        ('saida',7,[('arrasta',0,.1,.8),('saida',),('bloco',1),('liga',),('volta',)]),('preset',7,[('preset',7),('arrasta',1,.1,.6),('preset',2),('bloco',8),('liga',)]),
        ('paginas',5,[('modelo',6)]+[('pagina',1)]*5+[('arrasta',2,.2,.7)]+[('pagina',-1)]*5)]
    if sys.argv[1]=='acaso':
        R=random.Random(int(sys.argv[2])); s=[]
        for _ in range(22): s.append(R.choice([('bloco',R.randint(0,8)),('liga',),('modelo',R.randint(0,69)),('passo',R.choice((1,-1))),('pagina',R.choice((1,-1))),('arrasta',R.randint(0,2),R.random(),R.random()),('um',R.randint(0,2),R.choice((.2,.8)))]))
        pair('acaso'+sys.argv[2],R.randint(0,8),s)
    else:
        for x in c[int(sys.argv[1])::int(sys.argv[2])]: pair(*x)
