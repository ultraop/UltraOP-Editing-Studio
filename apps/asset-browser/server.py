"""
UltraOP Local Asset Browser Server
Fast, offline-capable local HTTP server powering both the standalone Asset Browser EXE
and the DaVinci Resolve Workflow Integration companion bridge.
"""
from __future__ import annotations

import base64
import json
import mimetypes
import os
import shutil
import socket
import subprocess
import sys
import threading
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

# Resolve base paths cleanly whether running from source or PyInstaller frozen bundle
if getattr(sys, "frozen", False):
    APP_DIR = Path(sys._MEIPASS)  # type: ignore[attr-defined]
    EXE_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent
    EXE_DIR = APP_DIR.parents[1]

sys.path.insert(0, str(APP_DIR))
for extra_mod in (
    EXE_DIR / "apps" / "asset-extractors",
    EXE_DIR / "apps" / "text-studio",
    APP_DIR / "bundled_modules",
):
    if extra_mod.exists():
        sys.path.insert(0, str(extra_mod))


def find_library_root() -> Path:
    candidates = [
        Path(os.environ.get("ULTRAOP_LIBRARY_ROOT", "")),
        EXE_DIR / "editing-asset-library" / "Editing Studio - UltraOP",
        EXE_DIR / "Editing Studio - UltraOP",
        Path(os.environ.get("LOCALAPPDATA", "")) / "UltraOP" / "Editing Studio - UltraOP",
    ]
    for c in candidates:
        if str(c) and (c / "catalog.json").exists():
            return c
    return candidates[1]


def find_repo_root() -> Path:
    if (EXE_DIR / "resolve-plugin").exists():
        return EXE_DIR
    return find_library_root().parent


def get_user_state_path() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "UltraOP"
    base.mkdir(parents=True, exist_ok=True)
    return base / "user_state.json"


def load_user_state() -> dict[str, Any]:
    p = get_user_state_path()
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"favorites": [], "recent": [], "custom_imports": [], "settings": {"auto_bin": True}}


def save_user_state(state: dict[str, Any]) -> None:
    get_user_state_path().write_text(json.dumps(state, indent=2), encoding="utf-8")


def reveal_in_explorer(target: Path) -> bool:
    if not target.exists():
        return False
    if os.name == "nt":
        subprocess.Popen(["explorer.exe", f"/select,{str(target)}"])
        return True
    return False


