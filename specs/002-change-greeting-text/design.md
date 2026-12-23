---
id: 002-change-greeting-text
title: Change the greeting text: Design
status: implemented
owner:
approved_by: autopilot
supersedes:
---

# Change the greeting text: Design

## 1. Overview
This feature changes one literal value, not the architecture. `GET /` is
already served by the pure core `hello.app.handle()` (ADR-0002), which looks
`"/"` up in the `ROUTES` table and returns the immutable `GREETING`
`Response`; the transport adapter `hello.server.HelloHandler.do_GET`
(ADR-0001) already writes `Content-Length: len(response.body)` from that
value rather than a hardcoded number. So the only change anywhere in
`src/` is the `body` bytes of the `GREETING` constant in `hello.app`
(13 bytes `b"Hello, world!"` -> 32 bytes
`b"Hello from the software factory!"`); `hello.server`, `hello.config` and
`hello.__main__` are untouched, and no new component, data model, interface
or deployment behaviour is introduced. The existing seam is exactly what
makes this a one-line, disjoint change: the Developer edits
`src/hello/app.py` alone, and the Test Engineer's step definitions (already
generic — "the response body is exactly `{text}`") need no change at all,
only the already-revised assertion text in
`specs/001-hello-world-http-service/acceptance.feature`.

The one piece of drift this phase must also fix is documentation, not code:
`specs/001-hello-world-http-service/design.md` still states the old 13-byte
body and literal in its data model and interface sections. Per the path
policy the Architect may write any `specs/*/design.md`, so section 3 below
edits that file in place (mirroring how the Analyst edited
`001/requirements.md` and `001/acceptance.feature`), setting its status back
to `draft` with a `revised:` note, so no spec in the repository still
documents `Hello, world!` as current behaviour.

## 2. Component view
No component changes. For reference, the affected node is `hello.app`
(shaded); everything else from `001/design.md` section 2 is unchanged:

```mermaid
flowchart LR
    client[HTTP client<br/>behave steps / curl / deploy health] -->|GET| server
    subgraph proc["process: python3 -m hello"]
        main["hello.__main__<br/>unchanged"]
        config["hello.config<br/>unchanged"]
        server["hello.server<br/>unchanged: Content-Length derived from len(body)"]
        app["hello.app<br/>GREETING.body literal changes"]
    end
    main --> config
    main --> server
    server -->|"handle(self.path)"| app
    env[["env: PORT"]] -.-> config

    style app fill:#ffe9a8,stroke:#b8860b
```

## 3. Data model
Same two entities as `001/design.md` section 3 (`Response` NamedTuple,
`ROUTES` dict); only the `GREETING` constant's value changes:

| Entity | Kind | Change |
|---|---|---|
| `GREETING` (module constant in `hello.app`) | `Response(200, body, "text/plain; charset=utf-8")` | `body` changes from `b"Hello, world!"` (13 bytes) to `b"Hello from the software factory!"` (32 bytes). Status and `content_type` unchanged. |
| `ROUTES["/"]` | `dict` entry | Value follows `GREETING` automatically; the key `"/"` and the dict's shape are unchanged. |
| `HEALTH`, `NOT_FOUND`, `ROUTES["/health"]` | unchanged | Out of scope (requirements.md section 2). |

**Correction to `specs/001-hello-world-http-service/design.md` (edited in place by this
phase, not by source code):**
- Section 3: `GREETING = Response(200, b"Hello, world!", "text/plain; charset=utf-8")`
  (13 body bytes) -> `GREETING = Response(200, b"Hello from the software factory!",
  "text/plain; charset=utf-8")` (32 body bytes).
- Section 4.1 interface table: the two rows for `GET /` and `GET /?<anything>`
  update their body column from `Hello, world!` to
  `Hello from the software factory!`.
- Front matter: `status: implemented` -> `status: draft`,
  `revised: 2026-12-22 by specs/002-change-greeting-text` added — the design no
  longer matches the code until the Developer makes the corresponding change,
  the same reasoning already applied to `001/requirements.md` and
  `001/acceptance.feature`.

## 4. Interfaces

### 4.1 HTTP interface (supersedes the two changed rows of `001/design.md` section 4.1)
| Method | Request target | Status | `Content-Type` | Body (exact bytes) | REQ |
|---|---|---|---|---|---|
| GET | `/` | 200 | `text/plain; charset=utf-8` | `Hello from the software factory!` (32 bytes) | REQ-HTTP-001 |
| GET | `/?<anything>` | 200 | `text/plain; charset=utf-8` | `Hello from the software factory!` (32 bytes) | REQ-HTTP-001, REQ-HTTP-003 |

All other rows of `001/design.md` section 4.1 (`/health`, `/health?...`, 404s,
non-GET methods) are unchanged and not repeated here.

### 4.2 Python interface (`src/hello/app.py`)
No signature changes. One constant's literal value changes:

```python
# src/hello/app.py — only this line changes
GREETING = Response(200, b"Hello from the software factory!", "text/plain; charset=utf-8")
```

`split_target`, `handle`, `ROUTES`, `HEALTH`, `NOT_FOUND`, and every other
module (`hello.config`, `hello.server`, `hello.__main__`) keep the exact
signatures and docstrings already pinned in `001/design.md` sections 4.2.

