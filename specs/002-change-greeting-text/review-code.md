# Code Review: 002-change-greeting-text

## Attempt 1

### Scope reviewed
`git diff main...HEAD -- . ':!specs' ':!specs/steps'` → `src/hello/app.py` (1 line)
and `tests/test_app.py` (6 lines). Cross-checked against `requirements.md`,
`design.md`, `tasks.md`.

### Findings
- NON-BLOCKING: none found; the change is a one-line literal edit exactly as
  scoped. No issue to report at this severity.

### Correctness against REQ-IDs / design
- `src/hello/app.py:17` `GREETING.body` changes from `b"Hello, world!"` to
  `b"Hello from the software factory!"` — byte-exact match to design.md
  section 3/4.2 (32 bytes). `ROUTES`, `HEALTH`, `NOT_FOUND`, `handle`,
  `split_target` untouched, matching design.md section 1/4.2 ("no signature
  changes"). REQ-HTTP-001 (as revised by this feature) satisfied.
  `hello.server`'s `Content-Length` is still derived from `len(response.body)`
  (unchanged, confirmed by reading `src/hello/server.py`), so no hand-set
  length risk flagged by design.md section 7 materialised.
- `tests/test_app.py:34,78-79` (`test_root_path`, `test_greeting`) updated to
  assert the new 32-byte body and `len == 32`, exactly the two call sites
  design.md section 4.4 enumerated. No other assertion in the file changed;
  `test_health*`, `test_not_found`, `test_routes`, `SplitTargetTests` all
  untouched, confirming REQ-HTTP-002/003/004 behaviour is unaffected
  (verified by running the full suite below).
- `git grep -n "Hello, world!" src tests` → no hits, as task T1's "Done when"
  required.

### Traceability
- Commit `081a9de` ("feat(hello): change greeting literal to factory message
  [REQ-HTTP-001] [REQ-HTTP-002] [REQ-HTTP-003]") carries REQ-IDs and matches
  the tasks.md T1 scope; `tests/test_app.py` carries inline `# REQ-HTTP-*`
  comments already present and still accurate after the edit.
- T2 ("Files: none") required only confirming `config.py`, `server.py`,
  `__main__.py`, `tests/test_config.py` stayed byte-identical — diff confirms
  no edits to any of those files.

### Design drift
- None. `design.md` names exactly one changed line (`GREETING` literal in
  `hello.app`) and that is the only line changed in `src/`. No new
  component, interface, or data-model element was introduced or omitted.

### Task/file scope
- T1 declared `Files: src/hello/app.py, tests/test_app.py` — diff touches
  exactly those two files, nothing else in `src/`/`tests/`.
- T2 declared `Files: none` — no files changed for T2, consistent.
- No developer edits to `specs/**`, `specs/steps/**`, `docs/scripts.md`, or
  `.claude/**`, consistent with the path policy and design.md's explicit
  instruction that T1/T2 must not touch `specs/steps/*` or `docs/scripts.md`.

### Unit tests
- Each dev task (T1) has unit tests covering the behaviour change
  (`test_root_path`, `test_greeting` assert the new body/length). T2 has no
  `Files` and adds no code, so no new unit test is required for it; it is
  satisfied by the pre-existing, unmodified `tests/test_config.py` passing.
  REQ-CRV-003 is met.

### Script-first (REQ-SCR-012)
- No new repeatable operation was introduced or performed by hand; no row in
  `docs/scripts.md` was added, removed, or left dangling. Not applicable
  here — no blocking issue.

### Verification run
- `PYTHONPATH=src python3 -m unittest discover -s tests -q` → 27 tests, OK.
- `python3 scripts/factory_cmd.py lint` → clean (compileall, no errors).
- `python3 scripts/factory_cmd.py cucumber` → 1 feature passed (7 scenarios,
  26 steps), 1 feature skipped (`002-change-greeting-text/acceptance.feature`
  has no dev-testable scenarios, by design — no test task for this feature).

VERDICT: PASS
