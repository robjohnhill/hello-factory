"""Process entry point: ``PYTHONPATH=src python3 -m hello``.

Resolves the listen port, binds the HTTP server, prints a startup line and
serves until SIGTERM/SIGINT. REQ-HTTP-004.
"""
import signal
import threading
from typing import Sequence

from .config import HOST, resolve_port
from .server import make_server


def main(argv: Sequence[str] | None = None) -> int:
    """Resolve the port, bind, print one startup line to stdout
    (`listening on 0.0.0.0:<port>`), serve until SIGTERM/SIGINT, return 0.
    SIGTERM and SIGINT shut the server down from a helper thread (calling
    shutdown() from the serving thread would deadlock)."""
    try:
        port = resolve_port()
    except ValueError:
        return 1

    server = make_server(port)
    print(f"listening on {HOST}:{port}")

    def _handle_signal(signum: int, frame: object) -> None:
        # server.shutdown() blocks until serve_forever() returns; calling it
        # from the serving thread (which is running serve_forever) would
        # deadlock, so run it on a dedicated helper thread instead.
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    try:
        server.serve_forever()
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
