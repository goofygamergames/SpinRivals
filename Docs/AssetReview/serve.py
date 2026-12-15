#!/usr/bin/env python3
"""Local server for the Spin Rivals Asset Review page.

Serves this AssetReview/ folder plus a small JSON API. The data is read fresh from the markdown files
(assets/<asset>/asset.md and one .md per generation) on every request, so a file added by hand, by
review.py or by an agent shows up on the next refresh. Reviews made on the page are written back into
the generation's .md and, when sheet.json is set up, pushed to the Google Sheet.

  GET  /api/data     every asset, the types and colours, the issue tags, the reports, the sheet status
  POST /api/review   {"asset", "generation", "verdict", "notes", "issues", "failure", "reviewer"}

Usage:
    python serve.py              # http://localhost:8042
    python serve.py --port 9000
"""
import argparse
import importlib
import datetime as dt
import json
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import review

# Pick up changes to review.py without a restart: an old server process would otherwise keep reviewing
# with old rules (it once kept one approved take per kind after views got their own slots).
_review_lock = threading.Lock()
_review_mtime = [review.Path(review.__file__).stat().st_mtime]


def fresh_review():
    with _review_lock:
        m = review.Path(review.__file__).stat().st_mtime
        if m != _review_mtime[0]:
            importlib.reload(review)
            _review_mtime[0] = m
            print("review.py changed: reloaded.")

DEFAULT_PORT = 8042
sheet_state = {"last": "", "ok": None, "error": ""}


def push_to_sheet(rows):
    """Send rows to the Google Sheet in the background; a failure is reported on the page, never lost locally."""
    def run():
        try:
            review.sheet_post(rows)
            sheet_state.update(ok=True, error="")
        except Exception as e:  # network, auth or script errors
            sheet_state.update(ok=False, error=str(e))
        sheet_state["last"] = dt.datetime.now().strftime("%H:%M:%S")
    threading.Thread(target=run, daemon=True).start()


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
        fresh_review()
        if self.path.split("?")[0] == "/api/data":
            assets = review.all_assets()
            self.send_json({
                "assets": review.public(assets),
                "types": {k: {"label": v[0], "color": v[1]} for k, v in review.TYPES.items()},
                "stages": {k: {"label": v[0], "description": v[1], "kinds": v[2]} for k, v in review.STAGES.items()},
                "kinds": review.KIND_LABELS,
                "views": review.VIEWS,
                "pipelines": review.PIPELINES,
                "issues": {k: {"label": v[0], "section": v[1]} for k, v in review.ISSUES.items()},
                "failures": review.FAILURES,
                "reports": review.list_reports(),
                "openLessons": len(review.open_lessons(assets)),
                "sheet": {"configured": bool(review.sheet_config()), **sheet_state},
            })
            return
        super().do_GET()

    def do_POST(self):
        fresh_review()
        if self.path.split("?")[0] == "/api/stage":
            try:
                data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
                asset = review.set_stage_approval(data["asset"], data["stage"], bool(data.get("approve", True)),
                                                  data.get("reviewer", ""))
                self.send_json({"ok": True, "asset": review.public(asset)})
            except review.ReviewError as e:
                self.send_json({"error": str(e)}, 400)
            except (KeyError, ValueError) as e:
                self.send_json({"error": f"bad request: {e}"}, 400)
            return
        if self.path.split("?")[0] != "/api/review":
            self.send_json({"error": "not found"}, 404)
            return
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            asset, changed = review.set_verdict(
                data["asset"], data["generation"], data["verdict"],
                data.get("notes", ""), data.get("issues", []), data.get("reviewer", ""), data.get("failure", []))
            if review.sheet_config():
                push_to_sheet([review.sheet_row(asset, g, "review") for g in asset["generations"] if g["id"] in changed])
            self.send_json({"ok": True, "asset": review.public(asset)})
        except review.ReviewError as e:
            self.send_json({"error": str(e)}, 400)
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
    print("Google Sheet: " + ("connected (sheet.json)" if review.sheet_config() else "not set up (see README.md)"))
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
