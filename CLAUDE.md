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

<!-- factory:begin: managed by the software factory (templates/claude-factory.md); edit it in the factory repo and sync, never here -->
## Software factory

This project is built and delivered by the [software factory](https://github.com/robjohnhill/software-factory).
Every factory project follows the same generic architecture: the same phases
P0–P16, agents, gates, guardrails, phase summaries, feature and release
reports, and these instructions. Only the technology-specific parts differ:
commands and toolchain in `.claude/factory.json`, environments and
deploy/test/rollback commands in `docs/deployment/deployment.md`.

- **The factory rules apply here.** They are in `.claude/factory/rules.md`, a copy
  of the factory's `docs/factory-rules.md`. Read them before changing how this
  project is specified, built, tested or delivered.
- **Factory files are managed.** The files listed in `.claude/factory.lock.json`,
  this section and the generated `.github/workflows/factory-*.yml` are never
  edited in this project. `scripts/factory_conformance.py` runs in every PR and
  fails on any drift. This project customises only `.claude/factory.json`, the
  deployment spec, its specs, code and project scripts, the rest of this file,
  and extra `permissions.allow` rules.
- **A merge conflict in a managed file is resolved by `factory_sync.py`
  (REQ-UNI-008),** run on the merged branch, never by choosing either side.
- **Features start from the base branch (REQ-ORCH-011).** Stack a feature on an
  unmerged one only when it needs that code: `factory_run.py "<request>" --on
  factory/<lower>`. Merge stacked PRs bottom-up into the base branch, never into
  each other.
- **Factory changes are made in the factory (REQ-UNI-005).** An owner instruction
  about how the factory works, or a factory bug found here, is a change to the
  software-factory repo: a rule in its `docs/factory-rules.md`, then spec-first,
  then code and tests. Then sync every project from the factory with
  `python3 scripts/factory_sync.py <project>` and deliver the sync as a PR.
- **Do everything unprompted (R17).** Commit, push, re-run autopilot, close stale
  alerts, approve waiting gates and production deployments, and fix factory bugs
  you find, without asking first. End with a report, never a question. Stop only to
  ask the owner's advice on a decision only they can make (R20). Run project and
  factory scripts without asking permission (R21).
<!-- factory:end -->
