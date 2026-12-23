# Request

issue: #9

## Change the greeting text

Change the greeting returned by `GET /` from `Hello, world!` to `Hello from the software factory!`.

- `GET /` returns status 200 with the plain-text body `Hello from the software factory!` (exactly that text, no trailing newline)
- Everything else is unchanged: `GET /health` still returns `ok`, unknown paths still return 404

This changes behaviour specified by feature `001-hello-world-http-service`, so supersede its greeting requirement and the scenarios that assert `Hello, world!`. Keep the greeting covered by a `@smoke` scenario.
