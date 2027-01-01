"""Writes dist/<edition>-builder.html from the .remap files:  python3 tools/make_builders.py [folder, default patches]"""
import base64, html, os, re, struct, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SIZE = 7598420
TITLE = {"RemapOGV6": "Remap OG V6", "RemapMachineV9": "Remap Machine V9"}
os.makedirs(os.path.join(R, "dist"), exist_ok=True)


def changes(title):
    """What CHANGELOG.md says about a version, e.g. "Remap OG V6"."""
    edition, version = title.rsplit(" ", 1); log = open(os.path.join(R, "CHANGELOG.md"), encoding="utf-8").read()
    text = re.search(r"- \*\*%s\*\* \([^)]*\): (.*)" % version, log.split("## %s\n" % edition)[1].split("\n## ")[0])[1]
    return text[0].upper() + text[1:]


page = open(os.path.join(R, "tools", "builder_template.html"), encoding="utf-8").read()
for name in TITLE:
    p = open(os.path.join(R, sys.argv[1] if len(sys.argv) > 1 else "patches", name + ".remap"), "rb").read(); at, extra = struct.unpack_from("<II", p, 68); out = page
    for k, v in {"TITLE": TITLE[name], "NAME": name + ".bin", "CHANGES": html.escape(changes(TITLE[name])), "INPUT_SHA": p[4:36].hex(), "OUTPUT_SHA": p[36:68].hex(),
                 "SIZE": str(SIZE), "INSERT_AT": str(at), "INSERT": str(extra), "DELTA": base64.b64encode(p[76:]).decode()}.items():
        assert "@%s@" % k in out, k; out = out.replace("@%s@" % k, v)
    open(os.path.join(R, "dist", name + "-builder.html"), "w", encoding="utf-8", newline="\n").write(out); print(name, len(out))
    open(os.path.join(R, "dist", name + "-changes.txt"), "w", encoding="utf-8", newline="\n").write(changes(TITLE[name]) + "\n")
