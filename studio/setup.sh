#!/bin/bash
# Prepares this computer for Remap Studio (Mac or Linux):  bash studio/setup.sh ["Ampero Mini_firmware_V2.2.zip"]
# Installs LLVM and Python with Homebrew only if they are missing. Everything else stays inside this folder.
set -e
cd "$(dirname "$0")/.."
say() { printf '\n== %s\n' "$1"; }
fail() { printf '\n%s\n' "$1"; exit 1; }
BREW=""; for b in brew /opt/homebrew/bin/brew /usr/local/bin/brew; do if command -v "$b" >/dev/null 2>&1; then BREW="$b"; break; fi; done

say "Python"
PY=""; for p in python3.14 python3.13 python3.12 python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then PY="$p"; break; fi; done
if [ -z "$PY" ]; then
  [ -n "$BREW" ] || fail "Python 3.12 or newer is missing. Install Homebrew (https://brew.sh) and run this again."
  "$BREW" install python@3.13; PY="$("$BREW" --prefix)/opt/python@3.13/bin/python3.13"
fi
[ -x .venv/bin/python ] || "$PY" -m venv .venv
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt
.venv/bin/python --version

say "Compiler"
if ! .venv/bin/python -c 'import sys; sys.path.insert(0, "studio"); import studio; studio.toolchain()' 2>/dev/null; then
  [ -n "$BREW" ] || fail "clang for ARM and llvm-objdump are missing. On a Mac, install Homebrew (https://brew.sh) and run this again. On Linux, install clang and llvm."
  "$BREW" install llvm
fi
command -v git >/dev/null 2>&1 || fail "git is missing. On a Mac:  xcode-select --install"
echo ok

say "Base firmware and emulator"
BASE="$1"
if [ -z "$BASE" ] && [ -f work/base-v0.9.6.bin ]; then BASE=work/base-v0.9.6.bin; fi
if [ -z "$BASE" ]; then echo "Downloading the official V2.2 from Hotone"; mkdir -p work; .venv/bin/python tools/fetch_official.py work/official.zip; BASE=work/official.zip; fi
.venv/bin/python studio/studio.py --setup "$BASE"

say "VS Code extension"
CODE=""; for c in code "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code" "$HOME/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"; do
  if command -v "$c" >/dev/null 2>&1; then CODE="$c"; break; fi; done
if [ ! -f vscode/remap-studio.vsix ]; then echo "skipped: vscode/remap-studio.vsix is not here (npm install && npm run package, inside vscode/)"
elif [ -n "$CODE" ]; then "$CODE" --install-extension vscode/remap-studio.vsix --force
else echo "VS Code was not found. In VS Code: Extensions, ... menu, Install from VSIX, and choose vscode/remap-studio.vsix"; fi

say "Done"
echo "In VS Code, open this folder, press Cmd+Shift+P and choose \"Remap: Open the pedal\"."
echo "With another editor:  .venv/bin/python studio/studio.py"
