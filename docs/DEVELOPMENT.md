# Development

## Run the prototype

Use Python 3.12, Node.js 24, npm and uv on Apple Silicon or Linux x86-64/arm64. The model setup downloads about 1.1 GB of pinned public weights and the matching llama.cpp runner. The application runs without paid model calls.

```sh
make install
./scripts/setup-models.sh
make build
./scripts/run-local.sh
```

Open [Studio](http://127.0.0.1:3000). The runner starts FastAPI on 127.0.0.1:8000 and authenticated llama.cpp on 127.0.0.1:18081. Run the scripts from the repository. The first setup creates two random keys in `.local/env`. SQLite uses `.local/querymune.sqlite3` by default. Its keys and state are ignored by Git. Set `QUERYMUNE_DB` to a new path for a fresh test session. The UI also lets an owner restore the baseline while preserving previous audit records. Keep the app on loopback. The browser UI represents the local machine's owner and the prototype has one workspace.

## Verify

```sh
make check
(cd apps/web && npx playwright install chromium)
./scripts/test-studio.sh
```

The E2E script starts isolated processes and a fresh database, marks approvals as automated tests, and requires the local model files and a production build. Set `QUERYMUNE_CHROMIUM_PATH` to use an existing Chromium binary. Set `QUERYMUNE_CAPTURE_DIR` to write browser screenshots and the recorded run IDs. Backend unit tests stub inference and embeddings explicitly. The browser workflow uses real inference and retrieval. The mobile error-path test has an explicitly simulated outage.

## Docker

```sh
./scripts/setup-models.sh weights
docker compose up --build --detach --wait
docker compose down
```

Compose publishes only loopback port 3000, mounts model files read-only, and keeps its database in the project volume. The image bundles the Linux runner. The setup can take a few minutes from a clean cache.

## Evaluation

```sh
uv run --project apps/api --locked python benchmarks/evaluate.py summarize
```

To run a new experiment, keep `./scripts/run-local.sh` running, export keys from `.local/env`, and use a new output path and database. The source snapshot and existing raw report stay available for comparison.

```sh
set -a
. ./.local/env
set +a
uv run --project apps/api --locked python benchmarks/evaluate.py run \
  --output .local/new-experiment --db .local/new-experiment.sqlite3
```

The checked-in calibration is warm and host-specific. To generate fresh calibration, first make a separate working copy and run `uv run --project apps/api --locked python benchmarks/retrieval.py` there. Recalibration changes the experiment inputs, so preserve the original [freeze](../benchmarks/reports/freeze.json).
