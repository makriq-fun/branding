"""A local static server for the previews. No dependencies, Ctrl-C to stop."""

from __future__ import annotations

import http.server
import socketserver
from pathlib import Path

from .config import ROOT


def serve(port: int = 8788, directory: Path | None = None) -> int:
    root = (directory or (ROOT / "dist")).resolve()

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(root), **kwargs)

        def translate_path(self, path: str) -> str:
            if path.startswith("/profiles/") and path.endswith("/"):
                path = path + "index.html"
            return super().translate_path(path)

        def log_message(self, *args):
            pass

    with socketserver.TCPServer(("127.0.0.1", port), Handler) as httpd:
        print(f"preview: http://127.0.0.1:{port}/preview/index.html")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0
