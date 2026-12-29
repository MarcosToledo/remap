import sys; sys.dont_write_bytecode=True
import config
from demo import *
from PIL import Image
def snap(m,name):
    m.shot(name,m.shown[-1] if m.shown else 0); Image.open(name+'.ppm').rotate(90,expand=True).save(name+'.png')
m=boot(config.BUILT,0)
preset(m,name='STOMP',quick=((1,0,0),(2,0,0),(2,0,1)),values={(1,0):64,(2,0):72,(2,1):45},bpm=88)
c=m.c
print('ptr tables', [hex(c.rd(0x80000014+4*i)) for i in range(20)])
print('touch', [hex(c.rd(0x800000cc+4*i)) for i in range(20)])
screen(m,1); tick(m,1); snap(m,'/root/work/out/s1')
screen(m,2); tick(m,2); snap(m,'/root/work/out/s2')
