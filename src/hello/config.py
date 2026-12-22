"""Port resolution for the hello world HTTP service.

REQ-HTTP-004: listen on all interfaces (0.0.0.0) on the TCP port given by
the PORT environment variable, or 8080 if PORT is not set.
"""

from __future__ import annotations

import os
from typing import Mapping

HOST: str = "0.0.0.0"
DEFAULT_PORT: int = 8080


def resolve_port(environ: Mapping[str, str] | None = None) -> int:
    """PORT from `environ` (default os.environ) as an int, else DEFAULT_PORT.

    An unset or empty PORT yields DEFAULT_PORT; a non-numeric or
    out-of-range PORT raises ValueError (fail fast at startup, never
    silently 8080). In range means 1 <= port <= 65535 inclusive.
    """
    if environ is None:
        environ = os.environ

    raw = environ.get("PORT", "")
    if raw == "":
        return DEFAULT_PORT

    try:
        port = int(raw)
    except ValueError:
        raise ValueError(f"PORT must be an integer, got {raw!r}") from None

    if not 1 <= port <= 65535:
        raise ValueError(f"PORT must be in range 1-65535, got {port}")

    return port
