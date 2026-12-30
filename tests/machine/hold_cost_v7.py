from scenes import *
from unicorn import UC_HOOK_CODE
m=new_machine('../out/M8.bin'); scene(m,tg=T,vol=0); c=m.c; c.wr(0x20008c46,0,2); tk(m,3); n=[0]; c.u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1)); c.u.ctl_flush_tb()
def t(k,d=0): m.t+=d; c.wr(0x20008ca4,m.t); n[0]=0; tk(m,1); print(k,'%.2f'%(n[0]/1e6),flush=True)
touch(m,400,180,1); t('apertou'); t('80ms',80); 
for _ in range(4): t('+60',60)
t('abre',300); t('aberta'); touch(m,400,180,0); t('solta'); t('parada'); touch(m,100,400,1); t('aperta regua')
for x in (110,120,130): touch(m,x,400,1); t('arrasta')
