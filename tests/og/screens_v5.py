"""Screens that V5 redraws (global, EXP, drum, looper, tuner, save, calibrate, reset, lock, moving a block, notice, knob strip).

    python3 screens_v5.py actions global|exp|drum|looper|others   # what each tap changes in the settings
    python3 screens_v5.py leftovers STATE SEED                    # after random taps, the screen must match a full redraw
    python3 screens_v5.py windows                                 # opening every screen again and again must not use up windows
    python3 screens_v5.py save                                    # the record written to flash
    python3 screens_v5.py over                                    # moving a block, overload notice and knob strip
"""
import hashlib, random, sys
from PIL import ImageChops
from scenes import *
import emulator
BIN = '../out/OG5.bin'; HW = 0x20008700
HANDLE = {3: 0x2000557C, 4: 0x200057EC, 5: 0x20005920, 6: 0x20005B00, 7: 0x20005B68, 8: 0x20005CA0, 9: 0x20005DA4, 10: 0x20005DAC, 13: 0x20006138}


def machine():
    m = new_machine(BIN); scene(m, tg=T, on=(1, 2, 3, 7)); c = m.c
    for a in (0x26228, 0xD680, 0x800B0166, 0x7A78, 0x284A4, 0x7644, 0x96C0, 0x33E08, 0x28FF8): c.stubs[a] = lambda c: None      # Flash, sound and the reset itself
    c.stubs[0x7A7C] = lambda c: c.r.__setitem__(0, 40)
    c.wr(HW + 0x220, 440, 2); c.wr(HW + 0x554, ord('F')); c.wr(HW + 0x558, 1); c.wr(HW + 0x550, 1); return m


def wait(m, n=1):
    for _ in range(n): m.t += 45; m.c.wr(0x20008CA4, m.t); tk(m, 1)


def open_screen(m, s): screen(m, s); wait(m, 6)


def press(m, x, y): touch(m, x, y, 1); wait(m); touch(m, x, y, 0); wait(m, 3)


