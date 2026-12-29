from effect import *
for P in ('../out/OG2.bin','../out/OG3.bin'):
    m=new_machine(P); scene(m,tg=T,on=(1,2,3,7)); screen(m,2); tk(m,2)
    for x in (210,365): tap(m,x,165); tk(m,2); print(P,x,sorted(((n,'%02x%02x%02x'%v) for n,v in rest(m).crop((35,365,105,425)).getcolors(9999)),reverse=True)[:4])
    m.call(0x3298c,m.c.rd(0x2000547c)); m.call(0x32992,m.c.rd(0x2000547c)); m.call(0x10074); print('inteira',sorted(((n,'%02x%02x%02x'%v) for n,v in rest(m).crop((35,365,105,425)).getcolors(9999)),reverse=True)[:4])
