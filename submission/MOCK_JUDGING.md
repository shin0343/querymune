# Historical simulated judging

For the release candidate, use the [Phase 10 independent scores and reasons](../docs/handoffs/phase-10.md#independent-judging).

Internal review of the recorded demo, code, raw evidence and copy. Scores are for prioritizing fixes.

| Rules rubric | Score | Evidence and unresolved question |
| --- | ---: | --- |
| Innovation | 22/25 | Evidence-linked approval changes physical retrieval. How widely does the change transfer across tasks? |
| Technical implementation | 22/25 | Real inference, FAISS planning, transactional checkpoint and digest approval. Is the HNSW setting viable for larger corpora? The separate scale test shows it needs calibration. |
| Real-world impact | 16/20 | A concrete finance-review decision and clear action boundary. Synthetic results leave operational impact open. |
| AI integration and responsible use | 14/15 | Pinned model extracts facts, recommends a bounded rule, and writes only through a guard. Local owner review is explicit. Opportunity remains for a broader test set. |
| UX and presentation | 13/15 | The comparison shows the actual plan and its source. Public link accessibility remains an owner action. |
| **Total** | **87/100** | |

| Judging Criteria panel | Score | Evidence and unresolved question |
| --- | ---: | --- |
| Innovation and creativity | 26/30 | Connects a blocked draft to a tested plan change. Related-work section bounds novelty. |
| Technical execution and complexity | 27/30 | Reproducible model and app setup and explicit failures. No held-out latency advantage claim. |
| Design and UX | 17/20 | Clickable workflow and responsive screenshots. Terminal trace display makes a long provider wait possible. |
| Presentation and impact | 16/20 | Narrated replay and practical procurement scenario. Link access requires owner action and the sample is small. |
| **Total** | **86/100** | |

The opening explains the conflict between a supplier quote and company policy. The first half moves from the blocked run through candidate validation and approval. The recovery screen displays both executed plans and source IDs. The highest-leverage remaining steps for this package are verifying judge access and reviewing the final video upload. [Judge FAQ](JUDGE_GUIDE.md)
