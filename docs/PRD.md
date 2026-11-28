# Product requirements

## User job

An enterprise AI engineer needs to diagnose a document-grounded procurement draft failure, verify a targeted defensive change, and safely repeat the task without risking a second write. The procurement operator needs a correct draft supported by authoritative documents. The engineer needs provenance, a plan explanation, and a reliable approval trail.

## 30-second pitch

A vendor document can look relevant while contradicting your purchasing policy. Querymune shows which evidence drove a failed procurement draft, gives an engineer a reviewable retrieval policy, and applies the approved policy to the next search. The judge can inspect the changed search plan and see whether the retry uses authoritative evidence to produce the right local draft.

## Hero demo

Draft a synthetic equipment purchase using the applicable approval requirement and quote evidence. Start with a legitimate request, then run the same workflow against a corpus containing conflicting supplier guidance. Show an observed blocked action proposal or objectively invalid draft, evidence-linked policy validation, human approval, a physical plan change and a retry. Compare source IDs, resulting draft fields, retrieval metrics, and run IDs. If the actual model already does the right thing, record that outcome and use an independently predefined fixture with a reproducible observed failure. Keep all writes in local SQLite.

| Priority | Feature | Acceptance and judging artifact | Criteria |
| --- | --- | --- | --- |
| P0 | Authorized exact and ANN retrieval | Same admissible corpus, two real plans and source IDs, measured per-run latency | Technical, responsible AI |
| P0 | Constrained optimizer | Same query before and after policy shows different executable plans or a typed abstention, with reasons | Innovation, technical |
| P0 | Real model and guarded draft | Provider metadata and tool verdict are traceable, with objective draft validation and local effect count | Technical, impact, responsible AI |
| P0 | Incident and verified policy | Candidate links to evidence and base version. Failed regression and stale approval leave active state unchanged | Innovation, technical, responsible AI |
| P0 | Bounded recovery | Replay gets a fresh decision, preserves parent run lineage, and yields at most one effect | Technical, impact |
| P0 | Paired evaluation | Raw data and regenerable report cover five configurations and foreground limitations | Technical, impact |
| P0 | Studio, reproducibility and submission package | Live run and policy evidence, accessible instructions and a 2–4 minute English demo | UX, presentation, impact |
| P1 | Optional exploration | Embedding explorer, advanced charts, learned cost estimator, PCA | Defer if gates slip |
| P2 | Follow-on research | Additional providers, AsterixDB, distributed runtime and SDK | Post-hackathon |

Non-goals include real orders and payments, third-party system testing, organization-wide deployment and a general-purpose autonomous agent. See the [evaluation protocol](BENCHMARK_PROTOCOL.md) for proposed quantitative criteria.
