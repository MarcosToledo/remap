"""Screens that V8 redraws (drum, EXP, global, looper, tuner, save, reset, calibrate, lock, POSITION SELECT).

    python3 screens_v8.py actions drum|exp|global|looper|others   # what each tap changes in the settings
    python3 screens_v8.py leftovers STATE SEED                    # after random taps, the screen must match a full redraw
    python3 screens_v8.py windows                                 # opening every screen again and again must not use up windows
    python3 screens_v8.py save                                    # the record written to flash
"""
import hashlib, json, os, random, struct, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from scenes import *
import emulator
BIN = "../out/M8.bin"; HW = 0x20008700
COVERS = json.load(open(BIN + ".sym"))["covers"]


def machine(state=0):
    m = new_machine(BIN); m.c.stubs[0x800a264c] = lambda c: c.r.__setitem__(0, 2); scene(m, tg=T); c = m.c
    for a in (0x26228, 0xD680): c.stubs[a] = lambda c: None                                       # Saving the calibration, writing to flash
    if state == 9:                                                                                 # Erasing the presets
        for a in (0x7A78, 0x284A4, 0x7644, 0x96C0, 0x33E08): c.stubs[a] = lambda c: None
        c.stubs[0x7A7C] = lambda c: c.r.__setitem__(0, 40)
    c.wr(HW + 0x220, 440, 2); c.wr(HW + 0x554, ord("F")); c.wr(HW + 0x558, 1); c.wr(HW + 0x550, 1); return m


def open_screen(m, s, n=2): screen(m, s); tk(m, n)


def press(m, x, y): touch(m, x, y, 1); tk(m, 1); touch(m, x, y, 0); tk(m, 2)


