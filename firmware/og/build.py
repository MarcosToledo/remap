"""Builds RemapOGV6.bin from the v0.9.6 .bin:  python3 build.py OUT.bin
Writes nothing to the pedal."""
import os, struct, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.environ.get('PATCHER', os.path.dirname(HERE))]
import patcher
from PIL import Image, ImageDraw, ImageFont
JOST = os.environ.get('JOST', os.path.join(HERE, '..', '..', 'fonts'))
START, END, EMPTY = 0x8022F050, 0x80285000, 0x80285000      # Empty glyphs of the 144 px font
HEADER2 = 0x80222BD8                                         # Header of a smoothed (2-bit) font in v0.9.6
# v0.9.6 font: (line height, baseline, cap height in Jost, weight)
FONTS = {0x801DA0B0: (100, 84, 57, 600), 0x80191AB8: (80, 67, 47, 600), 0x801F5FF4: (60, 51, 36, 600), 0x80162934: (42, 35, 25, 600),
          0x803209A8: (34, 27, 17.8, 500), 0x802F7F64: (30, 23, 15.4, 500), 0x80428C6C: (20, 16, 13, 500),
          0x80386878: (60, 48, 31, 500), 0x804270F4: (32, 25, 20, 500), 0x80424A2C: (24, 19, 15, 500), 0x80131D28: (44, 35, 29, 500)}
SAME_ADVANCE = {0x80131D28}                                # Name on the SAVE keyboard: spaced letters, keeps the original advance
CONTROLS = {0x803: (57, 138, 72, 86), 0x804: (0, 138, 57, 86), 0x805: (129, 138, 57, 86), 0x806: (712, 400, 88, 80), 0x807: (712, 284, 88, 80),
             0x812: (820, 0, 10, 10), 0x813: (820, 0, 10, 10), 0x814: (820, 0, 10, 10), 0x815: (820, 0, 10, 10), 0x816: (820, 0, 10, 10),
             0x821: (20, 290, 221, 171), 0x822: (256, 290, 221, 171), 0x823: (492, 290, 220, 171), 0x831: (20, 92, 760, 380)}

LEFTOVER = 0x80191ADC, 0x8019FA4C                           # Bitmaps of characters 32 to 126 in Hotone's 100 px font, which Jost replaces
CAPS_ONLY = {0x80386878}                              # Only the CAUTION! title uses this one: stops at Z to save space


def jump(a, target, call):
    d = target - (a + 4); assert -1 << 24 <= d < 1 << 24
    sg = d >> 24 & 1; j1 = (d >> 23 & 1) ^ sg ^ 1; j2 = (d >> 22 & 1) ^ sg ^ 1
    return struct.pack('<HH', 0xF000 | sg << 10 | d >> 12 & 0x3FF, (0xD000 if call else 0x9000) | j1 << 13 | j2 << 11 | d >> 1 & 0x7FF)


def mov(r, v, high):
    """movw (high=0) or movt (high=1)."""
    return struct.pack('<HH', (0xF2C0 if high else 0xF240) | v >> 12 | (v >> 11 & 1) << 10, (v >> 8 & 7) << 12 | r << 8 | v & 255)


