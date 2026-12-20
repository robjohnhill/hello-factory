# hello-factory

Proof of concept for the [software factory](https://github.com/robjohnhill/software-factory):
a hello world HTTP service built entirely by the factory's agents, in autopilot mode.

## App contract (every feature must keep it)

- Python 3.12, **standard library only** (no runtime dependencies).
- Code in the package `src/hello/`. `PYTHONPATH=src python3 -m hello` starts the
  HTTP server on `0.0.0.0:$PORT` (default `8080`) and serves until killed.
- `GET /health` returns `200` with body `ok`. Deploy health checks use it.
- Unit tests in `tests/` (stdlib `unittest`), run with
  `PYTHONPATH=src python3 -m unittest discover -s tests -q`.
- Acceptance tests: behave reads `specs/*/acceptance.feature` directly. Step
  definitions go in `specs/steps/`. `specs/environment.py` (already written)
  sets `context.base_url`: the deployed URL in CI, or a locally started
  `python3 -m hello` otherwise. Steps must call the service over HTTP at
  `context.base_url`, never import the app.
- `Dockerfile` and `deploy/` belong to the deployment spec; features don't change them.

## Commands

All project commands are in `.claude/factory.json`; run them with
`python3 scripts/factory_cmd.py unit|lint|typecheck|cucumber`.
