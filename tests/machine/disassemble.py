import sys; sys.path.insert(0,'/root/work/../../firmware'); sys.dont_write_bytecode=True
import patcher,struct,capstone
fw=patcher.Firmware(); md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB); md.skipdata=True
def d(a,b):
    pend={}
    for i in md.disasm(fw.read(a,b-a),a):
        x=''
        if i.mnemonic in('movw','mov.w') and '#' in i.op_str:
            r,v=i.op_str.split(', #'); 
            try: pend[r]=int(v,0)
            except: pass
        if i.mnemonic=='movt':
            r,v=i.op_str.split(', #'); x=' ; '+hex(pend.get(r,0)|int(v,0)<<16)
        print('%x %s %s%s'%(i.address,i.mnemonic,i.op_str,x))
a,b=(int(x,16) for x in sys.argv[1:3]); d(a,b)
