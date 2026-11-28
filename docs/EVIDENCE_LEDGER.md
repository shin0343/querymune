# Evidence ledger

Phase 0 rows refer to the source revision that contains this ledger. Runtime and experiment rows will pin their own revisions and digests. Use the exact command or reproduction steps in the [handoff](handoffs/phase-0.md).

| ID | State | Verification | Outcome and artifact |
| --- | --- | --- | --- |
| FND-E01 | Checked | Read official event, rules and schedule pages on Nov 28 | Deadline, submission requirements, rubrics and discrepancies in [competition](COMPETITION.md) |
| FND-E02 | Implemented (specification) | Cross-check judging evidence, policy transitions, optimizer constraint and metric definitions | [PRD](PRD.md), [architecture](ARCHITECTURE.md), [policy](POLICY_SPEC.md), [benchmark protocol](BENCHMARK_PROTOCOL.md) |
| FND-E03 | Checked | Read the cited authors' publications or official documentation | Six sources and bounded differentiation in [related work](RELATED_WORK.md) |
| FND-E04 | Tested locally | `make install`, then `make check` | Locked install, 1 pytest passed, Ruff and ESLint checks, TypeScript, and webpack production build passed on macOS arm64 |
| FND-E05 | Tested locally | Launch built Studio and Uvicorn on loopback, fetch API and Studio, stop API, fetch Studio again | HTTP 200 with `{"status":"ok"}`, then Studio rendered `Online` and `Unavailable` in the corresponding states |
| FND-E06 | Checked (package metadata) | Inspect PyPI release file names | Python 3.12-compatible FAISS and Torch wheel names for macOS arm64 and Linux x86_64, and pure Python Sentence Transformers wheel. Phase 1 installs and tests chosen versions. |
| FND-E07 | Implemented (CI workflow) | Inspect [.github/workflows/ci.yml](../.github/workflows/ci.yml) | See GitHub Actions for the hosted Linux check of the initial `main` revision. |
| FND-E08 | Deferred | `docker info --format '{{.ServerVersion}}'` | Local CLI 29.9.3 present. Daemon unavailable at the default socket. Docker is outside the foundation verification gate. |
| FND-E09 | Pending owner verification | Check entrant's eligibility, submission form and future judge access to source | Individual student entry is the planning assumption. [Competition](COMPETITION.md) |
| EVA-E01 | Proposed | Implement and execute the frozen paired benchmark | No experimental or model claims from Phase 0. [Protocol](BENCHMARK_PROTOCOL.md) |