class UltraOPHandler(BaseHTTPRequestHandler):
    server_version = "UltraOPAssetBrowser/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        return  # Keep stdout clean

    def _send_json(self, payload: Any, status: int = 200) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._send_json({"ok": True, "library_root": str(find_library_root())})
            return

        if path == "/api/catalog":
            lib_root = find_library_root()
            cat_file = lib_root / "catalog.json"
            catalog = json.loads(cat_file.read_text(encoding="utf-8")) if cat_file.exists() else {"items": [], "workspaces": []}
            state = load_user_state()
            self._send_json({
                "catalog": catalog,
                "user_state": state,
                "library_root": str(lib_root),
                "repo_root": str(find_repo_root()),
            })
            return

        if path.startswith("/files/"):
            rel = urllib.parse.unquote(path[len("/files/"):]).lstrip("/")
            repo = find_repo_root()
            lib = find_library_root()
            target = (repo / rel).resolve()
            if not target.exists():
                target = (lib / rel).resolve()
            # Security: ensure path stays inside repo or library root
            allowed = any(
                str(target).lower().startswith(str(base.resolve()).lower())
                for base in (repo, lib, Path(os.environ.get("LOCALAPPDATA", "")) / "UltraOP")
                if str(base)
            )
            if not allowed or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "File not found")
                return
            self._serve_file(target)
            return

        # Serve UI static files
        ui_dir = APP_DIR / "ui"
        if not ui_dir.exists():
            ui_dir = EXE_DIR / "apps" / "asset-browser" / "ui"
        rel_ui = "index.html" if path in ("/", "") else path.lstrip("/")
        file_path = (ui_dir / rel_ui).resolve()
        if not str(file_path).lower().startswith(str(ui_dir.resolve()).lower()) or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        self._serve_file(file_path)

    def _serve_file(self, fp: Path) -> None:
        ctype, _ = mimetypes.guess_type(str(fp))
        if fp.suffix == ".js":
            ctype = "application/javascript; charset=utf-8"
        elif fp.suffix == ".json":
            ctype = "application/json; charset=utf-8"
        elif fp.suffix == ".glb":
            ctype = "model/gltf-binary"
        elif fp.suffix == ".wav":
            ctype = "audio/wav"
        ctype = ctype or "application/octet-stream"

        size = fp.stat().st_size
        range_hdr = self.headers.get("Range")
        if range_hdr and range_hdr.startswith("bytes="):
            parts = range_hdr[6:].split("-")
            start = int(parts[0]) if parts[0] else 0
            end = int(parts[1]) if len(parts) > 1 and parts[1] else size - 1
            end = min(end, size - 1)
            length = end - start + 1
            self.send_response(206)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(length))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            with open(fp, "rb") as f:
                f.seek(start)
                self.wfile.write(f.read(length))
            return

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(size))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        with open(fp, "rb") as f:
            shutil.copyfileobj(f, self.wfile)

    def do_POST(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)
            return

        if path == "/api/open-folder":
            target = self._resolve_asset_path(body.get("path", ""))
            ok = reveal_in_explorer(target) if target else False
            self._send_json({"ok": ok, "resolved": str(target) if target else ""})
            return

        if path == "/api/open-file":
            target = self._resolve_asset_path(body.get("path", ""))
            if target and target.exists() and os.name == "nt":
                os.startfile(str(target))  # type: ignore[attr-defined]
                self._send_json({"ok": True})
                return
            self._send_json({"ok": False, "error": "File not found"}, status=404)
            return

        if path == "/api/favorite":
            item_id = body.get("id")
            state = load_user_state()
            favs = state.setdefault("favorites", [])
            if item_id in favs:
                favs.remove(item_id)
                active = False
            else:
                favs.append(item_id)
                active = True
            save_user_state(state)
            self._send_json({"ok": True, "active": active, "favorites": favs})
            return

        if path == "/api/recent":
            item_id = body.get("id")
            state = load_user_state()
            rec = [x for x in state.get("recent", []) if x != item_id]
            if item_id:
                rec.insert(0, item_id)
            state["recent"] = rec[:40]
            save_user_state(state)
            self._send_json({"ok": True, "recent": state["recent"]})
            return

        if path == "/api/text-studio/export":
            try:
                from text_studio import export_text_studio_asset  # type: ignore
                out_dir = find_library_root() / "09 - Text and Typography" / "Text Studio Exports"
                res = export_text_studio_asset(
                    text=body.get("text", "ULTRAOP"),
                    style_key=body.get("style", "minecraft_diamond"),
                    out_dir=out_dir,
                    export_format=body.get("format", "png"),
                )
                state = load_user_state()
                state.setdefault("custom_imports", []).insert(0, {
                    "id": f"CUSTOM_TXT_{Path(res['path']).stem}",
                    "name": f"{body.get('text', 'Title')} ({body.get('style')}) — Custom",
                    "category": "Text and Typography",
                    "workspace": "Text and Typography",
                    "subcategory": "Text Studio Export",
                    "kind": "custom_export",
                    "editability": "exported_render",
                    "file_path": res["path"],
                    "file_format": res["format"].upper(),
                })
                save_user_state(state)
                self._send_json({"ok": True, "result": res})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return

        if path == "/api/skin-swap":
            try:
                from blockbench_converter import build_minecraft_character_rig  # type: ignore
                skin_b64 = body.get("skin_base64", "")
                rig_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in body.get("rig_name", "Custom_Skin_Rig"))
                slim = bool(body.get("slim", False))
                if "," in skin_b64:
                    skin_b64 = skin_b64.split(",", 1)[1]
                out_dir = find_library_root() / "01 - Minecraft" / "3D Models" / "Characters" / rig_name
                out_dir.mkdir(parents=True, exist_ok=True)
                tmp_skin = out_dir / f"{rig_name}_input.png"
                tmp_skin.write_bytes(base64.b64decode(skin_b64))
                res = build_minecraft_character_rig(tmp_skin, out_dir, rig_name=rig_name, slim=slim)
                self._send_json({"ok": True, "files": {k: str(v) for k, v in res.items()}})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return

        if path == "/api/mojang-extract":
            try:
                from mojang_extractor import run_best_available_extraction  # type: ignore
                mc_root = find_library_root() / "01 - Minecraft"
                stats = run_best_available_extraction(mc_root, allow_network=bool(body.get("allow_network", True)))
                self._send_json({"ok": True, "stats": stats})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def _resolve_asset_path(self, raw: str) -> Path | None:
        if not raw:
            return None
        p = Path(raw)
        if p.is_absolute() and p.exists():
            return p
        for base in (find_repo_root(), find_library_root()):
            cand = (base / raw).resolve()
            if cand.exists():
                return cand
        return None


def find_free_port(preferred: int = 48920) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def start_server(port: int | None = None) -> tuple[ThreadingHTTPServer, int]:
    p = port or find_free_port()
    srv = ThreadingHTTPServer(("127.0.0.1", p), UltraOPHandler)
    return srv, p


if __name__ == "__main__":
    srv, port = start_server(int(os.environ.get("ULTRAOP_PORT", "48920")))
    print(f"UltraOP Asset Browser Server running at http://127.0.0.1:{port}/")
    srv.serve_forever()
