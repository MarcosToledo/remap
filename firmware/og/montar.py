"""Monta o RemapOGV4.bin a partir do .bin da v0.9.6:  python3 montar.py SAIDA.bin
Nao grava nada na pedaleira."""
import os, struct, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.environ.get('MONTADOR', os.path.dirname(AQUI))]
import montador
from PIL import Image, ImageDraw, ImageFont
JOST = os.environ.get('JOST', os.path.join(AQUI, '..', '..', 'fonts'))
INI, FIM, VAZIO = 0x8022F050, 0x80285000, 0x80285000      # glifos vazios da fonte de 144 px
CAB2 = 0x80222BD8                                         # cabecalho de uma fonte suavizada (2 bits) da v0.9.6
# fonte da v0.9.6: (altura da linha, linha de base, altura das maiusculas na Jost, peso)
FONTES = {0x801DA0B0: (100, 84, 57, 600), 0x80191AB8: (80, 67, 47, 600), 0x801F5FF4: (60, 51, 36, 600), 0x80162934: (42, 35, 25, 600),
          0x803209A8: (34, 27, 17.8, 500), 0x802F7F64: (30, 23, 15.4, 500), 0x80428C6C: (20, 16, 13, 500),
          0x80386878: (60, 48, 31, 500), 0x804270F4: (32, 25, 20, 500), 0x80424A2C: (24, 19, 15, 500), 0x80131D28: (44, 35, 29, 500)}
MESMO_PASSO = {0x80131D28}                                # nome no teclado do SAVE: letras espacadas, mantem o passo original
CONTROLES = {0x803: (57, 138, 72, 86), 0x804: (0, 138, 57, 86), 0x805: (129, 138, 57, 86), 0x806: (712, 400, 88, 80), 0x807: (712, 284, 88, 80),
             0x812: (820, 0, 10, 10), 0x813: (820, 0, 10, 10), 0x814: (820, 0, 10, 10), 0x815: (820, 0, 10, 10), 0x816: (820, 0, 10, 10),
             0x821: (20, 290, 221, 171), 0x822: (256, 290, 221, 171), 0x823: (492, 290, 220, 171), 0x831: (20, 92, 760, 380)}

SOBRA = 0x80191ADC, 0x8019FA4C                           # desenho das letras 32 a 126 da fonte de 100 px da Hotone, que a Jost substitui
SO_CAIXA_ALTA = {0x80386878}                              # so o titulo CAUTION! usa esta: guarda ate o Z e poupa espaco


def salto(a, alvo, chamada):
    d = alvo - (a + 4); assert -1 << 24 <= d < 1 << 24
    sg = d >> 24 & 1; j1 = (d >> 23 & 1) ^ sg ^ 1; j2 = (d >> 22 & 1) ^ sg ^ 1
    return struct.pack('<HH', 0xF000 | sg << 10 | d >> 12 & 0x3FF, (0xD000 if chamada else 0x9000) | j1 << 13 | j2 << 11 | d >> 1 & 0x7FF)


def mov(r, v, alto):
    """movw (alto=0) ou movt (alto=1)"""
    return struct.pack('<HH', (0xF2C0 if alto else 0xF240) | v >> 12 | (v >> 11 & 1) << 10, (v >> 8 & 7) << 12 | r << 8 | v & 255)


