"""Checks Remap Studio itself, on a copy of the sources:  python3 studio/selftest.py      (after --setup, about 1 minute)"""
import http.client, json, os, shutil, socket, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with tempfile.TemporaryDirectory() as d:
        copy = os.path.join(d, "remap"); shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "node_modules", "dist", "test"))
        shutil.copytree(os.path.join(ROOT, "tests"), os.path.join(copy, "tests"), dirs_exist_ok=True); shutil.copytree(os.path.join(ROOT, "work", "test", "src"), os.path.join(copy, "work", "test", "src"))
        py = lambda *a: [sys.executable, "-u", os.path.join(copy, "studio", "studio.py"), *a]
        subprocess.run(py("--setup", os.path.join(copy, "work", "base-v0.9.6.bin")), check=True, stdout=subprocess.DEVNULL)
        with socket.socket() as k: k.bind(("127.0.0.1", 0)); port = k.getsockname()[1]
        p = subprocess.Popen(py("--no-browser", "--port", str(port)), stdout=subprocess.DEVNULL); C = os.path.join(copy, "firmware", "machine", "machine.c"); H = C[:-9] + "play_screen.h"
        def ask(path, body=None, headers={"X-Remap": "1"}, method="POST"):
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=60); c.request(method, path, json.dumps(body or {}) if method == "POST" else None, headers); r = c.getresponse(); data = r.read()
            return r.status, data
        state = lambda: json.loads(ask("/state", method="GET")[1])
        def until(good, seconds=40):
            end = time.time() + seconds
            while time.time() < end:
                try: s = state()
                except OSError: s = None
                if s and good(s): return s
                time.sleep(.2)
            raise AssertionError("timeout: %s" % s)
        settled = lambda n: lambda s: s["build_id"] >= n and s["build"] in ("ok", "failed")
        def change(path, old, new):
            n = state()["build_id"]; text = open(path).read(); assert old in text; open(path, "w").write(text.replace(old, new, 1)); return until(settled(n + 1))
        tap = lambda x, y: ask("/do", {"commands": [["touch", x, y, 1, 30], ["touch", x, y, 0, 30], ["wait", 100]]})
        def ok(name, good): print("ok  " if good else "FAIL", name, flush=True); results.append(good)
        results = []
        try:
            s = until(settled(1)); ok("builds the released firmware", s["same"] and s["screen"] == "play" and not s["crash"])
            tap(400, 170); ok("a tap opens EDIT", state()["screen"] == "edit")
            s = change(H, "BPM_X    156", "BPM_X    170"); ok("rebuilds on save and comes back to the same screen", s["build"] == "ok" and not s["same"] and s["screen"] == "edit")
            s = change(H, "BPM_X    170", "BPM_X    abc"); ok("a wrong number is explained", s["build"] == "failed" and "BPM_X" in s["message"])
            s = change(H, "BPM_X    abc", "BPM_X    156"); ok("back to the released firmware", s["same"])
            s = change(C, "void machine_home(void) {", "void machine_home(void) { oops;"); e = s["errors"]; ok("a C error has file and line", bool(e) and os.path.realpath(e[0]["file"]) == os.path.realpath(C) and e[0]["line"] > 100)
            s = change(C, "{ oops;", "{ while (FINGER) ;"); t = time.time(); ask("/restart"); tap(400, 170); s = state(); ok("an endless loop is stopped", "endless loop" in s["crash"] and time.time() - t < 40)
            s = change(C, "{ while (FINGER) ;", "{"); ok("recovers after it", s["same"] and not s["crash"] and s["screen"] == "play")
            ok("refuses other sites", ask("/restart", headers={})[0] == 403 and ask("/state", method="GET", headers={"Host": "example.com"})[0] == 403)
            ok("refuses bad commands", ask("/do", {"commands": [["touch", -1, 0, 1, 30]]})[0] == 400 and ask("/do", {"commands": [["__init__", 1]]})[0] == 400)
            ask("/bin"); ok("makes the .bin", state()["bin"].endswith("RemapMachineV8.bin") and os.path.getsize(state()["bin"]) > 7000000)
            n = state()["build_id"]; ask("/edition", {"edition": "og"}); s = until(settled(n + 1)); ok("Remap OG", s["same"] and s["screen"] == "play" and not s["crash"])
        finally: p.terminate(); p.wait()
    return 0 if all(results) else 1


if __name__ == "__main__": sys.exit(main())
