"""Tiny example API using only the Python standard library.

Endpoints:
    GET /health      -> {"status": "ok"}
    GET /            -> {"service": "example-api", "status": "ok"}
    GET /api/hello   -> {"message": "hello from the example api"}
    anything else    -> 404 {"error": "not found"}

Configuration (environment):
    HOST  bind address (default 0.0.0.0)
    PORT  bind port    (default 8000)

No dependencies, no secrets, no database — this exists so the nginx reverse
proxy in front of it has something real to proxy to.
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROUTES = {
    "/health": {"status": "ok"},
    "/": {"service": "example-api", "status": "ok"},
    "/api/hello": {"message": "hello from the example api"},
}


class Handler(BaseHTTPRequestHandler):
    server_version = "ExampleAPI/0.1"

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 (stdlib naming)
        path = urlparse(self.path).path
        payload = ROUTES.get(path)
        if payload is None:
            self._send_json(404, {"error": "not found", "path": path})
        else:
            self._send_json(200, payload)

    def do_POST(self) -> None:  # noqa: N802 (stdlib naming)
        self._send_json(405, {"error": "method not allowed"})


def make_server(host: str, port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Handler)


def main() -> None:
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    server = make_server(host, port)
    print(f"example-api listening on {host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
