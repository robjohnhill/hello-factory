# hello-factory

A hello world HTTP service built end to end by the
[software factory](https://github.com/robjohnhill/software-factory) in
**autopilot** mode: a labelled GitHub issue becomes specs, code, tests,
reviews, a merged PR and a release, with no human input unless something
goes wrong.

- App contract: see [CLAUDE.md](CLAUDE.md).
- Delivery: see [docs/deployment/deployment.md](docs/deployment/deployment.md).
  Environments are **simulated** (the image runs inside the Actions job).
- Features and their full record: `specs/NNN-*/`.

## Use

1. Open an issue describing a feature.
2. Label it `factory`.
3. Wait. You'll hear from the factory only if it needs you (a comment on the
   issue, or an issue labelled `factory:alert`).

Kill switch: `gh variable set FACTORY_AUTOPILOT --body off`.
