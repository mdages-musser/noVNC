"""Start the noVNC proxy on 127.0.0.1:6080 (--port to change) and open the launcher window (connect.html).

The entry point for both `mise run start` and start.cmd in the release zip. Close the console window to stop.
The proxy listens on 127.0.0.1 only and reaches any host:port the launcher asks for -- keep it local.
"""
import argparse
import os
import socket
import subprocess
import sys
import threading
import time
import warnings
import webbrowser
from pathlib import Path

DEFAULT_PORT = 6080

# numpy is left out of the release zip on purpose (see package.py). Module level, so the per-connection children,
# which re-import this file, are quiet too.
warnings.filterwarnings("ignore", message="no 'numpy' module")


def web_root() -> Path:
    """The folder holding vnc.html, app/ and core/: the repo root, or files/ in the release zip (same layout)."""
    return Path(__file__).resolve().parents[2]


def proxy_listening(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def open_launcher(url: str) -> None:
    """Edge app mode gives a small chromeless window; any browser will do if Edge is missing."""
    program_files = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    edge = Path(program_files) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
    if edge.exists():
        subprocess.Popen([str(edge), f"--app={url}", "--window-size=480,420"])
    else:
        webbrowser.open(url)


def open_launcher_when_ready(port: int, url: str) -> None:
    deadline = time.monotonic() + 15
    while not proxy_listening(port):
        if time.monotonic() > deadline:
            print(f"Proxy did not come up; open {url} by hand once it does.")
            return
        time.sleep(0.2)
    open_launcher(url)


def main() -> None:
    parser = argparse.ArgumentParser(description="B&R VNC launcher: noVNC proxy on 127.0.0.1")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"proxy port (default {DEFAULT_PORT})")
    port = parser.parse_args().port
    url = f"http://127.0.0.1:{port}/connect.html"

    if proxy_listening(port):
        print(f"Something is already listening on 127.0.0.1:{port}; opening the launcher against it.")
        open_launcher(url)
        return

    # anyhost, serve. The release zip's embeddable Python doesn't add the script's folder to sys.path by itself.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import serve  # noqa: F401 -- patches websockify to send no-cache headers
    from websockify import websocketproxy

    print(f"Launcher: {url}  (close this window to stop)")
    threading.Thread(target=open_launcher_when_ready, args=(port, url), daemon=True).start()
    sys.argv = [
        sys.argv[0],
        "--web", str(web_root()),
        "--token-plugin", "anyhost.AnyHost",
        f"127.0.0.1:{port}",
    ]
    websocketproxy.websockify_init()


if __name__ == "__main__":  # websockify spawns a process per connection, and each child re-imports this file
    main()
