"""Remap Studio: the pedal on your computer. It rebuilds when you save, and works with any editor.

    python3 studio/studio.py                    # Opens http://127.0.0.1:8765
    python3 studio/studio.py --setup FILE       # First time: FILE is Hotone's official V2.2 (.zip or .bin), or our v0.9.6 .bin
    options: --port N   --edition machine|og   --no-browser

Everything stays on this computer. Nothing is sent to the pedal: install the .bin with Ampero Editor.
"""
import argparse, base64, hashlib, http.server, json, os, re, select, shutil, subprocess, sys, threading, time, webbrowser
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
import build, check, delta
WORK = os.path.join(ROOT, "work"); LIVE = os.path.join(WORK, "studio"); DIST = os.path.join(ROOT, "dist")
BASE = os.path.join(WORK, "base-v0.9.6.bin"); BLANK = os.path.join(LIVE, "blank.bin")
BASE_SHA256 = "5fee548d6529661c6eb3a3ab380f49ca4b95782f2cdc7281eb63b31f7d00ed22"
LLVM = ["/opt/homebrew/opt/llvm/bin", "/usr/local/opt/llvm/bin"] + ["/usr/lib/llvm-%d/bin" % v for v in range(22, 16, -1)]
GENERATED = ("pieces.h", "letters.h")


def toolchain():
    """A PATH whose clang can make ARM code (the one that comes with macOS may not) and has llvm-objdump beside it"""
    for folder in [None] + LLVM:
        path = os.environ["PATH"] if folder is None else folder + os.pathsep + os.environ["PATH"]
        if (folder and not os.path.exists(os.path.join(folder, "clang"))) or not shutil.which("clang", path=path) or not shutil.which("llvm-objdump", path=path): continue
        r = subprocess.run([shutil.which("clang", path=path), "--target=thumbv7em-none-eabi", "-mcpu=cortex-m7", "-x", "c", "-c", "-", "-o", os.devnull],
                           input=b"int x;", capture_output=True)
        if r.returncode == 0: return path
    raise SystemExit("No clang for ARM with llvm-objdump was found. On a Mac:  brew install llvm")


def setup(file):
    os.makedirs(LIVE, exist_ok=True); data = open(file, "rb").read()
    if hashlib.sha256(data).hexdigest() != BASE_SHA256:
        data = delta.apply(delta.official(file), open(os.path.join(ROOT, "patches", "base-v0.9.6.remap"), "rb").read())
    open(BASE, "wb").write(data); print("ok, base firmware")
    env = {**os.environ, "PATH": toolchain(), "OBJDUMP": "llvm-objdump"}
    subprocess.run(["bash", os.path.join(ROOT, "tests", "prepare.sh")], check=True, stdout=subprocess.DEVNULL, env=env); print("ok, emulator")
    subprocess.run([sys.executable, os.path.join(HERE, "pedal.py"), "blank", BASE, BLANK], check=True, stderr=subprocess.DEVNULL, env=env); print("ok, sample presets")


