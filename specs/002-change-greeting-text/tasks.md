---
id: 002-change-greeting-text
title: Change the greeting text: Tasks
status: implemented
owner:
approved_by: factory
supersedes:
---

# Change the greeting text: Tasks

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

- [x] **T1: Change the greeting literal** `REQ-HTTP-001` `REQ-HTTP-002` `REQ-HTTP-003`
  - Track: dev
  - Files: src/hello/app.py, tests/test_app.py
  - Depends on: none
  - Done when: `src/hello/app.py`'s `GREETING` constant is
    `Response(200, b"Hello from the software factory!", "text/plain; charset=utf-8")`
    (32 body bytes), per design.md sections 3 and 4.2 — no other line of
    `src/hello/app.py` changes (`ROUTES`, `HEALTH`, `NOT_FOUND`, `handle`,
    `split_target` stay as-is); `tests/test_app.py`'s `test_root_path` and
    `test_greeting` assert the new 32-byte body (`len(GREETING.body) == 32`)
    instead of the old 13-byte `b"Hello, world!"` literal, per design.md
    section 4.4, with no other test in the file changed; the existing
    `tests/test_app.py` assertions for `/health` (REQ-HTTP-002) and for
    unknown paths/query strings (REQ-HTTP-003) keep passing unmodified,
    confirming this feature leaves that behaviour untouched;
    `git grep -n "Hello, world!" src tests` returns no hits; unit tests pass;
    lint and typecheck clean.

- [x] **T2: Confirm the listening-port behaviour is unaffected** `REQ-HTTP-004`
  - Track: dev
  - Files: none
  - Depends on: none
  - Done when: `tests/test_config.py` and `src/hello/config.py`,
    `src/hello/server.py`, `src/hello/__main__.py` are confirmed unchanged
    (this feature touches only the `GREETING` literal in `src/hello/app.py`,
    per design.md sections 1 and 6); the full unit test suite
    (`python3 scripts/factory_cmd.py unit`) passes, including
    `tests/test_config.py`'s REQ-HTTP-004 coverage, with no source edits to
    those three files.

No test task: this feature adds no new scenario and no new step. The
"Greeting the visitor" and "A query string does not change which path
matched" scenarios in `specs/001-hello-world-http-service/acceptance.feature`
already assert the new 32-byte body (revised by the Analyst in P1, per this
feature's requirements.md section 6) against the already-generic step
`Then the response body is exactly "{text}"` in `specs/steps/http_steps.py`,
which needs no change (design.md section 4.3); the acceptance suite run in
P5/P6 confirms this without a dedicated task.

`specs/steps/*` and `docs/scripts.md` are unchanged by this feature
(design.md sections 1, 4.2-4.4, 8) and must not be touched by T1 or T2.
