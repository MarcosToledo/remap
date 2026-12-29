"""Remap patch files: only the bytes that differ from Hotone's official V2.2.

    python3 tools/delta.py make  OFFICIAL NEW.bin OUT.remap      # for maintainers
    python3 tools/delta.py apply OFFICIAL IN.remap OUT.bin

OFFICIAL is Hotone's .bin, or the .zip that contains it. Both SHA-256 are checked.
File: "RMP1", official SHA-256 (32), result SHA-256 (32), insert_at u32, insert u32,
then zlib data: records of (varint gap, varint length, new bytes).
The record format comes from HSM Studio's make_patcher.py.
"""
import hashlib, io, struct, sys, zipfile, zlib

OFFICIAL_SHA256 = "2928e3ca297cce1759944418cb91ce73a936a6b35032219086b652c3708c6f7c"
ROM_LENGTH, ROM_EXTRA = 0x4C324, 0x100        # the program area grows by 256 bytes (long jumps)


def official(path):
    data = open(path, "rb").read()
    if data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names = [n for n in z.namelist() if n.lower().endswith(".bin") and not n.startswith("__MACOSX/")]
            if len(names) != 1: raise SystemExit("Expected exactly one .bin inside the .zip.")
            data = z.read(names[0])
    got = hashlib.sha256(data).hexdigest()
    if got != OFFICIAL_SHA256:
        raise SystemExit("This is not Hotone's official Ampero Mini V2.2 firmware.\nIts SHA-256 is " + got)
    return data


def varint(v):
    out = bytearray()
    while True:
        b = v & 0x7F; v >>= 7; out.append(b | (0x80 if v else 0))
        if not v: return bytes(out)


def records(old, new):
    assert len(old) == len(new)
    out, at, last = bytearray(), 0, 0
    while at < len(old):
        if old[at] == new[at]: at += 1; continue
        end = at
        while end < len(old) and old[end] != new[end]: end += 1
        out += varint(at - last) + varint(end - at) + new[at:end]; last = at = end
    return bytes(out)


def make(old, new):
    insert_at = 48 + struct.unpack_from("<I", old, 48)[0] + 0x1C + ROM_LENGTH
    grown = old[:insert_at] + bytes(ROM_EXTRA) + old[insert_at:]
    return (b"RMP1" + hashlib.sha256(old).digest() + hashlib.sha256(new).digest()
            + struct.pack("<II", insert_at, ROM_EXTRA) + zlib.compress(records(grown, new), 9))


def apply(old, patch):
    assert patch[:4] == b"RMP1", "not a Remap patch"
    if hashlib.sha256(old).digest() != patch[4:36]: raise SystemExit("Wrong base firmware.")
    insert_at, insert = struct.unpack_from("<II", patch, 68); d = zlib.decompress(patch[76:])
    out = bytearray(old[:insert_at] + bytes(insert) + old[insert_at:]); i = pos = 0

    def num():
        nonlocal i
        v = s = 0
        while True:
            b = d[i]; i += 1; v |= (b & 0x7F) << s; s += 7
            if not b & 0x80: return v
    while i < len(d):
        pos += num(); n = num(); out[pos:pos + n] = d[i:i + n]; i += n; pos += n
    if hashlib.sha256(out).digest() != patch[36:68]: raise SystemExit("The result does not match. Nothing was saved.")
    return bytes(out)


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("make", "apply"): raise SystemExit(__doc__)
    base = official(sys.argv[2]); other = open(sys.argv[3], "rb").read()
    open(sys.argv[4], "wb").write(make(base, other) if sys.argv[1] == "make" else apply(base, other))
