from edit import *
import threading,time,collections
m=new_machine(B); c=m.c; scene(m,tg=T); screen(m,2)
threading.Thread(target=lambda:(time.sleep(4),c.u.emu_stop()),daemon=True).start()
safe_tick(m); pc=c.r[15]; print('pc',hex(pc),'lr',hex(c.r[14]),[hex(c.r[i]) for i in range(14)]); sp=c.r[13]
print([hex(c.rd(sp+4*i)) for i in range(60) if (c.rd(sp+4*i)&1) and (0x4000<c.rd(sp+4*i)<0x4d000 or 0x800a0000<c.rd(sp+4*i)<0x800b8000)])
O=[]
c.u.hook_add(4,lambda u,a,s,_:O.append(a)); c.u.ctl_flush_tb(); c.u.emu_start(pc|1,0x200000,count=300000); C=collections.Counter(O); print([(hex(a),n) for a,n in C.most_common(10)])
print([(hex(a),n) for a,n in C.items() if a>=0x800af000 and a<0x800b16c0][:40])
