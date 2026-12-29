"""Desenha as pecas da tela de tocar da Remap Machine e as converte para o formato do firmware.

Cada peca sai de um HTML (mesmos estilos do prototipo) fotografado pelo Chrome, em RGB565 e
comprimida em linhas de cor igual: (quantidade u8, cor u16). Os degrades sao so verticais, para
que cada linha seja quase toda uma cor.
"""
import math, os, struct, subprocess, sys, tempfile
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True

INK, PANEL, FACE = '#4A4438', '#DED7C5', '#F3EEE1'
JOST = os.path.abspath(os.environ.get('JOST', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fonts')))
DESENHO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'design')
FOTOS = os.path.join(DESENHO, 'rendered')     # pecas ja fotografadas; REMAP_RENDER=1 fotografa de novo com o Chrome
FULL = 0x80427234          # tabela de rotinas da imagem; montar.py troca pela da Machine


def el(x, y, w, h, st='', c='', cls=''):
    return f'<div class="{cls}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{st}">{c}</div>'


def ribs(n, h, c='#7C745F', l='#FBF7EC'):
    return f'<svg width="{n*6}" height="{h}" style="display:block;flex:none">' + ''.join(f'<path d="M{i*6+2} 1V{h-1}" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/><path d="M{i*6+4.2} 1V{h-1}" stroke="{l}" stroke-width="1.4"/>' for i in range(n)) + '</svg>'


def cap(x, y, w, h, v='k', d=0, r=13, c=''):
    return el(x, y, w, h, f'border-radius:{r}px', c, f'cap {v}' + ' dn' * d)


def facetas(w, h, cx):
    o = ''
    for i, op in enumerate((.05, 0, .12, 0, .08, .16, 0, .06)):
        p = lambda a: '%.1f %.1f' % (cx + 900 * math.cos((-180 + 22.5 * a) * math.pi / 180), h + 34 + 900 * math.sin((-180 + 22.5 * a) * math.pi / 180))
        o += f'<path d="M{cx} {h+34}L{p(i)}L{p(i+1)}z" fill="#fff" opacity="{op}"/>'
    return f'<svg width="{w}" height="{h}" style="position:absolute;left:0;top:0">{o}</svg>'


def lista():
    """nome -> (largura, altura, html). Teclas: 5 px de margem dos lados, 1 em cima e 14 embaixo (altura da tecla e sombra)."""
    p = {}; fundo = lambda w, h, cor, c: el(0, 0, w, h, f'background:{cor};overflow:hidden', c)
    for v in ('k', 'off', 'on', 'luz'):
        for d in (0, 1):
            p[f'{v}{d}'] = (110, 85, cap(5, 1, 100, 70, v, d))
            if v != 'k':                                       # com a moldura de escolhido: 7 px em volta, 11 embaixo
                p[f'esc_{v}{d}'] = (114, 88, el(0, 0, 114, 88, 'border:3px solid #4A4438;border-radius:20px;background:#F8F4E9') + cap(7, 7, 100, 70, v, d, 14))
    p['vidro'] = (110, 105, el(5, 5, 100, 90, 'border-radius:22px', '', 'vidro'))
    for d in (0, 1):
        p[f'edit{d}'] = (112, 48, fundo(112, 48, '#12110E', cap(5, 1, 102, 40, 'esc', d, 10)))
        p[f'fs0{d}'] = (384, 148, cap(8, 8, 368, 174, 'fsoff fs', d, 24))
        for i, cx in enumerate((64, 304)):
            p[f'fs1{d}{i}'] = (384, 148, cap(8, 8, 368, 174, 'luz fs', d, 24, facetas(368, 174, cx)))
        punho = lambda w, h, r, c: cap(0, 0, w, h, 'k', d, r, c)
        p[f'punho{d}'] = (54, 64, fundo(54, 64, FACE, punho(54, 50, 11, ribs(6, 28))))
        p[f'punhov{d}'] = (68, 66, punho(68, 52, 12, ribs(7, 28)))
    W = 210
    p['regua'] = (224, 233, cap(5, 1, 214, 218, 'k', 0, 16, el(9, 9, W - 18, 96, 'border-radius:12px;background:#12110E;box-shadow:inset 0 5px 7px #000,0 2px 0 #FFFDF6')
                 + el(14, 154, W - 28, 16, 'border-radius:9px;background:#2B2820;box-shadow:0 2px 0 #FFFDF6')))
    p['trilho'] = (100, 19, el(0, 0, 100, 16, 'border-radius:9px;background:#2B2820;box-shadow:0 2px 0 #F6F1E3'))
    for i, (cor, bg) in enumerate(((INK, FACE), ('#F6EDD6', '#4A4438'))):      # barra do "segure"
        p[f'barra{i}'] = (50, 11, fundo(50, 11, bg, el(0, 0, 50, 11, f'border:2px solid {cor};border-radius:9px')))
    for i, (cor, bg) in enumerate(((INK, '#EFE7CE'), ('#1E1A12', '#F7BE59'))):  # etiqueta FS1 / FS2
        p[f'etq{i}'] = (40, 24, fundo(40, 24, bg, el(0, 0, 40, 24, f'border:2px solid {cor};border-radius:7px')))
    p['vaga'] = (244, 62, el(0, 0, 244, 62, 'border:2px dashed #A79F8A;border-radius:14px'))
    return p


LARGAS = ('k', 'off', 'on', 'luz', 'esc_', 'vidro', 'trilho', 'barra', 'etq', 'edit', 'regua')


def fotografa(itens, saida):
    x = y = lin = 0; lugar = {}; html = ''
    for n, (w, h, c) in itens.items():
        if x + w > 1600: x, y, lin = 0, y + lin + 4, 0
        lugar[n] = (x, y, x + w, y + h); lin = max(lin, h)
        html += el(x, y, w, h, 'overflow:hidden', c); x += w + 4
    H = y + lin + 4
    if os.environ.get('REMAP_RENDER') or not os.path.exists(saida):
      os.makedirs(FOTOS, exist_ok=True)
      with tempfile.TemporaryDirectory() as d:
        a = os.path.join(d, 'a.html')
        open(a, 'w').write(f'<!doctype html><meta charset=utf-8><style>@font-face{{font-family:Jost;font-weight:100 900;src:url(file://{JOST}/Jost-variable.ttf)}}{open(DESENHO + "/tela.css").read()}body{{margin:0;background:{PANEL};font-family:Jost;color:{INK}}}*{{box-sizing:border-box;transition:none!important}}.cap.off{{--f:#EFE7CE}}</style>' + html)
        subprocess.run([os.environ.get('CHROME', 'google-chrome'), '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        f'--window-size=1600,{H}', '--screenshot=' + saida, 'file://' + a], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    im = Image.open(saida).convert('RGB')
    return {n: im.crop(b) for n, b in lugar.items()}


def cor565(p):          # vermelho nos bits baixos, como a v0.9.6 espera
    r, g, b = p
    return (b * 31 + 127) // 255 << 11 | (g * 63 + 127) // 255 << 5 | (r * 31 + 127) // 255


def comprime(im, tol=5):
    """Junta vizinhos quase iguais (o Chrome pontilha os degrades) e grava a cor media de cada trecho."""
    w, h = im.size; px = im.load(); o = bytearray()
    for y in range(h):
        x = 0
        while x < w:
            lo = hi = px[x, y]; s = list(lo); n = 1
            while x + n < w and n < 255:
                q = px[x + n, y]; l2 = tuple(map(min, lo, q)); h2 = tuple(map(max, hi, q))
                if any(b - a > tol for a, b in zip(l2, h2)): break
                lo, hi = l2, h2; s = [a + b for a, b in zip(s, q)]; n += 1
            o += struct.pack('<BH', n, cor565(tuple(round(v / n) for v in s))); x += n
    return bytes(o)


def figura(im, em, larga=False):
    """Imagem emWin pronta para gravar no endereco `em`: cabecalho de 20 bytes + dados.
    As largas guardam antes dos dados a largura e a altura desenhadas; o miolo estica ou encolhe."""
    w, h = im.size; d = comprime(im)
    if larga: return struct.pack('<HHHHIIIHH', w, h, w * 2, 16, em + 20, 0, FULL + 28, w, h) + d
    return struct.pack('<HHHHIII', w, h, w * 2, 16, em + 20, 0, FULL) + d


# ---- letras ----
def fonte(glifos, H, base, cab, em, bits=2):
    """glifos: {codigo: (mascara L, avanco)}, faixa contigua. `cab`: 36 bytes de uma fonte da v0.9.6."""
    cods = sorted(glifos); infos = b''; bm = b''; ini = em + 36 + 12 + 8 * len(cods); per = 8 // bits; mx = (1 << bits) - 1
    assert cods == list(range(cods[0], cods[-1] + 1))
    g = {}
    for c in cods:
        im, av = glifos[c]; w = im.width; bpl = (w + per - 1) // per; px = im.load(); d = bytearray(bpl * H)
        for y in range(H):
            for x in range(w): d[y * bpl + x // per] |= ((px[x, y] * mx + 127) // 255) << (8 - bits * (x % per + 1))
        g[c] = (w, av, bpl, bytes(d))
    # cada letra comeca e termina com linhas vazias: o fim de uma serve de comeco da outra
    ponta = lambda d: len(d) - len(d.lstrip(b'\0')); fim = lambda d: len(d) - len(d.rstrip(b'\0'))
    onde = {}; falta = sorted({v[3] for v in g.values() if any(v[3])}, key=lambda d: (-fim(d), d))
    while falta:
        s = fim(bm); d = min(falta, key=lambda d: (-min(s, ponta(d)), -fim(d), d)); falta.remove(d); onde[d] = len(bm) - min(s, ponta(d)); bm = bm[:onde[d]] + d
    maior = max([len(v[3]) for v in g.values() if not any(v[3])] or [0]); vazio = len(bm) - fim(bm)
    if maior: bm += bytes(max(0, maior - fim(bm)))
    for c in cods:
        w, av, bpl, d = g[c]; em_ = onde.get(d, vazio); assert bm[em_:em_ + len(d)] == d
        infos += struct.pack('<BBBBI', w, av, bpl, 0, ini + em_)
    h = bytearray(cab); h[24:28] = bytes((H, H, 1, 1)); h[28:32] = struct.pack('<I', em + 36); h[32:35] = bytes((base, base * 7 // 10, base))
    return bytes(h[:36]) + struct.pack('<HHII', cods[0], cods[-1], em + 48, 0) + infos + bm


def jost(peso, px, cods=range(32, 127)):
    """Letras com a altura cortada no maior glifo usado. Devolve ({codigo: (mascara, avanco)}, altura, linha de base)."""
    from PIL import ImageFont
    F = ImageFont.truetype(f'{JOST}/Jost-{peso}.ttf', px); bb = {c: F.getbbox(chr(c), anchor='ls') for c in cods}
    top = -min(b[1] for b in bb.values()); bot = max(b[3] for b in bb.values()); g = {}
    for c, b in bb.items():
        l = min(0, b[0]); im = Image.new('L', (max(b[2] - l, 1), top + bot))
        ImageDraw.Draw(im).text((-l, top), chr(c), font=F, fill=255, anchor='ls'); g[c] = (im, round(F.getlength(chr(c))) - l)
    return g, top + bot, top


def icones(tmp, lado):
    """Os 9 blocos, na ordem do firmware (FX1 FX2 AMP NR CAB EQ FX3 DLY RVB), como letras 'A' a 'I'. No jogo grande vem ainda:
    J liga, K L < > de 24, M N de 36, O P ^ v de 36, Q R < > de 50, S T triangulos para cima e para baixo."""
    import json
    IC = json.loads(open(DESENHO + '/ic.js').read().split('=', 1)[1].strip().rstrip(';')); H = 52 if lado > 42 else lado; it = {}
    def poe(w, svg): it[65 + len(it)] = (w, H, el(0, 0, w, H, 'background:#000;color:#fff;display:flex;align-items:center;justify-content:center', svg))
    for n in ('fx', 'fx', 'amp', 'nr', 'cab', 'eq', 'fx', 'dly', 'rvb'):
        poe(lado, IC[n].replace('width="46" height="46"', f'width="{lado}" height="{lado}"'))
    if lado > 42:
        poe(30, '<svg width="30" height="30" viewBox="0 0 32 32" style="display:block"><path d="M16 4v11M9.5 8a10.5 10.5 0 1 0 13 0" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/></svg>')
        ch = lambda d, s: f'<svg width="{s*.62}" height="{s}" viewBox="0 0 12 20" style="flex:none;display:block"><path d="{d}" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        L, R = 'M10 2 2 10l8 8', 'M2 2l8 8-8 8'
        poe(16, ch(L, 24)); poe(16, ch(R, 24)); poe(24, ch(L, 36)); poe(24, ch(R, 36))
        for a in (90, -90): poe(36, f'<div style="transform:rotate({a}deg)">' + ch(L, 36) + '</div>')
        poe(32, ch(L, 50)); poe(32, ch(R, 50))
        for q in ('M4 21h20L14 5z', 'M4 5h20L14 21z'): poe(28, f'<svg width="28" height="26"><path d="{q}" fill="#fff"/></svg>')
    f = fotografa({str(k): v for k, v in it.items()}, tmp)
    return {int(k): (v.convert('L'), v.width) for k, v in f.items()}, H, H // 2


if __name__ == '__main__':
    P = fotografa(lista(), FOTOS + '/pecas.png'); t = 0
    for n, im in P.items(): z = len(figura(im, 0)); t += z; print(n, im.size, z)
    print('figuras', t)
    for a in ((600, 86), (600, 62), (600, 50), (600, 38), (600, 32), (600, 25), (600, 21), (600, 18), (500, 22)):
        g, H, b = jost(*a); f = fonte(g, H, b, bytes(36), 0); print(a, 'altura', H, 'base', b, len(f), max(i.width for i, _ in g.values()))
    
    for z in (48, 42): g, H, b = icones(FOTOS + '/icones-%d.png' % z, z); print('icones', z, len(fonte(g, H, b, bytes(36), 0)))
