"""HTTP transport adapter: binds a socket and writes hello.app Responses to it.

REQ-HTTP-001, REQ-HTTP-002, REQ-HTTP-003, REQ-HTTP-004
"""
from __future__ import annotations

import http.server

from hello.app import handle
from hello.config import HOST


class HelloHandler(http.server.BaseHTTPRequestHandler):
    """Writes the Response from hello.app.handle() to the wire, verbatim."""

    server_version = "hello/1.0"

    def do_GET(self) -> None:  # noqa: N802 (BaseHTTPRequestHandler API)
        response = handle(self.path)
        self.send_response(response.status)
        self.send_header("Content-Type", response.content_type)
        self.send_header("Content-Length", str(len(response.body)))
        self.end_headers()
        self.wfile.write(response.body)


class _ReusableThreadingHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True


def make_server(port: int, host: str = HOST) -> http.server.ThreadingHTTPServer:
    """Bind (host, port) with HelloHandler. Sets allow_reuse_address."""
    return _ReusableThreadingHTTPServer((host, port), HelloHandler)
