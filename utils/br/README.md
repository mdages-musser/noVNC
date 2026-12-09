# B&R VNC tooling

Fork-local tools for viewing B&R VC4 visualizations (ARsim or a real target) through noVNC.

**No install:** download `noVNC-BR.zip` from the repo's GitHub Releases, extract it, double-click `start.cmd`.
No Python or mise needed; `--port` changes the default 6080. End-user notes: `RELEASE.md`.

**From the repo:** install mise (`winget install jdx.mise`), then double-click `start.cmd` in the repo root.
It installs Python, builds `.venv`, starts the proxy and opens the launcher window. Close its console window
to stop the proxy.

| Command | What it does |
|---|---|
| `start.cmd` | Double-click launcher: `mise trust`, `mise install`, then `mise run start` |
| `mise install` | Installs the pinned Python and creates `.venv` |
| `mise run start` | Starts websockify on `127.0.0.1:6080` and opens `connect.html` in an Edge app window |
| `mise run orca -- -target 127.0.0.1:5903` | Starts the proxy if needed and opens the target inline in an Orca browser tab (default `127.0.0.1:5902`) |
| `mise run probe -- 127.0.0.1:5902 1` | Prints a server's native pixel format and whether it honours SetPixelFormat |
| `mise run package` | Builds `dist\noVNC-BR.zip`: embeddable Python + websockify + web client + `start.cmd` |

| File | Purpose |
|---|---|
| `../../connect.html` | Launcher: host box, recent targets; each target opens in its own window |
| `anyhost.py` | websockify token plugin: the `token` URL parameter is the target `host[:port]` (default 5900) |
| `vncfmt.py` | The pixel-format probe |
| `serve.py` | Runs websockify with `Cache-Control: no-cache`, so browsers never run stale noVNC JS |
| `launch.py` | Starts the proxy and opens the launcher; what `mise run start` and the zip's `start.cmd` run |
| `package.py` | Builds the zip; pins the embeddable Python's SHA-256 per version |
| `orca.ps1` | What `mise run orca` runs |

Bookmark a target directly:
`http://127.0.0.1:6080/vnc.html?host=127.0.0.1&port=6080&autoconnect=1&resize=scale&show_dot=true&path=websockify%3Ftoken%3D127.0.0.1%3A5902`

## B&R quirks handled in `core/`

- **Red/blue swapped.** The VC4 server reports BGRX and ignores SetPixelFormat. `rfb.js` detects it
  (name `VC Project ...`, 32 bpp, red shift 16, blue shift 0) and `display.js` swaps the two bytes when drawing.
- **No cursor.** The server sends no cursor image; `connect.html` sets `show_dot=true`.

## Releasing

Push a `br-v*` tag (`git tag br-v1.1; git push origin br-v1.1`). `.github/workflows/br-release.yml` builds the
zip on a Windows runner with the same mise-pinned Python and publishes a GitHub Release with `RELEASE.md` as notes.
Bumping Python in `mise.toml` needs its embeddable zip's SHA-256 added to `package.py` (from the python.org release page).

Why a zip and not a single exe: a PyInstaller one-file exe was quarantined by Defender on download
(`Trojan:Win32/Sabsik.TE.A!ml`, an ML false positive common to self-extracting exes). The zip's `python.exe` is PSF-signed.

## Safety

The proxy connects to whatever host the URL names. It must only listen on `127.0.0.1`.
