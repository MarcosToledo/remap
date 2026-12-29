"""The simulated pedal: runs one firmware file in the emulator and answers one JSON command per line.

    python3 pedal.py EDITION FIRMWARE.bin BLANK   (started by studio.py, not meant to be used by hand)

Runs in its own process, so that a firmware that crashes or never returns can be stopped without stopping Studio.
No sound and no real speed: the audio processor is imitated, and the clock is the one Studio sends.
"""
import base64, io, json, os, struct, sys, zlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); TEST = os.path.join(os.path.dirname(HERE), "work", "test")

NAMES = ["CLEAN", "CRUNCH", "STOMP", "LEAD", "AMBIENT", "BASS", "FUNK", "ROCK", "METAL", "BLUES", "CHORUS", "ECHO", "SOLO 1977", "LONG NAME HERE 18"]
SCREENS = {1: "play", 2: "edit", 3: "save", 5: "drum", 6: "looper", 7: "ctrl/exp", 8: "global"}
CLOCK, KNOB, FLASH_USER, RECORD = 0x20008CA4, 0x20008C46, 0x778000, 0x22C


def record(blank, n):
    """One saved preset, as the pedal keeps it: made from the pedal's own blank preset. The last two bytes are the sum."""
    d = bytearray(blank)
    def put(at, *v): struct.pack_into("<%dH" % len(v), d, at, *v)
    d[:19] = NAMES[n].encode().ljust(18) + b"\0"
    put(0x14, 180)                                                             # Preset level
    put(0x212, 60000 // (80 + 10 * n))                                         # Tempo, in ms
    d[0x1AE:0x1B7] = bytes((n >> k & 1) if k not in (2, 4) else 1 for k in range(9))   # Which blocks are on
    put(0x1FA, 0, 1, 0, 0, 0, 0, 0, 2, 2)                                      # FX2 on footswitch 1, delay and reverb on footswitch 2
    for k in range(9): put(0x46 + 30 * k, *(30 + (7 * n + 13 * k + 9 * p) % 60 for p in range(3)))
    models = struct.unpack_from("<9H", d, 0x2E); put(0x216, 1, 2, 2); put(0x21C, models[1], models[2], models[2]); put(0x222, 0, 0, 1)   # Quick controls
    put(RECORD - 2, sum(d[:RECORD - 2]) & 0xFFFF)
    return bytes(d)


class Pedal:
    def __init__(self, edition, path, blank=None):
        folder = os.path.join(TEST, "m" if edition == "machine" else "og"); os.chdir(folder); sys.path.insert(0, folder)
        import scenes, demo
        self.v, self.demo, self.seen = scenes, demo, None; m = self.m = scenes.new_machine(path); c = self.c = m.c
        c.stubs[0x28AB8] = lambda c: (c.wr(scenes.TEMPO, c.r[0], 2), c.r.__setitem__(0, 0))          # The audio processor takes a new tempo
        c.stubs[0xD680] = self.write_flash; self.unhook(0x13990, 0x800B0166)
        for at, value in ((0x1FA, 8), (0x1FC, 9)): c.wr(0x20008700 + at, value, 2)               # The footswitches are CTRL1 and CTRL2
        if blank:
            for n in range(len(NAMES)): self.keep(FLASH_USER + RECORD * n, record(blank, n))
        scenes.scene(m, name=NAMES[0], tg=scenes.T, on=(1, 2, 3)); self.unhook(0x13990); self.knob(158); self.wait(300)
        if blank: self.tap(740, 150); self.tap(740, 150)                                         # Load a preset the way the pedal does
        self.wait(100)

    def unhook(self, *addresses):
        for a in addresses:
            self.c.stubs.pop(a, None); h = self.c.h.pop(a, None)
            if h is not None: self.c.u.hook_del(h); self.c.u.ctl_flush_tb()

    def keep(self, at, data):
        for i, b in enumerate(data): self.m.flash[at + i] = b

    def write_flash(self, c):
        self.keep(c.r[1], bytes(c.u.mem_read(c.r[0], c.r[2]))); c.r[0] = 0

    def wait(self, ms):
        """The pedal's main loop, once for every 60 ms at most"""
        while True:
            step = min(ms, 60); self.m.t += step; self.c.wr(CLOCK, self.m.t); self.demo.tick(self.m, self.c.rd(self.v.ST), 1); ms -= step
            if ms <= 0: return

    def touch(self, x, y, down, ms=30):
        self.v.touch(self.m, min(max(int(x), 0), 799), min(max(int(y), 0), 479), down, 0); self.wait(ms)

    def tap(self, x, y): self.touch(x, y, 1); self.touch(x, y, 0); self.wait(60)

    def key(self, n, ms=80):
        c, m, v = self.c, self.m, self.v
        for event in (1, 4):                                                                     # Pressed, let go
            m.t += ms; c.wr(CLOCK, m.t); c.wr(v.MSG, m.t); c.wr(v.MSG + 4, 0, 2); c.wr(v.MSG + 6, event, 1); c.wr(v.MSG + 7, 0x40 | n, 1)
            m.call(c.rd(0x800000CC + 4 * c.rd(v.ST)) & ~1, v.MSG, 0, name="footswitch"); m.call(0x10074); self.wait(30)

    def knob(self, value): self.c.wr(KNOB, min(max(int(value), 0), 200), 2)

    def view(self):
        """What the screen shows; the picture only when it changed"""
        im = self.m.img().crop((0, 0, 800, 480)); mark = zlib.crc32(im.tobytes()); state = self.c.rd(self.v.ST)
        out = {"screen": SCREENS.get(state, str(state)), "png": None}
        if mark != self.seen: b = io.BytesIO(); im.save(b, "PNG", compress_level=1); out["png"] = base64.b64encode(b.getvalue()).decode(); self.seen = mark
        return out


def blank_record(base):
    """The pedal's own blank preset, taken by saving one on the base firmware"""
    p = Pedal("og", base); got = []; keep = p.write_flash
    p.c.stubs[0xD680] = lambda c: (got.append((c.r[1], bytes(c.u.mem_read(c.r[0], c.r[2])))), keep(c))
    for x, y in ((400, 170), (720, 40), (720, 40)): p.tap(x, y)
    return next(d for at, d in got if len(d) == RECORD and sum(d[:-2]) & 0xFFFF == int.from_bytes(d[-2:], "little"))


def main():
    out = sys.stdout; sys.stdout = sys.stderr                                                    # The harness prints; keep the answers clean
    edition, path = sys.argv[1:3]
    path, blank = os.path.abspath(path), os.path.abspath(sys.argv[3])
    if edition == "blank":
        data = blank_record(path); open(blank, "wb").write(data); return
    p = Pedal(edition, path, open(blank, "rb").read()); say = lambda d: (out.write(json.dumps(d) + "\n"), out.flush())
    say(p.view())
    for line in sys.stdin:
        try:
            for cmd, *args in json.loads(line): {"touch": p.touch, "key": p.key, "knob": p.knob, "wait": p.wait}[cmd](*args)
            say(p.view())
        except Exception as e:
            say({"error": "%s, at 0x%08x" % (str(e) or type(e).__name__, p.c.r[15])}); return


if __name__ == "__main__": main()
