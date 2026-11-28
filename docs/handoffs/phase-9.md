# Phase 9 handoff

**Gate: local release candidate.** Phase 9 code and evidence live on `perf/phase-9`. The unmodified reference is `09243c2c0ee49278da05e30138f910861e484e6c`. The new semantic study and runtime were frozen at `6288faacb6ca12155457ddb30c5d00e0830741ed`. Later API changes serve Phase 9 evidence and do not change the frozen measured planner, retriever, guard or study. The original reports, dataset and MP4 remain intact. [14-section report and gate](../PHASE9_REPORT.md)

## Reproduce stored summaries and charts

From the repository root with Python 3.12, Node 24 and uv.

```sh
uv run --project apps/api --locked python benchmarks/evaluate.py summarize
uv run --project apps/api --locked python benchmarks/phase9/evaluate.py summarize \
  --output benchmarks/phase9/evidence/heldout
python3 benchmarks/phase9/export.py
MPLCONFIGDIR=/tmp/querymune-mpl uv run --no-project --with 'matplotlib==3.11.0' \
  python benchmarks/phase9/export.py --plots
```

## Replay the reference

Prepare local model weights and start the pinned authenticated server with `./scripts/run-local.sh` in the Phase 9 tree. In another terminal from that tree, load its keys and start the original in a temporary detached worktree. The existing model server stays on loopback. New calculations write outside the tracked reports.

```sh
phase9_root="$PWD"
work="$(mktemp -d /tmp/querymune-p9-original.XXXXXX)"
git worktree add --detach "$work/stable" 09243c2
ln -s "$phase9_root/.models" "$work/stable/.models"
set -a
. ./.local/env
set +a
export QUERYMUNE_LLM_ORIGIN=http://127.0.0.1:18081
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd "$work/stable"
uv sync --project apps/api --locked
uv run --project apps/api --locked python benchmarks/evaluate.py run \
  --output "$work/original" --db "$work/original.sqlite3"
uv run --project apps/api --locked python "$phase9_root/benchmarks/phase9/profile_pipeline.py" \
  --output "$work/original" --db "$work/original-profile.sqlite3" --repeats 20
querymune_reference_output="$work/original" uv run --project apps/api --locked python - <<'PY'
import os
import sys
from pathlib import Path
sys.path.insert(0, "benchmarks")
from retrieval import calibration, scale
destination = Path(os.environ["querymune_reference_output"])
calibration(destination)
scale(destination)
PY
cd "$phase9_root"
```

## New measurements

For a new run use fresh paths and the exported local provider settings above. To replay the exact semantic source, run the cohort command in a detached worktree at `6288faa` with the pinned weights linked into its model directory. `run-local.sh` loads the provider and reads the generated owner and model keys. Keep the original and new report directories separate.

```sh
trial="$(mktemp -d /tmp/querymune-p9-replay.XXXXXX)"
uv run --project apps/api --locked python benchmarks/phase9/ann.py tune --output "$trial"
uv run --project apps/api --locked python benchmarks/phase9/ann.py confirm --size 10000 --output "$trial"
uv run --project apps/api --locked python benchmarks/phase9/ann.py confirm --size 100000 --output "$trial"
uv run --project apps/api --locked python benchmarks/phase9/evaluate.py run \
  --calibration benchmarks/phase9/evidence/cohort-calibration.json \
  --output "$trial/heldout" --db "$trial/holdout.sqlite3"
uv run --project apps/api --locked python benchmarks/phase9/profile_pipeline.py \
  --output "$trial/optimized" --db "$trial/profile.sqlite3" --repeats 20
uv run --project apps/api --locked python benchmarks/phase9/profile_pipeline.py \
  --output "$trial/no-reuse" --db "$trial/no-reuse.sqlite3" --repeats 5 --no-validation-reuse
uv run --project apps/api --locked python benchmarks/phase9/validation_ablation.py \
  --output "$trial/validation-ablation.json" --pairs 10
uv run --project apps/api --locked python benchmarks/phase9/isolate.py \
  --db "$trial/profile.sqlite3" --output "$trial/isolated-costs.json" --pairs 200
```

Optional recalibration in a separate directory uses `python benchmarks/phase9/calibrate.py --output …` via uv. Supply `--corpus datasets/phase9-procurement.tsv` for the expanded study. A recalibrated timing distribution is a new experiment.

## Verification

| Command | Actual result |
| --- | --- |
| `make check` on macOS arm64 | 13 pytest tests, Ruff check and format, ESLint, TypeScript and Next production build passed |
| `./scripts/test-studio.sh` with Chrome | Two Playwright tests passed. The first runs real Qwen through the native API and verifies the exact-to-verified transition, benchmark table and 100K selector. The second checks keyboard/mobile layout with an explicitly simulated outage. |
| `docker build -t querymune-phase9-studio .` and `docker compose -p querymune-phase9 up --no-build --detach --wait` | Isolated Colima Linux ARM64 image built and became healthy. Same-origin Studio request saved a real normal draft with `chair.policy`. The API served the 500-run summary and both vector scales. |
| Linux container reproducing the Actions `check` commands | Locked dependency installs, pytest, Ruff, ESLint, TypeScript and production build passed. [Local log](../../benchmarks/phase9/evidence/linux-ci-parity.log) |
| Hosted GitHub Actions on Phase 9 | BLOCKED by publication boundary. The branch has no remote push. Previous main CI applies only to Phase 8. |

Linux CI parity ran the following commands inside the image against a fresh copy of the manifests, source, datasets, scripts and tests.

```sh
uv sync --project apps/api --locked
npm --prefix apps/web ci
uv run --project apps/api --locked pytest -c apps/api/pyproject.toml tests
uv run --project apps/api --locked ruff check apps/api/src tests benchmarks
uv run --project apps/api --locked ruff format --check apps/api/src tests benchmarks
npm --prefix apps/web run lint
npm --prefix apps/web run typecheck
npm --prefix apps/web run build
```

## Handoff status

- Phase 9 evidence, three figures, and the submission draft are ready for owner review. The Phase 9 storyboard uses actual browser screenshots and identifies which footage to replace.
- Recall at 100K reached 98.74%. It missed the 99% stretch and was slower than Flat at matched quality. The protected p95 improvement missed 30% versus the tuned fixed verified arm. The final report explains both.
- No paid model calls. No Phase 9 MP4 render, external publication, remote push, merge or Devpost submission. [Phase 9 assets](../../submission/phase9/) · [Phase 8 permanent recording](../../submission/assets/demo.mp4)
