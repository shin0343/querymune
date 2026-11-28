# Phase 6. Studio

**Gate: PASS on the production build.** The workbench shows real scenario results, provenance, failed checks, regression details, owner approval and before/after physical plans. Benchmark data loads the generated summary and offers raw rows. The application is a single local-owner session. Trace detail is shown after a run returns.

`make check` passes. `./scripts/test-studio.sh` passed two browser tests on local Chrome, including real inference and policy recovery at 1440×900. The mobile test checked keyboard interaction and horizontal overflow at 390×844. It explicitly mocked the outage response. A test selector initially matched Next's route announcer as well as the error alert. It was narrowed to the intended alert and both tests passed on rerun. [Recorded browser evidence](../../submission/assets/browser-run.json) links the captured screenshots to actual run data.
