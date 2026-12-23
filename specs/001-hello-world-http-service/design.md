---
id: 001-hello-world-http-service
title: Hello world HTTP service: Design
status: draft
owner:
approved_by: autopilot
supersedes:
revised: 2026-12-22 by specs/002-change-greeting-text
---

# Hello world HTTP service: Design

## 1. Overview
The service is a single-process HTTP server built from the Python 3.12 standard
library only (REQ-NFR-001). It is split into four small modules behind one
seam: a **pure application core** (`hello.app`) that maps a request target to a
`Response` value with no knowledge of sockets, and a thin **transport adapter**
(`hello.server`) that runs `http.server.ThreadingHTTPServer` and writes that
`Response` to the wire. Port resolution lives in its own module
(`hello.config`) so the `PORT`/`8080` contract (REQ-HTTP-004) is unit-testable
without binding a socket — the one clause the acceptance suite cannot reach
(see the Gate 1 NOTE in `review-spec.md`). Routing is an exact, case-sensitive
match on the path portion of the request target, so the query-string,
trailing-slash and case rules in REQ-HTTP-003 are decided in one place by one
pure function. The seam also lets the Planner split work into disjoint files:
core, transport, entry point, unit tests and step definitions never touch each
other.

## 2. Component view
```mermaid
flowchart LR
    client[HTTP client<br/>behave steps / curl / deploy health] -->|GET| server
    subgraph proc["process: python3 -m hello"]
        main["hello.__main__<br/>main(): wire up, serve, shut down"]
        config["hello.config<br/>resolve_port(), HOST"]
        server["hello.server<br/>ThreadingHTTPServer + HelloHandler"]
        app["hello.app<br/>handle(target) -> Response (pure)"]
    end
    main --> config
    main --> server
    server -->|"handle(self.path)"| app
    env[["env: PORT"]] -.-> config
```

## 3. Data model
No persistence, no migrations, no external state. One in-memory value object
and one lookup table:

| Entity | Kind | Fields | Notes |
|---|---|---|---|
| `Response` | `typing.NamedTuple` in `hello.app` | `status: int`, `body: bytes`, `content_type: str` | Immutable; `body` is already encoded, so byte counts in REQ-HTTP-001/002 are exact. |
| `ROUTES` | `dict[str, Response]` in `hello.app` | `"/" -> GREETING`, `"/health" -> HEALTH` | Module-level constant; keys are exact paths, so lookup is exact and case-sensitive by construction. |

Constants (module-level, in `hello.app`):

