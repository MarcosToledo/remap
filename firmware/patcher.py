"""Builds a new firmware on top of the v0.9.6 .bin. Used by Remap OG and Remap Machine.

    from patcher import Firmware
    fw = Firmware()                                   # checks the SHA-256 of the base
    symbols = fw.code(["screen.c"])                 # compiles and writes to the free area
    fw.word(0x80000018, old, symbols["x"] | 1)     # replaces a pointer
    fw.replace(0x1234, old_bytes, new_bytes)            # every change checks what was there before
    fw.save("out.bin")                               # redoes the checksum

python3 patcher.py  -> self-test. Writes nothing to the pedal.
"""
import hashlib, os, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("REMAP_BASE", os.path.join(HERE, "..", "work", "base-v0.9.6.bin"))   # Written by build.py
BASE_SHA256 = "5fee548d6529661c6eb3a3ab380f49ca4b95782f2cdc7281eb63b31f7d00ed22"
SDRAM = 0x80000000
FREE = ((0x800B16C0, 0x800B8000), (0x8009C42C, 0x8009F800))   # Zeros in v0.9.6; the second one was NOT tested in use
JUMPS, N_JUMPS = 0x4C324, 32
CFLAGS = ("--target=thumbv7em-none-eabi -mcpu=cortex-m7 -mthumb -Os -std=c11 -ffreestanding -fno-builtin "
          "-fno-pic -mfloat-abi=soft -fno-common -fno-unwind-tables -fno-asynchronous-unwind-tables "
          "-Wall -Wextra -Werror").split()


def _linker():
    """HSM Studio's linker (linker.py)."""
    sys.path.insert(0, HERE)
    import linker
    return linker


def _call(a, target):
    """Thumb BL from a to target."""
    d = target - (a + 4); sg = d >> 24 & 1; j1 = (d >> 23 & 1) ^ sg ^ 1; j2 = (d >> 22 & 1) ^ sg ^ 1
    return struct.pack("<HH", 0xF000 | sg << 10 | d >> 12 & 0x3FF, 0xD000 | j1 << 13 | j2 << 11 | d >> 1 & 0x7FF)


