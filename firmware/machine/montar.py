"""Monta o RemapMachineV7.bin a partir do .bin da v0.9.6:  python3 montar.py SAIDA.bin
Nao grava nada na pedaleira."""
import os, struct, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.environ.get('MONTADOR', os.path.dirname(AQUI))]
import montador, pecas

INI, FIM = 0x8022F050, 0x80285000      # figuras e letras, depois do ultimo glifo com desenho; ate 0x80286590 fica zerado
VAZIO = 0x80285000
METODOS = 0x80427234                   # rotinas da v0.9.6 para imagem de 16 bits em trechos de cor igual
TELA, EPILOGO = 0x800AE0A0, 0x800AE920


def salto(a, alvo, chamada):
    d = alvo - (a + 4); assert -1 << 24 <= d < 1 << 24
    sg = d >> 24 & 1; j1 = (d >> 23 & 1) ^ sg ^ 1; j2 = (d >> 22 & 1) ^ sg ^ 1
    return struct.pack('<HH', 0xF000 | sg << 10 | d >> 12 & 0x3FF, (0xD000 if chamada else 0x9000) | j1 << 13 | j2 << 11 | d >> 1 & 0x7FF)


def mov(r, v, alto):
    """movw (alto=0) ou movt (alto=1)"""
    return struct.pack('<HH', (0xF2C0 if alto else 0xF240) | v >> 12 | (v >> 11 & 1) << 10, (v >> 8 & 7) << 12 | r << 8 | v & 255)


