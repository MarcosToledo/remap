# Remap Studio for VS Code

Shows the simulated Ampero Mini beside your code. Save a file and the pedal rebuilds, coming back to the screen you were on.
Build errors appear in the editor, at the line where they are.

All the work is done by `studio/studio.py`, which also runs alone with any other editor. This extension only starts it and shows its page.

Commands (Cmd+Shift+P, then "Remap"): Open the pedal, Build, Test, Make .bin, Set up this computer.

To change the extension: `npm install && npm run package`, then install `remap-studio.vsix`.