class Studio:
    def __init__(self, edition):
        self.edition, self.lock, self.pedal, self.png = edition, threading.RLock(), None, b""
        self.path = toolchain(); self.log = []; self.again = threading.Event(); self.wanted = 0
        self.s = {"edition": edition, "screen": "", "frame": 0, "build": "waiting", "errors": [], "message": "", "memory": [], "same": None, "build_id": 0,
                  "tests": [], "testing": False, "bin": "", "crash": ""}

    # ---- The simulated pedal ----
    def ask(self, commands, seconds=20):
        p = self.pedal
        if not p or p.poll() is not None: return False
        try:
            if commands is not None: p.stdin.write((json.dumps(commands) + "\n").encode()); p.stdin.flush()
            if not select.select([p.stdout], [], [], seconds)[0]: raise TimeoutError
            r = json.loads(p.stdout.readline())
        except TimeoutError: r = {"error": "the firmware did not answer in %d s. It is probably in an endless loop" % seconds}
        except (ValueError, OSError): r = {"error": "the emulator closed"}
        if "error" in r: p.kill(); p.wait(); self.pedal = None; self.s["crash"] = r["error"]; return False
        self.s["screen"] = r["screen"]
        if r["png"]: self.png = base64.b64decode(r["png"]); self.s["frame"] += 1
        return True

    def start(self, replay):
        """Starts the pedal again; with `replay`, repeats what was done since the last start, to come back to the same screen"""
        with self.lock:
            if self.pedal: self.pedal.kill(); self.pedal.wait()
            self.s["crash"] = ""; log, self.log = self.log if replay else [], []
            self.pedal = subprocess.Popen([sys.executable, os.path.join(HERE, "pedal.py"), self.edition, self.out(), BLANK], stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={**os.environ, "PATH": self.path, "OBJDUMP": "llvm-objdump"})
            if self.ask(None) and log and self.ask(log): self.log = log

    def do(self, commands):
        allowed = {"touch": 4, "key": 1, "knob": 1, "wait": 1}
        for c in commands:
            if not (isinstance(c, list) and c and allowed.get(c[0]) == len(c) - 1 and all(type(v) in (int, float) and 0 <= v <= 5000 for v in c[1:])): raise ValueError("bad command")
        with self.lock:
            if not self.ask(commands): return
            for c in commands:
                if c[0] == "wait" and self.log and self.log[-1][0] == "wait": self.log[-1] = ["wait", min(self.log[-1][1] + c[1], 1000)]
                else: self.log.append(list(c))
            if len(self.log) > 400: self.log = []                             # Too long to repeat: the next build starts at the play screen

    # ---- Build ----
    def out(self): return os.path.join(LIVE, build.EDITIONS[self.edition])

    def sources(self):
        found = {}
        for folder in ("firmware", "fonts"):
            for at, _, files in os.walk(os.path.join(ROOT, folder)):
                if "__pycache__" in at or os.path.basename(at) == "rendered": continue
                for f in files:
                    if f not in GENERATED and not f.startswith(".") and not f.endswith(("~", ".swp")):
                        p = os.path.join(at, f)
                        try: found[p] = os.stat(p).st_mtime_ns
                        except OSError: pass
        return found

    def build(self, changed=()):
        edition, out = self.edition, self.out(); os.makedirs(LIVE, exist_ok=True); s = self.s; s.update(build="running", errors=[], message="")
        env = {**os.environ, "PATH": self.path, "REMAP_BASE": BASE}
        if any(os.path.basename(p) == "pieces.py" or os.sep + "design" + os.sep in p for p in changed):         # The key pictures changed: Chrome draws them again
            env["REMAP_RENDER"] = "1"; mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
            if "CHROME" not in env and os.path.exists(mac): env["CHROME"] = mac
        tmp = out + ".new"
        r = subprocess.run([sys.executable, os.path.join(ROOT, "firmware", edition, "build.py"), tmp], capture_output=True, text=True, env=env)
        text = r.stdout + r.stderr
        if r.returncode:
            s["errors"] = [{"file": os.path.normpath(os.path.join(ROOT, f)), "line": int(l), "column": int(c), "text": t}
                           for f, l, c, t in re.findall(r"^(.+?):(\d+):(\d+): (?:fatal )?error: (.+)$", text, re.M)]
            last = [l for l in text.strip().split("\n") if l.strip()]
            s.update(build="failed", message=s["errors"][0]["text"] if s["errors"] else re.sub(r"^\w*(Error|Exit): ", "", last[-1]) if last else "unknown error"); ok = False
        else:
            data = open(tmp, "rb").read(); os.replace(tmp, out)
            if os.path.exists(tmp + ".sym"): os.replace(tmp + ".sym", out + ".sym")
            released = dict(reversed(l.split()) for l in open(os.path.join(ROOT, "patches", "SHA256SUMS")))
            m = re.search(r"(\d+) of (\d+) bytes; (?:code: (\d+) bytes|spare area: (\d+) of (\d+) bytes)", text)      # OG keeps its code in a smaller area than Machine
            s.update(build="starting", same=hashlib.sha256(data).hexdigest() == released.get(build.EDITIONS[edition]),
                     memory=[26944 - int(m[3]) if m[3] else int(m[5]) - int(m[4]), int(m[2]) - int(m[1])] if m else [], tests=[], bin=""); ok = True
        s["build_id"] += 1; return ok

    def loop(self):
        seen = self.sources(); first = True
        while True:
            now = self.sources(); changed = [p for p in now if seen.get(p) != now[p]] + [p for p in seen if p not in now]
            if changed or first or self.again.is_set():
                time.sleep(0 if first else .15); seen = self.sources(); self.again.clear(); edition = self.edition
                try:
                    if self.build(changed) and edition == self.edition: self.start(replay=not first); self.s["build"] = "ok"
                except Exception as e: self.s.update(build="failed", message=str(e))
                first = False
            time.sleep(.3)

    def choose(self, edition):
        if edition not in build.EDITIONS: raise ValueError("unknown edition")
        with self.lock:
            if self.s["testing"]: return
            self.edition = self.s["edition"] = edition; self.log = []; self.s.update(tests=[], bin=""); self.again.set()

    # ---- Tests and .bin ----
    def test(self):
        s = self.s
        if s["testing"] or s["build"] != "ok": return
        s["testing"] = True; ident, edition = s["build_id"], self.edition
        todo = [t for t in check.TESTS if t[1] == ("m" if edition == "machine" else "og")]; s["tests"] = [{"name": t[0].split(": ", 1)[1], "ok": None} for t in todo]
        def work():
            try:
                name = build.EDITIONS[edition]
                for end in ("", ".sym"):
                    if os.path.exists(self.out() + end): shutil.copyfile(self.out() + end, os.path.join(WORK, name + end))
                env = {**os.environ, "PATH": self.path}; subprocess.run(["bash", os.path.join(ROOT, "tests", "prepare.sh")], check=True, stdout=subprocess.DEVNULL, env=env)
                os.environ.update(PATH=self.path, OBJDUMP="llvm-objdump")
                def one(i):
                    ok = check.run(todo[i])
                    if s["build_id"] == ident: s["tests"][i]["ok"] = ok
                with check.ThreadPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as pool: list(pool.map(one, range(len(todo))))
            except Exception as e: s["message"] = "tests: %s" % e
            finally: s["testing"] = False
        threading.Thread(target=work, daemon=True).start()

    def save_bin(self):
        with self.lock:
            if self.s["build"] != "ok": return
            os.makedirs(DIST, exist_ok=True); name = build.EDITIONS[self.edition]
            to = os.path.join(DIST, name if self.s["same"] else name[:-4] + "-dev.bin"); shutil.copyfile(self.out(), to); self.s["bin"] = to


