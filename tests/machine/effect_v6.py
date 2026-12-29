"""Effect screen: effect.py with the taps of the new screen."""
import json, edit_v6; from edit_v6 import *
import effect
src=open('effect.py').read()
src=src.replace("from edit import *","from edit_v6 import *")
def tr(a,b):
    global src
    assert a in src,a; src=src.replace(a,b)
tr("s.tp(*block_xy(block)); v=","edit.NEW_SCREEN=s.n; s.tp(*block_xy(block)); v=")
tr("s.tp(s.x0,420)\n","s.tp(560 if s.n else s.x0,420); edit.NEW_SCREEN=0\n")
tr("s.tp(20+int(86.5*a[1])+34,124,a)","s.tp(24+int(85.5*a[1])+34,112,a)")
tr("(84,210) if s.n","(84,195) if s.n")
tr("s.tp(470,210,a)","s.tp(470,195,a)"); tr("s.tp(759,180 if pg>k//10 else 390)","s.tp(744,160 if pg>k//10 else 380)")
tr("s.tp(180 if k%2==0 else 540,135+73*(k//2),a)","s.tp(180 if k%2==0 else 540,118+77*(k//2),a)")
tr("s.tp(748 if a[1]>0 else 196,210,a)","s.tp(737 if a[1]>0 else 200,195,a)")
tr("s.tp(750,350,a)","s.tp(737,350,a)"); tr("s.tp(750,315 if a[1]>0 else 385,a)","s.tp(737,290 if a[1]>0 else 420,a)")
tr("22+234*a[1]-(-round(100*f)*213//100)","56+224*a[1]-(-round(100*f)*150//100)"); tr("y=370 if s.n","y=410 if s.n")
exec(compile(src,'effect_v6','exec'))
