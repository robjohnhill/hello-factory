---
phase: P2
name: Design
scope: feature 001-hello-world-http-service
owner: architect
result: PASS
started: 2026-12-22T00:19:28Z
finished: 2026-12-22T00:19:28Z
input: 1cd73379de280be30f5e2aa318312e0941944ff5
gate: approved:autopilot
link: https://github.com/robjohnhill/hello-factory/actions/runs/50929966952
---
## Summary
Designed the hello world service as a stdlib-only `ThreadingHTTPServer` with a pure `handle(target) -> Response` core, splitting port resolution into `hello.config` so the `PORT`-unset branch of REQ-HTTP-004 is unit-testable, and routing into one exact `dict` lookup so every REQ-HTTP-003 near-miss is decided in a single place. Two ADRs record the costly-to-reverse choices: the server model (ADR-0001) and the transport/behaviour seam (ADR-0002). Gate 2 took two Spec Critic attempts: attempt 1 blocked on `resolve_port`'s undefined "out-of-range" bound; attempt 2 pinned it to `1-65535` (with `PORT=0` an explicit error) and added the matching test rows, and passed clean. Deployment impact is none: the existing `Dockerfile`, `deploy/sim_env.sh` and deployment spec already fit, so `docs/deployment/deployment.md` stays approved and untouched.

## Metrics
- components: 4
- adrs: 2
- deployment_changes: 0

## Issues and follow-ups
None blocking. Non-blocking notes from the Gate 2 review for the Developer: `hello.__main__` must actually invoke `main()` under `if __name__ == "__main__"` or the server exits immediately and every acceptance scenario times out; `main()`'s non-zero exit on a `ValueError` from `resolve_port` should be explicit. Three cosmetic items (empty path listed as an HTTP target, `allow_reuse_address` restating a default, `collections.abc` missing from an import list) are left as-is.
