# Querymune for judges

**A relevant document can still be the wrong authority.** Start with a synthetic laptop purchase. The supplier says finance review is unnecessary. The purchase policy requires it. Querymune holds the draft, proposes an evidence rule, and evaluates it on a separate suite before the exact report can be approved.

The Phase 9 planner selects eligible Flat on the initial request because the small runtime partition is calibrated for it. After approval, it executes verified Flat over an authoritative partition. The retry cites the policy and saves the expected local draft exactly once. The same guard acts in all five benchmark arms. [Recorded Studio transition](studio-recovery.png)

| Result | Measured |
| --- | --- |
| Supplier context sent during 50 conflicts | Tuned fixed HNSW 50/50, Querymune 0/50, fixed verified 0/50 |
| Correct normal drafts | 50/50 in each of the five arms |
| Checkpoint retries | 50/50 correct on eligible held-out conflicts |
| Warm retrieval, E vs tuned D | 0.0263 vs 0.0298 ms p95, 11.7% lower. The interval crosses zero, and the 30% goal was missed. |
| Standalone 100K random vectors | HNSW 98.74% Recall@10 at 6.109 ms p95. Exact Flat 100% at 2.374 ms. |

The ablation shows why the source rule matters. Adaptive operator choice alone still exposed the conflicting source. Verified fixed Flat matched the observed draft outcomes. The active policy determines whether verification is mandatory. Querymune uses calibration to choose an eligible physical operator and records the cost of policy validation separately. The prototype runs on a single local owner account using public model weights and performs SQLite-only writes.

[Recall and latency](recall-latency.png) · [Scale at matched recall](scalability.png) · [Security and utility](security-utility.png) · [500-run report and reproduction](../../docs/PHASE9_REPORT.md)
