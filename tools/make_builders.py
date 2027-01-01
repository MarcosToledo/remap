"""Writes dist/<edition>-builder.html from the .remap files:  python3 tools/make_builders.py [folder, default patches]"""
import base64, os, struct, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SIZE = 7598420
STATUS = {
    "RemapOGV6": "This build was tested in an emulator only. It has not run on a real pedal yet. The previous build, Remap OG V5, has.",
    "RemapMachineV9": "This build was tested in an emulator only. It has not run on a real pedal yet. The previous build, Remap Machine V8, has.",
}
TITLE = {"RemapOGV6": "Remap OG V6", "RemapMachineV9": "Remap Machine V9"}
os.makedirs(os.path.join(R, "dist"), exist_ok=True)
page = open(os.path.join(R, "tools", "builder_template.html"), encoding="utf-8").read()
for name in TITLE:
    p = open(os.path.join(R, sys.argv[1] if len(sys.argv) > 1 else "patches", name + ".remap"), "rb").read(); at, extra = struct.unpack_from("<II", p, 68); out = page
    for k, v in {"TITLE": TITLE[name], "NAME": name + ".bin", "STATUS": STATUS[name], "INPUT_SHA": p[4:36].hex(), "OUTPUT_SHA": p[36:68].hex(),
                 "SIZE": str(SIZE), "INSERT_AT": str(at), "INSERT": str(extra), "DELTA": base64.b64encode(p[76:]).decode()}.items():
        assert "@%s@" % k in out, k; out = out.replace("@%s@" % k, v)
    open(os.path.join(R, "dist", name + "-builder.html"), "w", encoding="utf-8", newline="\n").write(out); print(name, len(out))
