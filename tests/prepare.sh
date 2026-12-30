#!/bin/bash
# Prepares the emulator tests:  bash tests/prepare.sh   (run build.py first)
# Needs git, clang, llvm-objdump and:  pip install unicorn capstone pillow numpy
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"; W="$R/work/test"
HSM=9003cdba697f5a57b47653570032b773595a9b66
[ -f "$R/work/base-v0.9.6.bin" ] || { echo "run build.py first"; exit 1; }
mkdir -p "$W"/{src,fw,tools,out,og,m}
if [ ! -d "$W/src/fw" ]; then
  git clone -q https://github.com/hsmariotti/HSM_AMPERO_MINI_FIRMWARE "$W/src/fw"
  git -C "$W/src/fw" checkout -q $HSM && git -C "$W/src/fw" apply "$R/history/v0.1.diff"
fi
cp "$R/tests/harness/"*.py "$W/tools/"; cp "$R/tests/og/"*.py "$W/og/"; cp "$R/tests/machine/"*.py "$W/m/"
sed -i.bak "s#/root/work#$W#g" "$W"/{tools,og,m}/*.py; rm -f "$W"/*/*.py.bak
cp "$R/work/base-v0.9.6.bin" "$W/fw/Ampero_Mini_custom_v0.9.6.bin"
[ -f "$R/work/RemapOGV4.bin" ] && cp "$R/work/RemapOGV4.bin" "$W/out/OG4.bin"
[ -f "$R/work/RemapMachineV8.bin" ] && cp "$R/work/RemapMachineV8.bin" "$W/out/M8.bin" && cp "$R/work/RemapMachineV8.bin.sym" "$W/out/M8.bin.sym"
echo "Ready. Examples:"
echo "  cd $W/og && OBJDUMP=llvm-objdump python3 quick_cases.py"
echo "  cd $W/m  && OBJDUMP=llvm-objdump python3 play_v7.py 1 0"
