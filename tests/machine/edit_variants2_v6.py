import edit_v6; from edit_v6 import *
P={'a':A,'b':B}[sys.argv[1]]; src=open('edit_variants.py').read().replace('from edit import *',''); 
lon={0:3,1:5,2:7,3:1,5:1,6:4,7:3,8:2}
CS=[(7,{},dict(tg={6:1,7:2},on=(0,1,2,3,4,5,7))),(8,{},dict(tg={0:3,7:3,8:3},on=(8,),order=(8,7,6,5,4,3,2,1,0))),(4,{4:1},dict(on=(4,))),(5,{},dict(on=(5,))),(2,lon,dict(on=range(9))),(7,lon,dict(tg={n:3 for n in range(9)},on=()))]
g={}; exec(src[:src.index('show(7,')].replace('new_machine(B)','new_machine(P)'),globals())
for i,(s,mod,k) in enumerate(CS):
    if not os.fork():
        signal.alarm(14)
        try: show(s,mod,**k); L[-1].save(f'../out/var_{sys.argv[1]}{i}.png'); print(i,'ok',flush=True)
        except Exception as e: print(i,repr(e),flush=True)
        os._exit(0)
    _,rc=os.wait(); 
    if rc: print(i,'preso',rc,flush=True)
