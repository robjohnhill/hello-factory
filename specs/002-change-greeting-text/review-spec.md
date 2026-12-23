# Spec review: 002-change-greeting-text

## Gate 1 attempt 1
- NOTE: Request coverage is complete and there is no scope creep. Every bullet of
  `request.md` is accounted for: the new body text and "no trailing newline" land in the
  revised `REQ-HTTP-001` (`Hello from the software factory!`, correctly counted as 32
  bytes); `GET /health` returning `ok` and unknown paths returning 404 stay with the
  untouched `REQ-HTTP-002`/`REQ-HTTP-003`; the greeting is still covered by the `@smoke`
  "Greeting the visitor" scenario. This feature adds no requirement of its own, which is
  right: restating behaviour it edited in place in 001 would breach REQ-SPEC-010.
- NOTE: The REQ-SPEC-008 edit-in-place discipline is honoured. `REQ-HTTP-001` keeps its
  REQ-ID and its `@REQ-HTTP-001` tag; both 001 files carry
  `revised: 2026-12-22 by specs/002-change-greeting-text`; `supersedes:` is empty in this
  feature's front-matter. `request.md` says "supersede its greeting requirement", but the
  analyst correctly read that as the factory's edit-in-place mechanism rather than a
  literal `supersedes:` entry.
- NOTE: No earlier scenario still asserts the old behaviour. Both scenarios that asserted
  `Hello, world!` ("Greeting the visitor" and "A query string does not change which path
  matched", `@REQ-HTTP-003`) were edited in place to the new text with tags unchanged;
  nothing was deleted, skipped or tagged `@manual`. The only remaining `Hello, world!`
  strings in `specs/` are in `001/request.md` and `001/review-code.md`, which are
  historical records and must not be rewritten.
- NOTE: An empty `acceptance.feature` for this feature is legitimate here, not a coverage
  hole: `spec_lint.py` suppresses GHK001 ("no scenarios found") exactly when the feature
  revises an earlier feature's requirements, and the behaviour is exercised by the revised
  001 scenarios, which behave picks up via `specs/*/acceptance.feature`.
- NOTE: For the Architect at Gate 2, not a Gate 1 defect:
  `specs/001-hello-world-http-service/design.md` still documents
  `GREETING = Response(200, b"Hello, world!", ...)` with "13 body bytes" (lines 55, 72-73),
  and `src/hello/app.py:17` plus the unit tests at `tests/test_app.py:34,78` still pin the
  old string. The design and tasks for this feature need to cover both the 001 design
  update and the `Content-Length` change from 13 to 32 bytes that
  `src/hello/server.py` derives from the body.
- NOTE: Reverting `001/requirements.md` and `001/acceptance.feature` to `status: draft`
  while leaving `approved_by: autopilot` in place is metadata only; lint accepts it
  (FM004 fires only for approved-or-later specs). Flagging in case the owner would rather
  see `approved_by` cleared when a spec goes back to draft.
- NOTE: The greeting text is an externally visible change to `GET /`, so any consumer
  asserting the old body breaks. It is not raised as a RISK: the maintainer asked for
  exactly this change in `request.md`, the deploy health check (`GET /health` -> `ok`) is
  explicitly unchanged, and no ADR, `docs/deployment/deployment.md` or README hardcodes
  the greeting.
VERDICT: PASS
