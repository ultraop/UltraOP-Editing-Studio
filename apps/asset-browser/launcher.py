"""
UltraOP Asset Browser Desktop Launcher (EXE Entrypoint)
Starts the local offline Asset Browser server and opens it in an app-mode window
(Edge/Chrome --app mode if available, falling back to default browser).
"""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from server import start_server  # noqa: E402


def open_app_window(url: str) -> None:
    edge_paths = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    ]
    for browser in edge_paths:
        if browser.exists():
            subprocess.Popen([str(browser), f"--app={url}", "--window-size=1420,900"])
            return
    webbrowser.open(url)


def main() -> None:
    srv, port = start_server()
    url = f"http://127.0.0.1:{port}/"
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    time.sleep(0.25)
    open_app_window(url)
    print(f"UltraOP Asset Browser active at {url}. Close this window to stop server.")
    try:
        while t.is_alive():
            time.sleep(0.5)
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    main()
