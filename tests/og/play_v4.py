"""Same sequence of taps on both builds: the state must advance equally."""
import sys
from scenes import *
from unicorn import UC_HOOK_CODE
A='/root/work/fw/Ampero_Mini_custom_v0.9.6.bin'; B='/root/work/out/OG4.bin'
def state(m):
    c=m.c; return (c.rd(ST),c.rd(0x800aed80,1),c.rd(0x800aed81,1),c.rd(0x800aed84,1),c.rd(0x800aed85,1),c.rd(0x800aed8c,1),c.rd(0x20005446,1),bytes(c.u.mem_read(0x20008b8e,9)).hex(),c.rd(0x2000a0bc),c.rd(0x2000a0c0))
seqs={ 'menu':[(715,40)],'presets':[(570,40)],'ant':[(60,160)],'prox':[(740,160)],'nome':[(400,170)],'fs1':[(200,420)],'fs2':[(600,420)],'menu-voltar':[(715,40),(60,40)],'presets-voltar':[(570,40),(60,40)],'vazio':[(200,40)]}
for i in range(9): seqs[f'bloco{i}']=[(60+85*i,285)]
LAY=int(sys.argv[1]); PART=int(sys.argv[2])
def run(P):
    o={}
    for lay in ((LAY,LAY),):
        for k,s in list(seqs.items())[PART::2]:
            m=new_machine(P); calls=[]
            for a in (0x800a39f0,0x2d1e2,0x2d240):
                m.c.stubs[a]=(lambda a:lambda c:calls.append((hex(a),c.r[0])))(a)
            m.c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,2)
            scene(m,tg=T,fs=lay); tr=[]
            for x,y in s:
                try:
                    touch(m,x,y,1); tk(m,1); tr.append(state(m)); touch(m,x,y,0); tk(m,2); tr.append(state(m))
                except Exception as e: tr.append(repr(e)); break
            o[(lay,k)]=(tr,calls,m.img())
    if LAY==0 or PART: return o
    # Lock
    m=new_machine(P); scene(m,lock=1,tg=T); tr=[]
    for x,y in ((60,160),(570,40),(145,285),(715,40)): touch(m,x,y,1); tr.append(state(m)); touch(m,x,y,0); tk(m); tr.append(state(m))
    touch(m,715,40,1); m.t+=900; m.c.wr(0x20008ca4,m.t); touch(m,715,40,0); tk(m); tr.append(state(m)); o['trava']=(tr,[],m.img())
    # Slides the finger off the key
    m=new_machine(P); scene(m,tg=T); touch(m,570,40,1); tk(m); a=m.img(); touch(m,570,200,1); tk(m); o['solta']=([state(m)],[],m.img()); 
    n=[0]; h=m.c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); m.c.u.ctl_flush_tb(); m.call(0x3298c,m.c.rd(0x200053a0)); n[0]=0; m.call(0x10074); print(P[-8:],'instrucoes para desenhar a tela',n[0]); 
    return o
a,b=run(A),run(B); ok=0
for k in a:
    same=a[k][:2]==b[k][:2]; ok+=same
    if not same: print('DIFERE',k,'\n ',a[k][:2],'\n ',b[k][:2])
print('iguais',ok,'de',len(a))
all_diffs=[ImageChops.difference(a[k][2],b[k][2]).getbbox() for k in b if k not in('trava','solta') and (b[k][0][-1][1] or b[k][0][-1][0]!=1)]; print('outras telas abertas',len(all_diffs),'com diferenca',sum(d is not None for d in all_diffs))
