"""Build dist/noVNC-BR.zip: a portable folder that needs nothing installed. Unzip, double-click start.cmd.

Run through mise (`mise run package`). No PyInstaller: a self-extracting exe trips antivirus heuristics
(Defender: Trojan:Win32/Sabsik.TE.A!ml). Instead the zip carries python.org's embeddable Python, whose
python.exe is signed by the PSF, plus websockify and the noVNC web client.

Layout -- files/ mirrors the repo, so launch.py finds the web root two levels up exactly as it does here:
    noVNC-BR/start.cmd
    noVNC-BR/files/python/            embeddable Python + Lib/site-packages/websockify
    noVNC-BR/files/utils/br/*.py      launch.py, serve.py, anyhost.py
    noVNC-BR/files/vnc.html, app/ ... the web client
"""
import hashlib
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO / "build" / "package"
DIST = REPO / "dist"
NAME = "noVNC-BR"

# Published on https://www.python.org/downloads/release/python-<ver>/ ; add a line when mise.toml's python moves.
EMBED_SHA256 = {
    "3.13.17": "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38",
}

# What vnc.html and connect.html load, plus the licences that must ship with a redistributed copy.
WEB_FILES = [
    "connect.html", "vnc.html", "vnc_lite.html", "defaults.json", "mandatory.json",
    "package.json", "app", "core", "vendor", "LICENSE.txt", "AUTHORS",
]
SCRIPTS = ["launch.py", "serve.py", "anyhost.py"]

START_CMD = r"""@echo off
rem Starts the noVNC proxy on 127.0.0.1:6080 and opens the launcher window. Close this window to stop.
cd /d "%~dp0"
"files\python\python.exe" "files\utils\br\launch.py" %*
if errorlevel 1 pause
"""


def python_version() -> str:
    return ".".join(map(str, sys.version_info[:3]))


def fetch_embeddable(version: str) -> Path:
    """Download (once) and verify python.org's embeddable zip for the Python this build runs on."""
    expected = EMBED_SHA256.get(version)
    if expected is None:
        sys.exit(f"No pinned SHA-256 for Python {version}; add it to EMBED_SHA256 in {Path(__file__).name}.")
    archive = BUILD / f"python-{version}-embed-amd64.zip"
    if not archive.exists():
        url = f"https://www.python.org/ftp/python/{version}/{archive.name}"
        print(f"Downloading {url}")
        archive.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, archive)
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != expected:
        archive.unlink()
        sys.exit(f"{archive.name}: SHA-256 {actual} does not match the pinned {expected}")
    return archive


def websockify_pin() -> str:
    """The launcher needs websockify alone; take its pin from requirements.txt so there is one source."""
    for line in (HERE / "requirements.txt").read_text().splitlines():
        if line.strip().lower().startswith("websockify"):
            return line.strip()
    sys.exit("websockify not found in requirements.txt")


def main() -> None:
    version = python_version()
    stage = BUILD / NAME
    files = stage / "files"
    python_dir = files / "python"
    shutil.rmtree(stage, ignore_errors=True)

    with zipfile.ZipFile(fetch_embeddable(version)) as embed:
        embed.extractall(python_dir)

    # --no-deps: websockify's declared deps (numpy, requests, redis, jwcrypto) are optional imports, used only by
    # token plugins this tool doesn't load.
    site_packages = python_dir / "Lib" / "site-packages"
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q", "--no-deps",
         "--no-compile", "--target", str(site_packages), websockify_pin()],
        check=True,
    )
    # The embeddable Python ignores PYTHONPATH and site-packages; its ._pth file is the whole sys.path.
    pth = next(python_dir.glob("python3*._pth"))
    pth.write_text(pth.read_text().rstrip() + "\nLib\\site-packages\n")

    for name in WEB_FILES:
        src = REPO / name
        if src.is_dir():
            shutil.copytree(src, files / name)
        else:
            shutil.copy2(src, files / name)
    (files / "utils" / "br").mkdir(parents=True)
    for name in SCRIPTS:
        shutil.copy2(HERE / name, files / "utils" / "br" / name)
    (stage / "start.cmd").write_text(START_CMD.replace("\n", "\r\n"), newline="")
    shutil.copy2(HERE / "RELEASE.md", stage / "README.md")

    DIST.mkdir(exist_ok=True)
    out = DIST / f"{NAME}.zip"
    out.unlink(missing_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in sorted(stage.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                zf.write(path, path.relative_to(stage.parent))
    print(f"Built {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
