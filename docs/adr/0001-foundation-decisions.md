# ADR 0001. Foundation decisions

Accepted for the prototype on November 28, 2026.

1. **Access scope.** Use per-authorized-partition indexes plus a server-side candidate recheck. This makes unauthorized data absent from candidate generation and protects hydration even if an index or mapping is stale.
2. **Cost estimation.** Use observed workload bins and transparent conservative bounds before training a predictor. Instrument missing calibration and abstain when requirements cannot be supported.
3. **Policy lifecycle.** Use a bounded declarative contract, immutable versions, candidate/report digest binding and an owner-only compare-and-swap activation. Bind each run to the version it used and replan on retry.
4. **Agent.** Use a small explicit workflow and a single structured provider adapter. Reconsider LangGraph when Phase 3 tests show a benefit. Every proposal crosses the same deterministic guard.
5. **Storage.** Use SQLite for the single-host audit trail, safe checkpoint claims, policy transitions and idempotent draft writes. Use transactional writes and per-run sequence keys. Maintain corpus manifests and immutable experiment outputs as files.
6. **Foundation tooling.** Use FastAPI with uv, Next.js with npm and native CSS for the minimal status shell. Add design and retrieval dependencies with their respective milestones, with runnable macOS and hosted Linux checks.
