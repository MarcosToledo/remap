from effect import *
m=open_screen('../out/OG1.bin'); c=m.c; W=[]
def fw(c):
    d,a,n=c.r[0],c.r[1],c.r[2]; W.append((a,bytes(c.u.mem_read(d,n)))); c.r[0]=0
c.stubs[0xd680]=fw
tap(m,400,290); tap(m,320,420); tk(m,5)
for x in (100,140,180): touch(m,x,420,1); tk(m,1)
touch(m,180,420,0); tk(m,2); print(params(m)); tap(m,705,40)
pre=bytes(c.u.mem_read(0x20008a26+210,10))
print('OK',tap(m,705,40)); tk(m,4); print(c.rd(ST),[(hex(a),len(d),pre in d) for a,d in W],pre.hex())
