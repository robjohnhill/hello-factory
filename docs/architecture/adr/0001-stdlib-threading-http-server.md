---
id: ADR-0001
title: Serve HTTP with the standard library's ThreadingHTTPServer
status: approved
owner:
approved_by: autopilot
supersedes:
date: 2026-12-22
---

# ADR-0001: Serve HTTP with the standard library's ThreadingHTTPServer

## Context and problem statement
Feature 001 is the first code in this repository, so whatever HTTP machinery it
picks becomes the project's de facto web layer: every later feature's handlers,
tests and deployment assumptions are written against it, and the `Dockerfile`
(`CMD ["python", "-m", "hello"]`, no install step) is already built around it.
CLAUDE.md fixes the app contract (Python 3.12, `python3 -m hello` serving on
`0.0.0.0:$PORT`) and REQ-NFR-001 requires zero third-party runtime
dependencies, so the real question is *which* standard-library server model to
commit to: blocking one-request-at-a-time, thread-per-request, or asyncio. The
choice is costly to reverse because the concurrency model leaks into every
handler signature written after it.

## Considered options
1. `http.server.HTTPServer` + `BaseHTTPRequestHandler` — single-threaded,
   serialises requests.
2. `http.server.ThreadingHTTPServer` + `BaseHTTPRequestHandler` —
   thread-per-request, daemon threads, otherwise identical API.
3. `asyncio` with a hand-written HTTP/1.1 parser on `asyncio.start_server` —
   no HTTP implementation in the stdlib's asyncio layer, so the protocol
   handling is ours.
4. A third-party ASGI/WSGI stack (FastAPI/Flask + uvicorn/gunicorn).

## Decision outcome
**Chosen: option 2**, because it is the only option that satisfies REQ-NFR-001
and the `Dockerfile`'s no-install build while still letting the deploy health
check (`curl -fsS /health` every second for 30s) and the acceptance/smoke suite
hit the service concurrently without queueing behind each other. Option 4 is
excluded outright by REQ-NFR-001. Option 3 means writing and owning an HTTP/1.1
parser, which is far more risk and code than this proof of concept can justify
and would not be byte-exact for free. Option 1 is the same amount of code as
option 2 (`ThreadingHTTPServer` is a one-word change) but trades away all
concurrency, and a single hung request would stall the health check and look
like a failed deploy. Threads are a defensible default at this traffic level:
handlers are pure table lookups with no shared mutable state, so there is
nothing to synchronise.

### Consequences
- Good: zero runtime dependencies; the image stays `python:3.12-slim` with a
  plain `COPY src/`, and `[scan]`'s `python3 -m compileall -q src` is the whole
  build check.
- Good: a slow or stuck request cannot block `/health`, so deploy health,
  staging acceptance and production smoke are independent of each other.
- Good: `BaseHTTPRequestHandler` gives request logging on stderr for free,
  which is exactly what `docker logs` surfaces in `deploy/sim_env.sh`.
- Bad: `http.server` is explicitly "not recommended for production" upstream —
  acceptable for a simulated-environment proof of concept, but a real
  deployment would need a reverse proxy or a different server, which is the
  decision this ADR would be superseded by.
- Bad: thread-per-request has no connection limit, so it is trivially
  exhaustible; no requirement covers load, and nothing here is internet-facing.
- Bad: inherits `http.server` defaults we must work around deliberately —
  HTTP/1.0 responses unless `protocol_version` is raised, `Server`/`Date`
  headers on every response, and an HTML body from `send_error`. Design
  section 4 pins the response writing so these defaults never reach an
  asserted value.
