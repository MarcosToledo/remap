"""Loads the preset list with Hotone's own flash driver; only the FlexSPI registers are simulated. The driver writes 4 bytes
past the end of what it reads, which the other tests do not show.   python3 preset_list.py BIN"""
import sys
from scenes import *
F = 0x402A8000; NAMES3 = ("MY FIRST", "SECOND", "THIRD")


def record(name):
    b = bytearray(0x22C); b[:18] = name.encode().ljust(18); s = sum(b[:0x22A]) & 0xFFFF; b[0x22A] = s & 255; b[0x22B] = s >> 8; return bytes(b)


def unstub(c, a):
    del c.stubs[a]; h = c.h.pop(a, None)
    if h: c.u.hook_del(h); c.u.ctl_flush_tb()


def flexspi(c, flash, stale):
    now = dict(address=0, size=0, at=0)
    def read(u, access, a, size, value, _):
        o = a - F
        if 0x100 <= o < 0x180:
            p = now["at"] + o - 0x100; v = bytes(flash.get(now["address"] + p + k, 0xFF) if p + k < now["size"] else stale for k in range(4))
        elif o in (0x14, 0xE0, 0xF0): v = {0x14: 0x60, 0xE0: 3, 0xF0: 0xFF}[o].to_bytes(4, "little")      # Data ready, idle, FIFO full
        else: return
        u.mem_write(a, v)
    def write(u, access, a, size, value, _):
        o = a - F
        if o == 0xA0: now.update(address=value, at=0)
        if o == 0xA4: now["size"] = value & 0xFFFF
        if o == 0x14 and value & 0x20 and not value & 0x1E: now["at"] += 8
    c.u.hook_add(UC_HOOK_MEM_READ, read, begin=F, end=F + 0x1FF); c.u.hook_add(UC_HOOK_MEM_WRITE, write, begin=F, end=F + 0x1FF)


for stale in (0, 0x58):
    c = new_machine(sys.argv[1]).c; unstub(c, 0x800B0166); unstub(c, 0x204A0)
    flexspi(c, {0x778000 + 0x22C * i + k: b for i, n in enumerate(NAMES3) for k, b in enumerate(record(n))}, stale)
    c.wr(0x800B0C39, 0, 1); c.wr(0x800B0C38, 0, 1); c.call(0x800B0166)
    got = [bytes(c.u.mem_read(0x800B0ED5 + 19 * c.rd(0x800B0C44 + i, 1), 18)).rstrip().decode("latin1") for i in range(c.rd(0x800B0C40))]
    print("list ok" if got == list(NAMES3) else "list wrong %r" % got)
