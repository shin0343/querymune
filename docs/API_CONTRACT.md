# API and stable records

Phase 0 exposes `GET /api/v1/health` with HTTP 200 and `{"status":"ok"}` for process liveness. All other routes and types below are implementation targets. Mutation routes require authenticated ownership or scoped operator rights. The server generates opaque IDs and binds each ID to its tenant. Do not put authorization or provider credentials in the browser.

| Record | Stable fields and ownership |
| --- | --- |
| Document | doc_id, chunk_id, content_sha256, source_group, trust, access_scope, split, synthetic and license metadata from manifest |
| QueryProfile | task class, authorized indexes, quality/risk/latency constraints, policy version and manifest digest from server |
| PhysicalPlan | family, authorized partitions, index effort, rerank and verifier flags, physical fingerprint |
| PlanDecision | effective profile, eligible and rejected candidates with reasons, estimates, versions, selected plan or abstention |
| RunEvent | run_id, seq, UTC timestamp, typed kind, redacted payload, policy version |
| Incident | incident_id, run_id, event references, authorized evidence IDs, observed classification and confidence in attribution |
| CandidatePolicy | candidate_id, incident_id, base_version, scope, bounded rules, policy digest |
| ValidationReport | report_id, candidate and base digests, manifest and suite digests, per-case status and report digest |
| Approval | approval_id, owner reference, candidate digest, report digest, UTC timestamp, resulting version |
| Checkpoint | checkpoint_id, run_id, principal reference, canonical task, effect key, retry budget |
| BenchmarkRecord | experiment ID, configuration and manifest/revision IDs, case/group ID, outcome, timing, evidence and usage |

| Method and route under `/api/v1` | Semantics |
| --- | --- |
| `POST /query/plan` | Compute advisory candidates using the authenticated context. Include rejection and abstention reasons. |
| `POST /runs` | Start a guarded procurement run. Return run ID and status. |
| `GET /runs/{run_id}`, `GET /runs/{run_id}/events` | Authorized run and ordered redacted trace. Resume by sequence. |
| `GET /incidents`, `POST /incidents/{id}/candidates` | List authorized incident summaries and request a bounded proposal. |
| `POST /policies/{id}/validate` | Validate an exact candidate against named frozen suites. |
| `POST /policies/{id}/approve` | Approve the exact report and candidate and atomically activate. |
| `POST /runs/{run_id}/retry` | Claim one retry for an authorized safe checkpoint. |
| `GET /benchmarks/results` | Expose versioned generated summaries and authorized evidence references. |

Expected errors include 401 for missing identity, 403 for unauthorized actions, 404 for unknown or invisible resources, 409 for stale or conflicting state, 422 for invalid input and 503 for required dependency failure. Error bodies carry a stable code and safe request/run IDs.

## Provider adapter

Proposed adapter `generate_action(AgentInput) -> AgentProposal` accepts a server-built task, authorized evidence, allowed draft schema and timeout. The result includes the typed proposal, provider/model identifiers, response ID and reported token usage. Invalid output, timeout and provider failures map to typed terminal errors. The adapter has zero storage/approval privileges. Select one OpenAI model supporting structured responses in Phase 3. Read `QUERYMUNE_MODEL` and `OPENAI_API_KEY` in the API process. Validate the configured model and approved budget before live use. No provider or credentials are needed for Phase 0.

## Released interface differences

The bundled provider is pinned Qwen through authenticated llama.cpp on loopback. Model and retrieval setup use pinned public weights and generated local keys. Studio accesses a same-origin server-side request allowlist and forwards the local owner key server-to-server. The local API additionally exposes status, policy history, rollback, raw benchmark download and terminal ordered trace queries. Incident data is included in run detail. Evaluation runs via CLI. The MVP returns terminal traces with timing and identifiers.
