# Test review: 002-change-greeting-text

## Attempt 1

Reviewed `requirements.md`, `design.md`, `traceability.md`, the revised
`specs/001-hello-world-http-service/acceptance.feature`, `specs/steps/http_steps.py`,
`tests/test_app.py`, and the P4/P5 phase summaries, and re-ran `unit` and `cucumber`
locally.

- Scope check: `requirements.md` section 3 declares no new functional REQ-ID for this
  feature (it only revises `REQ-HTTP-001`'s body text in
  `001-hello-world-http-service/requirements.md`, REQ-ID unchanged); this feature's own
  `acceptance.feature` is correctly empty of scenarios (`specs/002-change-greeting-text/acceptance.feature:12`),
  and the revised assertions live in `001`'s feature file as design.md section 4.3
  specifies. `traceability.md` for `002` has zero rows and "Functional requirements
  without tests: **0**", which is correct given zero REQ-IDs are owned by this
  feature — not a REQ-TRC-002 violation.
- Ran `PYTHONPATH=src behave specs --tags='not @manual' -f progress`: 7 scenarios
  passed, 0 failed, 0 skipped, 26 steps passed (002's own feature file correctly
  contributes 0 scenarios and is reported as 1 skipped feature). Both scenarios that
  changed assertion text — "Greeting the visitor" (`001/acceptance.feature:18`,
  `@smoke @REQ-HTTP-001 @REQ-HTTP-004`) and "A query string does not change which path
  matched" (`001/acceptance.feature:47`, `@REQ-HTTP-003`) — now assert
  `"Hello from the software factory!"` and executed in the full suite.
- `specs/steps/http_steps.py` is untouched and still generic: `step_send_get_request`
  (`http_steps.py:26-37`) makes a real HTTP call to `context.base_url` and reads the
  real response/error; `step_response_body_is_exactly` (`http_steps.py:55-60`) does a
  byte-exact comparison against the literal from the Gherkin argument and raises an
  `AssertionError` with both values on mismatch if the server returned the wrong text —
  this is an observable, failing assertion, not a tautology, and there is no mocking of
  `hello.app`/`hello.server`: the whole stack runs over real sockets. No `pending` steps,
  no swallowed exceptions (the only `except` re-exposes the error response for the
  `Then` steps to check, per the module docstring).
- `tests/test_app.py` (`test_root_path:34`, `test_greeting:78-79`) now assert
  `handle("/").body == b"Hello from the software factory!"` and
  `len(GREETING.body) == 32` against the pure `hello.app.handle()`/`GREETING` interface
  from `design.md` sections 4.2/4.4, not an internal mock; a Developer who left the old
  13-byte literal, or introduced any other wrong literal, would fail both this unit test
  and the two acceptance scenarios above — the tests can fail and would catch a wrong
  implementation. Ran `python3 -m unittest discover -s tests -q`: 27/27 pass, matching
  the P4 summary's `unit: 27/27`.
- The `@smoke` scenario "Greeting the visitor" is an idempotent `GET /`, no state
  mutation, safe to run in production.
- Confirmed no edits to `hello.server`, `hello.config`, `hello.__main__`, or
  `specs/steps/*` (design.md's explicit no-touch list, section 4.2-4.3): `git diff`
  shows only `src/hello/app.py` (1 line) and `tests/test_app.py` (2 lines) changed in
  `src/`/`tests/`, matching design.md section 4 exactly.

- NON-BLOCKING: `tests/test_app.py:93-94` (`test_routes`, pre-existing, unchanged by
  this feature) restates the `ROUTES` data table rather than exercising request
  handling through `handle()`; cosmetic only, already noted in `001`'s P7 review and not
  introduced or worsened by this feature.
- NON-BLOCKING: no new or changed unit/acceptance test independently pins
  `len(GREETING.body) == 32` against the `Content-Length` header actually sent on the
  wire (the acceptance step only checks the body bytes, not the header value); the
  existing design (section 1) relies on `hello.server` deriving `Content-Length` from
  `len(response.body)`, which is unit-untested at the transport layer but out of scope
  for this feature (design.md section 1) and already flagged as a risk with a
  mitigation (design.md section 7, row 2) rather than a new test.

No BLOCKING findings. Every changed assertion is observable, exercises the public
HTTP/Python interfaces from `design.md`, ran in the full suite, and would fail against
a wrong implementation (e.g. a Developer who left the old text, used the wrong byte
count, or edited `hello.server`/`specs/steps/*` instead of `hello.app`).

VERDICT: PASS