def make_font(header, at, H, base, cap, weight, advances={}, last=126):
    """Smoothed emWin font, with the same line height and baseline as the original."""
    F = ImageFont.truetype(f'{JOST}/Jost-{weight}.ttf', cap / 0.7); infos = b''; bm = b''; start = at + 48 + (last - 31) * 8
    for c in map(chr, range(32, last + 1)):
        advance = advances.get(c)
        if advance:                                          # Letter centred in its advance, shrunk only if it does not fit
            g = F
            while g.getlength(c) > advance + 1: g = ImageFont.truetype(F.path, g.size - 1)
            w = advance; bpl = (w + 3) // 4; im = Image.new('L', (w, H)); ImageDraw.Draw(im).text((w / 2, base), c, font=g, fill=255, anchor='ms')
        else:
            g = F
            x0, _, x1, _ = F.getbbox(c, anchor='ls'); l = min(0, x0); w = max(x1 - l, 1); bpl = (w + 3) // 4
            im = Image.new('L', (w, H)); ImageDraw.Draw(im).text((-l, base), c, font=F, fill=255, anchor='ls')
        px = im.load(); d = bytearray(bpl * H)
        for y in range(H):
            for x in range(w): d[y * bpl + x // 4] |= (px[x, y] * 3 + 127) // 255 << (6 - 2 * (x % 4))
        infos += struct.pack('<BBBBI', w, advance or round(F.getlength(c)), bpl, 0, start + len(bm)); bm += d
    h = bytearray(header); h[24:28] = bytes((H, H, 1, 1)); h[28:32] = struct.pack('<I', at + 36)
    return bytes(h) + struct.pack('<HHII', 32, last, at + 48, 0) + infos + bm


def advance_of(fw, header, c):
    """Advance of a character in a Hotone font."""
    p, = struct.unpack('<I', fw.read(header + 28, 4))
    while p:
        a, b, info, p2 = struct.unpack('<HHII', fw.read(p, 12))
        if a <= c <= b: return fw.read(info + 8 * (c - a), 2)[1]
        p = p2


def rgb(fw, a, old, new, advance=4):
    """Replaces a colour written as movw + movt (conditional or not), adjacent or `advance` bytes apart."""
    r = fw.read(a + 3, 1)[0] & 15
    for high in (0, 1):
        v, n = (old >> 16, new >> 16) if high else (old & 0xFFFF, new & 0xFFFF)
        fw.replace(a + advance * high, mov(r, v, high), mov(r, n, high))


def colors(fw, symbols):
    """V3: gold only on what a footswitch turned on, and the BPM tap."""
    GOLD, BRASS, GREY, LIGHT, LINE, WHITE = 0xEFBE73, 0xA5865A, 0x84867B, 0xC6C7B7, 0x5A5D52, 0xFFFFFF
    nop = bytes.fromhex('aff30080')
    def call_at(a, name, rest, n=4):                        # Replaces the colour load with a call; `rest` = where the movt was
        fw.replace(a, fw.read(a, 4), jump(a, symbols[name], True)); fw.replace(rest, fw.read(rest, n), nop[:n] if n == 4 else bytes.fromhex('00bf'))
    # The maths that turns RGB into BGR only let the bits of the gold, brass and grey through
    for a in (0x800A526A, 0x800A537A, 0x800A5526, 0x800AE1C2, 0x800AE2B8, 0x800AE310, 0x800AE688):
        v = fw.read(a, 4); assert v[2] == 0x3E; fw.replace(a, v, v[:2] + bytes([0x7F, v[3]]))
    for a in (0x800AE1BE, 0x800AE2B4, 0x800AE30C, 0x800AE684):
        v = fw.read(a, 4); assert v[2] == 0x7B; fw.replace(a, v, v[:2] + bytes([0xFF, v[3]]))
    rgb(fw, 0x800A50C2, 0x73BEEF, 0xB7C7C6, 8)             # Volume bar
    rgb(fw, 0x800A523C, GOLD, WHITE, 6); rgb(fw, 0x800A5248, BRASS, LIGHT)      # BACK, SAVE and other buttons
    fw.replace(0x800A52C0, fw.read(0x800A52C0, 6), jump(0x800A52C0, symbols['button_line'], True) + bytes.fromhex('00bf'))
    fw.replace(0x800A535E, bytes.fromhex('04bf'), bytes.fromhex('00bf')); call_at(0x800A5360, 'edit_power', 0x800A5364)
    rgb(fw, 0x800A5408, GOLD, WHITE, 6)                   # Line of the power button, touched
    rgb(fw, 0x800A5502, GOLD, WHITE, 8); rgb(fw, 0x800A5514, BRASS, LINE)      # Line of the parameters in EDIT
    call_at(0x800A564E, 'edit_bar', 0x800A5656); call_at(0x800A567E, 'edit_icon', 0x800A5682)
    call_at(0x800A59A0, 'play_icon', 0x800A59A4); call_at(0x800A5AAE, 'play_bar', 0x800A5AB6)
    fw.replace(0x800A50F8, fw.read(0x800A50F8, 4), jump(0x800A50F8, symbols['text_button'], False))
    rgb(fw, 0x800AE008, GOLD, WHITE, 16); rgb(fw, 0x800AE00C, BRASS, GREY, 16); rgb(fw, 0x800AE1F8, GOLD, WHITE, 16)
    rgb(fw, 0x800AE674, BRASS, GREY, 8)                   # Preset arrows; gold = footswitch pressed
    rgb(fw, 0x800AF75A, BRASS, GREY, 12); rgb(fw, 0x800AFE9A, BRASS, GREY, 14)                 # FS1 and FS2 labels
    rgb(fw, 0x800B05F0, BRASS, GREY, 14); rgb(fw, 0x800B0548, GOLD, WHITE, 8); rgb(fw, 0x800B0780, GOLD, LIGHT)
    fw.replace(0x800AE1BA, jump(0x800AE1BA, 0x800A4D36, True), jump(0x800AE1BA, symbols['menu_text'], True))
    target = symbols['menu_line'] | 1
    fw.replace(0x800AE1D2, mov(1, 0x15E3, 0), mov(1, target & 0xFFFF, 0)); fw.replace(0x800AE1D6, mov(1, 1, 1), mov(1, target >> 16, 1))
    fw.replace(0x800AE432, jump(0x800AE432, 0x800A4CD0, True), jump(0x800AE432, symbols['bpm_label'], True))
    fw.replace(0x800AEA40, fw.read(0x800AEA40, 4), jump(0x800AEA40, symbols['bpm_zone'], False))


# V5: (state, periodic routine, touch routine or 0, word that holds the dialog routine, dialog routine, new one)
SCREENS = ((8, 0x16E09, 0x17CB9, 0x17CB0, 0x45A91, 'global_dialog'), (7, 0x57B5, 0x6DA5, 0x6D9C, 0x45025, 'exp_dialog'),
           (5, 0x9979, 0x9C39, 0x9C30, 0x43F61, 'drum_dialog'), (6, 0x1C389, 0x1CD8D, 0x1CD84, 0x4456D, 'looper_dialog'),
           (4, 0x2C245, 0x2C4DD, 0x2C4D4, 0x43AD1, 'tuner_dialog'), (3, 0x2635D, 0, 0x264F4, 0x434AD, 'save_dialog'),
           (10, 0xA989, 0, 0xAC30, 0x48255, 'calibrate_dialog'), (9, 0xD4E5, 0, 0xD600, 0x4618D, 'reset_dialog'),
           (13, 0x1BD31, 0, 0x1C010, 0x48521, 'lock_dialog'))


def screens(fw, symbols, at):
    """V5: Hotone's remaining screens, redrawn. The code sits after the letters, in the zeroed area of the 144 px font."""
    new = fw.code([os.path.join(HERE, 'screens.c')], at=at, end=END, known=symbols)
    print(f'screens: {fw.last_size} bytes; free: {END - at - fw.last_size}')
    for state, tick, touch, where, dialog, name in SCREENS:
        fw.word(0x80000014 + 4 * state, tick, new['panel_tick'] | 1); fw.word(where, dialog, new[name] | 1)
        if touch: fw.word(0x800000CC + 4 * state, touch, new['panel_touch'] | 1)
    # Hotone draws the EXP frames, the tuner needle and the reset frame straight on the screen, outside any window
    fw.replace(0x8124, fw.read(0x8124, 2), bytes.fromhex('7047')); fw.replace(0x2BCC0, fw.read(0x2BCC0, 2), bytes.fromhex('7047'))
    fw.replace(0xD506, jump(0xD506, 0xFF1C, True), bytes.fromhex('aff30080'))
    for a in (0xC03C, 0xC05C): fw.replace(a, jump(a, 0xFF1C, True), bytes.fromhex('aff30080'))      # Same for the frames of POSITION SELECT
    # EDIT: new place for a block, and black behind it; overload notice; knob volume
    fw.word(0x8000001C, symbols['edit_tick'] | 1, new['edit_tick5'] | 1); fw.word(0x43478, 0x48829, new['place_dialog'] | 1); fw.word(0x2377C, 0x429E5, new['notice_dialog'] | 1)
    target = new['knob_window'] | 1
    fw.replace(0x800AF1FC, mov(0, 0xF2D9, 0), mov(0, target & 0xFFFF, 0)); fw.replace(0x800AF202, mov(0, 0x800A, 1), mov(0, target >> 16, 1))
    for theme in range(7):
        for k in (0, 3, 12): fw.word(0x80099000 + 128 * theme + 4 * k, 0x0E0E0D, 0)
    symbols.update(new)


def build(out, name='RemapOGV6'):
    fw = patcher.Firmware(); at = START; pairs = []
    for a in range(0x80286590, 0x802869F0, 8):             # Gathers the empty glyphs in a corner that stays zeroed
        w, av, bpl, z, p = struct.unpack('<BBBBI', fw.read(a, 8))
        if z == 0 and START <= p < 0x80286590:
            assert not any(fw.read(p, min(bpl * 144, 0x80286590 - p))); fw.word(a + 4, p, EMPTY)
    assert not any(fw.read(START, 0x80286590 - START))
    for old, (H, base, cap, weight) in FONTS.items():
        assert fw.read(old + 24, 2) == bytes((H, H))
        if old in SAME_ADVANCE: continue
        last = 90 if old in CAPS_ONLY else 126
        d = make_font(fw.read(HEADER2, 36), at, H, base, cap, weight, last=last)
        fw.data(d, at); pairs.append('{0x%xu, 0x%xu, %d}' % (old, at, last)); at = at + len(d) + 3 & ~3
    for old in SAME_ADVANCE:                              # This one does not fit in the free space: goes over the letters no longer in use
        H, base, cap, weight = FONTS[old]; where = LEFTOVER[0]
        d = make_font(fw.read(HEADER2, 36), where, H, base, cap, weight, {chr(c): advance_of(fw, old, c) for c in range(32, 127)}); assert len(d) <= LEFTOVER[1] - where
        fw.replace(where, fw.read(where, len(d)), d); pairs.append('{0x%xu, 0x%xu, 126}' % (old, where))
    assert at <= END, at - END
    open(os.path.join(HERE, 'letters.h'), 'w').write('/* generated by build.py */\n#define JOST_PAIRS {%s}\n' % ', '.join(pairs))
    symbols = fw.code([os.path.join(HERE, 'remap.c')]); symbols = fw.code([os.path.join(HERE, 'panel.c')], known=symbols)
    for old in FONTS: fw.word(old, 0xE5E9, symbols['letter_draw'] | 1); fw.word(old + 4, 0xE8C5, symbols['letter_width'] | 1)
    # Play screen: VOL is wider in Jost and touched the number; it now starts 10 px earlier
    fw.replace(0x800AEF12, bytes.fromhex('b021'), bytes.fromhex('a621'))
    fw.word(0x8000001C, 0x800AF3D9, symbols['edit_tick'] | 1)
    fw.word(0x43484, 0x4779D, symbols['adjust_dialog'] | 1)  # Whatever creates the effect screen now uses the new routine
    for a in range(0x80000B1C, 0x80000CF8, 28):            # Position of the effect screen controls
        i, = struct.unpack('<H', fw.read(a + 8, 2))
        if i in CONTROLS: fw.replace(a + 10, fw.read(a + 10, 8), struct.pack('<4h', *CONTROLS.pop(i)))
    assert not CONTROLS, CONTROLS
    # Where the finger counts for each ruler, and the stretch in which a drag goes from 0 to 100% (same as the drawn line)
    for k, (x0, x1) in enumerate(((8, 248), (249, 484), (485, 706))):
        fw.replace(0x80000F20 + 8 * k, struct.pack('<4H', 103 + 201 * k, 368, 295 + 201 * k, 476), struct.pack('<4H', x0, 288, x1, 470))
        fw.replace(0x80000F50 + 8 * k, struct.pack('<4H', 103 + 201 * k, 368, 295 + 201 * k, 476), struct.pack('<4H', 20 + 236 * k, 288, 225 + 236 * k, 470))
    fw.replace(0x43240, bytes.fromhex('6724'), bytes.fromhex('1424'))                        # Drag area: starts at x 20
    fw.replace(0x43242, bytes.fromhex('4ff4b87c'), bytes.fromhex('4ff4907c'))                # And at y 288
    # Tap on the ruler: left half = -1, right half = +1. Hotone compares x with (origin + 90);
    # the origins become 40, 276 and 512, so the split falls in the middle of each new ruler
    fw.replace(0x48070, bytes.fromhex('6d20'), bytes.fromhex('2820'))
    old = fw.read(0x48058, 4); assert old == bytes.fromhex('4ff49b70'), old.hex()       # mov.w r0, #0x136
    fw.replace(0x48058, old, bytes.fromhex('4ff48a70'))                                    # mov.w r0, #0x114
    # EDIT: drawing over the background, hint on the FS1 and FS2 cards, and the window of the 10th slot back over VOL
    fw.replace(0x800A0378, jump(0x800A0378, 0x800A57F2, True), jump(0x800A0378, symbols['edit_background'], True))
    fw.replace(0x800AF436, jump(0x800AF436, 0x800AFA3C, True), jump(0x800AF436, symbols['edit_cards'], True))
    target = symbols['fs_card'] | 1
    fw.replace(0x800AFB9E, mov(2, 0xFBE1, 0), mov(2, target & 0xFFFF, 0)); fw.replace(0x800AFBA6, mov(2, 0x800A, 1), mov(2, target >> 16, 1))
    fw.word(0x7B10, 0x42BE9, symbols['edit_dialog'] | 1)
    fw.replace(0x800009B8, struct.pack('<5h', 0x80C, 636, 600, 140, 122), struct.pack('<5h', 0x80C, 632, 228, 148, 126))
    colors(fw, symbols)
    screens(fw, symbols, at)
    # V4: quick controls around the play screen routines
    for where, old, new in ((0x800A39DC, 0x800ADFFE, 'play_paint'), (0x800A39E4, 0x800AE928, 'play_touch'), (0x800A3936, 0x800AEC1E, 'play_tick')):
        fw.replace(where, jump(where, old, True), jump(where, symbols[new], True))
    fw.replace(0x8009F800, b'CUSTOM v0.9.6(HSM 1.1)'.ljust(28, b'\0'), (name + ' (HSM 1.1)').encode().ljust(28, b'\0'))
    fw.move_list_buffer(); fw.quiet_alarm()                                    # Faults that come from v0.9.6
    sha = fw.save(out)
    print(f'letters: {at - START} of {END - START} bytes; code: {fw.next_free - patcher.FREE[0][0]} bytes'); print(out, sha)
    return symbols


if __name__ == '__main__': build(sys.argv[1])
