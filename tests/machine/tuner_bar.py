"""The tuner marker must follow the offset that Hotone's own code computes.   python3 tuner_bar.py"""
import struct
from screens_v8 import *
import screens_v8

m = machine(4); c = m.c; offset = c.rd(0x166D8) + 0x15C; c.stubs[0x140F8] = lambda c: c.r.__setitem__(0, 4)      # Where 0x166cc, Hotone's getter, reads it
open_screen(m, 4); places = []
for v in (-80., -45., -8., 0., 12., 37., 90.):
    c.u.mem_write(offset, struct.pack("<f", v)); tk(m, 2); p = m.img().convert("RGB"); row = [p.getpixel((x, 381)) for x in range(64, 532)]
    places.append(sum(x for x, q in enumerate(row) if sum(q) > 400) // max(1, sum(sum(q) > 400 for q in row)))
print("marker follows" if places == sorted(set(places)) else "marker stuck", places)
