"""Draws the pieces of the Remap Machine screens and converts them to the firmware format.

Each piece comes from HTML (same styles as the prototype) photographed by Chrome, in RGB565 and
compressed in runs of equal colour: (count u8, colour u16). Gradients are vertical only, so that
each line is almost all one colour.
"""
import math, os, struct, subprocess, sys, tempfile
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True

INK, PANEL, FACE = '#4A4438', '#DED7C5', '#F3EEE1'
JOST = os.path.abspath(os.environ.get('JOST', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fonts')))
DESIGN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'design')
SHOTS = os.path.join(DESIGN, 'rendered')     # Pieces already photographed; REMAP_RENDER=1 photographs them again with Chrome
FULL = 0x80427234          # Table of picture routines; build.py replaces it with the Machine one


def el(x, y, w, h, st='', c='', cls=''):
    return f'<div class="{cls}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{st}">{c}</div>'


def ribs(n, h, c='#7C745F', l='#FBF7EC'):
    return f'<svg width="{n*6}" height="{h}" style="display:block;flex:none">' + ''.join(f'<path d="M{i*6+2} 1V{h-1}" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/><path d="M{i*6+4.2} 1V{h-1}" stroke="{l}" stroke-width="1.4"/>' for i in range(n)) + '</svg>'


def cap(x, y, w, h, v='k', d=0, r=13, c=''):
    return el(x, y, w, h, f'border-radius:{r}px', c, f'cap {v}' + ' dn' * d)


def facets(w, h, cx):
    o = ''
    for i, op in enumerate((.05, 0, .12, 0, .08, .16, 0, .06)):
        p = lambda a: '%.1f %.1f' % (cx + 900 * math.cos((-180 + 22.5 * a) * math.pi / 180), h + 34 + 900 * math.sin((-180 + 22.5 * a) * math.pi / 180))
        o += f'<path d="M{cx} {h+34}L{p(i)}L{p(i+1)}z" fill="#fff" opacity="{op}"/>'
    return f'<svg width="{w}" height="{h}" style="position:absolute;left:0;top:0">{o}</svg>'


def all_pieces():
    """name -> (width, height, html). Keys: 5 px margin on the sides, 1 above and 14 below (key thickness and shadow)."""
    p = {}; backing = lambda w, h, color, c: el(0, 0, w, h, f'background:{color};overflow:hidden', c)
    for v in ('k', 'off', 'on', 'lit'):
        for d in (0, 1):
            p[f'{v}{d}'] = (110, 85, cap(5, 1, 100, 70, v, d))
            if v != 'k':                                       # With the selection frame: 7 px around, 11 below
                p[f'sel_{v}{d}'] = (114, 88, el(0, 0, 114, 88, 'border:3px solid #4A4438;border-radius:20px;background:#F8F4E9') + cap(7, 7, 100, 70, v, d, 14))
    p['glass'] = (110, 105, el(5, 5, 100, 90, 'border-radius:22px', '', 'glass'))
    for d in (0, 1):
        p[f'edit{d}'] = (112, 48, backing(112, 48, '#12110E', cap(5, 1, 102, 40, 'dark', d, 10)))
        p[f'fs0{d}'] = (384, 148, cap(8, 8, 368, 174, 'fsoff fs', d, 24))
        for i, cx in enumerate((64, 304)):
            p[f'fs1{d}{i}'] = (384, 148, cap(8, 8, 368, 174, 'lit fs', d, 24, facets(368, 174, cx)))
        grip = lambda w, h, r, c: cap(0, 0, w, h, 'k', d, r, c)
        p[f'grip{d}'] = (54, 64, backing(54, 64, FACE, grip(54, 50, 11, ribs(6, 28))))
        p[f'gripv{d}'] = (68, 66, grip(68, 52, 12, ribs(7, 28)))
    W = 210
    p['ruler'] = (224, 233, cap(5, 1, 214, 218, 'k', 0, 16, el(9, 9, W - 18, 96, 'border-radius:12px;background:#12110E;box-shadow:inset 0 5px 7px #000,0 2px 0 #FFFDF6')
                 + el(14, 154, W - 28, 16, 'border-radius:9px;background:#2B2820;box-shadow:0 2px 0 #FFFDF6')))
    p['track'] = (100, 19, el(0, 0, 100, 16, 'border-radius:9px;background:#2B2820;box-shadow:0 2px 0 #F6F1E3'))
    for i, (color, bg) in enumerate(((INK, FACE), ('#F6EDD6', '#4A4438'))):      # "Hold" bar
        p[f'bar{i}'] = (50, 11, backing(50, 11, bg, el(0, 0, 50, 11, f'border:2px solid {color};border-radius:9px')))
    for i, (color, bg) in enumerate(((INK, '#EFE7CE'), ('#1E1A12', '#F7BE59'))):  # FS1 / FS2 label
        p[f'tag{i}'] = (40, 24, backing(40, 24, bg, el(0, 0, 40, 24, f'border:2px solid {color};border-radius:7px')))
    p['slot'] = (244, 62, el(0, 0, 244, 62, 'border:2px dashed #A79F8A;border-radius:14px'))
    return p


WIDE = ('k', 'off', 'on', 'lit', 'sel_', 'glass', 'track', 'bar', 'tag', 'edit', 'ruler')


def photograph(items, out):
    x = y = row_h = 0; place = {}; html = ''
    for n, (w, h, c) in items.items():
        if x + w > 1600: x, y, row_h = 0, y + row_h + 4, 0
        place[n] = (x, y, x + w, y + h); row_h = max(row_h, h)
        html += el(x, y, w, h, 'overflow:hidden', c); x += w + 4
    H = y + row_h + 4
    if os.environ.get('REMAP_RENDER') or not os.path.exists(out):
      os.makedirs(SHOTS, exist_ok=True)
      with tempfile.TemporaryDirectory() as d:
        a = os.path.join(d, 'a.html')
        open(a, 'w').write(f'<!doctype html><meta charset=utf-8><style>@font-face{{font-family:Jost;font-weight:100 900;src:url(file://{JOST}/Jost-variable.ttf)}}{open(DESIGN + "/screen.css").read()}body{{margin:0;background:{PANEL};font-family:Jost;color:{INK}}}*{{box-sizing:border-box;transition:none!important}}.cap.off{{--f:#EFE7CE}}</style>' + html)
        subprocess.run([os.environ.get('CHROME', 'google-chrome'), '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        f'--window-size=1600,{H}', '--screenshot=' + out, 'file://' + a], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    im = Image.open(out).convert('RGB')
    return {n: im.crop(b) for n, b in place.items()}


def color565(p):          # Red in the low bits, as v0.9.6 expects
    r, g, b = p
    return (b * 31 + 127) // 255 << 11 | (g * 63 + 127) // 255 << 5 | (r * 31 + 127) // 255


def compress(im, tol=5):
    """Merges almost equal neighbours (Chrome dithers gradients) and stores the average colour of each run."""
    w, h = im.size; px = im.load(); o = bytearray()
    for y in range(h):
        x = 0
        while x < w:
            lo = hi = px[x, y]; s = list(lo); n = 1
            while x + n < w and n < 255:
                q = px[x + n, y]; l2 = tuple(map(min, lo, q)); h2 = tuple(map(max, hi, q))
                if any(b - a > tol for a, b in zip(l2, h2)): break
                lo, hi = l2, h2; s = [a + b for a, b in zip(s, q)]; n += 1
            o += struct.pack('<BH', n, color565(tuple(round(v / n) for v in s))); x += n
    return bytes(o)


def picture(im, at, wide=False):
    """emWin picture ready to be written at address `at`: 20-byte header + data.
    Wide ones store the drawn width and height before the data; their middle stretches or shrinks."""
    w, h = im.size; d = compress(im)
    if wide: return struct.pack('<HHHHIIIHH', w, h, w * 2, 16, at + 20, 0, FULL + 28, w, h) + d
    return struct.pack('<HHHHIII', w, h, w * 2, 16, at + 20, 0, FULL) + d


# ---- Letters ----
def make_font(glyphs, H, base, header, at, bits=2):
    """glyphs: {code: (L mask, advance)}, contiguous range. `header`: 36 bytes of a v0.9.6 font."""
    codes = sorted(glyphs); infos = b''; bm = b''; start = at + 36 + 12 + 8 * len(codes); per = 8 // bits; mx = (1 << bits) - 1
    assert codes == list(range(codes[0], codes[-1] + 1))
    g = {}
    for c in codes:
        im, av = glyphs[c]; w = im.width; bpl = (w + per - 1) // per; px = im.load(); d = bytearray(bpl * H)
        for y in range(H):
            for x in range(w): d[y * bpl + x // per] |= ((px[x, y] * mx + 127) // 255) << (8 - bits * (x % per + 1))
        g[c] = (w, av, bpl, bytes(d))
    # Every letter starts and ends with empty lines: the end of one serves as the start of the next
    head = lambda d: len(d) - len(d.lstrip(b'\0')); tail = lambda d: len(d) - len(d.rstrip(b'\0'))
    where = {}; missing = sorted({v[3] for v in g.values() if any(v[3])}, key=lambda d: (-tail(d), d))
    while missing:
        s = tail(bm); d = min(missing, key=lambda d: (-min(s, head(d)), -tail(d), d)); missing.remove(d); where[d] = len(bm) - min(s, head(d)); bm = bm[:where[d]] + d
    longest = max([len(v[3]) for v in g.values() if not any(v[3])] or [0]); blank = len(bm) - tail(bm)
    if longest: bm += bytes(max(0, longest - tail(bm)))
    for c in codes:
        w, av, bpl, d = g[c]; at_ = where.get(d, blank); assert bm[at_:at_ + len(d)] == d
        infos += struct.pack('<BBBBI', w, av, bpl, 0, start + at_)
    h = bytearray(header); h[24:28] = bytes((H, H, 1, 1)); h[28:32] = struct.pack('<I', at + 36); h[32:35] = bytes((base, base * 7 // 10, base))
    return bytes(h[:36]) + struct.pack('<HHII', codes[0], codes[-1], at + 48, 0) + infos + bm


def jost(weight, px, codes=range(32, 127)):
    """Letters cropped to the tallest glyph used. Returns ({code: (mask, advance)}, height, baseline)."""
    from PIL import ImageFont
    F = ImageFont.truetype(f'{JOST}/Jost-{weight}.ttf', px); bb = {c: F.getbbox(chr(c), anchor='ls') for c in codes}
    top = -min(b[1] for b in bb.values()); bot = max(b[3] for b in bb.values()); g = {}
    for c, b in bb.items():
        l = min(0, b[0]); im = Image.new('L', (max(b[2] - l, 1), top + bot))
        ImageDraw.Draw(im).text((-l, top), chr(c), font=F, fill=255, anchor='ls'); g[c] = (im, round(F.getlength(chr(c))) - l)
    return g, top + bot, top


def icons(tmp, side):
    """The 9 blocks, in firmware order (FX1 FX2 AMP NR CAB EQ FX3 DLY RVB), as letters 'A' to 'I'. The large set also has:
    J power, K L < > at 24, M N at 36, O P ^ v at 36, Q R < > at 50, S T triangles up and down."""
    import json
    IC = json.loads(open(DESIGN + '/icons.js').read().split('=', 1)[1].strip().rstrip(';')); H = 52 if side > 42 else side; it = {}
    def put(w, svg): it[65 + len(it)] = (w, H, el(0, 0, w, H, 'background:#000;color:#fff;display:flex;align-items:center;justify-content:center', svg))
    for n in ('fx', 'fx', 'amp', 'nr', 'cab', 'eq', 'fx', 'dly', 'rvb'):
        put(side, IC[n].replace('width="46" height="46"', f'width="{side}" height="{side}"'))
    if side > 42:
        put(30, '<svg width="30" height="30" viewBox="0 0 32 32" style="display:block"><path d="M16 4v11M9.5 8a10.5 10.5 0 1 0 13 0" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/></svg>')
        ch = lambda d, s: f'<svg width="{s*.62}" height="{s}" viewBox="0 0 12 20" style="flex:none;display:block"><path d="{d}" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        L, R = 'M10 2 2 10l8 8', 'M2 2l8 8-8 8'
        put(16, ch(L, 24)); put(16, ch(R, 24)); put(24, ch(L, 36)); put(24, ch(R, 36))
        for a in (90, -90): put(36, f'<div style="transform:rotate({a}deg)">' + ch(L, 36) + '</div>')
        put(32, ch(L, 50)); put(32, ch(R, 50))
        for q in ('M4 21h20L14 5z', 'M4 5h20L14 21z'): put(28, f'<svg width="28" height="26"><path d="{q}" fill="#fff"/></svg>')
    f = photograph({str(k): v for k, v in it.items()}, tmp)
    return {int(k): (v.convert('L'), v.width) for k, v in f.items()}, H, H // 2


if __name__ == '__main__':
    P = photograph(all_pieces(), SHOTS + '/pieces.png'); t = 0
    for n, im in P.items(): z = len(picture(im, 0)); t += z; print(n, im.size, z)
    print('pictures', t)
    for a in ((600, 86), (600, 62), (600, 50), (600, 38), (600, 32), (600, 25), (600, 21), (600, 18), (500, 22)):
        g, H, b = jost(*a); f = make_font(g, H, b, bytes(36), 0); print(a, 'height', H, 'baseline', b, len(f), max(i.width for i, _ in g.values()))
    
    for z in (48, 42): g, H, b = icons(SHOTS + '/icons-%d.png' % z, z); print('icons', z, len(make_font(g, H, b, bytes(36), 0)))
