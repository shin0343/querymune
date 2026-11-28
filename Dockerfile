FROM ghcr.io/astral-sh/uv:0.12.19 AS uv
FROM node:24-trixie-slim
COPY --from=uv /uv /usr/local/bin/uv
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl libgomp1 openssl perl \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python \
    UV_CACHE_DIR=/opt/uv-cache \
    NEXT_TELEMETRY_DISABLED=1 \
    QUERYMUNE_LLAMA_BIN=/opt/querymune/llama/llama-server \
    QUERYMUNE_WEB_BIND=0.0.0.0
COPY .python-version ./
COPY scripts ./scripts
RUN QUERYMUNE_MODEL_DIR=/opt/querymune ./scripts/setup-models.sh runner \
    && rm -f /opt/querymune/llama-*.tar.gz
COPY apps/api ./apps/api
COPY apps/web ./apps/web
RUN uv python install && uv sync --project apps/api --locked --no-dev \
    && npm --prefix apps/web ci \
    && npm --prefix apps/web run build
COPY datasets ./datasets
COPY benchmarks/reports ./benchmarks/reports
COPY benchmarks/phase9/evidence/runtime-calibration.json benchmarks/phase9/evidence/studio.json ./benchmarks/phase9/evidence/
COPY benchmarks/phase9/evidence/heldout/holdout.jsonl ./benchmarks/phase9/evidence/heldout/
EXPOSE 3000
ENTRYPOINT ["./scripts/run-local.sh"]
