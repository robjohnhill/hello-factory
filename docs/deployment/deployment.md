---
id: deployment
title: hello-factory deployment spec
status: approved
owner: robjohnhill
approved_by: robjohnhill
supersedes:
---

# hello-factory: Deployment spec

This document is the source of truth for how this project is built,
deployed, tested and rolled back. The GitHub Actions workflows are generated
from it (P0), and `scripts/dspec.py` runs its commands at release time.
Change it through Gate 2 like any other spec. Under autopilot, any change to
it is high-risk and needs a human.

Approved by robjohnhill on 2026-12-20 through the setup choices (Python
service, simulated environments).

## Artifact

A container image built from `Dockerfile` and pushed to
`ghcr.io/robjohnhill/hello-factory`, tagged with the release version and
identified by its **digest**. Every later phase uses that digest; nothing is
rebuilt. Promotion adds the `stable` tag to the tested digest.

## Environments

This is a proof of concept, so the environments are **simulated**: deploying
runs the image by digest inside the GitHub Actions job (`deploy/sim_env.sh`)
at `http://localhost:8080`. Every phase is exercised, but nothing stays
running after the job.

| Environment | Purpose | Approval |
|---|---|---|
| `staging` | Pre-prod: full acceptance suite | none |
| `production` | Live (simulated) | `production`: required reviewer robjohnhill; `production-auto`: none (autopilot, low-risk releases only) |

Because the test job runs on a different runner from the deploy job, the
staging `tests` command starts the same digest again before testing.

## Health, tests and smoke

- Healthy: `GET /health` returns 200 within 30 seconds.
- Staging: every scenario not tagged `@manual` or `@superseded`, run with behave.
- Production smoke: scenarios tagged `@smoke`, except `@superseded` ones. On success the digest is
  tagged `last-good-production`.

## Rollback

`deploy/sim_env.sh rollback` runs `last-good-<env>` (the last version that
passed), then the smoke tests run against it. If there is no previous good
version, the environment is stopped.

## Secrets

`GITHUB_TOKEN` only (provided by GitHub Actions; used to push and pull the
image). No secrets to create.

## Contract
Commands run with `bash -euo pipefail` and receive `FACTORY_DIGEST`,
`FACTORY_VERSION`, `FACTORY_REGISTRY`, `FACTORY_ENV`, `FACTORY_ENV_URL`,
`FACTORY_DIGEST_FILE` and `FACTORY_PHASE_DIR`.

```toml
[release]
trigger = "manual"                # autopilot also releases on every merge

[build]
artifact_type = "container-image"
registry = "ghcr.io/robjohnhill/hello-factory"
command = '''
echo "$GITHUB_TOKEN" | docker login ghcr.io -u "${GITHUB_ACTOR:-factory}" --password-stdin
docker build -t "$FACTORY_REGISTRY:$FACTORY_VERSION" .
docker push "$FACTORY_REGISTRY:$FACTORY_VERSION"
docker inspect --format='{{index .RepoDigests 0}}' "$FACTORY_REGISTRY:$FACTORY_VERSION" > "$FACTORY_DIGEST_FILE"
'''
secrets = ["GITHUB_TOKEN"]

[scan]
command = '''
if git grep -nIE 'sk-ant-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----' -- ':!docs' ':!specs'; then
  echo "possible secret committed"; exit 1
fi
python3 -m compileall -q src
'''

[promote]
command = '''
echo "$GITHUB_TOKEN" | docker login ghcr.io -u "${GITHUB_ACTOR:-factory}" --password-stdin
docker buildx imagetools create -t "$FACTORY_REGISTRY:stable" "$FACTORY_DIGEST"
'''
secrets = ["GITHUB_TOKEN"]

[[environments]]
name = "staging"
url = "http://localhost:8080"
deploy = "bash deploy/sim_env.sh deploy"
health = "bash deploy/sim_env.sh health"
tests = '''bash deploy/sim_env.sh ensure && behave specs --tags='not @manual and not @superseded' -f json -o "$FACTORY_PHASE_DIR/cucumber.json" -f progress'''
rollback = "bash deploy/sim_env.sh rollback"
secrets = ["GITHUB_TOKEN"]

[[environments]]
name = "production"
production = true
url = "http://localhost:8080"
deploy = "bash deploy/sim_env.sh deploy"
health = "bash deploy/sim_env.sh health"
smoke = '''behave specs --tags='@smoke and not @manual and not @superseded' -f json -o "$FACTORY_PHASE_DIR/cucumber.json" -f progress && bash deploy/sim_env.sh mark-good'''
rollback = "bash deploy/sim_env.sh rollback"
secrets = ["GITHUB_TOKEN"]
```
