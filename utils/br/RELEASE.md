A browser-based VNC viewer for B&R VC4 visualizations (ARsim or a real target). Nothing to install.

**Run it**
1. Download `noVNC-BR.exe` below and double-click it.
2. First run only: Windows SmartScreen may say "Windows protected your PC" (the exe isn't code-signed).
   Click **More info**, then **Run anyway**.
3. A small launcher window opens. Type the target, e.g. `192.168.0.10:5900` or `127.0.0.1:5902` for ARsim,
   and each target opens in its own window.
4. Close the black console window to stop it.

**Why it beats RealVNC on VC4**
- Correct colours: VC4 reports its pixels as BGR and ignores requests to change that, so most viewers show red
  and blue swapped. This one detects VC4 and swaps them back.
- Shows a cursor dot (VC4 sends no cursor image), scales the panel to the window, and remembers recent targets.

**Safety:** the exe runs a small proxy that listens on `127.0.0.1` only, so nothing is exposed on your network.
Optional: `noVNC-BR.exe --port 6081` if port 6080 is taken.
