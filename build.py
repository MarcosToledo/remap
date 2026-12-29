"""Builds Remap from source, on top of your own copy of Hotone's official V2.2.

    python3 build.py "Ampero Mini_firmware_V2.2.zip"            # both editions
    python3 build.py "Ampero Mini_firmware_V2.2.zip" og         # only Remap OG
    python3 build.py "Ampero Mini_firmware_V2.2.zip" machine    # only Remap Machine

Results go to work/. Needs clang and Pillow. Nothing is sent to the pedal.
"""
import hashlib, os, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "work")
sys.path.insert(0, os.path.join(HERE, "tools"))
import delta

EDITIONS = {"og": "RemapOGV4.bin", "machine": "RemapMachineV7.bin"}


def main(args):
    if not args or any(a not in EDITIONS for a in args[1:]): raise SystemExit(__doc__)
    os.makedirs(WORK, exist_ok=True); base = os.path.join(WORK, "base-v0.9.6.bin")
    patch = open(os.path.join(HERE, "patches", "base-v0.9.6.remap"), "rb").read()
    official = delta.official(args[0]); open(base, "wb").write(delta.apply(official, patch))
    released = dict(reversed(l.split()) for l in open(os.path.join(HERE, "patches", "SHA256SUMS")))
    for name in args[1:] or EDITIONS:
        out = os.path.join(WORK, EDITIONS[name])
        subprocess.run([sys.executable, os.path.join(HERE, "firmware", name, "montar.py"), out],
                       check=True, env={**os.environ, "REMAP_BASE": base})
        new = open(out, "rb").read(); open(out[:-4] + ".remap", "wb").write(delta.make(official, new))      # the shareable differences
        same = hashlib.sha256(new).hexdigest() == released.get(EDITIONS[name])
        print("%s: %s" % (EDITIONS[name], "identical to the released build" if same else "DIFFERENT from the released build (expected if you changed something)"))


if __name__ == "__main__": main(sys.argv[1:])
