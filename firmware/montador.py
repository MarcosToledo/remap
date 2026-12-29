"""Monta um firmware novo a partir do .bin da v0.9.6. Usado pelo Remap OG e pela Remap Machine.

    from montador import Firmware
    fw = Firmware()                                   # confere o SHA-256 da base
    simbolos = fw.codigo(["tela.c"])                  # compila e grava na area livre
    fw.palavra(0x80000018, antigo, simbolos["x"] | 1) # troca um ponteiro
    fw.troca(0x1234, bytes_antigos, bytes_novos)      # toda troca confere o que havia antes
    fw.salva("saida.bin")                             # refaz a soma de verificacao

python3 montador.py  -> autoteste. Nao grava nada na pedaleira.
"""
import hashlib, os, struct, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("REMAP_BASE", os.path.join(AQUI, "..", "work", "base-v0.9.6.bin"))   # build.py cria este arquivo
BASE_SHA256 = "5fee548d6529661c6eb3a3ab380f49ca4b95782f2cdc7281eb63b31f7d00ed22"
SDRAM = 0x80000000
LIVRES = ((0x800B16C0, 0x800B8000), (0x8009C42C, 0x8009F800))   # zeros na v0.9.6; a segunda NAO foi testada em uso
DESVIOS, N_DESVIOS = 0x4C324, 32
CFLAGS = ("--target=thumbv7em-none-eabi -mcpu=cortex-m7 -mthumb -Os -std=c11 -ffreestanding -fno-builtin "
          "-fno-pic -mfloat-abi=soft -fno-common -fno-unwind-tables -fno-asynchronous-unwind-tables "
          "-Wall -Wextra -Werror").split()


def _ligador():
    """O ligador do HSM Studio (linker.py)."""
    sys.path.insert(0, AQUI)
    import linker
    return linker


class Firmware:
    def __init__(self, base=BASE, sha=BASE_SHA256):
        self.fw = bytearray(open(base, "rb").read())
        assert hashlib.sha256(self.fw).hexdigest() == sha, "a base nao e a v0.9.6"
        self.imagem = 48 + struct.unpack_from("<I", self.fw, 48)[0]
        _, self.rom_n, _, self.ram_n = struct.unpack_from("<4I", self.fw, self.imagem)
        self.rom = self.imagem + 0x1C; self.ram = self.rom + self.rom_n
        self.proximo = LIVRES[0][0]

    def onde(self, a, n=1):
        if a >= SDRAM:
            assert a - SDRAM + n <= self.ram_n, hex(a)
            return self.ram + a - SDRAM
        assert a + n <= self.rom_n, hex(a)
        return self.rom + a

    def le(self, a, n):
        o = self.onde(a, n); return bytes(self.fw[o:o + n])

    def troca(self, a, antigo, novo):
        assert len(antigo) == len(novo), "tamanhos diferentes"
        assert self.le(a, len(antigo)) == antigo, "bytes inesperados em 0x%08x" % a
        o = self.onde(a, len(novo)); self.fw[o:o + len(novo)] = novo

    def palavra(self, a, antigo, novo):
        self.troca(a, struct.pack("<I", antigo), struct.pack("<I", novo))

    def dados(self, dados, em=None):
        """Grava em area zerada. Sem `em`, usa a proxima area livre. Devolve o endereco."""
        if em is None:
            em = self.proximo = (self.proximo + 3) & ~3
            assert em + len(dados) <= LIVRES[0][1], "nao cabe: faltam %d bytes" % (em + len(dados) - LIVRES[0][1])
            self.proximo += len(dados)
        self.troca(em, bytes(len(dados)), dados)
        return em

    def codigo(self, fontes, definicoes=()):
        """Compila os .c/.s, liga na area livre e devolve {simbolo: endereco}. Some 1 (Thumb) ao usar."""
        lig = _ligador(); self.proximo = (self.proximo + 3) & ~3; lig.BASE = self.proximo
        with tempfile.TemporaryDirectory() as d:
            objs = []
            for i, f in enumerate(fontes):
                o = os.path.join(d, "%d.o" % i)
                flags = CFLAGS + ["-D" + x for x in definicoes] if f.endswith(".c") else CFLAGS[:3]
                subprocess.run(["clang"] + flags + ["-c", f, "-o", o], check=True)
                objs.append(lig.Object(open(o, "rb").read()))
            blob, simbolos = lig.link(objs)
        assert self.dados(blob) == lig.BASE
        return simbolos

    def desvio(self, a, antigo, alvo, chamada):
        """Troca 4 bytes por um desvio longo ate `alvo`. So resta 1 vaga na v0.9.6."""
        for i in range(N_DESVIOS):
            s = DESVIOS + 8 * i
            if self.le(s, 8) == bytes(8):
                break
        else:
            raise AssertionError("sem vaga de desvio longo")
        self.troca(s, bytes(8), struct.pack("<HHI", 0xF8DF, 0xF000, alvo | 1))
        d = s - (a + 4); sg = d >> 24 & 1
        j1 = (d >> 23 & 1) ^ sg ^ 1; j2 = (d >> 22 & 1) ^ sg ^ 1
        self.troca(a, antigo, struct.pack("<HH", 0xF000 | sg << 10 | d >> 12 & 0x3FF,
                   (0xD000 if chamada else 0x9000) | j1 << 13 | j2 << 11 | d >> 1 & 0x7FF))

    def soma(self):
        return sum(self.fw[48:]) & 0xFF

    def salva(self, saida):
        struct.pack_into("<H", self.fw, 14, self.soma())
        assert len(self.fw) == struct.unpack_from("<I", self.fw, 4)[0] + 48
        open(saida, "wb").write(self.fw)
        return hashlib.sha256(self.fw).hexdigest()


def autoteste():
    f = Firmware(); antes = bytes(f.fw)
    assert struct.unpack_from("<H", f.fw, 14)[0] == f.soma(); print("ok soma da base")
    with tempfile.TemporaryDirectory() as d:
        s = os.path.join(d, "x.bin")
        assert f.salva(s) == BASE_SHA256; print("ok sem mudancas sai identico a base")
        c = os.path.join(d, "t.c"); open(c, "w").write("extern int n; int n=7; int mais(int a){return a+n;}\n")
        sim = f.codigo([c]); assert LIVRES[0][0] <= sim["mais"] < LIVRES[0][1]
        f.salva(s); novo = open(s, "rb").read()
        mud = [i for i in range(len(novo)) if novo[i] != antes[i]]
        a, b = f.onde(LIVRES[0][0]), f.onde(f.proximo - 1)
        assert all(i in (14, 15) or a <= i <= b for i in mud)
        assert struct.unpack_from("<H", novo, 14)[0] == sum(novo[48:]) & 0xFF
        print("ok codigo novo: so mudaram a area livre e a soma")
        try: f.troca(0x100, b"\1\2\3\4\5\6\7\x08", bytes(8)); raise SystemExit("falhou")
        except AssertionError: print("ok recusa bytes inesperados")
        g = Firmware(); g.desvio(0x1000, g.le(0x1000, 4), 0x800B16C0, True)
        try: g.desvio(0x1010, g.le(0x1010, 4), 0x800B16C0, True); raise SystemExit("falhou")
        except AssertionError as e: print("ok desvio:", e)


if __name__ == "__main__":
    autoteste()
