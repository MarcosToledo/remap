from scenes import *
import os,signal
from PIL import Image
P='../fw/Ampero_Mini_custom_v0.9.6.bin'; m=new_machine(P); scene(m,tg=T); S=(5,7,8,10); W=Image.new('RGB',(1600,960))
for i,st in enumerate(S):
    if not os.fork():
        signal.alarm(40); screen(m,st)
        try: tk(m,1)
        except Exception as e: print(st,e)
        m.img().save('/tmp/st%d.png'%st); os._exit(0)
    os.wait()
    try: W.paste(Image.open('/tmp/st%d.png'%st),(800*(i%2),480*(i//2)))
    except Exception as e: print(e)
W.resize((1000,600)).save('/tmp/st.png')
