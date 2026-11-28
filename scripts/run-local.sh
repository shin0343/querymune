#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
if [ -f .local/env ]; then
  set -a
  . ./.local/env
  set +a
fi
: "${QUERYMUNE_OWNER_KEY:?Run scripts/setup-models.sh first}"
: "${QUERYMUNE_LLM_KEY:?Run scripts/setup-models.sh first}"
llama="${QUERYMUNE_LLAMA_BIN:-.models/llama/llama-server}"
llm_port="${QUERYMUNE_LLM_PORT:-18081}"
api_port="${QUERYMUNE_API_PORT:-8000}"
web_port="${QUERYMUNE_WEB_PORT:-3000}"
web_bind="${QUERYMUNE_WEB_BIND:-127.0.0.1}"
gpu_layers=0
if [ "$(uname -sm)" = "Darwin arm64" ]; then gpu_layers=99; fi

export QUERYMUNE_LLM_ORIGIN="http://127.0.0.1:$llm_port"
export QUERYMUNE_API_ORIGIN="http://127.0.0.1:$api_port"
export QUERYMUNE_WEB_ORIGIN="http://127.0.0.1:$web_port"
export NEXT_TELEMETRY_DISABLED=1
umask 077
mkdir -p .local
key_file="$(mktemp .local/provider.XXXXXX)"
printf '%s\n' "$QUERYMUNE_LLM_KEY" > "$key_file"
model_pid=""
api_pid=""
web_pid=""
cleanup() {
  for pid in "$model_pid" "$api_pid" "$web_pid"; do
    if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || true; fi
  done
  rm -f "$key_file"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

"$llama" --model .models/qwen/model.gguf --alias querymune-qwen --host 127.0.0.1 \
  --port "$llm_port" --ctx-size 2048 --parallel 1 --threads 4 --n-gpu-layers "$gpu_layers" \
  --api-key-file "$key_file" --no-ui --cors-origins "$QUERYMUNE_API_ORIGIN" \
  > .local/model.log 2>&1 &
model_pid=$!
for attempt in $(seq 1 90); do
  kill -0 "$model_pid" 2>/dev/null || { echo "Model failed to start. See .local/model.log." >&2; exit 1; }
  if curl -fsS "$QUERYMUNE_LLM_ORIGIN/health" >/dev/null 2>&1; then break; fi
  if [ "$attempt" -eq 90 ]; then echo "Model startup timed out." >&2; exit 1; fi
  sleep 1
done

apps/api/.venv/bin/uvicorn querymune.main:app --host 127.0.0.1 --port "$api_port" &
api_pid=$!
node apps/web/node_modules/next/dist/bin/next start apps/web --hostname "$web_bind" --port "$web_port" &
web_pid=$!
printf 'Open %s\n' "$QUERYMUNE_WEB_ORIGIN"
while kill -0 "$model_pid" "$api_pid" "$web_pid" 2>/dev/null; do sleep 1; done
exit 1
