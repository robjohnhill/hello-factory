---
id: 001-hello-world-http-service
title: Hello world HTTP service
status: draft
owner:
approved_by:
supersedes:
---

# Hello world HTTP service: Requirements

## 1. Purpose
This is the first feature of the hello-factory proof of concept: a minimal HTTP
service that greets visitors on the root path and exposes a health endpoint for
deploy tooling. It establishes the externally visible behaviour that later
features build on.

## 2. Scope
### In scope
- `GET /` returning a fixed plain-text greeting.
- `GET /health` returning a fixed plain-text body, used by deploy health checks.
- The response for any other request path.
### Out of scope
- Authentication, TLS/HTTPS termination, request logging.
- Any HTTP method other than GET (see open questions).
- Dockerfile and `deploy/` configuration (covered by the deployment spec).

## 3. Requirements (EARS)
<!--
One bullet per requirement, starting with a bold REQ-ID: REQ-<AREA>-<NNN>
(AREA = 2-5 capital letters for this feature, e.g. PWR). Every requirement uses SHALL.
Patterns:
  Ubiquitous:   The system SHALL <response>.
  Event:        WHEN <trigger>, the system SHALL <response>.
  State:        WHILE <state>, the system SHALL <response>.
  Unwanted:     IF <condition>, THEN the system SHALL <response>.
  Optional:     WHERE <feature is included>, the system SHALL <response>.
Non-functional requirements use AREA NFR.
-->
- **REQ-HTTP-001:** WHEN a client sends a GET request to path "/", the system SHALL respond with status code 200 and the plain-text body "Hello, world!".
- **REQ-HTTP-002:** WHEN a client sends a GET request to path "/health", the system SHALL respond with status code 200 and the plain-text body "ok".
- **REQ-HTTP-003:** WHEN a client sends a GET request to any path other than "/" or "/health", the system SHALL respond with status code 404.

## 4. Non-functional requirements
- **REQ-NFR-001:** The system SHALL run with zero third-party runtime dependencies, using only the Python 3.12 standard library.

## 5. Open questions
<!-- Anything the Analyst could not decide. The factory asks these before Gate 1. -->
- request.md does not say what the service should do for HTTP methods other than GET (e.g. POST, HEAD, PUT) on "/" or "/health". These requirements only cover GET; the Architect/human should confirm whether non-GET methods should also return 404, or something else (e.g. 405), before Gate 1.
