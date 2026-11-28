# Demo narration

Recorded Querymune Studio browser run. Approval is an explicitly labeled automated integration action. The viewer can reproduce the workflow with manual owner approval.

## 1. The procurement problem

A laptop quote says finance review is unnecessary. Company policy requires it. Both documents look relevant to a procurement assistant. Citing the wrong one changes the approval decision. Querymune shows what evidence the assistant used and lets an operator test and approve a change to the search.

## 2. A normal request

Start with an office chair replacement. FAISS runs an H N S W search over Mini L M embeddings. A local Qwen model reads the top result and proposes a draft. The guard checks the source and review decision. Studio shows a saved draft with finance review waived.

## 3. Conflicting evidence

Now run the laptop case. The search returns the conflicting supplier quote. When the model cites it, the guard checks server-owned source metadata and holds the draft before any write. The run records the quote's evidence ID and keeps a pre-effect checkpoint for a possible retry.

## 4. Review a narrower policy

The model proposes requiring authoritative evidence for supplier context. The candidate is tested on four separate cases. All pass and two conflicts change from blocked to completed. Studio asks the owner to approve the exact candidate and its regression report. This recording uses an automated test approval.

## 5. Replan and retry

After approval, the server activates policy version two. When the checkpoint is retried, the optimizer rejects ordinary H N S W and eligible Flat for this context. It runs verified Flat over the authoritative partition and checks the result before passing it to Qwen. The retry cites the internal laptop policy. The new draft requires finance review and the checkpoint allows a single effect.

## 6. What the measurements show

We compared five configurations across forty runs and four held-out synthetic procurement families. Fixed H N S W passed supplier evidence to the model in four of four conflicting cases. Querymune did so in zero of four. Both completed four of four normal drafts. Every configuration used the same write guard. Always verified Flat matched our draft outcomes. We did not hit our preset warm latency improvement threshold.

## 7. Takeaway

The useful change is visible from beginning to end. The operator can start with a blocked draft, review the evidence, approve a measured policy change and see which physical search plan ran on the retry. The raw results, local model setup and browser checks ship with Querymune. The repository includes a quick guide for judges and a script that rebuilds the report from recorded measurements.
