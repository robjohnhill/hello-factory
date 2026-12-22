# Test review: 001-hello-world-http-service

## Attempt 1

Scope reviewed: `specs/001-hello-world-http-service/acceptance.feature`,
`specs/steps/http_steps.py`, `specs/environment.py`, `tests/test_app.py`,
`tests/test_config.py`, `traceability.md`, and the P5 summary. Suites were
re-run locally with `python3 scripts/factory_cmd.py unit|lint|cucumber`:
27 unit tests OK; 1 feature / 7 scenarios / 26 steps passed, 0 failed,
0 skipped, 0 undefined.

### Coverage and execution
- All 7 scenarios (including the 4 `Scenario Outline` examples) have matching
  step definitions and executed in the full suite; behave reported no undefined
  or skipped steps.
- `traceability.md:3` reports "Functional requirements without tests: **0**";
  every functional REQ-ID (REQ-HTTP-001..004) has at least one executing
  scenario and at least one unit test (REQ-TRC-002 satisfied).
- Steps drive only the HTTP interface of `design.md` section 4.1 via
  `context.base_url` and never import `hello`
  (`specs/steps/http_steps.py:26-37`), as required by CLAUDE.md and
  design.md section 4.3.
- Every `Then` step compares a real observed value with a literal and can fail:
  status (`specs/steps/http_steps.py:42`), header value
  (`specs/steps/http_steps.py:50`) and byte-exact body
  (`specs/steps/http_steps.py:58`). No tautologies, no `pending`, no mocks, no
  swallowed errors; `urllib.error.HTTPError` is caught and read as the response
  object (`specs/steps/http_steps.py:34-37`) so the 404 scenarios assert rather
  than error.
- `@smoke` scenarios (`acceptance.feature:16`, `acceptance.feature:24`) are two
  idempotent `GET` requests to `/` and `/health` with no writes and no
  destructive side effects: safe to run against production.

### Findings
- NON-BLOCKING: `specs/001-hello-world-http-service/traceability.md:11`
  (REQ-NFR-001) is a `**none**` row. REQ-TRC-002 applies to functional
  requirements only and REQ-NFR-001 ("standard library only") is enforced by
  review plus the image having no install step (design.md:210), so this does not
  block. Consider a cheap executable guard (e.g. an import-allowlist unit test
  over `src/hello/`) in a later feature so the constraint cannot silently rot.
- NON-BLOCKING: `src/hello/server.py:31` — the `0.0.0.0` clause of REQ-HTTP-004
  is pinned only as the constant assertion `HOST == "0.0.0.0"`
  (`tests/test_config.py:13`); nothing asserts that `make_server` actually binds
  `HOST`. A mutant `def make_server(port, host="127.0.0.1")` would keep both
  suites green locally, because `specs/environment.py:41` dials
  `http://127.0.0.1:<port>`. requirements.md:56 explicitly accepts implicit
  verification via the container port mapping in staging/production, so this was
  approved at Gate 1; keep the staging/production smoke run (which reaches the
  service through `docker run -p 8080:8080`) as the real detector.
- NON-BLOCKING: nothing asserts the `Content-Length` header that design.md:68
  promises is accurate. It carries no REQ-ID, and a wrong value would surface as
  a truncated/hung body in the byte-exact body assertions, so coverage is
  indirect but adequate.
- NON-BLOCKING: `tests/test_app.py:93` (`test_routes`) restates the `ROUTES`
  table from design.md:51 rather than exercising behaviour; it is subsumed by
  the `handle()` tests. Harmless, but it is the one assertion in the suite that
  cannot distinguish a wrong implementation from a wrong expectation.
- NON-BLOCKING: `specs/steps/http_steps.py:16-23` — `Given the service is
  running` only asserts `context.base_url` is set. This is exactly the contract
  in design.md:161, and `specs/environment.py:20-29` (`_wait_healthy`) already
  fails the whole run if the service is not serving `200` on `/health`, so the
  weak step hides nothing.

### Mutants the suite would catch (reasoned, not executed)
A trailing newline or changed greeting bytes (`tests/test_app.py:34`,
`tests/test_app.py:78`, `acceptance.feature:22`), a dropped or wrong
`Content-Type` (`acceptance.feature:21`, `acceptance.feature:29`,
`tests/test_app.py:35`), a normalising router that lowercases or strips a
trailing slash (`tests/test_app.py:53-62`, `acceptance.feature:41-43`), a router
that keeps the query string (`tests/test_app.py:16`, `acceptance.feature:48`), a
`startswith`/prefix route (`tests/test_app.py:65`, `acceptance.feature:40`), a
`resolve_port` that silently falls back to `8080` on a malformed `PORT`
(`tests/test_config.py:34-52`), and a changed default port
(`tests/test_config.py:18`, `tests/test_config.py:24`).

VERDICT: PASS
