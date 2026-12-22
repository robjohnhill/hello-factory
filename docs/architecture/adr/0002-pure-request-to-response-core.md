---
id: ADR-0002
title: Keep the application core a pure request-to-response function
status: approved
owner:
approved_by: autopilot
supersedes:
date: 2026-12-22
---

# ADR-0002: Keep the application core a pure request-to-response function

## Context and problem statement
The obvious way to write a hello world on `http.server` is to put the routing
and the bodies straight into `do_GET`, branching on `self.path` and calling
`send_response`/`wfile.write` inline. That shape makes behaviour reachable only
through a live socket: every assertion about a path rule needs a bound port,
and the only way to unit-test the `PORT`/`8080` contract is to start a server.
It also couples all behaviour to ADR-0001's choice of server, which upstream
documents as not production-ready, so it is the thing most likely to be
replaced. Gate 1 left two constraints that bear directly on this: step
definitions must go over HTTP at `context.base_url` and never import the app,
and the "`PORT` not set" branch of REQ-HTTP-004 is unreachable from the
acceptance suite (`specs/environment.py` always sets `PORT`, the `Dockerfile`
sets `PORT=8080`), so it needs a non-HTTP test. Where the seam between
behaviour and transport sits is costly to reverse: it decides the signature of
every handler and test written afterwards.

## Considered options
1. Handlers inline in `BaseHTTPRequestHandler.do_GET`, behaviour tested only
   over HTTP.
2. A pure core: `hello.app.handle(target) -> Response` (an immutable value with
   status, body bytes and content type) plus a thin `hello.server` adapter that
   only translates `Response` onto the wire, with `hello.config.resolve_port`
   as a separate pure function.
3. Adopt the WSGI contract (`def app(environ, start_response)`) and serve it
   with `wsgiref.simple_server`.

## Decision outcome
**Chosen: option 2**, because it makes every requirement in this feature
testable at the cheapest level that can still fail for the right reason, and
it gives the Planner genuinely disjoint files. Each path rule in REQ-HTTP-003
(query string, trailing slash, case) is a one-line assertion on `handle()`, and
`resolve_port({})` covers the default-port clause of REQ-HTTP-004 that no
scenario can reach — neither needs a socket. The acceptance suite still
exercises the whole stack over HTTP, so the seam adds coverage rather than
replacing it. Option 1 was rejected because it makes those two cases either
untestable or flaky, and it welds all behaviour to the server that ADR-0001
already flags as replaceable. Option 3 is the same idea with a standardised
interface, and `wsgiref` is stdlib, but it buys portability we have no demand
for while costing byte-exact control of the response (REQ-HTTP-001/002 pin
exact bodies and `Content-Type`) and giving a clumsier test target than a
`NamedTuple` — WSGI's `start_response` callback is more ceremony than three
lines of adapter.

### Consequences
- Good: `src/hello/app.py`, `src/hello/config.py`, `src/hello/server.py`,
  `src/hello/__main__.py`, `tests/test_app.py`, `tests/test_config.py` and
  `specs/steps/` are mutually disjoint, so the Planner can hand them out in
  parallel and the Test Engineer can write step definitions from design
  section 4 while the Developer implements.
- Good: replacing the server (ADR-0001's likely successor) touches
  `hello/server.py` and `hello/__main__.py` only; no route, body or test moves.
- Good: routing lives in exactly one pure function, so the exact,
  case-sensitive matching rule cannot drift between endpoints.
- Bad: four modules and a value type for ~40 lines of behaviour is more
  structure than a hello world needs on its own; it is justified by being the
  first feature, not by this feature's size.
- Bad: two layers of tests can cover the same 200-path twice (unit and
  acceptance); accepted, because the acceptance tests are the deployment
  contract and the unit tests are the fast feedback.
- Bad: `Response` carries no header map, so any later feature needing custom
  headers (caching, CORS) must extend the value type — a deliberate
  YAGNI, cheap to change because only the adapter reads it.