def drag(m, x0, y0, x1, y1, n=4):
    touch(m, x0, y0, 1); tk(m, 1)
    for k in range(1, n + 1): touch(m, x0 + (x1 - x0) * k // n, y0 + (y1 - y0) * k // n, 1); tk(m, 1)
    touch(m, x1, y1, 0); tk(m, 2)


ACTIONS = {
    "drum": [(5, [("pattern 3", 200, 220), ("scroll", 200, 250, 200, 100), ("rail", 476, 110, 476, 280), ("pattern", 200, 107), ("tempo +", 250, 430), ("tempo -", 60, 430),
                  ("tempo", 110, 430, 280, 430), ("volume +", 560, 430), ("volume", 360, 430, 480, 430), ("sync", 700, 400), ("play", 640, 200), ("stop", 640, 200), ("back", 80, 40)])],
    "exp": [(7, [("tab 2", 300, 105), ("model +", 230, 260), ("model -", 50, 260), ("para +", 230, 420), ("tab 3", 490, 105), ("ctrl 1 fx1", 150, 190), ("ctrl 3 rvb", 740, 410), ("tab 4", 680, 105),
                 ("slot 3", 276, 170), ("model +", 190, 290), ("para +", 190, 420), ("min +", 380, 430), ("min", 250, 390, 340, 390), ("max", 450, 390, 560, 390), ("curve +", 750, 430),
                 ("vol", 480, 170), ("calibrate", 680, 170), ("back", 80, 40)])],
    "global": [(8, [("input +", 230, 260), ("input", 50, 260, 200, 260), ("no cab", 500, 260), ("eq", 140, 400), ("open eq", 520, 400), ("low", 112, 240, 112, 180), ("low freq +", 190, 430),
                    ("mid freq +", 350, 430), ("q +", 460, 430), ("mid", 340, 240, 340, 300), ("high freq +", 640, 430), ("high", 570, 240, 570, 200), ("eq volume", 720, 240, 720, 190), ("back", 80, 40),
                    ("usb", 210, 105), ("rec left", 370, 250), ("rec right", 750, 250), ("rec level", 100, 430, 250, 430), ("monitor", 700, 430), ("fs", 335, 105), ("fs mode", 250, 250), ("fs 3", 500, 250),
                    ("leds", 700, 40), ("led 1", 250, 250), ("led 3", 760, 250), ("display", 460, 105), ("mode", 250, 250), ("language", 500, 250), ("time", 250, 400),
                    ("reset", 710, 105), ("no", 200, 400)])],
    "looper": [(6, [("half", 240, 286), ("reverse", 350, 286), ("drum", 446, 286), ("sync", 545, 286), ("pre", 640, 286), ("post", 735, 286), ("rec +", 700, 120), ("rec", 530, 130, 700, 130),
                    ("loop", 530, 214, 650, 214), ("fs1", 100, 400), ("fs1", 300, 400), ("fs2", 600, 400), ("back", 80, 40)])],
    "others": [(4, [("ref +", 735, 200), ("ref +", 735, 200), ("ref -", 630, 200), ("thru", 680, 280), ("bypass", 680, 350), ("mute", 680, 420), ("back", 80, 40)]),
               (9, [("yes", 600, 400), ("ok", 400, 400)]), (10, [("next", 700, 40), ("back", 80, 40)])],
}


def actions(name):
    for state, steps in ACTIONS[name]:
        m = machine(state); c = m.c; open_screen(m, state)
        snap = lambda: bytes(c.u.mem_read(HW, 0x5A0)); before = snap()
        for label, *a in steps:
            (press if len(a) == 2 else drag)(m, *a); tk(m, 1)
            if (state, label) == (9, "yes"): tk(m, 45)
            now = snap(); print(name, label, "state", c.rd(ST), [(hex(i), before[i], now[i]) for i in range(len(now)) if before[i] != now[i] and not 0x24C <= i < 0x250 and i != 0x54A][:9]); before = now


def leftovers(state, seed, n=14):
    r = random.Random(seed); m = machine(state); c = m.c; open_screen(m, state); bad = compared = 0
    picture = lambda: m.img().crop((0, 0, 800, 480)).convert("RGB")
    for k in range(n):
        if c.rd(ST) != state: open_screen(m, state)
        x, y = r.randrange(10, 790), r.randrange(10, 350 if state == 13 else 470); touch(m, x, y, 1); tk(m, 1)
        if r.random() < .5:
            for _ in range(3): x = min(790, max(5, x + r.randrange(-120, 120))); touch(m, x, y, 1); tk(m, 1)
        if r.random() < .7: touch(m, x, y, 0); tk(m, 2)
        if c.rd(ST) != state: touch(m, x, y, 0); tk(m, 1); continue
        a = picture(); compared += 1
        for b in range(3): c.u.mem_write(emulator.VRAM + b * 0xBB800, b"\x12" * 768000)
        m.call(0x3298C, c.rd(COVERS)); m.call(0x10074); box = ImageChops.difference(a, picture()).getbbox()
        if box: bad += 1; print("tap", k, (x, y), box)
    print("screen", state, "compared", "enough" if compared > n // 2 else compared, "differences", bad)


def windows():
    m = machine(); top = 0
    for r in range(6):
        for s in (3, 4, 5, 6, 7, 8, 9, 10, 13): screen(m, s); tk(m, 1); top = max(top, m.c.rd(COVERS))
        screen(m, 1); tk(m, 1)
    print("windows ok" if 0 < top < 0x400 else "windows leak %#x" % top)


def save():
    m = machine(); c = m.c; out = []; c.stubs[0xD680] = lambda c: out.append((c.r[1], bytes(c.u.mem_read(c.r[0], c.r[2]))))
    open_screen(m, 3)
    for _ in range(17): press(m, 741, 427)
    for x, y in ((57, 215), (133, 215), (133, 427), (57, 320), (209, 215), (57, 427), (57, 215), (533, 40), (533, 40), (605, 40), (712, 40)): press(m, x, y)
    tk(m, 4)
    for a, b in out: print(hex(a), len(b), hashlib.sha256(b).hexdigest()[:16], b[:6])


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    {"actions": lambda: actions(a[0]), "leftovers": lambda: leftovers(int(a[0]), int(a[1])), "windows": windows, "save": save}[what]()
