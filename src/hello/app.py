"""Pure request-to-response core for the hello world HTTP service.

REQ-HTTP-001, REQ-HTTP-002, REQ-HTTP-003: maps a raw HTTP request target to
the `Response` to send, with no knowledge of sockets (see design.md section
4.2 and ADR-0002).
"""

from typing import NamedTuple


class Response(NamedTuple):
    status: int
    body: bytes
    content_type: str


GREETING = Response(200, b"Hello from the software factory!", "text/plain; charset=utf-8")
HEALTH = Response(200, b"ok", "text/plain; charset=utf-8")
NOT_FOUND = Response(404, b"Not Found", "text/plain; charset=utf-8")

ROUTES: dict[str, Response] = {
    "/": GREETING,
    "/health": HEALTH,
}


def split_target(target: str) -> str:
    """Return the path portion of a raw request target (everything before the
    first '?'). No normalisation of any kind."""
    path, _, _ = target.partition("?")
    return path


def handle(target: str) -> Response:
    """Pure: map a raw request target to the Response to send. Never raises."""
    path = split_target(target)
    return ROUTES.get(path, NOT_FOUND)
