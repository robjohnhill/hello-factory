---
id: 002-change-greeting-text
title: Change the greeting text
status: implemented
owner:
approved_by: autopilot
supersedes:
---

# Change the greeting text: Requirements

## 1. Purpose
The greeting served at `GET /` must read `Hello from the software factory!` instead
of `Hello, world!`. This feature only changes behaviour already specified by feature
`001-hello-world-http-service`; it introduces no new externally visible behaviour of
its own.

## 2. Scope
### In scope
- The exact body text returned by `GET /`.

### Out of scope
- `GET /health`, unknown-path handling, listen address/port, and any other
  behaviour of `001-hello-world-http-service`: all unchanged.
- Dockerfile and `deploy/` configuration (covered by the deployment spec).

## 3. Requirements (EARS)
- none: this feature only changes earlier behaviour (see section 6).

## 4. Non-functional requirements
- none.

## 5. Open questions
- none

## 6. Changes to earlier features
- `specs/001-hello-world-http-service/requirements.md`: `REQ-HTTP-001` revised so
  the `GET /` body is exactly `Hello from the software factory!` (32 bytes) instead
  of `Hello, world!` (13 bytes). REQ-ID and tag unchanged. Front-matter `status` set
  to `draft` and `revised: 2026-12-22 by specs/002-change-greeting-text` added.
- `specs/001-hello-world-http-service/acceptance.feature`: the "Greeting the
  visitor" scenario (tagged `@smoke` `@REQ-HTTP-001` `@REQ-HTTP-004`) and the
  "A query string does not change which path matched" scenario (tagged
  `@REQ-HTTP-003`) now assert the body is exactly `Hello from the software
  factory!`. Tags unchanged. Front-matter `status` set to `draft` and
  `revised: 2026-12-22 by specs/002-change-greeting-text` added.
