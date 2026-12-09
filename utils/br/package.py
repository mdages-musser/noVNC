"""Build dist/noVNC-BR.exe: one file holding Python, websockify and the noVNC web client.

Run through mise (`mise run package`). The exe needs nothing installed on the target machine.
"""
import os
from pathlib import Path

import PyInstaller.__main__

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

# What vnc.html and connect.html load, plus the licences that must ship with a redistributed copy.
WEB_FILES = [
    "connect.html", "vnc.html", "vnc_lite.html", "defaults.json", "mandatory.json",
    "package.json", "app", "core", "vendor", "LICENSE.txt", "AUTHORS",
]


def main() -> None:
    args = [
        str(HERE / "launch.py"),
        "--name", "noVNC-BR",
        "--onefile",
        "--console",
        "--noconfirm",
        "--clean",
        "--icon", str(REPO / "app" / "images" / "icons" / "novnc.ico"),
        "--paths", str(HERE),
        "--hidden-import", "anyhost",  # websockify imports the token plugin by name at runtime
        "--hidden-import", "serve",
    ]
    # websockify imports these only optionally: numpy (faster unmasking of the small browser->server frames) and
    # the deps of token plugins we don't use. Leaving them out takes ~20 MB of OpenBLAS etc. off the exe.
    for module in ["numpy", "requests", "redis", "jwcrypto", "cryptography", "urllib3", "charset_normalizer"]:
        args += ["--exclude-module", module]
    args += [
        "--distpath", str(REPO / "dist"),
        "--workpath", str(REPO / "build" / "pyinstaller"),
        "--specpath", str(REPO / "build" / "pyinstaller"),
    ]
    for name in WEB_FILES:
        src = REPO / name
        dest = "web" if src.is_file() else f"web/{name}"
        args += ["--add-data", f"{src}{os.pathsep}{dest}"]
    PyInstaller.__main__.run(args)
    print(f"Built {REPO / 'dist' / 'noVNC-BR.exe'}")


if __name__ == "__main__":
    main()