def handler(studio, port):
    class H(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def log_message(self, *a): pass
        def send(self, code, kind, body):
            self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)
        def local(self):                                                     # Only pages served from here: other sites cannot reach the studio
            if self.headers.get("Host") in ("127.0.0.1:%d" % port, "localhost:%d" % port): return True
            self.send(403, "text/plain", b"local only"); return False
        def do_GET(self):
            if not self.local(): return
            path = self.path.split("?")[0]
            if path == "/": self.send(200, "text/html; charset=utf-8", open(os.path.join(HERE, "index.html"), "rb").read())
            elif path == "/font": self.send(200, "font/ttf", open(os.path.join(ROOT, "fonts", "Jost-variable.ttf"), "rb").read())
            elif path == "/frame": self.send(200, "image/png", studio.png)
            elif path == "/state": self.send(200, "application/json", json.dumps(studio.s).encode())
            else: self.send(404, "text/plain", b"not found")
        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(min(size, 100000))
            if not self.local(): return
            if self.headers.get("X-Remap") != "1": self.send(403, "text/plain", b"missing header"); return
            try:
                q = json.loads(body or b"{}"); path = self.path
                if path == "/do": studio.do(q["commands"])
                elif path == "/edition": studio.choose(q["edition"])
                elif path == "/build": studio.again.set()
                elif path == "/restart": studio.start(replay=False)
                elif path == "/test": studio.test()
                elif path == "/bin": studio.save_bin()
                else: self.send(404, "text/plain", b"not found"); return
            except (ValueError, KeyError, TypeError) as e: self.send(400, "text/plain", str(e).encode()); return
            self.send(200, "application/json", json.dumps(studio.s).encode())
    return H


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, address):                                # A page that closed in the middle of an answer is not a problem
        if not isinstance(sys.exc_info()[1], ConnectionError): super().handle_error(request, address)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--setup", metavar="FILE"); a.add_argument("--port", type=int, default=8765); a.add_argument("--edition", choices=list(build.EDITIONS), default="machine"); a.add_argument("--no-browser", action="store_true")
    o = a.parse_args()
    if o.setup: setup(o.setup); return
    if not all(map(os.path.exists, (BASE, BLANK))): raise SystemExit("First time here? Run:  bash studio/setup.sh")
    studio = Studio(o.edition); server = Server(("127.0.0.1", o.port), handler(studio, o.port))
    threading.Thread(target=studio.loop, daemon=True).start(); url = "http://127.0.0.1:%d" % o.port; print("Remap Studio: %s   (Ctrl+C closes it)" % url, flush=True)
    if not o.no_browser: webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        if studio.pedal: studio.pedal.kill()


if __name__ == "__main__": main()
