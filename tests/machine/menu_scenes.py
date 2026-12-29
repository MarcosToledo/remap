import sys
from scenes import *
def fill_list(m,n=14,page=0,mov=0,ids=None):
    c=m.c
    for i in range(n): c.wr(0x800b0c44+i,(ids[i] if ids else i),1)
    for i in range(n): c.u.mem_write(0x800b0ed5+19*(ids[i] if ids else i),(('' if NAMES[i%14]=='NO NAME' else NAMES[i%14]) if i!=16 else 'WWWWWWWWWWWWWWWWWW').encode().ljust(18)+b'\0')
    c.wr(0x800b0c40,n); c.wr(0x800b0ca7,page,1); c.wr(0x800b0ca8,mov,1); c._sync()
def mode(m,md,z=0,num=8,**k):
    c=m.c; scene(m,num=num,tg=T); fill_list(m,**k); c.wr(0x800aed80,md,1); c.wr(0x800aed84,int(z>0),1); c.wr(0x800aed85,z,1); c._sync() 
    m.call(0x3298c,c.rd(0x200053a0)); m.call(0x10074); return m.img().crop((0,0,800,480))
if __name__=='__main__':
    m=new_machine(sys.argv[1]); 
    ims=[mode(m,1),mode(m,1,z=9),mode(m,2),mode(m,2,z=0x24),mode(m,2,n=40,page=1,num=16,z=0x21),mode(m,2,mov=4),mode(m,2,n=0),mode(m,2,n=40,page=2,num=35,mov=35)]
    sheet(ims,f'../out/{sys.argv[2]}_mp.png')
