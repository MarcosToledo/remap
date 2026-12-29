import sys,os
EM='/root/work/src/fw/tools/emulator'; FW='/root/work/src/fw/firmware'
for p in (EM,FW):
    if p not in sys.path: sys.path.append(p)
HERE=EM; WORK='/root/work/out'; os.makedirs(WORK,exist_ok=True)
OFFICIAL=BUILT=NEW=os.environ.get('BIN','/root/work/fw/Ampero_Mini_custom_v0.9.6.bin')
