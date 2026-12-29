# Notices

Remap is a modification of the Hotone Ampero Mini firmware. It is **unofficial: not affiliated with,
endorsed by or supported by Hotone**. Hotone and Ampero are trademarks of their owner.

- **Original firmware and published source:** copyright Hotone Audio Co., Ltd.
  ([hotonelabs/AmperoMini](https://github.com/hotonelabs/AmperoMini)), under the
  [Source Available Non-Commercial License](LICENSE).
- **HSM Studio v1.1:** copyright hsmariotti (HSM Studio)
  ([HSM_AMPERO_MINI_FIRMWARE](https://github.com/hsmariotti/HSM_AMPERO_MINI_FIRMWARE)), shared under the same
  non-commercial terms. Remap is built on top of it. `firmware/linker.py`, the patch format and the browser
  builder are adapted from it.
- **Remap changes:** copyright 2026 Marcos Toledo, shared under those same non-commercial terms. They grant no
  broader rights to Hotone's code than Hotone's licence does.
- **Jost typeface** (`fonts/`): SIL Open Font License 1.1, see [fonts/OFL.txt](fonts/OFL.txt).

This repository contains no complete Hotone firmware file. The files in `patches/` hold only the bytes that differ
from the official V2.2, plus checksums.

## Changes made to the official V2.2

HSM Studio's changes are described in its repository. Remap's are in the [README](README.md#what-it-changes) and the
[CHANGELOG](CHANGELOG.md).

## A gap in the source

The source written between v0.1 and v0.9.6 was lost. Those changes exist here only as compiled bytes, in
`patches/base-v0.9.6.remap`. The source of v0.1 (`history/v0.1.diff`) and of everything after v0.9.6
(`firmware/`) is complete.

## Warranty and liability

Supplied "as is", without any warranty. Unofficial firmware may cause malfunction, loss of data, failure to boot or
hardware damage. You install it at your own risk.
