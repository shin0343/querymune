#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
models="${QUERYMUNE_MODEL_DIR:-.models}"
mode="${1:-all}"

download() {
  url="$1"
  destination="$2"
  expected="$3"
  if [ -f "$destination" ] && [ "$(shasum -a 256 "$destination" | cut -d ' ' -f 1)" = "$expected" ]; then
    return
  fi
  mkdir -p "$(dirname "$destination")"
  temp="$(mktemp "$(dirname "$destination")/download.XXXXXX")"
  if ! curl -fLSs --retry 2 "$url" -o "$temp" ||
     [ "$(shasum -a 256 "$temp" | cut -d ' ' -f 1)" != "$expected" ]; then
    rm -f "$temp"
    printf 'Download or checksum verification failed for %s\n' "$destination" >&2
    exit 1
  fi
  mv "$temp" "$destination"
}

case "$mode" in all|weights|runner) ;; *) echo "Usage: $0 [all|weights|runner]" >&2; exit 2 ;; esac

if [ "$mode" != runner ]; then
  embed=https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41
  llm=https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9
  download "$embed/tokenizer.json" "$models/minilm/tokenizer.json" be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037
  download "$embed/onnx/model.onnx" "$models/minilm/model.onnx" 6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452
  download "$llm/qwen2.5-1.5b-instruct-q4_k_m.gguf" "$models/qwen/model.gguf" 6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e
fi

if [ "$mode" != weights ]; then
  case "$(uname -sm)" in
    'Darwin arm64')
      platform=macos-arm64
      checksum=af115e29003ba98a20b51500628dea215919b9614416abd5fd604795ef8d225c ;;
    'Linux x86_64')
      platform=ubuntu-x64
      checksum=92627825b3d5bf50f47d140019bf71b3ba2bcfe67b6ff1b541fb9c49c31588cd ;;
    'Linux aarch64')
      platform=ubuntu-arm64
      checksum=37664bf0e2e08f98796747ae94313c54619f4a9e1e1de6195320c0d46c26907d ;;
    *) printf 'Use the Docker path or a local b12833 llama-server build on this platform.\n' >&2; exit 1 ;;
  esac
  release=b12833
  archive=llama-$release-bin-$platform.tar.gz
  download "https://github.com/ggml-org/llama.cpp/releases/download/$release/$archive" \
    "$models/$archive" "$checksum"
  mkdir -p "$models/llama"
  tar -xzf "$models/$archive" -C "$models/llama" --strip-components=1
fi

if [ "$mode" != runner ]; then
  umask 077
  mkdir -p .local
  if [ ! -e .local/env ]; then
    owner_key="$(openssl rand -hex 24)"
    model_key="$(openssl rand -hex 24)"
    {
      printf 'QUERYMUNE_OWNER_KEY=%s\n' "$owner_key"
      printf 'QUERYMUNE_LLM_KEY=%s\n' "$model_key"
    } > .local/env
  fi
fi