def drag(m, x0, y0, x1, y1, n=4):
    touch(m, x0, y0, 1); wait(m)
    for k in range(1, n + 1): touch(m, x0 + (x1 - x0) * k // n, y0 + (y1 - y0) * k // n, 1); wait(m)
    touch(m, x1, y1, 0); wait(m, 3)


def picture(m): return m.img().crop((0, 0, 800, 480)).convert('RGB')


ACTIONS = {
    'global': [(8, [('input +', 160, 230), ('input', 30, 230, 150, 230), ('cab left', 500, 220), ('cab right', 770, 220), ('eq', 140, 390), ('open eq', 500, 390), ('low', 30, 180, 150, 180), ('mid +', 370, 160),
                    ('high freq -', 420, 370), ('mid q', 610, 370, 740, 370), ('back', 90, 40), ('usb', 210, 110), ('rec left', 350, 230), ('rec right', 750, 230), ('rec level', 30, 370, 205, 370),
                    ('monitor +', 750, 370), ('fs', 340, 110), ('mode', 250, 220), ('fs 3', 510, 220), ('fs 4', 770, 220), ('scene', 250, 370), ('hold', 510, 370), ('leds', 700, 40), ('led 1', 250, 220),
                    ('led 3', 770, 220), ('active', 250, 370), ('display', 460, 110), ('mode', 250, 220), ('color', 770, 220), ('time', 250, 370), ('tap tempo', 510, 370), ('language', 510, 220),
                    ('about', 590, 110), ('reset', 720, 110), ('no', 200, 400)])],
    'exp': [(7, [('tab 2', 300, 110), ('module +', 240, 250), ('module -', 40, 250), ('para +', 240, 400), ('tab 3', 490, 110), ('ctrl 1 fx1', 150, 190), ('ctrl 3 rvb', 740, 410), ('tab 4', 680, 110), ('target 3', 256, 175),
                 ('module +', 220, 280), ('para +', 220, 420), ('min +', 400, 330), ('min', 280, 330, 380, 330), ('max', 460, 330, 560, 330), ('curve +', 765, 410), ('volume', 480, 170), ('calibrate', 680, 170),
                 ('back', 90, 40)])],
    'drum': [(5, [('pattern 2', 200, 170), ('scroll', 200, 250, 200, 110), ('pattern', 200, 110), ('strip', 452, 110, 452, 290), ('last', 200, 270), ('tempo +', 260, 400), ('tempo', 40, 400, 200, 400),
                  ('volume +', 480, 400), ('volume', 320, 400, 450, 400), ('sync', 670, 390), ('play', 630, 200), ('stop', 630, 200), ('back', 90, 40)])],
    'looper': [(6, [('half', 240, 230), ('reverse', 346, 230), ('drum', 442, 230), ('sync', 545, 230), ('pre', 642, 230), ('post', 735, 230), ('rec', 500, 140, 580, 140), ('loop', 650, 140, 750, 140),
                    ('fs1', 250, 400), ('fs1', 250, 400), ('fs2', 650, 400), ('back', 90, 40)])],
    'others': [(4, [('ref +', 740, 210), ('ref +', 740, 210), ('ref -', 640, 210), ('thru', 680, 280), ('bypass', 680, 350), ('mute', 680, 420), ('back', 90, 40)]),
               (9, [('yes', 600, 400), ('ok', 400, 400)]), (10, [('next', 700, 40), ('back', 90, 40)])],
}


def actions(name):
    for state, steps in ACTIONS[name]:
        m = machine(); c = m.c; open_screen(m, state)
        snap = lambda: bytes(c.u.mem_read(HW, 0x5A0)); before = snap()
        for label, *a in steps:
            (press if len(a) == 2 else drag)(m, *a)
            wait(m, 45 if (state, label) == (9, 'yes') else 6)
            now = snap(); print(name, label, 'state', c.rd(ST), [(hex(i), before[i], now[i]) for i in range(len(now)) if before[i] != now[i] and not 0x24C <= i < 0x250][:9]); before = now


def leftovers(state, seed, n=16):
    r = random.Random(seed); m = machine(); c = m.c; open_screen(m, state); bad = compared = 0
    for k in range(n):
        if c.rd(ST) != state: open_screen(m, state)
        x, y = r.randrange(10, 790), r.randrange(10, 350 if state == 13 else 470); touch(m, x, y, 1); wait(m, 2)
        if r.random() < .5:
            for _ in range(3): x = min(790, max(5, x + r.randrange(-120, 120))); touch(m, x, y, 1); wait(m, 2)
        if r.random() < .7: touch(m, x, y, 0); wait(m, 3)
        if c.rd(ST) != state: touch(m, x, y, 0); wait(m); continue
        a = picture(m); compared += 1
        for b in range(3): c.u.mem_write(emulator.VRAM + b * 0xBB800, b'\x12' * 768000)
        m.call(0x3298C, c.rd(HANDLE[state])); m.call(0x10074); box = ImageChops.difference(a, picture(m)).getbbox()
        if box: bad += 1; print('tap', k, (x, y), box)
    print('screen', state, 'compared', 'enough' if compared > n // 2 else compared, 'differences', bad)


def windows():
    m = machine(); top = []
    for r in range(6):
        for s in HANDLE: screen(m, s); tk(m, 1); w = m.c.rd(HANDLE[s])
        screen(m, 1); tk(m, 1); top.append(w)
    print('windows ok' if 0 < max(top) < 0x400 else 'windows leak %s' % [hex(x) for x in top])


def save():
    m = machine(); c = m.c; out = []; c.stubs[0xD680] = lambda c: out.append((c.r[1], bytes(c.u.mem_read(c.r[0], c.r[2]))))
    open_screen(m, 3)
    for _ in range(17): press(m, 745, 415)
    for x, y in ((54, 220), (130, 220), (54, 320), (207, 220), (54, 415), (54, 220), (60, 120), (284, 220), (514, 40), (514, 40), (588, 40), (705, 40)): press(m, x, y)
    wait(m, 4)
    for a, b in out: print(hex(a), len(b), hashlib.sha256(b).hexdigest()[:16], b[:8])


def over():
    m = machine(); c = m.c; screen(m, 2); wait(m, 3); order = lambda: [c.rd(0x200089F6 + 2 * i, 2) for i in range(9)]
    tap(m, 240, 150); tap(m, 240, 150); wait(m, 4); print('open', c.rd(0x20005442, 1), order()); press(m, 90, 40); print('back', c.rd(0x20005442, 1), order())
    tap(m, 240, 150); tap(m, 240, 150); wait(m, 4); press(m, 550, 290); wait(m, 3); print('moved', c.rd(0x20005442, 1), order())
    c.stubs[0x138C8] = lambda c: c.wr(c.r[0], 0x700)
    for _ in range(12): m.t += 250; c.wr(0x20008CA4, m.t); m.call(0x236C8)
    m.call(0x10074); a = picture(m); touch(m, 400, 320, 1); wait(m); print('notice', c.rd(0x20005294) != 0xFFFF, 'lit', ImageChops.difference(a, picture(m)).getbbox())
    touch(m, 400, 320, 0); wait(m, 2); print('closed', c.rd(0x20005294) == 0xFFFF)
    screen(m, 1); wait(m, 16); a = picture(m).crop((0, 90, 800, 220)); c.wr(0x20008C46, 130, 2); wait(m, 3); b = picture(m).crop((0, 90, 800, 220)); print('knob strip', a != b)
    wait(m, 45); print('gone', a == picture(m).crop((0, 90, 800, 220)))


if __name__ == '__main__':
    what, *a = sys.argv[1:]
    {'actions': lambda: actions(a[0]), 'leftovers': lambda: leftovers(int(a[0]), int(a[1])), 'windows': windows, 'save': save, 'over': over}[what]()
