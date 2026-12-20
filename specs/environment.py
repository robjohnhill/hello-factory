"""behave hooks: give every scenario `context.base_url` (see CLAUDE.md).

In CI pre-prod and prod phases, FACTORY_ENV_URL points at the deployed service.
Otherwise (local runs, PR checks) start `python3 -m hello` on a free port.
"""
import os
import socket
import subprocess
import sys
import time
import urllib.request


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_healthy(url: str, timeout: float = 15.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=2) as r:
                if r.status == 200:
                    return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"service at {url} did not become healthy within {timeout}s")


def before_all(context):
    context.proc = None
    url = os.environ.get("FACTORY_ENV_URL")
    if url:
        context.base_url = url.rstrip("/")
        return
    port = _free_port()
    env = {**os.environ, "PORT": str(port), "PYTHONPATH": "src"}
    context.proc = subprocess.Popen([sys.executable, "-m", "hello"], env=env)
    context.base_url = f"http://127.0.0.1:{port}"
    try:
        _wait_healthy(context.base_url)
    except RuntimeError:
        context.proc.kill()
        raise


def after_all(context):
    if context.proc is not None:
        context.proc.terminate()
        try:
            context.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            context.proc.kill()
