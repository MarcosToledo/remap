# Contributing

You can write in English or Portuguese.

- **Tested it on a pedal?** Open a "Pedal test" issue, including when everything worked. These reports are the most useful.
- **Found a problem?** Open a "Problem" issue with the version shown in GLOBAL > About and the exact steps.
- **Changing the code?** Fork, make a branch and open a pull request.

## Rules for code

1. Never commit firmware files (`.bin`, `.zip`) or presets. `.gitignore` blocks them.
2. Every patch checks the original bytes before replacing them. `patcher.py` does this for you; keep it that way.
3. Never remove an original function of the pedal. What the screen shows can change, the function must stay.
4. Keep the crash report screen.
5. Do not use code from another mod unless its licence allows it, and credit it.
6. Say in the pull request whether you tested on a pedal or only in the emulator.
7. Write names and comments in English. For comments: capital first letter, no final period on a single phrase, and say why rather than what.
   Section headers look like `/* ---- Effect screen ---- */`.
8. Contributions are shared under the same non-commercial licence.

## Checking a change

```
python3 check.py "Ampero Mini_firmware_V2.2.zip"
```

If you change how the Machine keys are drawn (`pieces.py` or `design/`), run the build with `REMAP_RENDER=1` and Chrome
installed, so the pictures in `design/rendered/` are made again.

GitHub runs the same check on your pull request and leaves builder pages with your change under Artifacts.
More tests are in `tests/`. Some older ones compare against builds that are not in this repository.
