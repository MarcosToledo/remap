import sys
from scenes import *
P,O,st=sys.argv[1],sys.argv[2],int(sys.argv[3])
m=new_machine(P); scene(m,tg=T); screen(m,st); tk(m,1); m.img().save(f'../out/t_{O}_{st}.png')
