"""Builds both editions and runs the emulator tests. This is what GitHub runs on every change.

    python3 check.py "Ampero Mini_firmware_V2.2.zip"

Needs git, clang, llvm-objdump and:  pip install -r requirements.txt
Takes about 2 minutes. A pass means the emulator found no difference. It does not replace a test on a real pedal.
"""
import os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "work", "test")


def same(out):                      # "iguais 12 de 12": same behaviour as the base, in every sequence
    if re.search(r"(Name|Attribute|Type|Import)Error", out): return False     # A broken test fails the same way on both builds
    m = re.findall(r"iguais (\d+) de (\d+)", out); return bool(m) and all(a == b and a != "0" for a, b in m)


def has(*parts): return lambda out: all(p in out for p in parts)


def golden(name):                   # deterministic tests: the output must be the recorded one
    want = open(os.path.join(HERE, "tests", "expected", name + ".txt")).read().split("\n")
    return lambda out: [l for l in out.split("\n") if not l.startswith("theme")] == want


TESTS = [                           # name, folder, command, how to read the result
    ("OG: play screen, no footswitch layer", "og", "play_v4.py 0 0", same),
    ("OG: play screen, other taps", "og", "play_v4.py 1 1", same),
    ("OG: CHOOSE follows the original path", "og", "quick_choose.py", has("igual ao caminho original None", "para 2 None")),
    ("OG: quick controls, values", "og", "quick.py", golden("quick")),
    ("OG: quick controls, special types and lock", "og", "quick_cases.py", golden("quick_cases")),
    ("OG: quick controls, random taps", "og", "quick_random.py 1 B", has("diferencas 0 pintura 0")),
    *[("OG: %s, what each tap changes" % n, "og", "screens_v5.py actions " + n, golden("og_screens_v5-" + n)) for n in ("global", "exp", "drum", "looper", "others")],
    ("OG: saving a preset", "og", "screens_v5.py save", golden("og_screens_v5-save")),
    ("OG: moving a block, notice and knob strip", "og", "screens_v5.py over", golden("og_screens_v5-over")),
    ("OG: opening screens again and again", "og", "screens_v5.py windows", has("windows ok")),
    *[("OG: screen %d, random taps" % s, "og", "screens_v5.py leftovers %d 1" % s, has("compared enough differences 0")) for s in (3, 4, 5, 6, 7, 8, 10, 13)],
    ("Machine: play screen, no footswitch layer", "m", "play_v7.py 0 1", same),
    ("Machine: play screen, other taps", "m", "play_v7.py 1 0", same),
    ("Machine: menu and presets", "m", "menu_v7.py 0 4", same),
    ("Machine: EDIT", "m", "edit_v7.py 0 4", same),
    ("Machine: EDIT, random taps", "m", "edit_random_v7.py 1", has("acoes 26 diferencas []")),
    ("Machine: effect screen", "m", "effect_v7.py 0 4", lambda o: "DIFERE" not in o and len(re.findall(r"^b\d ok \d+", o, re.M)) >= 2 and "saida ok" in o),
    ("Machine: screen refresh", "m", "leftovers.py ../out/M8.bin", golden("leftovers")),
    ("Machine: quick controls, values", "m", "quick_v7.py 0", golden("quick_v7-0")),
    ("Machine: quick controls, special types", "m", "quick_v7.py 1", golden("quick_v7-1")),
    ("Machine: quick controls, preset change and lock", "m", "quick_v7.py 2", golden("quick_v7-2")),
    ("Machine: drum, what each tap changes", "m", "screens_v8.py actions drum", golden("screens_v8-drum")),
    ("Machine: EXP, what each tap changes", "m", "screens_v8.py actions exp", golden("screens_v8-exp")),
    ("Machine: global, what each tap changes", "m", "screens_v8.py actions global", golden("screens_v8-global")),
    ("Machine: looper, what each tap changes", "m", "screens_v8.py actions looper", golden("screens_v8-looper")),
    ("Machine: tuner, reset and calibrate", "m", "screens_v8.py actions others", golden("screens_v8-others")),
    ("Machine: saving a preset", "m", "screens_v8.py save", golden("screens_v8-save")),
    ("Machine: opening screens again and again", "m", "screens_v8.py windows", has("windows ok")),
    *[("Machine: screen %d, random taps" % s, "m", "screens_v8.py leftovers %d 1" % s, has("compared enough differences 0")) for s in (3, 4, 5, 6, 7, 8, 10, 13)],
    ("Machine: the tuner marker moves", "m", "tuner_bar.py", has("marker follows")),
    *[("%s: preset list read by the real flash driver" % n, "m", "preset_list.py ../out/%s.bin" % b, lambda o: o.count("list ok") == 2) for n, b in (("OG", "OG5"), ("Machine", "M8"))],
    *[("%s: freeze alarm" % n, "m", "alarm.py ../out/%s.bin" % b, lambda o: o.count("false alarms 0 freeze noticed 1") == 7) for n, b in (("OG", "OG5"), ("Machine", "M8"))],
]


def run(test):
    name, folder, cmd, good = test; t = time.time()
    try:
        r = subprocess.run([sys.executable] + cmd.split(), cwd=os.path.join(T, folder), capture_output=True, text=True, timeout=400,
                           env={**os.environ, "OBJDUMP": os.environ.get("OBJDUMP", "llvm-objdump")})
        ok, out = r.returncode == 0 and good(r.stdout), r.stdout + r.stderr
    except subprocess.TimeoutExpired: ok, out = False, "timeout"
    print("%s  %s (%d s)" % ("ok  " if ok else "FAIL", name, time.time() - t), flush=True)
    if not ok: print("      %s/%s\n%s" % (folder, cmd, out[-3000:]), flush=True)
    return ok


def main(args):
    if len(args) != 1: raise SystemExit(__doc__)
    subprocess.run([sys.executable, os.path.join(HERE, "build.py"), args[0]], check=True)
    subprocess.run(["bash", os.path.join(HERE, "tests", "prepare.sh")], check=True, stdout=subprocess.DEVNULL)
    with ThreadPoolExecutor(os.cpu_count() or 2) as pool: results = list(pool.map(run, TESTS))
    print("%d of %d tests passed" % (sum(results), len(results))); return 0 if all(results) else 1


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
