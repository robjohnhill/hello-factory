# Code review: 001-hello-world-http-service

## Attempt 1

Scope reviewed: `git diff main...HEAD -- . ':!specs' ':!specs/steps'` —
`src/hello/{__init__,__main__,app,config,server}.py`, `tests/test_app.py`,
`tests/test_config.py` (455 added lines, no deletions, no files outside the
`Files:` lists of T1–T4). `python3 scripts/factory_cmd.py unit` → 27 tests, OK.
`lint` (compileall) → clean. `cucumber` → 1 feature, 7 scenarios, 26 steps
passed.

### Correctness against requirements

- REQ-HTTP-001: `src/hello/app.py:17` `GREETING = Response(200, b"Hello, world!", "text/plain; charset=utf-8")` is byte-exact (13 bytes, no newline); `src/hello/server.py:19-24` writes status, `Content-Type` and `Content-Length: 13` and the raw bytes. Verified over the wire by the `@smoke` "Greeting the visitor" scenario. Correct.
- REQ-HTTP-002: `src/hello/app.py:18` (`b"ok"`, 2 bytes) and `ROUTES["/health"]`. Correct.
- REQ-HTTP-003: `src/hello/app.py:28-31` `split_target` uses `str.partition("?")` with no unquoting, normalisation, case folding or trailing-slash stripping, and `src/hello/app.py:34-37` does an exact `dict.get` with `NOT_FOUND` as default. `/health/`, `/Health`, `/HEALTH`, `/does-not-exist` and `""` all 404; `/?x=1` and `/health?x=1` still match. Matches design.md sections 4.1 rules 1-2 and risk 1. Correct.
- REQ-HTTP-004: `src/hello/config.py:12-13` (`HOST = "0.0.0.0"`, `DEFAULT_PORT = 8080`) and `resolve_port` (`src/hello/config.py:16-38`): unset/empty → 8080, numeric in 1-65535 accepted, non-numeric and out-of-range raise `ValueError`. `make_server` binds `(host, port)`; `main()` resolves then binds. Correct.
- REQ-NFR-001: the only imports across the package are `http.server`, `os`, `signal`, `threading`, `typing` — standard library only, exactly the set design.md section 6 permits. Correct.
- Scope exclusions respected: no handler for non-GET methods, so `http.server` answers `501` as design.md section 4.1 predicts; the 404 body is defined but not asserted.

### Findings

- NON-BLOCKING: `src/hello/__main__.py:20-22` (REQ-HTTP-004) — `except ValueError: return 1` discards the message `resolve_port` raised (`"PORT must be an integer, got 'abc'"`). The task's "non-zero exit" contract is met, but design.md section 7 introduced the `ValueError` precisely so a malformed `PORT` fails *visibly* rather than as a confusing timeout; with the message swallowed, `docker logs` shows nothing and the operator sees only exit code 1. Suggest printing the exception to `stderr` before returning 1.
- NON-BLOCKING: `src/hello/__main__.py:25` (REQ-HTTP-004) — `print(f"listening on {HOST}:{port}")` without `flush=True`. When stdout is not a tty (every container and the behave harness) Python block-buffers, so the startup line only appears when the process exits; the acceptance run above shows `listening on 0.0.0.0:41721` printed *after* all seven scenarios. The design asks for a startup line on stdout; nothing asserts it, so this is diagnostics only, but `flush=True` would make it useful.
- NON-BLOCKING: `src/hello/server.py:27-28` (REQ-HTTP-004) — `_ReusableThreadingHTTPServer` subclass exists only to set `allow_reuse_address = True`, which `http.server.HTTPServer` already sets (`allow_reuse_address = 1`) and `ThreadingHTTPServer` inherits. The subclass is dead weight; `make_server` could return `ThreadingHTTPServer((host, port), HelloHandler)` directly and still satisfy the design's "Sets allow_reuse_address".
- NON-BLOCKING: `src/hello/server.py:9-10` vs `src/hello/__main__.py:8-9` — `server.py` imports absolutely (`from hello.app import handle`), `__main__.py` relatively (`from .config import ...`). Both work under `PYTHONPATH=src`, but the absolute form makes `hello.server` silently depend on the package being importable as top-level `hello`. Pick one style; relative is the safer one inside a package.
- NON-BLOCKING: T3 (`src/hello/server.py`) and T4 (`src/hello/__main__.py`) ship with no unit tests (REQ-HTTP-001..004). This is not developer drift: tasks.md states "no dedicated unit tests (behaviour is covered end-to-end by the acceptance suite in P5/P6)" for both, and that plan was approved at Gate 2. The claim holds in practice — the passing acceptance run exercises `do_GET`'s status, `Content-Type` and byte-exact bodies on the 200 paths, the 404 paths, and `make_server`/`main()` binding `$PORT` on `0.0.0.0` (the harness sets a random free `PORT` and `_wait_healthy` would time out otherwise). Not treated as the REQ-CRV-003 "task without unit tests" failure because the gap is an approved, independently covered plan decision rather than untested behaviour, but a future feature touching `server.py` should add a direct test of `do_GET`'s header writing.
- NON-BLOCKING: `specs/001-hello-world-http-service/traceability.md:7-10` — the generated Tests column lists `__pycache__/*.pyc` artefacts alongside the real test files. The `.pyc` files are untracked (gitignored), so this is cosmetic noise from `scripts/traceability.py`, not a code defect; worth a filter in the generator.

### Checks with no findings

- Every behaviour change traces to a REQ-ID: all five source files carry a module docstring naming their REQ-IDs, every unit test carries a `# REQ-HTTP-00N` comment or a REQ-ID in its class docstring, and all five feature commits are tagged `[REQ-HTTP-00N]`.
- No design drift: `Response`, `GREETING`/`HEALTH`/`NOT_FOUND`, `ROUTES`, `split_target`, `handle`, `HOST`, `DEFAULT_PORT`, `resolve_port`, `HelloHandler` (`server_version = "hello/1.0"`, default `protocol_version`, never `send_error`), `make_server` and `main` all match the signatures and semantics in design.md sections 3 and 4.2. No persistence or external state, as designed.
- Security: no user input reaches the filesystem, a subprocess, `eval`, or a format string used as a template; responses are fixed byte constants, so no injection or reflection surface. `PORT` is the only external input and is validated and range-checked before `bind()`. No secrets, no logging of request bodies. Unprivileged port default is compatible with `USER nobody`.
- Error handling: `handle` cannot raise (total function over `str`); `resolve_port` raises only `ValueError` with actionable messages and uses `from None` to keep the traceback clean; `main` closes the socket in a `finally`; `shutdown()` runs on a helper thread, avoiding the documented deadlock.
- No files changed outside the tasks' `Files:` lists. The two ADRs under `docs/architecture/adr/` were added by the Gate 2 commit `1f255d4` (architect phase), not by P4.
- Tests test behaviour, not implementation: `tests/test_app.py` asserts status, byte-exact bodies and content types for all nine targets in design.md section 4.4; `tests/test_config.py` covers both default branches, the happy path, non-numeric, all three out-of-range values and both inclusive boundaries.

VERDICT: PASS
