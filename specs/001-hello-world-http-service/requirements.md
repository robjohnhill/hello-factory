---
id: 001-hello-world-http-service
title: Hello world HTTP service
status: approved
owner:
approved_by: autopilot
supersedes:
revised: 2026-12-22 by specs/002-change-greeting-text
---

# Hello world HTTP service: Requirements

## 1. Purpose
This is the first feature of the hello-factory proof of concept: a minimal HTTP
service that greets visitors on the root path and exposes a health endpoint for
deploy tooling. It establishes the externally visible behaviour that later
features build on.

## 2. Scope
### In scope
- `GET /` returning a fixed plain-text greeting.
- `GET /health` returning a fixed plain-text body, used by deploy health checks.
- The response for any other request path.
- The server's listen address and port, per the app contract in CLAUDE.md
  (`PYTHONPATH=src python3 -m hello` serving on `0.0.0.0:$PORT`, default `8080`).
- Path matching is exact and case-sensitive. A query string does not change
  which path matched (e.g. `GET /?x=1` matches `/`), but a trailing slash or a
  different case (e.g. `/health/`, `/Health`) is a different, unknown path.

### Out of scope
- Authentication, TLS/HTTPS termination, request logging.
- Any HTTP method other than GET. request.md only describes GET requests, and
  this feature deliberately defines no behaviour for other methods (POST,
  HEAD, PUT, DELETE, ...): whatever an implementation does for them (including
  a library default) is acceptable until a future feature specifies it.
- The exact body and Content-Type of the 404 response for unknown paths (only
  the status code is specified); a framework or stdlib default error page
  satisfies REQ-HTTP-003.
- Dockerfile and `deploy/` configuration (covered by the deployment spec).

## 3. Requirements (EARS)
<!--
One bullet per requirement, starting with a bold REQ-ID: REQ-<AREA>-<NNN>
(AREA = 2-5 capital letters for this feature, e.g. PWR). Every requirement uses SHALL.
Patterns:
  Ubiquitous:   The system SHALL <response>.
  Event:        WHEN <trigger>, the system SHALL <response>.
  State:        WHILE <state>, the system SHALL <response>.
  Unwanted:     IF <condition>, THEN the system SHALL <response>.
  Optional:     WHERE <feature is included>, the system SHALL <response>.
Non-functional requirements use AREA NFR.
-->
- **REQ-HTTP-001:** WHEN a client sends a GET request to path "/", the system SHALL respond with status code 200, header `Content-Type: text/plain; charset=utf-8`, and a body of exactly the 32 bytes `Hello from the software factory!` (no leading or trailing whitespace or newline).
- **REQ-HTTP-002:** WHEN a client sends a GET request to path "/health", the system SHALL respond with status code 200, header `Content-Type: text/plain; charset=utf-8`, and a body of exactly the 2 bytes `ok` (no leading or trailing whitespace or newline).
- **REQ-HTTP-003:** WHEN a client sends a GET request to any path other than exactly "/" or "/health" (ignoring any query string, but not a trailing slash or a different case), the system SHALL respond with status code 404.
- **REQ-HTTP-004:** WHEN the system starts, the system SHALL listen for HTTP connections on all network interfaces (bind address `0.0.0.0`) on the TCP port given by the `PORT` environment variable, or TCP port `8080` if `PORT` is not set.
  - Verification: covered implicitly, not by a standalone scenario. `specs/environment.py`'s `before_all` starts the one permitted service instance per test run (locally via `python3 -m hello` with `PORT` set to a free port, or in staging/production via the already-deployed container reachable at `FACTORY_ENV_URL`, `http://localhost:8080`, mapped by `deploy/sim_env.sh` with `docker run -p 8080:8080`) and fails fast (`_wait_healthy` times out) if the server does not honor `$PORT` locally; the container port mapping likewise fails to reach the server in staging/production if it does not bind `0.0.0.0`. Any scenario that reaches `context.base_url` (e.g. the `@smoke` "Greeting the visitor" and "Health check succeeds" scenarios, tagged `@REQ-HTTP-004`) is therefore proof the requirement holds.

## 4. Non-functional requirements
- **REQ-NFR-001:** The system SHALL run with zero third-party runtime dependencies, using only the Python 3.12 standard library.

## 5. Open questions
<!-- Anything the Analyst could not decide. The factory asks these before Gate 1. -->
- none
