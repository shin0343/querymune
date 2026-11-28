#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
mkdir -p .local
test_dir="$(mktemp -d "$PWD/.local/e2e.XXXXXX")"
export QUERYMUNE_TEST_SESSION=1
export QUERYMUNE_DB="$test_dir/workflow.sqlite3"
export QUERYMUNE_WEB_PORT="${QUERYMUNE_E2E_WEB_PORT:-18301}"
export QUERYMUNE_API_PORT="${QUERYMUNE_E2E_API_PORT:-18302}"
export QUERYMUNE_LLM_PORT="${QUERYMUNE_E2E_LLM_PORT:-18303}"
export QUERYMUNE_WEB_ORIGIN="http://127.0.0.1:$QUERYMUNE_WEB_PORT"

./scripts/run-local.sh > "$test_dir/servers.log" 2>&1 &
service="$!"
trap 'kill "$service" 2>/dev/null || true' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
for attempt in $(seq 1 90); do
  if curl -fsS "$QUERYMUNE_WEB_ORIGIN/api/studio/status" >/dev/null 2>&1; then break; fi
  if ! kill -0 "$service" 2>/dev/null || [ "$attempt" -eq 90 ]; then
    cat "$test_dir/servers.log"
    exit 1
  fi
  sleep 1
done

npm --prefix apps/web run test:e2e
