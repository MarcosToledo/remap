# Remap for the Hotone Ampero Mini

[Português](README.pt-BR.md)

Remap is a free, unofficial firmware for the **Hotone Ampero Mini**. Each footswitch turns on the effects you choose, and
the screen shows what each one controls. It comes in two editions with the same functions and a different look.

| Remap OG | Remap Machine |
|---|---|
| ![Remap OG screens: black background, thin lines](images/remap-og-v5.png) | ![Remap Machine screens: light panel with keys and faders](images/remap-machine-v8.png) |

*Pictures drawn by the firmware running in an emulator, not photos.*

> [!CAUTION]
> Installing erases your user presets. You install it at your own risk.

The author installed and tried Remap OG V5 and Remap Machine V8 on a real pedal. Remap OG V6 and Remap Machine V9, which fix three faults, have only run in an emulator so far.

## Install

1. Download **Ampero Mini Firmware V2.2** from [Hotone's support page](https://www.hotone.com/support/12?expand=2).
2. Download a builder from the [Releases page](../../releases): `RemapOGV6-builder.html` or `RemapMachineV9-builder.html`.
3. Open it in your browser and choose Hotone's file. Save the `.bin` it makes. Your file is not uploaded.
4. In Ampero Editor, use **Export All Patches** and write down your GLOBAL settings. Close the editor and unplug power and USB.
5. Hold **footswitch 1** while you connect power, then connect USB.
6. Open Ampero Editor, click **Update** and choose the `.bin`. When it finishes, power cycle the pedal and import your backup.

To go back, install Hotone's V2.2 the same way.

## What it changes

- Each footswitch turns one effect or a group on and off. In EDIT, tap a block and then FS1 or FS2. Hold to add it to a group.
- The play screen shows what each footswitch controls, whether it is on, the knob volume and the tempo.
- PRESETS opens a list you can reorder. Tap the preset name to open EDIT. UNSAVED appears when you have not saved.
- EDIT draws the signal chain. Drag a block to change its order.
- The effect screen has model and values in one place, and keeps your whole chain at the top. Tap another block there to
  adjust it or swap its model, without going back to EDIT.
- Preset level and tempo have their own screen, opened from VOL in EDIT.
- The audio gap when an effect switches is shorter: 7 to 9 ms instead of 29 ms, measured in the emulator.
- Tap the BPM number on the play screen to set the tempo.
- Hold the preset name for half a second to open three quick controls. CHOOSE picks what they change.

## More screens

The rest of Remap Machine V8: drum, EXP, global, looper, tuner, save, knob volume, moving a block, calibrate, reset and lock.

![Twelve more Remap Machine screens with the same light panel and keys](images/remap-machine-v8-screens.png)

The screens that Remap OG V5 redraws, plus EDIT: global, EXP, drum, looper, tuner, save, calibrate, reset, lock, moving a block, the overload notice and the knob volume.

![Twenty-seven Remap OG screens: black background, thin lines, gold only on what a footswitch turned on](images/remap-og-v5-screens.png)

## Known limits

- An early build froze on a real pedal and the cause was never found.
- Factory presets, the IN/OUT meters and HSM Studio's scenes have no button on screen.
- In Remap OG, a large EDIT button can cover the parameter values the second time you open EDIT. It comes from v0.9.6, was
  seen only in the emulator, and does not change the sound or your presets.
- The newer screens of both editions stay mostly in English when you pick another language.
- Remap OG is always gold: GLOBAL > DISPLAY > COLOR still saves your choice but does not change the screens.

## Build from source

You need Python 3, Pillow, clang with ARM support, and Hotone's official file.

```
pip install pillow
python3 build.py "Ampero Mini_firmware_V2.2.zip"
```

`python3 check.py "Ampero Mini_firmware_V2.2.zip"` builds and also runs the emulator tests. GitHub runs it on every change.
It needs `pip install -r requirements.txt` and `llvm-objdump`.

The results go to `work/`, and the script says whether they are identical to the released builds.

| Folder | What is in it |
|---|---|
| `firmware/og`, `firmware/machine` | The C code of each edition and the Python that places it in the firmware |
| `firmware/patcher.py`, `firmware/linker.py` | The tools that write new code into the `.bin` |
| `patches/` | Differences from Hotone's V2.2: the common base and each release |
| `tools/` | Patch tool and browser builder |
| `tests/` | Emulator tests (`bash tests/prepare.sh`) |
| `notes/` | Working notes with addresses, in Portuguese |
| `history/` | v0.1, as a diff on top of HSM Studio |

The source written between v0.1 and v0.9.6 was lost. That part exists only as a patch, in `patches/base-v0.9.6.remap`.
Both editions are built on top of it. Names and comments are in English; the working notes and the text
printed by the tests are still in Portuguese.

## Taking part

Bug reports, pedal test reports and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).
If you make your own version, fork this repository so others can find it.

## Licence and credits

This is source-available for **non-commercial use**, under [Hotone's licence](LICENSE). It is not "open source" in the
OSI sense. Remap is built on [HSM Studio](https://github.com/hsmariotti/HSM_AMPERO_MINI_FIRMWARE) by hsmariotti, on top
of [Hotone's published source](https://github.com/hotonelabs/AmperoMini). Details in [NOTICE.md](NOTICE.md).
