#!/usr/bin/env python3
"""Preview the site locally the way GitHub Pages serves it.

  python3 tools/serve.py [port]      then open http://localhost:8000/rukus-website/

Pages are served under the path in site.json's "url" (/rukus-website/), missing pages get 404.html
with a 404 status, folders without an index.html are not listed, and nothing is cached, so a reload
always shows the latest files. Python 3.9+, standard library only. Only reachable from this computer.
"""

from __future__ import annotations

import http.server
import json
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
BASE = urlsplit(json.loads((ROOT / "site.json").read_text(encoding="utf-8"))["url"]).path


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".avif": "image/avif",
        ".woff2": "font/woff2",
        ".xml": "application/xml",
        ".txt": "text/plain; charset=utf-8",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self) -> None:
        if self.route():
            super().do_GET()

    def do_HEAD(self) -> None:
        if self.route():
            super().do_HEAD()

    def route(self) -> bool:
        path = unquote(urlsplit(self.path).path)
        if path == "/" and BASE != "/":
            return self.redirect(BASE)
        if not path.startswith(BASE) or any(part.startswith(".") for part in path.split("/")):
            self.send_error(404)
            return False
        target = ROOT / path[len(BASE):]
        if target.is_dir() and not path.endswith("/"):
            return self.redirect(path + "/")
        self.path = "/" + self.path[len(BASE):]
        return True

    def redirect(self, location: str) -> bool:
        self.send_response(301)
        self.send_header("Location", location)
        self.end_headers()
        return False

    def list_directory(self, path):
        self.send_error(404)
        return None

    def send_error(self, code, message=None, explain=None) -> None:
        page = ROOT / "404.html"
        if code != 404 or not page.exists():
            super().send_error(code, message, explain)
            return
        body = page.read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Serving the RUKUS website at http://localhost:{port}{BASE} (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