def fonte(cab, em, H, base, cap, peso, passos={}, ate=126):
    """Fonte emWin suavizada, com a mesma altura de linha e linha de base da original."""
    F = ImageFont.truetype(f'{JOST}/Jost-{peso}.ttf', cap / 0.7); infos = b''; bm = b''; ini = em + 48 + (ate - 31) * 8
    for c in map(chr, range(32, ate + 1)):
        passo = passos.get(c)
        if passo:                                          # letra no meio do passo, encolhida so se nao couber
            g = F
            while g.getlength(c) > passo + 1: g = ImageFont.truetype(F.path, g.size - 1)
            w = passo; bpl = (w + 3) // 4; im = Image.new('L', (w, H)); ImageDraw.Draw(im).text((w / 2, base), c, font=g, fill=255, anchor='ms')
        else:
            g = F
            x0, _, x1, _ = F.getbbox(c, anchor='ls'); l = min(0, x0); w = max(x1 - l, 1); bpl = (w + 3) // 4
            im = Image.new('L', (w, H)); ImageDraw.Draw(im).text((-l, base), c, font=F, fill=255, anchor='ls')
        px = im.load(); d = bytearray(bpl * H)
        for y in range(H):
            for x in range(w): d[y * bpl + x // 4] |= (px[x, y] * 3 + 127) // 255 << (6 - 2 * (x % 4))
        infos += struct.pack('<BBBBI', w, passo or round(F.getlength(c)), bpl, 0, ini + len(bm)); bm += d
    h = bytearray(cab); h[24:28] = bytes((H, H, 1, 1)); h[28:32] = struct.pack('<I', em + 36)
    return bytes(h) + struct.pack('<HHII', 32, ate, em + 48, 0) + infos + bm


def largura(fw, cab, c):
    """Passo de um caractere numa fonte da Hotone."""
    p, = struct.unpack('<I', fw.le(cab + 28, 4))
    while p:
        a, b, info, p2 = struct.unpack('<HHII', fw.le(p, 12))
        if a <= c <= b: return fw.le(info + 8 * (c - a), 2)[1]
        p = p2


def rgb(fw, a, velha, nova, passo=4):
    """Troca uma cor escrita como movw + movt (com ou sem condicao), seguidos ou separados por `passo` bytes."""
    r = fw.le(a + 3, 1)[0] & 15
    for alto in (0, 1):
        v, n = (velha >> 16, nova >> 16) if alto else (velha & 0xFFFF, nova & 0xFFFF)
        fw.troca(a + passo * alto, mov(r, v, alto), mov(r, n, alto))


def cores(fw, sim):
    """V3: dourado so no que um footswitch ligou, e o toque no BPM."""
    OURO, LATAO, CINZA, CLARO, RISCO, BRANCO = 0xEFBE73, 0xA5865A, 0x84867B, 0xC6C7B7, 0x5A5D52, 0xFFFFFF
    nop = bytes.fromhex('aff30080')
    def chama(a, nome, resto, n=4):                        # troca a carga da cor por uma chamada; `resto` = onde estava o movt
        fw.troca(a, fw.le(a, 4), salto(a, sim[nome], True)); fw.troca(resto, fw.le(resto, n), nop[:n] if n == 4 else bytes.fromhex('00bf'))
    # as contas que viram a cor de RGB para BGR so deixavam passar os bits do dourado, do latao e do cinza
    for a in (0x800A526A, 0x800A537A, 0x800A5526, 0x800AE1C2, 0x800AE2B8, 0x800AE310, 0x800AE688):
        v = fw.le(a, 4); assert v[2] == 0x3E; fw.troca(a, v, v[:2] + bytes([0x7F, v[3]]))
    for a in (0x800AE1BE, 0x800AE2B4, 0x800AE30C, 0x800AE684):
        v = fw.le(a, 4); assert v[2] == 0x7B; fw.troca(a, v, v[:2] + bytes([0xFF, v[3]]))
    rgb(fw, 0x800A50C2, 0x73BEEF, 0xB7C7C6, 8)             # barra do volume
    rgb(fw, 0x800A523C, OURO, BRANCO, 6); rgb(fw, 0x800A5248, LATAO, CLARO)      # BACK, SAVE e outros botoes
    fw.troca(0x800A52C0, fw.le(0x800A52C0, 6), salto(0x800A52C0, sim['button_line'], True) + bytes.fromhex('00bf'))
    fw.troca(0x800A535E, bytes.fromhex('04bf'), bytes.fromhex('00bf')); chama(0x800A5360, 'edit_power', 0x800A5364)
    rgb(fw, 0x800A5408, OURO, BRANCO, 6)                   # risco do botao de ligar, tocado
    rgb(fw, 0x800A5502, OURO, BRANCO, 8); rgb(fw, 0x800A5514, LATAO, RISCO)      # risco dos parametros na EDIT
    chama(0x800A564E, 'edit_bar', 0x800A5656); chama(0x800A567E, 'edit_icon', 0x800A5682)
    chama(0x800A59A0, 'play_icon', 0x800A59A4); chama(0x800A5AAE, 'play_bar', 0x800A5AB6)
    fw.troca(0x800A50F8, fw.le(0x800A50F8, 4), salto(0x800A50F8, sim['text_button'], False))
    rgb(fw, 0x800AE008, OURO, BRANCO, 16); rgb(fw, 0x800AE00C, LATAO, CINZA, 16); rgb(fw, 0x800AE1F8, OURO, BRANCO, 16)
    rgb(fw, 0x800AE674, LATAO, CINZA, 8)                   # setas de troca de preset; dourado = footswitch apertado
    rgb(fw, 0x800AF75A, LATAO, CINZA, 12); rgb(fw, 0x800AFE9A, LATAO, CINZA, 14)                 # etiquetas FS1 e FS2
    rgb(fw, 0x800B05F0, LATAO, CINZA, 14); rgb(fw, 0x800B0548, OURO, BRANCO, 8); rgb(fw, 0x800B0780, OURO, CLARO)
    fw.troca(0x800AE1BA, salto(0x800AE1BA, 0x800A4D36, True), salto(0x800AE1BA, sim['menu_text'], True))
    alvo = sim['menu_line'] | 1
    fw.troca(0x800AE1D2, mov(1, 0x15E3, 0), mov(1, alvo & 0xFFFF, 0)); fw.troca(0x800AE1D6, mov(1, 1, 1), mov(1, alvo >> 16, 1))
    fw.troca(0x800AE432, salto(0x800AE432, 0x800A4CD0, True), salto(0x800AE432, sim['bpm_label'], True))
    fw.troca(0x800AEA40, fw.le(0x800AEA40, 4), salto(0x800AEA40, sim['bpm_zone'], False))


def monta(saida, nome='RemapOGV4'):
    fw = montador.Firmware(); em = INI; pares = []
    for a in range(0x80286590, 0x802869F0, 8):             # junta os glifos vazios num canto que continua zerado
        w, av, bpl, z, p = struct.unpack('<BBBBI', fw.le(a, 8))
        if z == 0 and INI <= p < 0x80286590:
            assert not any(fw.le(p, min(bpl * 144, 0x80286590 - p))); fw.palavra(a + 4, p, VAZIO)
    assert not any(fw.le(INI, 0x80286590 - INI))
    for velha, (H, base, cap, peso) in FONTES.items():
        assert fw.le(velha + 24, 2) == bytes((H, H))
        if velha in MESMO_PASSO: continue
        ate = 90 if velha in SO_CAIXA_ALTA else 126
        d = fonte(fw.le(CAB2, 36), em, H, base, cap, peso, ate=ate)
        fw.dados(d, em); pares.append('{0x%xu, 0x%xu, %d}' % (velha, em, ate)); em = em + len(d) + 3 & ~3
    for velha in MESMO_PASSO:                              # esta nao cabe no espaco livre: vai por cima das letras que sairam de uso
        H, base, cap, peso = FONTES[velha]; onde = SOBRA[0]
        d = fonte(fw.le(CAB2, 36), onde, H, base, cap, peso, {chr(c): largura(fw, velha, c) for c in range(32, 127)}); assert len(d) <= SOBRA[1] - onde
        fw.troca(onde, fw.le(onde, len(d)), d); pares.append('{0x%xu, 0x%xu, 126}' % (velha, onde))
    assert em <= FIM, em - FIM
    open(os.path.join(AQUI, 'letras.h'), 'w').write('/* gerado por montar.py */\n#define JOST_PARES {%s}\n' % ', '.join(pares))
    sim = fw.codigo([os.path.join(AQUI, 'remap.c')])
    for velha in FONTES: fw.palavra(velha, 0xE5E9, sim['letter_draw'] | 1); fw.palavra(velha + 4, 0xE8C5, sim['letter_width'] | 1)
    # tela de tocar: VOL fica mais largo na Jost e encostava no numero; comeca 10 px antes
    fw.troca(0x800AEF12, bytes.fromhex('b021'), bytes.fromhex('a621'))
    fw.palavra(0x8000001C, 0x800AF3D9, sim['edit_tick'] | 1)
    fw.palavra(0x43484, 0x4779D, sim['adjust_dialog'] | 1)  # quem cria a tela de ajuste passa a usar a rotina nova
    for a in range(0x80000B1C, 0x80000CF8, 28):            # posicao dos controles da tela de ajuste
        i, = struct.unpack('<H', fw.le(a + 8, 2))
        if i in CONTROLES: fw.troca(a + 10, fw.le(a + 10, 8), struct.pack('<4h', *CONTROLES.pop(i)))
    assert not CONTROLES, CONTROLES
    # onde o dedo vale para cada regua, e o trecho em que o arrasto vai de 0 a 100% (igual ao risco desenhado)
    for k, (x0, x1) in enumerate(((8, 248), (249, 484), (485, 706))):
        fw.troca(0x80000F20 + 8 * k, struct.pack('<4H', 103 + 201 * k, 368, 295 + 201 * k, 476), struct.pack('<4H', x0, 288, x1, 470))
        fw.troca(0x80000F50 + 8 * k, struct.pack('<4H', 103 + 201 * k, 368, 295 + 201 * k, 476), struct.pack('<4H', 20 + 236 * k, 288, 225 + 236 * k, 470))
    fw.troca(0x43240, bytes.fromhex('6724'), bytes.fromhex('1424'))                        # area do arrasto: comeca em x 20
    fw.troca(0x43242, bytes.fromhex('4ff4b87c'), bytes.fromhex('4ff4907c'))                # e em y 288
    # toque parado na regua: metade esquerda = -1, direita = +1. A Hotone compara x com (origem + 90);
    # as origens passam a ser 40, 276 e 512, e o meio cai no meio de cada regua nova
    fw.troca(0x48070, bytes.fromhex('6d20'), bytes.fromhex('2820'))
    velho = fw.le(0x48058, 4); assert velho == bytes.fromhex('4ff49b70'), velho.hex()       # mov.w r0, #0x136
    fw.troca(0x48058, velho, bytes.fromhex('4ff48a70'))                                    # mov.w r0, #0x114
    # EDIT: desenho por cima do fundo, dica nos cartoes FS1 e FS2, e a janela do 10o lugar volta para cima do VOL
    fw.troca(0x800A0378, salto(0x800A0378, 0x800A57F2, True), salto(0x800A0378, sim['edit_background'], True))
    fw.troca(0x800AF436, salto(0x800AF436, 0x800AFA3C, True), salto(0x800AF436, sim['edit_cards'], True))
    alvo = sim['fs_card'] | 1
    fw.troca(0x800AFB9E, mov(2, 0xFBE1, 0), mov(2, alvo & 0xFFFF, 0)); fw.troca(0x800AFBA6, mov(2, 0x800A, 1), mov(2, alvo >> 16, 1))
    fw.palavra(0x7B10, 0x42BE9, sim['edit_dialog'] | 1)
    fw.troca(0x800009B8, struct.pack('<5h', 0x80C, 636, 600, 140, 122), struct.pack('<5h', 0x80C, 632, 228, 148, 126))
    cores(fw, sim)
    # V4: controles rapidos em volta das rotinas da tela de tocar
    for onde, velha, nova in ((0x800A39DC, 0x800ADFFE, 'play_paint'), (0x800A39E4, 0x800AE928, 'play_touch'), (0x800A3936, 0x800AEC1E, 'play_tick')):
        fw.troca(onde, salto(onde, velha, True), salto(onde, sim[nova], True))
    fw.palavra(0x80000030, 0x57B5, sim['exp_tick'] | 1)
    fw.troca(0x8009F800, b'CUSTOM v0.9.6(HSM 1.1)'.ljust(28, b'\0'), (nome + ' (HSM 1.1)').encode().ljust(28, b'\0'))
    sha = fw.salva(saida)
    print(f'letras: {em - INI} de {FIM - INI} bytes; codigo: {fw.proximo - montador.LIVRES[0][0]} bytes'); print(saida, sha)
    return sim


if __name__ == '__main__': monta(sys.argv[1])
