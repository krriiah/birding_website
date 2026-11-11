#!/usr/bin/env python3
"""Local preview server that tells the browser never to cache anything.

Serves the `upload/` folder — the same files that get dragged to Cloudflare —
so what you see locally is exactly what goes live, with none of the build
scripts or guides reachable.

Plain `python3 -m http.server` sends no cache headers, so browsers guess —
and often guess wrong, showing an old version after a rebuild. This avoids
that entirely. Usage:

    python3 scripts/serve.py            # serves on port 8765
    python3 scripts/serve.py 8080       # or a different port
"""
import http.server
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "upload")


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()


if __name__ == "__main__":
    if not os.path.isdir(OUT):
        sys.exit("There's no upload/ folder yet — run this first:\n"
                 "    python3 scripts/build.py")
    os.chdir(OUT)
    http.server.test(HandlerClass=NoCacheHandler, port=PORT)
