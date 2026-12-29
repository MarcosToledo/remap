"""Menu and presets: same taps on v0.9.6 and on the new build. The state and the list must advance equally."""
import sys,os,pickle,signal
from menu_scenes import *
from unicorn import UC_HOOK_CODE
A='/root/work/fw/Ampero_Mini_custom_v0.9.6.bin'; B='/root/work/out/M5.bin'
def state(m):
    c=m.c; g=lambda a:c.rd(a,1)
    return (c.rd(ST),[g(a) for a in (0x800aed80,0x800aed81,0x800aed84,0x800aed85,0x800aed8c,0x800b0ca7,0x800b0ca8,0x800b0c38)],c.rd(0x800b0c40),bytes(c.u.mem_read(0x800b0c44,45)).hex(),c.rd(TEMPO,2))
tile=lambda i:(140+253*(i%3),125+77*(i//3)); BACK=(80,40); SIDE=(715,40)
H='seg'   # Hold
S={}
for i in range(6): S[f'menu{i}']=(1,dict(),[(200+400*(i&1),150+124*(i//2))])
S['menu-voltar']=(1,{},[BACK]); S['menu-vazio']=(1,{},[(400,40)]); S['tap2']=(1,{},[(200,270)]*3)
for i in range(15): S[f'ficha{i}']=(2,{},[tile(i)])
S['pag']=(2,dict(n=40),[SIDE,SIDE,SIDE]); S['pag2-carrega']=(2,dict(n=40),[SIDE,tile(4)]); S['pag3-vazio']=(2,dict(n=40,page=2),[tile(12)])
S['mover']=(2,{},[(H,)+tile(3),tile(9)]); S['mover-tras']=(2,{},[(H,)+tile(9),tile(2)]); S['mover-pag']=(2,dict(n=40),[(H,)+tile(3),tile(14)])
S['mover-cancela']=(2,{},[(H,)+tile(3),BACK]); S['tirar']=(2,{},[(H,)+tile(3),SIDE]); S['tirar-ultimo']=(2,dict(n=1),[(H,)+tile(0),SIDE])
S['tirar-pag']=(2,dict(n=16,page=1),[(H,)+tile(0),SIDE]); S['vazia']=(2,dict(n=0),[tile(0),SIDE,BACK]); S['voltar']=(2,{},[BACK])
for x in (13,19,20,21,272,274,276,526,528,779,781): S[f'bx{x}']=(2,{},[(x,200)])
for y in (84,86,89,91,166,168,243,245,473,475): S[f'by{y}']=(2,{},[(140,y)])
def run_case(m,k,md,kw,s):
    c=m.c; ch=[]
    for a in (0x800a39f0,0x2d1e2,0x2d240): c.stubs[a]=(lambda a:lambda c:ch.append((hex(a),c.r[0],c.r[1])))(a)
    c.stubs[0xd680]=lambda c:ch.append(('grava',hex(c.r[1]),bytes(c.u.mem_read(c.r[0],c.r[2])).hex()))   # Flash
    c.stubs[0x22d68]=lambda c:ch.append(('carrega',c.r[0],c.r[1])); mode(m,md,**kw); tr=[]
    for t in s:
        hold=t[0]==H; x,y=t[-2:]
        try:
            touch(m,x,y,1); tk(m,1); tr.append(state(m))
            if hold:
                for _ in range(8): m.t+=100; c.wr(0x20008ca4,m.t); touch(m,x,y,1); tk(m,1)
                tr.append(state(m))
            touch(m,x,y,0); tk(m,2); tr.append(state(m))
        except Exception as e: tr.append(repr(e)); break
    return (tr,ch,m.img().tobytes())
def run(P,ks):
    """Boots once and forks the process for each sequence."""
    m=new_machine(P); o={}
    for k in ks:
        r,w=os.pipe(); pid=os.fork()
        if not pid:
            os.close(r); signal.alarm(20)
            with os.fdopen(w,'wb') as f: pickle.dump(run_case(m,k,*S[k]),f)
            os._exit(0)
        os.close(w)
        with os.fdopen(r,'rb') as f: d=f.read()
        os.waitpid(pid,0); o[k]=pickle.loads(d) if d else (['TRAVOU 20 s'],[],b'')
    return o
if __name__=='__main__':
    p,d=int(sys.argv[1]),int(sys.argv[2]); ks=[k for k in S if len(sys.argv)<4 or sys.argv[3] in k][p::d]; a,b=run(A,ks),run(B,ks); ok=0; ex=[]
    for k in ks:
        same=a[k][:2]==b[k][:2]; ok+=same
        if any(isinstance(x,str) for x in a[k][0]): ex.append((k,a[k][0][-1][:40]))
        if not same: print('DIFERE',k,a[k][:2],b[k][:2])
        if k in('mover','tirar','ficha4','menu0','menu5','tap2','pag2-carrega'): print(k,[(x[0],x[1],x[2],x[3][:24],x[4]) if not isinstance(x,str) else x for x in b[k][0]],str(b[k][1])[:90])
        if not isinstance(b[k][0][-1],str) and b[k][0][-1][0]!=1 and a[k][2]!=b[k][2]: print('tela diferente',k)
    print('iguais',ok,'de',len(ks),'interrompidas (nas duas)',ex)
