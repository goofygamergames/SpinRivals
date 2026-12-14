#!/usr/bin/env python3
"""Local server for the Spin Rivals Asset Review page.

Serves this AssetReview/ folder plus a small JSON API, so reviews made on the page are saved
straight into assets/<id>/asset.json (the same files review.py writes).

  GET  /api/data     every asset, the issue tags, the feedback reports and the open lesson count
  POST /api/review   {"asset", "generation", "verdict", "notes", "issues", "reviewer"}

Usage:
    python serve.py              # http://localhost:8042
    python serve.py --port 9000
"""
import argparse
import json
import sys
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import review

DEFAULT_PORT = 8042


class ExclusiveServer(ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows, refuse a busy port instead of sharing it


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(review.ROOT), **kwargs)

    def send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] == "/api/data":
            assets = review.all_assets()
            for a in assets:
                a["status"] = review.derived_status(a)
            self.send_json({
                "assets": assets,
                "types": review.TYPES,
                "issues": {k: {"label": v[0], "section": v[1]} for k, v in review.ISSUES.items()},
                "reports": review.list_reports(),
                "openLessons": len(review.open_lessons(assets)),
            })
            return
        super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/review":
            self.send_json({"error": "not found"}, 404)
            return
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            asset, gen = review.set_verdict(
                data["asset"], data["generation"], data["verdict"],
                data.get("notes", ""), data.get("issues", []), data.get("reviewer", ""))
            asset["status"] = review.derived_status(asset)
            self.send_json({"ok": True, "asset": asset})
        except SystemExit:  # review.die() on bad input
            self.send_json({"error": "invalid review (unknown asset, generation, verdict or issue tag)"}, 400)
        except (KeyError, ValueError) as e:
            self.send_json({"error": f"bad request: {e}"}, 400)

    def end_headers(self):
        if self.path.split("?")[0].endswith((".md", ".html", ".json", "/")):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()

    server = None
    for port in range(args.port, args.port + 10):
        try:
            server = ExclusiveServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            print(f"Port {port} is busy, trying {port + 1}...")
    if server is None:
        print("ERROR: no free port found. Close old Asset Review server windows and try again.")
        return 1

    url = f"http://localhost:{port}"
    print(f"Spin Rivals Asset Review -> {url}  (Ctrl+C to stop)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
