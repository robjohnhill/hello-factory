---
id: 001-hello-world-http-service
title: Hello world HTTP service: Tasks
status: implemented
owner:
approved_by: factory
supersedes:
---

# Hello world HTTP service: Tasks

<!--
Rules (REQ-PLN-*):
- Every functional REQ-ID in at least one dev task; every scenario's REQ-ID in at least one test task.
- Track: dev (code + unit tests, P4) or test (Cucumber step definitions, P5).
- Files: every file or directory the task will touch. Tasks with disjoint Files and
  met dependencies run in PARALLEL, so keep Files accurate and tasks small (<~400 lines).
- Depends on: task IDs or "none". Prefer few dependencies: more parallelism.
- Flags: optional, e.g. "complex" (runs the Developer on the stronger model).
- `REQ-<AREA>-*` covers every requirement in an area.
-->

- [x] **T1: Port resolution** `REQ-HTTP-004`
  - Track: dev
  - Files: src/hello/config.py, tests/test_config.py
  - Depends on: none
  - Done when: `tests/test_config.py` passes `resolve_port` per design.md
    section 4.4 — `resolve_port({})` and `resolve_port({"PORT": ""})` are
    `8080`, `resolve_port({"PORT": "9000"})` is `9000`, non-numeric (`"abc"`)
    and out-of-range (`"0"`, `"-1"`, `"65536"`) raise `ValueError`, and the
    boundaries `"1"` and `"65535"` are accepted; `HOST == "0.0.0.0"` and
    `DEFAULT_PORT == 8080`; lint and typecheck clean.

- [x] **T2: Request-to-response core** `REQ-HTTP-001` `REQ-HTTP-002` `REQ-HTTP-003`
  - Track: dev
  - Files: src/hello/__init__.py, src/hello/app.py, tests/test_app.py
  - Depends on: none
  - Done when: `tests/test_app.py` passes `handle()` and `split_target()` per
    design.md section 4.4 — byte-exact status/body/content-type for `/`,
    `/?x=1`, `/health`, `/health?x=1`, `/health/`, `/Health`, `/HEALTH`,
    `/does-not-exist` and `""`; `GREETING`, `HEALTH`, `NOT_FOUND` and `ROUTES`
    match design.md section 3; `src/hello/__init__.py` is empty; lint and
    typecheck clean.

- [x] **T3: HTTP transport adapter** `REQ-HTTP-001` `REQ-HTTP-002` `REQ-HTTP-003` `REQ-HTTP-004`
  - Track: dev
  - Files: src/hello/server.py
  - Depends on: none
  - Done when: `HelloHandler.do_GET` and `make_server` match the contract in
    design.md sections 4.1/4.2 exactly — calls `handle(self.path)`, writes
    `status`, `Content-Type` and an accurate `Content-Length` from the
    returned `Response`, never calls `send_error`, and `make_server` binds
    `(host, port)` with `allow_reuse_address` set; no dedicated unit tests
    (behaviour is covered end-to-end by the acceptance suite in P5/P6); lint
    and typecheck clean.

- [x] **T4: Process entry point** `REQ-HTTP-004`
  - Track: dev
  - Files: src/hello/__main__.py
  - Depends on: none
  - Done when: `main()` matches design.md section 4.2 — resolves the port,
    binds via `make_server`, prints the `listening on 0.0.0.0:<port>` startup
    line, serves until SIGTERM/SIGINT by calling `shutdown()` from a helper
    thread, returns a non-zero exit on a `ValueError` from `resolve_port`,
    and is invoked under `if __name__ == "__main__"`; no dedicated unit
    tests (covered end-to-end by the acceptance suite); lint and typecheck
    clean.

- [x] **T5: Step definitions for the HTTP scenarios** `REQ-HTTP-001` `REQ-HTTP-002` `REQ-HTTP-003` `REQ-HTTP-004`
  - Track: test
  - Files: specs/steps/http_steps.py
  - Depends on: none
  - Done when: all scenarios in `acceptance.feature` ("Greeting the visitor",
    "Health check succeeds", "Unknown path is not found", "A query string
    does not change which path matched") are runnable via
    `python3 scripts/factory_cmd.py cucumber`; steps implement the table in
    design.md section 4.3 (`Given the service is running`, `When a client
    sends a GET request to "{target}"`, `Then the response status is
    {code:d}`, `Then the response header "{name}" is "{value}"`, `Then the
    response body is exactly "{text}"`); steps call `context.base_url` over
    HTTP only (never import `hello`), build URLs by string concatenation,
    and catch `urllib.error.HTTPError` to read 4xx responses.
