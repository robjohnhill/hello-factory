# Request

issue: #1

## Hello world HTTP service

As a visitor, I want the service to greet me so that I can see it is running.

- `GET /` returns status 200 with the plain-text body `Hello, world!`
- `GET /health` returns status 200 with the body `ok` (used by deploy health checks)
- Any other path returns status 404

Follow the app contract in CLAUDE.md. The greeting is the critical path, so it should be covered by a `@smoke` scenario.
