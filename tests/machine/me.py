"""Edicao: mesmos toques na v0.9.6 e na nova; estado igual, e a pintura por partes igual a pintura inteira."""
import sys,os,pickle,signal
from v import *
A='/root/work/fw/Ampero_Mini_custom_v0.9.6.bin'; B='/root/work/out/M5.bin'
bl=lambda i:(94+153*(i%5),150+140*(i//5))
S={f'bloco{i}':[(bl(i),0)] for i in range(9)}
S|={'back':[((80,40),0)],'save':[((715,40),0)],'liga':[((70,420),0)]*3,'fs1':[((590,420),0)]*2,'fs2':[((720,420),0)]*3,'fs1-segura':[(bl(1),0),((590,420),8)],'fs2-segura':[(bl(7),0),((720,420),8)],
'valores':[((320,420),0)],'dois':[(bl(1),0),(bl(1),0)],'titulo':[((400,40),0)],'vao':[((400,222),0)],'bloco-segura':[(bl(3),9)],'fora':[('sai',(590,420),(590,200))],
 'fs-seq':[(bl(0),0),((590,420),0),((720,420),0),(bl(8),0),((720,420),0),((70,420),0)]}
for a,b in ((0,1),(2,7),(8,0),(4,5),(6,3),(3,3)): S[f'leva{a}-{b}']=[('leva',bl(a),bl(b))]
def est(m):
    c=m.c; g=lambda a,n:bytes(c.u.mem_read(a,n)).hex()
    return (c.rd(ST),g(0x20005440,24),g(0x200089f6,18),g(0x20008a0e,18),g(0x20008b8e,9),g(0x20008bda,18),g(0x800affc8,14),c.rd(0x2000547c)>0,c.rd(0x20005480)>0)
def per(m,n=1):
    try: tk(m,n)
    except Exception: return 'E'
def inteira(m,ch,k):
    """a tela que esta la tem de ser igual a uma pintura completa"""
    c=m.c
    if c.rd(ST)!=2 or c.rd(0x20005442,1): return
    if not c.rd(0x800affc4): return
    a=m.img()
    m.call(0x3298c,c.rd(0x2000547c)); m.call(0x3298c,c.rd(0x800affc4)); m.call(0x10074); b=m.img(); d=ImageChops.difference(a,b).getbbox()
    if d: ch.append(('PINTURA',k,d)); a.save(f'../out/pa.png'); b.save(f'../out/pb.png')
def um(m,P,k):
    c=m.c; ch=[]; dif=[]; tr=[]
    for a in (0x2d68,0x2d1e2,0x2d240,0x164,): pass
    c.stubs[0xd680]=lambda c:ch.append(('grava',hex(c.r[1]),bytes(c.u.mem_read(c.r[0],c.r[2])).hex()))
    cena(m,tg=T); screen(m,2); per(m); m.call(0x10074); per(m); m.call(0x10074); tr.append(est(m)); inteira(m,dif,'abre')
    for i,t in enumerate(S[k]):
        try:
            if t[0] in('leva','sai'):
                (x,y),(x2,y2)=t[1:]; touch(m,x,y,1); per(m)
                if t[0]=='leva':
                    for _ in range(9): m.t+=60; c.wr(0x20008ca4,m.t); touch(m,x,y,1); per(m)
                for q in range(1,11):
                    touch(m,x+(x2-x)*q//10,y+(y2-y)*q//10,1); per(m); tr.append(est(m))
                    if q in(4,10): inteira(m,dif,(i,q))
                x,y=x2,y2
            else:
                (x,y),n=t; touch(m,x,y,1); per(m); tr.append(est(m)); inteira(m,dif,(i,'dedo'))
                for _ in range(n): m.t+=100; c.wr(0x20008ca4,m.t); touch(m,x,y,1); per(m)
                tr.append(est(m))
            touch(m,x,y,0); per(m); m.call(0x10074); tr.append(est(m)); inteira(m,dif,(i,'solta'))
        except Exception as e: tr.append(repr(e)); break
    return tr,ch,dif if P==B else [],m.img().tobytes()
def roda(P,ks):
    m=nova(P); o={}
    for k in ks:
        r,w=os.pipe(); pid=os.fork()
        if not pid:
            os.close(r); signal.alarm(25)
            with os.fdopen(w,'wb') as f: pickle.dump(um(m,P,k),f)
            os._exit(0)
        os.close(w)
        with os.fdopen(r,'rb') as f: d=f.read()
        os.waitpid(pid,0); o[k]=pickle.loads(d) if d else (['TRAVOU'],[],[],b'')
    return o
if __name__=='__main__':
    p,d=int(sys.argv[1]),int(sys.argv[2]); ks=list(S)[p::d]; a,b=roda(A,ks),roda(B,ks)
    for k in ks:
        if a[k][:2]!=b[k][:2]:
            for x,y in zip(a[k][0],b[k][0]):
                if x!=y: print('DIFERE',k,'\n ',x,'\n ',y); break
        if b[k][2]: print(k,b[k][2])
        z=b[k][0][-1]
        if isinstance(z,str): print('erro',k,z, a[k][0][-1]==z)
        elif (z[0]!=2 or z[1][4:6]!='00') and a[k][3]!=b[k][3]: print('outra tela diferente',k,z[0])
    print('iguais',sum(a[k][:2]==b[k][:2] for k in ks),'de',len(ks))