def monta(saida, nome='RemapMachineV7'):
    fw = montador.Firmware(); cab = fw.le(0x80222BD8, 36); em = INI + 56; pecas.FULL = INI; h = []
    # a fonte de 144 px da v0.9.6 so tem os glifos que usa; os outros apontam para zeros. Junta esses num canto so.
    movidos = 0
    for a in range(0x80286590, 0x802869F0, 8):
        w, av, bpl, z, p = struct.unpack('<BBBBI', fw.le(a, 8))
        if z == 0 and INI <= p < 0x80286590:
            n = min(bpl * 144, 0x80286590 - p)
            assert not any(fw.le(p, n)), 'glifo com desenho em 0x%08x' % p
            fw.palavra(a + 4, p, VAZIO); movidos += 1
    assert not any(fw.le(INI, 0x80286590 - INI))
    for n, im in pecas.fotografa(pecas.lista(), pecas.FOTOS + '/pecas.png').items():
        d = pecas.figura(im, em, n.startswith(pecas.LARGAS)); fw.dados(d, em); h.append(f'#define P_{n.upper()} 0x{em:08x}u'); em = em + len(d) + 3 & ~3
    for n, (peso, px) in {'86': (600, 86), '62': (600, 62), '50': (600, 50), '38': (600, 38), '32': (600, 32), '25': (600, 25), '21': (600, 21), '18': (600, 18), '22': (500, 22), 'ICONE': (0, 48), 'ICONE42': (0, 42)}.items():
        g, H, b = pecas.jost(peso, px, range(32, 96 if px == 86 else 127)) if peso else pecas.icones(pecas.FOTOS + '/icones-%d.png' % px, px)
        d = pecas.fonte(g, H, b, cab, em); fw.dados(d, em); h += [f'#define F_{n} 0x{em:08x}u', f'#define F_{n}_BASE {b}']; em = em + len(d) + 3 & ~3
    assert em <= FIM, 'figuras e letras passaram %d bytes' % (em - FIM)
    open(os.path.join(AQUI, 'pecas.h'), 'w').write('/* gerado por montar.py */\n' + '\n'.join(h) + '\n')
    sim = fw.codigo([os.path.join(AQUI, 'machine.c')])
    for i, f in enumerate(('machine_draw', 'machine_draw_wide')): fw.dados(struct.pack('<I', sim[f] | 1) + fw.le(METODOS + 4, 24), INI + 28 * i)     # como desenhar as pecas
    # a tela de tocar passa a ser desenhada pelo machine.c
    fw.troca(TELA, bytes.fromhex('4ef66450c8f20a00'), salto(TELA, sim['machine_home'], True) + salto(TELA + 4, EPILOGO, False))
    # nome da versao, na tela que mostra a versao
    velho = b'CUSTOM v0.9.6(HSM 1.1)'.ljust(28, b'\0'); fw.troca(0x8009F800, velho, (nome + ' (HSM 1.1)').encode().ljust(28, b'\0'))
    # menu (modo 1) e presets (modo 2): mesma troca, cada um no comeco do seu desenho
    fw.troca(0x800AE05A, fw.le(0x800AE05A, 8), salto(0x800AE05A, sim['machine_menu'], True) + salto(0x800AE05E, EPILOGO, False))
    # edicao: o fundo desenha a tela toda; botoes e textos dela deixam de se pintar; o cartao dos footswitches tem janela propria
    fw.troca(0x800A0378, salto(0x800A0378, 0x800A57F2, True), salto(0x800A0378, sim['machine_edit'], True))
    for a, v, f in ((0x419C, '38b545680446', 'machine_button'), (0x2B1AC, '38b544680546', 'machine_text')):
        fw.troca(a, bytes.fromhex(v) + fw.le(a + 6, 2), struct.pack('<HHI', 0xF8DF, 0xF000, sim[f] | 1))
    assert fw.le(0x800AFB9E, 4) == mov(2, 0xFBE1, 0) and fw.le(0x800AFBA6, 4) == mov(2, 0x800A, 1)
    fw.troca(0x800AFB9E, mov(2, 0xFBE1, 0), mov(2, sim['machine_fs_card'] & 0xFFFF, 0)); fw.troca(0x800AFBA6, mov(2, 0x800A, 1), mov(2, sim['machine_fs_card'] >> 16, 1))
    fw.troca(0x800AF436, salto(0x800AF436, 0x800AFA3C, True), salto(0x800AF436, sim['machine_edit_tick'], True))
    # volume do preset e tempo: o botao do 10o lugar da EDIT, que a v0.9.6 tirava da tela, volta sobre o VOL
    fw.palavra(0x7B10, 0x42BE9, sim['machine_edit_dialog'] | 1)
    lugar = {0x80C: (636, 214, 140, 120), 0x80D: (162, 346, 112, 128), 0x80E: (282, 346, 356, 128), **{0x803 + i: (24 + 153 * (i % 5), 84 + 130 * (i // 5), 140, 120) for i in range(9)}}
    for i in range(2, 14):
        em_ = 0x8000087C + 28 * i; quem, *v = struct.unpack('<5h', fw.le(em_ + 8, 10)); fw.troca(em_ + 8, struct.pack('<5h', quem, *v), struct.pack('<5h', quem, *lugar.pop(quem)))
    assert not lugar
    # os textos com o nome do bloco e do modelo saem de vista: agora estao no proprio bloco
    for em_, v in ((0x80000A44, (0x812, 545, 371, 220, 34)), (0x80000A60, (0x813, 550, 414, 220, 50))): fw.troca(em_, struct.pack('<5h', *v), struct.pack('<5h', v[0], 900, *v[2:]))
    # onde o dedo pega ON/OFF e valores (na v0.9.6 eles ocupavam 22 a 118 e 140 a 512)
    fw.troca(0x80000F08, struct.pack('<8H', 22, 366, 118, 470, 140, 366, 512, 470), struct.pack('<8H', 164, 348, 272, 466, 284, 348, 636, 466))
    # arraste: onde cada bloco aceita ser solto (e os contornos da v0.9.6), e a peca que segue o dedo (com a moldura: 154 x 132)
    for i in range(9):
        for a, v, n in ((0x80000E80, ((89, 216), (229, 356)), ((77, 204), (207, 334))), (0x80000F68, ((99, 206), (239, 346)), ((87, 194), (217, 324)))):
            x0, y0, x1, y1 = struct.unpack('<4H', fw.le(a + 8 * i, 8)); assert (y0, y1) == v[i > 4]
            fw.troca(a + 8 * i, struct.pack('<4H', x0, y0, x1, y1), struct.pack('<4H', x0, n[i > 4][0], x1, n[i > 4][1]))
    for a, v, n in ((0xB74C, '7a20', '8420'), (0xB754, '8c23', '9a23'), (0xB756, '4639', '4d39'), (0xB758, 'a0f13d02', 'a0f14202')): fw.troca(a, bytes.fromhex(v), bytes.fromhex(n))
    # o cartao dos footswitches fica com o FS2 na ponta direita; machine.c cria o do FS1
    fw.troca(0x800AFBAE, bytes.fromhex('7423'), bytes.fromhex('8623')); fw.troca(0x800AFBC0, mov(0, 0x20E, 0), mov(0, 644, 0))
    fw.troca(0x800AFBC4, bytes.fromhex('4ff4b471'), mov(1, 346, 0)); fw.troca(0x800AFBC8, bytes.fromhex('4ff48272'), mov(2, 136, 0))
    # ajuste do efeito: a tela recebe as mensagens por machine_adjust, que desenha tudo; o que nao e tecla nem botao giratorio sai de vista
    fw.palavra(0x43484, 0x4779D, sim['machine_adjust'] | 1)
    fw.troca(0x800AF43A, bytes.fromhex('03202070'), salto(0x800AF43A, sim['machine_tick'], True))
    fora = {0x806: 86, 0x811: 465, 0x812: 282, 0x813: 200, 0x814: 200, 0x815: 180, 0x816: 64, 0x831: 270, 0x833: 300, 0x834: 300}
    lugar = {0x803: (22, 156, 132, 82), 0x804: (12, 78, 776, 74), 0x805: (156, 156, 624, 82), 0x807: (692, 246, 92, 230), **{0x821 + i: (19 + 224 * i, 247, 224, 233) for i in range(3)}}
    for i in range(19):
        em_ = 0x80000B1C + 28 * i; quem, x, y, w, h = struct.unpack('<5h', fw.le(em_ + 8, 10))
        novo = lugar.get(quem) or ((900, y, w, h) if quem in fora else None)
        if quem in fora: assert w == fora[quem]
        if novo: fw.troca(em_ + 8, struct.pack('<5h', quem, x, y, w, h), struct.pack('<5h', quem, *novo))
    # os gestos sobre os botoes giratorios (arrastar = valor; tocar na metade esquerda ou direita = um passo) acompanham as colunas novas
    # na primeira tabela, onde o dedo pega a regua; na segunda, o curso do punho (0 a 100%)
    for base, a, b, y0, y1 in ((0x80000F20, 24, 238, 248, 476), (0x80000F50, 56, 206, 248, 476)):
        for i, v in enumerate(((103, 368, 295, 476), (304, 368, 496, 476), (505, 368, 697, 476))):
            fw.troca(base + 8 * i, struct.pack('<4H', *v), struct.pack('<4H', a + 224 * i, y0, b + 224 * i, y1))
    fw.troca(0x48070, bytes.fromhex('6d20'), bytes.fromhex('1820'))                # 109 -> 24
    fw.troca(0x48058, bytes.fromhex('4ff49b70'), bytes.fromhex('4ff0f800'))        # 310 -> 248
    fw.troca(0x48066, bytes.fromhex('4ff40070'), bytes.fromhex('4ff4ec70'))        # 512 -> 472
    fw.troca(0x48088, bytes.fromhex('5a28'), bytes.fromhex('6b28'))                # metade: 90 -> 107
    # area repintada quando o VOL muda na edicao: a tecla VOL / BPM (era x 637 a 776, y 232 a 353)
    fw.troca(0x800AF490, mov(1, 0x27D, 0), mov(1, 636, 0)); fw.troca(0x800AF494, bytes.fromhex('e822'), bytes.fromhex('d622')); fw.troca(0x800AF498, mov(6, 0x161, 0), mov(6, 340, 0))
    # tela de tocar, onde o dedo pega: PRESETS a partir de 462, MENU de 645; setas ate 122 e a partir de 672; blocos de 85,5 em 85,5 px a partir de x=15
    fw.troca(0x800AE968, bytes.fromhex('b2f51e7f'), bytes.fromhex('b2f5217f')); fw.troca(0x800AEA60, bytes.fromhex('b2f5f07f'), bytes.fromhex('b2f5e77f'))
    fw.troca(0x800AEA4C, bytes.fromhex('2a29'), bytes.fromhex('2929')); fw.troca(0x800AEA52, bytes.fromhex('702a'), bytes.fromhex('7a2a'))
    M = -(-(1 << 37) // 171)
    for a, v, n in ((0x800AEA70, '49f60310', mov(0, M & 0xFFFF, 0)), (0x800AEA74, 'a2f10901', bytes.fromhex('a2f10f01')), (0x800AEA78, 'c2f61470', mov(0, M >> 16, 1)), (0x800AEA7C, '40f20f33', mov(3, 769, 0))):
        fw.troca(a, bytes.fromhex(v), n)
    # menu: linhas a partir de y=88 (era 94)
    fw.troca(0x800AE97A, bytes.fromhex('5e29'), bytes.fromhex('5829')); fw.troca(0x800AE97E, bytes.fromhex('a1f15e00'), bytes.fromhex('a1f15800'))
    # tela de tocar: toque e volta do programa passam por machine.c (BPM marca o tempo, controles rapidos)
    fw.troca(0x800A39E4, salto(0x800A39E4, 0x800AE928, True), salto(0x800A39E4, sim['machine_touch'], True))
    fw.troca(0x800A3936, salto(0x800A3936, 0x800AEC1E, True), salto(0x800A3936, sim['machine_play_tick'], True))
    # partes que a v0.9.6 repinta quando algo muda: agora do tamanho das pecas (e o BPM no lugar novo)
    for i, (v, n) in enumerate((((0, 10, 799, 79), (0, 0, 799, 83)), ((0, 92, 799, 222), (0, 83, 799, 229)), ((600, 84, 799, 124), (132, 84, 400, 132)), ((0, 232, 799, 328), (0, 230, 799, 341)), ((0, 370, 399, 476), (0, 325, 399, 479)), ((400, 370, 799, 476), (400, 325, 799, 479)))):
        fw.troca(0x800AEDA0 + 8 * i, struct.pack('<4h', *v), struct.pack('<4h', *n))
    sha = fw.salva(saida)
    print(f'figuras e letras: {em - INI} de {FIM - INI} bytes; codigo: {fw.proximo - montador.LIVRES[0][0]} bytes; glifos vazios movidos: {movidos}')
    import json; json.dump(sim, open(saida + '.sym', 'w'))
    print(saida, sha); return sim


if __name__ == '__main__':
    monta(sys.argv[1])
