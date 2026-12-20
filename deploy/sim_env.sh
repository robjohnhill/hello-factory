#!/usr/bin/env bash
# Simulated environment for the proof of concept (see docs/deployment/deployment.md).
# "Deploying" runs the release image, by digest, in this GitHub Actions job's Docker.
# Nothing stays running after the job. last-good-<env> tags make rollback real.
set -euo pipefail
cmd="${1:?usage: sim_env.sh deploy|health|ensure|rollback|mark-good}"
: "${FACTORY_ENV:?}" "${FACTORY_REGISTRY:?}"
NAME="hello-$FACTORY_ENV"
MARK="${FACTORY_PHASE_DIR:-.}/rolled-back"

login() { echo "${GITHUB_TOKEN:?GITHUB_TOKEN not set}" | docker login ghcr.io -u "${GITHUB_ACTOR:-factory}" --password-stdin >/dev/null; }
start() { docker rm -f "$NAME" >/dev/null 2>&1 || true; docker run -d --name "$NAME" -p 8080:8080 "$1" >/dev/null; echo "started $1"; }
health() {
  for _ in $(seq 1 30); do
    if curl -fsS "${FACTORY_ENV_URL:?}/health"; then echo; return 0; fi
    sleep 1
  done
  docker logs "$NAME" 2>&1 | tail -n 50 || true
  return 1
}

case "$cmd" in
  deploy)    login; start "${FACTORY_DIGEST:?}" ;;
  health)    health ;;
  ensure)    login; start "${FACTORY_DIGEST:?}"; health ;;   # tests run in a later job than deploy
  rollback)
    login
    prev="$FACTORY_REGISTRY:last-good-$FACTORY_ENV"
    if docker pull -q "$prev" >/dev/null 2>&1; then
      start "$prev"; health; touch "$MARK"
    else
      docker rm -f "$NAME" >/dev/null 2>&1 || true
      echo "no previous good version of $FACTORY_ENV; environment stopped"; touch "$MARK"
    fi ;;
  mark-good)
    if [ -f "$MARK" ]; then echo "rolled back: not marking $FACTORY_DIGEST as good"; exit 0; fi
    login; docker buildx imagetools create -t "$FACTORY_REGISTRY:last-good-$FACTORY_ENV" "${FACTORY_DIGEST:?}" ;;
  *) echo "unknown command $cmd" >&2; exit 2 ;;
esac
