#!/usr/bin/env python3
"""Local server for the Spin Rivals game design document.

Serves this GameDesign/ folder and generates manifest.json on the fly, so any
.md file you add/rename/delete shows up on the next browser refresh - no
manual bookkeeping.

Usage:
    python serve.py                  # serve on http://localhost:8043
    python serve.py --port 9000      # custom port
    python serve.py --write-manifest # just write manifest.json to disk (for CI) and exit
"""
import argparse
import json
import sys
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_PORT = 8043


def list_md_files():
    """All section .md files: not hidden (_-prefixed) and not README."""
    return sorted(
        p.name for p in ROOT.glob("*.md")
        if not p.name.startswith("_") and p.name.lower() != "readme.md"
    )


class ExclusiveServer(ThreadingHTTPServer):
    # Windows lets a second server bind a port that is already in use when SO_REUSEADDR is on, and the
    # browser then reaches whichever (often stale) server answers; refusing the bind sends us to the next port.
    allow_reuse_address = False


class GameDesignHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path.split("?")[0] == "/manifest.json":
            body = json.dumps(list_md_files()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def end_headers(self):
        # md files and the page change often while people edit - never cache them ('/' is index.html)
        if self.path.split("?")[0].endswith((".md", ".html", "/")):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):  # keep the console quiet
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--write-manifest", action="store_true",
                    help="write manifest.json next to this script and exit (used by CI)")
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()

    if args.write_manifest:
        out = ROOT / "manifest.json"
        out.write_text(json.dumps(list_md_files(), indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {out} ({len(list_md_files())} files)")
        return 0

    server = None
    port = args.port
    for candidate in range(args.port, args.port + 10):
        try:
            server = ExclusiveServer(("127.0.0.1", candidate), GameDesignHandler)
            port = candidate
            break
        except OSError:
            print(f"Port {candidate} is busy (old serve.py window still open?), trying {candidate + 1}...")
    if server is None:
        print("ERROR: no free port found. Close any old game design server windows and try again.")
        input("Press Enter to close...")
        return 1

    url = f"http://localhost:{port}"
    print(f"Spin Rivals game design -> {url}  (Ctrl+C to stop)")
    print(f"Serving {ROOT}")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    sys.exit(main() or 0)
