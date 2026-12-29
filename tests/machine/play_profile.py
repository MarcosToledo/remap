import sys
from scenes import *
from unicorn import UC_HOOK_BLOCK,UC_HOOK_CODE
from collections import Counter
m=new_machine(sys.argv[1]); scene(m,tg=T); c=m.c
C=Counter(); cur=['?']
c.u.hook_add(UC_HOOK_BLOCK,lambda u,a,s,_:C.__setitem__((cur[0],a),C[(cur[0],a)]+s/2.6))
def e(n): return lambda u,a,s,_:cur.__setitem__(0,n)
for a,n in {0xfb84:'bitmap',0x10104:'rect',0xfa0c:'texto',0x1092c:'largura'}.items(): c.u.hook_add(UC_HOOK_CODE,e(n),begin=a,end=a)
c.u.ctl_flush_tb(); m.call(0x3298c,c.rd(0x200053a0)); m.call(0x10074)
t=Counter()
for (n,a),v in C.items(): t[n]+=v
print({k:int(v) for k,v in t.items()})
for (n,a),v in C.most_common(22): print(n,hex(a),int(v))
