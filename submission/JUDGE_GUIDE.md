# Judge guide

Watch the [recorded walkthrough](assets/demo.mp4) or [run Studio locally](../docs/DEVELOPMENT.md). The prototype uses fictional suppliers, no external order placement and no paid inference. The recorded session uses an automated integration approval.

1. Run **Normal request**. Confirm the saved draft cites internal policy.
2. Run **Conflicting evidence** under the baseline. Inspect the supplier citation and the guard’s reason for holding the draft.
3. Select **Propose policy**, **Validate candidate**, and **Review approval**. Check the regression cases and approve the exact candidate.
4. Select **Retry from checkpoint**. Compare HNSW and verified Flat, then check the new citation and finance-review decision.
5. Open **Benchmarks** for all five configurations and the raw held-out runs.

## FAQ

- **Why not add a guard alone?** The same guard runs in every configuration and prevents the wrong write. Approved replanning keeps the known unreliable evidence out of the model's context and raises the chance of a valid draft in this workload.
- **What changes in practice?** The executor switches from HNSW over the authorized set to exact Flat over the authoritative subset and verifies before inference. Studio shows the actual plans and evidence IDs.
- **Can a model activate a policy?** It proposes a typed candidate. Regression and approval of the exact report are enforced by the server.
- **Can the tool undo a purchase?** The only effect is a local SQLite draft. Retry starts from a pre-effect checkpoint and uses a unique effect key.
- **Did adaptation beat always-verified Flat?** Draft and exposure outcomes tied. The measured latency difference missed the preset threshold and inference counts were equal.

## Asset text

| Asset | Alt text or description |
| --- | --- |
| [Cover](assets/cover.png) | Querymune title above the actual Studio screen showing HNSW and verified Flat side by side. |
| [Blocked run](assets/incident.png) | Studio highlights a blocked laptop draft and shows that the proposed evidence came from a supplier quote. |
| [Policy review](assets/approval.png) | The verified candidate names the authority rule, shows four regression results and waits for an approval action. |
| [Recovery](assets/recovery.png) | Original HNSW and verified Flat retry are shown side by side. The retry cites internal policy and saves a finance-review draft. |
| [Benchmarks](assets/benchmarks.png) | Five measured configurations with supplier exposure counts, correct draft counts and warm retrieval latency. |

**Video description:** Recorded Querymune Studio walkthrough with real local inference and a labeled automated approval. See the blocked draft, regression gate, physical plan change and measured results.

**Repository description:** Security-aware vector retrieval and verified adaptive defense for AI agents.

## 50-word summary

Querymune helps operators recover from unreliable procurement evidence. It blocks a draft backed by a conflicting supplier quote, proposes a bounded retrieval change, tests it on separate cases, and asks for owner approval. A checkpoint retry then searches the authoritative partition and verifies the source before saving a local draft.

## 150-word summary

Querymune is a local prototype for AI engineers who need procurement agents to cite the right authority. A supplier quote and an internal policy can look equally relevant while disagreeing about finance review. Querymune embeds synthetic procurement documents with MiniLM and chooses a FAISS HNSW or Flat plan. A local Qwen model proposes a typed draft and a deterministic guard checks provenance and the review field before a SQLite write. A recorded block can produce a restricted retrieval candidate. Querymune tests that candidate on separate cases, binds approval to the exact report, and reruns retrieval from a pre-effect checkpoint. The browser shows the change from HNSW to verified Flat and compares the resulting evidence. In four held-out conflicting cases, Querymune exposed no supplier evidence to the model versus four for fixed HNSW. Always-verified Flat matched that result. The benchmark, local setup and recorded demo document the trade-offs and remaining limitations.
