# Phase 7. Release QA and recording

**Gate: PASS for the local prototype.** The release code is in commit `9b568aa`. The candidate and model recordings use synthetic procurement data and a labeled automated approval. Testing and recording made no paid calls.

| Check | Observed result |
| --- | --- |
| Clean copy from `git archive`, pinned assets, `make install`, `make check` | Fresh Python and npm install on macOS arm64. Six backend tests passed, Ruff and ESLint passed, TypeScript checks and production webpack build passed. npm reported zero advisories and an ESLint 9 deprecation. |
| `./scripts/test-studio.sh` with production Next and fresh SQLite | Two Playwright tests passed. The actual model completed normal and checkpoint retry flows. The mobile test checked keyboard input, overflow and an explicitly simulated unavailable response. |
| `docker build -t query-mune-studio .` and `docker compose up --no-build --detach --wait` | Linux ARM64 container built and became healthy in an isolated Colima VM. A same-origin Studio request generated a real normal draft citing `chair.policy`. |
| `uv run --project apps/api --locked python benchmarks/evaluate.py summarize` | Summary and claim ledger regenerated with unchanged hashes. |
| Scoped safety review | Backend tests cover authentication, source/split restrictions, unsupported plan, timeout, rejected validation, digest mismatch, stale approval, rollback and concurrent retry. The local proxy requires the configured loopback host and a same-origin mutation request. |
| Recorded artifacts | [Cover, captures, captioned video and browser evidence](../../submission/assets/). The MP4 decodes with sound and includes English captions. |
| Mock judging and claim audit | [Both rubrics](../../submission/MOCK_JUDGING.md) reviewed. Exposure and recovery statements match recorded evidence. Sample size, latency shortfall and scale recall shortfall are disclosed. |

The single-owner runtime has synchronous trace display. It is packaged for local use, with no live public service. No submissions, uploads, or public GitHub changes were made. The release package user's remaining actions are in the [submission checklist](../../submission/FINAL_CHECKLIST.md).
