"""Physical footswitches: same key message on v0.9.6, on V7 and on V7 with the quick controls open."""
from scenes import *
A='../fw/Ampero_Mini_custom_v0.9.6.bin'; B='../out/M7.bin'
def run(P,ab,fs,mode,key,evs,fid):
    m=new_machine(P); c=m.c; log=[]; c.stubs[0x800a264c]=lambda c:c.r.__setitem__(0,mode)
    bs=c.stubs[0x3054]
    c.stubs[0x3054]=lambda c:(log.append(('efeito',c.r[0],c.r[2])),bs(c))
    for a,n in ((0x22d68,'preset'),(0x1f04c,'tap'),(0x27400,'ctrl1'),(0x27224,'ctrl2')): c.stubs[a]=(lambda n:lambda c:log.append((n,c.r[0]&0xffff,c.r[1]&0xffff if n=='preset' else 0)))(n)
    for i in range(12): c.wr(0x20008bda+2*i,{1:1,7:2,8:2}.get(i,0),2)
    for o in (0x1fa,0x1fc,0x202,0x204): c.wr(0x20008700+o,fid,2)
    scene(m,tg=T,fs=fs); tk(m,1)
    if ab:
        touch(m,400,180,1); m.t+=600; c.wr(0x20008ca4,m.t); tk(m,2); touch(m,400,180,0); tk(m,1); assert c.rd(QK,1)==1
    for ev in evs:
        m.t+=80; c.wr(0x20008ca4,m.t); c.wr(MSG,m.t); c.wr(MSG+4,0,2); c.wr(MSG+6,ev,1); c.wr(MSG+7,0x40|key,1)
        s=c.rd(ST); m.call(c.rd(0x800000cc+4*s)&~1,MSG,0,name='tecla'); m.call(0x10074); tk(m,1)
    if c.rd(ST)!=1: return ('estado',c.rd(ST),log)
    r=(c.rd(ST),bytes(c.u.mem_read(0x20008b8e,9)).hex(),c.rd(0x2000a0bc),c.rd(0x2000a0c0),log)
    if ab: 
        a=m.img().copy(); m.call(0x3298c,c.rd(0x200053a0)); m.call(0x10074); r+=(ImageChops.difference(a,m.img()).getbbox(),c.rd(QK,1))
    return r
import json
QK=json.load(open(B+'.sym'))['quick']&~1
PART=int(sys.argv[1]); bad=n=0
for fid in range(PART,24,4):
    for fs in ((1,1),(0,0)):
        for key in (0,1):
            for name,evs in (('clique',(1,4)),('segura',(1,2))):
                if name=='segura' and fid>3: continue
                def r(*k):
                    try: return run(*k)
                    except Exception as e: return repr(e)[:80]
                a=r(A,0,fs,2,key,evs,fid); b=r(B,0,fs,2,key,evs,fid); q=r(B,1,fs,2,key,evs,fid); n+=1
                ok=a==b and (q==a if len(a)<5 or isinstance(a,str) else q[:5]==a[:5] and q[5] is None and q[6]==1)
                bad+=not ok
                print('ok' if ok else 'DIFERE',fid,fs,key,name,a if ok else (a,b,q),flush=True)
print('iguais',n-bad,'de',n)
