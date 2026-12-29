"""Downloads Hotone's official V2.2 from Hotone's own server and checks its SHA-256:  python3 tools/fetch_official.py OUT.zip
Set FIRMWARE_URL to use another address."""
import os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import delta
URL = os.environ.get("FIRMWARE_URL") or "https://res.hotoneaudio.com/prod/support/Ampero%20Mini_firmware_V2.2.1773025831434.zip"
if len(sys.argv) != 2: raise SystemExit(__doc__)
os.makedirs(os.path.dirname(os.path.abspath(sys.argv[1])), exist_ok=True)
with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r: data = r.read()
open(sys.argv[1], "wb").write(data); delta.official(sys.argv[1]); print("ok, official V2.2,", len(data), "bytes")