### 4.3 Step definition contract
No change. `specs/steps/` already implements generic steps
(`Given the service is running`, `When a client sends a GET request to
"{target}"`, `Then the response status is {code:d}`,
`Then the response header "{name}" is "{value}"`,
`Then the response body is exactly "{text}"` — see `001/design.md` section
4.3) that take the expected body text as a Gherkin argument. The Test
Engineer does not touch `specs/steps/`; only the literal text asserted by the
already-revised scenarios in
`specs/001-hello-world-http-service/acceptance.feature` changed, and that
revision was made by the Analyst in P1.

### 4.4 Unit tests (`tests/`)
`tests/test_app.py` has the old literal hardcoded in three places that must
change (listed for the Planner/Developer, not a new test design):
- `test_root_path`: `handle("/").body == b"Hello, world!"` -> the new 32-byte
  literal.
- `test_greeting`: `GREETING.body == b"Hello, world!"` and
  `len(GREETING.body) == 13` -> the new literal and `32`.

No new test file or test case is needed; `001/design.md` section 4.4's test
inventory is otherwise unchanged.

## 5. Deployment impact
**None.** No new config, secrets, environments or build changes.
`docs/deployment/deployment.md` keeps `status: approved` and is not edited by
this phase:
- The build (`[build]`), scan (`[scan]`) and promote (`[promote]`) commands
  are content-agnostic (image build, secret grep, `compileall`); none inspect
  response bodies.
- The health check (`GET /health` -> `ok`) and smoke scenario tag (`@smoke`)
  are unaffected — the `@smoke` "Greeting the visitor" scenario still exists
  on `GET /`, just with the new expected body (already revised in P1).
- `Content-Length` is still computed, never hand-set (section 1), so the
  byte-count change needs no change to `Dockerfile` or `deploy/sim_env.sh`.

## 6. Requirement mapping
| REQ-ID | Components |
|---|---|
| REQ-HTTP-001 (revised by this feature; REQ-ID and `@REQ-HTTP-001` tag unchanged, see requirements.md section 6) | `hello.app` (`GREETING` literal, `ROUTES["/"]`, `handle`, `split_target` — unchanged logic, changed constant), `hello.server.HelloHandler.do_GET` (unchanged: still derives `Content-Length` from `len(response.body)`) |

REQ-HTTP-002, REQ-HTTP-003, REQ-HTTP-004 and REQ-NFR-001 are out of scope
(requirements.md section 2) and no component touched by this feature affects
them; `001/design.md` section 6 still maps them correctly.

## 7. Risks
| Risk | Mitigation |
|---|---|
| The old 13-byte literal is hardcoded in three places beyond `hello.app.GREETING` (`tests/test_app.py` twice, `001/design.md` sections 3 and 4.1); missing one leaves a stale test or a misleading design doc even though the HTTP behaviour is correct. | This design enumerates every location (section 3 and 4.4 above); the Planner turns each into a task; `git grep -n "Hello, world!"` after the Developer's change should return no hits outside `specs/001-hello-world-http-service/request.md` and `review-code.md`, which are historical records (per `review-spec.md`'s Gate 1 note) and must not be touched. |
| A Developer "fixing" `hello.server` to hardcode `Content-Length: 32` instead of relying on `len(response.body)` would silently break if the body ever changed again. | Not needed and not requested: `do_GET` already computes `Content-Length` dynamically (ADR-0002 consequence); section 4.2 states explicitly that `hello.server` is unchanged, so review should reject any edit to that file for this feature. |
| Reviewers or future features could assume `001/design.md`'s `status: implemented` is still accurate and skip re-checking it. | This phase sets `001/design.md` front matter back to `draft` with a `revised:` note (section 3), the same convention already used for `001/requirements.md` and `001/acceptance.feature`, so the drift is visible rather than silent. |

## 8. Project scripts
`REQ-SCR-010`: this feature changes one literal and introduces no new
repeatable operation (no new run/build/seed/scaffold/deploy/check step).
`docs/scripts.md` already lists everything this feature needs to verify
itself; no script is added or changed.

| Script | Purpose | Usage | New? |
|---|---|---|---|
| `scripts/factory_cmd.py` | Run unit tests (`unittest discover`), lint (`compileall`) or the acceptance suite (`behave`) from `.claude/factory.json` | `python3 scripts/factory_cmd.py unit` to verify the new 32-byte `GREETING` body and the updated `tests/test_app.py` assertions; `python3 scripts/factory_cmd.py cucumber` to run the revised `001/acceptance.feature` scenarios against the new text | Existing |
| `deploy/sim_env.sh` | Deploy/health-check the simulated environment at Gate 3/4 release time | `bash deploy/sim_env.sh deploy\|health\|ensure\|rollback\|mark-good` (unchanged; `GET /health` still returns `ok`, independent of the greeting) | Existing |

## 9. ADRs
None. Changing a response body literal is cheap to reverse (a one-line edit
to `hello.app.GREETING`, covered by unit and acceptance tests either way) and
does not meet the bar in the Architect's brief for an ADR; no existing ADR is
superseded.