- `GREETING = Response(200, b"Hello from the software factory!", "text/plain; charset=utf-8")` (32 body bytes; revised by `specs/002-change-greeting-text`, see that feature's `design.md` section 3)
- `HEALTH = Response(200, b"ok", "text/plain; charset=utf-8")` (2 body bytes)
- `NOT_FOUND = Response(404, b"Not Found", "text/plain; charset=utf-8")`

`NOT_FOUND` has a defined body only so that tests are deterministic;
REQ-HTTP-003 constrains the status code alone, and scope defers body and
content type for unknown paths.

## 4. Interfaces

### 4.1 HTTP interface (the contract the acceptance suite tests)
Base URL is `context.base_url` from `specs/environment.py`; it never ends in a
slash. All responses below are produced by `hello.app` and include an accurate
`Content-Length`.

| Method | Request target | Status | `Content-Type` | Body (exact bytes) | REQ |
|---|---|---|---|---|---|
| GET | `/` | 200 | `text/plain; charset=utf-8` | `Hello from the software factory!` (revised by `specs/002-change-greeting-text`) | REQ-HTTP-001 |
| GET | `/?<anything>` | 200 | `text/plain; charset=utf-8` | `Hello from the software factory!` (revised by `specs/002-change-greeting-text`) | REQ-HTTP-001, REQ-HTTP-003 |
| GET | `/health` | 200 | `text/plain; charset=utf-8` | `ok` | REQ-HTTP-002 |
| GET | `/health?<anything>` | 200 | `text/plain; charset=utf-8` | `ok` | REQ-HTTP-002, REQ-HTTP-003 |
| GET | any other target, e.g. `/does-not-exist`, `/health/`, `/Health`, `/HEALTH`, `` (empty path) | 404 | `text/plain; charset=utf-8` | `Not Found` (not asserted) | REQ-HTTP-003 |
| non-GET (POST, HEAD, PUT, DELETE, ...) | any | unspecified — `http.server` answers `501` | — | — | out of scope |

Rules the server applies, in order:
1. Split the request target at the first `?`; everything before it is the path,
   the query string is discarded. No unquoting, no normalisation, no case
   folding, no trailing-slash stripping.
2. Look the path up in `ROUTES`. A hit returns its `Response`; a miss returns
   `NOT_FOUND`.

Listening socket (REQ-HTTP-004): bind address `0.0.0.0`, TCP port
`int(os.environ["PORT"])` when `PORT` is set and non-empty (and in 1-65535;
see `resolve_port` in 4.2), otherwise `8080`.

### 4.2 Python interfaces (for unit tests and the implementation)
Package `src/hello/`, importable as `hello` with `PYTHONPATH=src`.

```python
# src/hello/app.py
class Response(NamedTuple):
    status: int
    body: bytes
    content_type: str

GREETING: Response
HEALTH: Response
NOT_FOUND: Response
ROUTES: dict[str, Response]

def split_target(target: str) -> str:
    """Return the path portion of a raw request target (everything before the
    first '?'). No normalisation of any kind."""

def handle(target: str) -> Response:
    """Pure: map a raw request target to the Response to send. Never raises."""
```

```python
# src/hello/config.py
HOST: str = "0.0.0.0"
DEFAULT_PORT: int = 8080

def resolve_port(environ: Mapping[str, str] | None = None) -> int:
    """PORT from `environ` (default os.environ) as an int, else DEFAULT_PORT.
    An unset or empty PORT yields DEFAULT_PORT; a non-numeric or out-of-range
    PORT raises ValueError (fail fast at startup, never silently 8080).
    In range means 1 <= port <= 65535 inclusive, so "0" is an error (the
    harness and the deploy health check need the configured port, not an
    ephemeral one), as are "-1", "65536" and "99999"; privileged ports 1-1023
    are accepted and left for bind() to reject if the process may not use
    them."""
```

```python
# src/hello/server.py
class HelloHandler(http.server.BaseHTTPRequestHandler):
    server_version = "hello/1.0"
    # protocol_version stays at the default "HTTP/1.0" (no keep-alive to get
    # wrong). do_GET: r = handle(self.path); send_response(r.status);
    # send_header Content-Type = r.content_type and Content-Length =
    # len(r.body); end_headers(); wfile.write(r.body). Never send_error().
def make_server(port: int, host: str = HOST) -> http.server.ThreadingHTTPServer:
    """Bind (host, port) with HelloHandler. Sets allow_reuse_address."""
```

```python
# src/hello/__main__.py
def main(argv: Sequence[str] | None = None) -> int:
    """Resolve the port, bind, print one startup line to stdout
    (`listening on 0.0.0.0:<port>`), serve until SIGTERM/SIGINT, return 0.
    SIGTERM and SIGINT shut the server down from a helper thread (calling
    shutdown() from the serving thread would deadlock)."""
```

`src/hello/__init__.py` exists and is empty. Request logging stays at the
`BaseHTTPRequestHandler` default (one line per request on stderr), which is
what `docker logs` shows in the simulated environments; it is not a
requirement and nothing asserts it.

### 4.3 Step definition contract (`specs/steps/`)
The Test Engineer can write these against section 4.1 alone; steps talk HTTP
to `context.base_url` and never import `hello` (CLAUDE.md).

| Gherkin step | Behaviour |
|---|---|
| `Given the service is running` | No-op beyond asserting `context.base_url` is set; `specs/environment.py:before_all` already started/located the single instance and waited for `/health`. Must not start a server. |
| `When a client sends a GET request to "{target}"` | `GET context.base_url + target`; store status, headers and raw body bytes on the context. |
| `Then the response status is {code:d}` | Integer compare. |
| `Then the response header "{name}" is "{value}"` | Case-insensitive header name, exact value string compare. |
| `Then the response body is exactly "{text}"` | `body == text.encode("utf-8")`; no stripping, no newline tolerance. |

Implementation notes for the client: `urllib.request.urlopen` raises
`urllib.error.HTTPError` for 4xx/5xx, and `HTTPError` *is* the response
object — catch it and read `.status`, `.headers`, `.read()` from it, otherwise
the 404 scenarios error instead of asserting. Build the URL by plain string
concatenation (no `urljoin`, which would drop the `/` + query forms), and do
not follow redirects or send an `Accept-Encoding` that could change the body.

### 4.4 Unit tests (`tests/`, stdlib `unittest`)
Disjoint files, one per module under test:

- `tests/test_app.py` — `handle()` for `/`, `/?x=1`, `/health`, `/health?x=1`,
  `/health/`, `/Health`, `/HEALTH`, `/does-not-exist`, `""`; byte-exact bodies
  and content types; `split_target()` directly.
- `tests/test_config.py` — `resolve_port({})` is 8080, `resolve_port({"PORT": ""})`
  is 8080, `resolve_port({"PORT": "9000"})` is 9000, non-numeric (`"abc"`)
  raises `ValueError`, out-of-range (`"0"`, `"-1"`, `"65536"`) raises
  `ValueError`, and the boundaries `"1"` and `"65535"` are accepted. This is
  the only coverage of the "`PORT` not set" branch of
  REQ-HTTP-004 (`specs/environment.py` always sets `PORT`, and the `Dockerfile`
  sets `PORT=8080`), so it is required, not optional.

## 5. Deployment impact
**None.** No new config, secrets, environments or build changes, so
`docs/deployment/deployment.md` keeps `status: approved` and is not edited by
this phase. The feature is written to fit the existing deployment spec exactly:

- `Dockerfile` already sets `PYTHONPATH=/app/src`, `PORT=8080` and
  `CMD ["python", "-m", "hello"]`, which `src/hello/__main__.py:main()` satisfies.
- `deploy/sim_env.sh` runs the image with `-p 8080:8080` and health-checks
  `GET /health` with `curl -fsS`; binding `0.0.0.0` (REQ-HTTP-004) and the 200
  `ok` body (REQ-HTTP-002) are what make that work.
- The container runs as `USER nobody`; port 8080 is unprivileged, so no change
  is needed.
- The `[scan]` step runs `python3 -m compileall -q src`, which the new package
  must pass; stdlib-only (REQ-NFR-001) means no change to the image build.

## 6. Requirement mapping
| REQ-ID | Components |
|---|---|
| REQ-HTTP-001 | `hello.app` (`GREETING`, `ROUTES["/"]`, `handle`, `split_target`), `hello.server.HelloHandler.do_GET` (status, `Content-Type`, `Content-Length`, body) |
| REQ-HTTP-002 | `hello.app` (`HEALTH`, `ROUTES["/health"]`, `handle`), `hello.server.HelloHandler.do_GET` |
| REQ-HTTP-003 | `hello.app` (`split_target` query-string rule, exact `ROUTES` lookup, `NOT_FOUND`), `hello.server.HelloHandler.do_GET` |
| REQ-HTTP-004 | `hello.config` (`HOST = "0.0.0.0"`, `DEFAULT_PORT = 8080`, `resolve_port`), `hello.server.make_server`, `hello.__main__.main` |
| REQ-NFR-001 | whole package `src/hello/` — imports restricted to `http.server`, `os`, `signal`, `threading`, `typing`; enforced by review and by the image having no install step |

## 7. Risks
| Risk | Mitigation |
|---|---|
| A framework-style router (regex, `urllib.parse.urlsplit` + normalisation, `startswith`) would accidentally match `/health/` or `/Health` and break REQ-HTTP-003. | Routing is a single exact `dict` lookup on the text before the first `?`; the near-miss paths are unit-tested in `tests/test_app.py` and covered by the Scenario Outline. |
| `BaseHTTPRequestHandler.send_response` emits `Server` and `Date` headers and, on error paths, an HTML body; an implementation using `send_error` for 404 would also log differently. | Only the status is asserted for 404; extra headers are allowed by the requirements. `do_GET` writes every response itself from a `Response` value, so the 200 paths never go through `send_error`. |
| `resolve_port` silently falling back to 8080 on a malformed `PORT` would make the local behave run bind the wrong port and fail with a confusing `_wait_healthy` timeout. | `resolve_port` raises `ValueError` for non-numeric/out-of-range `PORT`; only unset/empty falls back. Unit-tested. |
| Shutting down from a signal handler by calling `server.shutdown()` on the serving thread deadlocks, leaving the container to be SIGKILLed. | `main()` runs `shutdown()` on a helper thread; documented in the `__main__` docstring contract above. |
| Single-threaded `HTTPServer` would serialise requests and make the deploy health check contend with the smoke tests. | `ThreadingHTTPServer` (ADR-0001), which is stdlib and daemonises its threads. |
| Byte-exactness (no trailing newline) is easy to lose with `print`-style writes. | Bodies are `bytes` constants written with `wfile.write(response.body)` and an explicit `Content-Length`; asserted byte-exactly in both unit and acceptance tests. |

## 8. ADRs
- [ADR-0001: Serve HTTP with the standard library's `ThreadingHTTPServer`](../../docs/architecture/adr/0001-stdlib-threading-http-server.md)
- [ADR-0002: Keep the application core a pure request-to-response function](../../docs/architecture/adr/0002-pure-request-to-response-core.md)
