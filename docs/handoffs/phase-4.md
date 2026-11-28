# Phase 4. Verified policy and recovery

**Gate: PASS in the automated approval test; owner approval remains a separate live action.** An incident yielded a real structured candidate. The candidate was rejected in a preliminary regression run when the model misread a finance field. After clarifying the source format, the final candidate passed four separate regression cases and recovered two conflicting cases. Approval in the recorded run uses an explicitly labeled test identity.

The [original, validation and retry evidence](../../benchmarks/reports/learning.json) shows HNSW changing to verified Flat with fresh authoritative evidence. The retry produced one SQLite draft. `make test` verifies digests, denied early approval, rejected candidates, stale state, rollback and concurrent retry limits. A single policy family and one bounded local effect are in scope.