class Firmware:
    def __init__(self, base=BASE, sha=BASE_SHA256):
        self.fw = bytearray(open(base, "rb").read())
        assert hashlib.sha256(self.fw).hexdigest() == sha, "the base is not v0.9.6"
        self.image = 48 + struct.unpack_from("<I", self.fw, 48)[0]
        _, self.rom_n, _, self.ram_n = struct.unpack_from("<4I", self.fw, self.image)
        self.rom = self.image + 0x1C; self.ram = self.rom + self.rom_n
        self.next_free, self.limit = FREE[0]

    def where(self, a, n=1):
        if a >= SDRAM:
            assert a - SDRAM + n <= self.ram_n, hex(a)
            return self.ram + a - SDRAM
        assert a + n <= self.rom_n, hex(a)
        return self.rom + a

    def read(self, a, n):
        o = self.where(a, n); return bytes(self.fw[o:o + n])

    def replace(self, a, old, new):
        assert len(old) == len(new), "sizes differ"
        assert self.read(a, len(old)) == old, "unexpected bytes at 0x%08x" % a
        o = self.where(a, len(new)); self.fw[o:o + len(new)] = new

    def word(self, a, old, new):
        self.replace(a, struct.pack("<I", old), struct.pack("<I", new))

    def data(self, data, at=None):
        """Writes to a zeroed area. Without `at`, uses the next free one. Returns the address."""
        if at is None:
            at = self.next_free = (self.next_free + 3) & ~3
            assert at + len(data) <= self.limit, "does not fit: %d bytes short" % (at + len(data) - self.limit)
            self.next_free += len(data)
        self.replace(at, bytes(len(data)), data)
        return at

    def reclaim(self, a, end, sha):
        """Clears data that nothing uses any more, after checking it is what we expect. The space can then be written to."""
        o = self.where(a, end - a)
        assert hashlib.sha256(self.fw[o:o + end - a]).hexdigest() == sha, "unexpected data at 0x%08x" % a
        self.fw[o:o + end - a] = bytes(end - a)

    def code(self, sources, defines=(), at=None, end=None, known=()):
        """Compiles the .c/.s files, links them in the free area and returns {symbol: address}. Add 1 (Thumb) when using one.
        `at`..`end` picks another zeroed area; `known` = symbols of code already written, which the new code may call."""
        lk = _linker(); self.next_free = (self.next_free + 3) & ~3; lk.BASE = at or self.next_free
        with tempfile.TemporaryDirectory() as d:
            objs = []
            for i, f in enumerate(sources):
                o = os.path.join(d, "%d.o" % i)
                flags = CFLAGS + ["-D" + x for x in defines] if f.endswith(".c") else CFLAGS[:3]
                subprocess.run(["clang"] + flags + ["-c", f, "-o", o], check=True)
                objs.append(lk.Object(open(o, "rb").read()))
            blob, symbols = lk.link(objs, known)
        assert not at or at + len(blob) <= end, "does not fit: %d bytes short" % (at + len(blob) - end)
        assert self.data(blob, at) == lk.BASE
        self.last_size = len(blob)
        return symbols

    def long_jump(self, a, old, target, call):
        """Replaces 4 bytes with a long jump to `target`. Only 1 slot is left in v0.9.6."""
        for i in range(N_JUMPS):
            s = JUMPS + 8 * i
            if self.read(s, 8) == bytes(8):
                break
        else:
            raise AssertionError("no long jump slot left")
        self.replace(s, bytes(8), struct.pack("<HHI", 0xF8DF, 0xF000, target | 1))
        d = s - (a + 4); sg = d >> 24 & 1
        j1 = (d >> 23 & 1) ^ sg ^ 1; j2 = (d >> 22 & 1) ^ sg ^ 1
        self.replace(a, old, struct.pack("<HH", 0xF000 | sg << 10 | d >> 12 & 0x3FF,
                   (0xD000 if call else 0x9000) | j1 << 13 | j2 << 11 | d >> 1 & 0x7FF))

    def move_list_buffer(self):
        """The preset list of v0.9.6 reads each preset into a buffer that ends where the names start, and Hotone's flash driver
        writes 4 bytes past the end: the first name lost its first letters and showed as NO NAME. Gives the buffer its own room."""
        def mov(op, v):                                                       # movw/movt r5, #v
            return struct.pack("<HH", op | (v >> 11 & 1) << 10 | v >> 12, (v >> 8 & 7) << 12 | 5 << 8 | v & 0xFF)
        at = self.data(bytes(0x230))
        self.replace(0x800B01FA, mov(0xF240, 0x0CA9), mov(0xF240, at & 0xFFFF)); self.replace(0x800B0206, mov(0xF2C0, 0x800B), mov(0xF2C0, at >> 16))

    def quiet_alarm(self):
        """Leaving a screen no longer sets off the freeze alarm of v0.9.6 (see shared.c)."""
        target = self.code([os.path.join(HERE, "shared.c")])["alarm_check"]
        self.replace(0x800A027A, _call(0x800A027A, 0x800A1908), _call(0x800A027A, target))

    def checksum(self):
        return sum(self.fw[48:]) & 0xFF

    def save(self, out):
        struct.pack_into("<H", self.fw, 14, self.checksum())
        assert len(self.fw) == struct.unpack_from("<I", self.fw, 4)[0] + 48
        open(out, "wb").write(self.fw)
        return hashlib.sha256(self.fw).hexdigest()


def self_test():
    f = Firmware(); before = bytes(f.fw)
    assert struct.unpack_from("<H", f.fw, 14)[0] == f.checksum(); print("ok base checksum")
    with tempfile.TemporaryDirectory() as d:
        s = os.path.join(d, "x.bin")
        assert f.save(s) == BASE_SHA256; print("ok no changes gives a file identical to the base")
        c = os.path.join(d, "t.c"); open(c, "w").write("extern int n; int n=7; int plus(int a){return a+n;}\n")
        symbols = f.code([c]); assert FREE[0][0] <= symbols["plus"] < FREE[0][1]
        f.save(s); new = open(s, "rb").read()
        changed = [i for i in range(len(new)) if new[i] != before[i]]
        a, b = f.where(FREE[0][0]), f.where(f.next_free - 1)
        assert all(i in (14, 15) or a <= i <= b for i in changed)
        assert struct.unpack_from("<H", new, 14)[0] == sum(new[48:]) & 0xFF
        print("ok new code: only the free area and the checksum changed")
        try: f.replace(0x100, b"\1\2\3\4\5\6\7\x08", bytes(8)); raise SystemExit("failed")
        except AssertionError: print("ok refuses unexpected bytes")
        g = Firmware(); g.long_jump(0x1000, g.read(0x1000, 4), 0x800B16C0, True)
        try: g.long_jump(0x1010, g.read(0x1010, 4), 0x800B16C0, True); raise SystemExit("failed")
        except AssertionError as e: print("ok long jump:", e)


if __name__ == "__main__":
    self_test()
