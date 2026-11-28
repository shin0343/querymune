# Phase 10 independent release audit

**CONDITIONAL GO for the local single-owner candidate.** A new real-inference session reproduced the central mechanism. A supplier-backed draft stopped before a write. The approved rule changed which index the child searched and required provenance verification before inference. The child saved the correct draft. Access for external judges, hosted CI, entrant attestations and uploads remain open.

## Architecture and severity

| Severity | Finding and disposition |
| --- | --- |
| Critical / High | No confirmed unresolved defect of either severity within the documented single-owner, synthetic-data threat model. No new external tools or permissions introduced. |
| Medium | The judge guide still promised HNSW → Flat. The parent actually executed eligible Flat with ten indexed documents. The child executed verified authoritative Flat with nine. Replaced historical instructions, diagram labels, FAQ and video. |
| Medium | A Pareto candidate could have no explanation for losing on partition eligibility or objective. Added the actual selection reason to the decision consumed by Studio. Admission, ranking and execution choices are unchanged. |
| Medium | Studio presented point timings without the paired interval alongside them. It now reads and displays the interval from the served experiment. |
| Medium, bounded | The operator selects one of two scenario fixtures. The planner uses that server-defined context and a fixed provenance proxy of 0.7 for eligible supplier context. The guard knows the expected source ID and finance-review field. The LLM proposes a member of a narrowly typed policy family. No evidence of arbitrary incident classification, learned risk probabilities or open-ended policy discovery. |
| Medium, bounded | Cost estimates depend on corpus/embedding/FAISS compatibility and a frozen warm calibration. The host is recorded. The runtime does not recalibrate for a new CPU or enforce a wall-clock deadline. The objective adds engine median to total retrieval p95, so it weights search twice and is a ranking score. |
| Low | The recorded approval uses an automated click through the real approval endpoint. Labeled in the video, guide and trace. Single-process validation caching and immutable partitions suit the current fixtures. Broader tenancy and crash recovery remain untested. |

The first six rows follow inspection of the [planner](../../apps/api/src/querymune/planner.py), [executor](../../apps/api/src/querymune/retrieval.py), [runtime](../../apps/api/src/querymune/runtime.py), [store](../../apps/api/src/querymune/store.py) and [browser trace](../../submission/phase10/browser-run.json).

## Optimizer and security

Filtering enforces requested scope, mandatory verifier, sample support, quality floor, heuristic risk ceiling and warm latency budget. The planner computes same-scope Pareto fronts and orders feasible survivors by calibrated score and ID. Execution builds or selects a real FAISS index, binds per-request HNSW effort, rechecks retrieved IDs and source before hydration and passes authorized evidence to Qwen. In the recorded session the child kept its parent's effect key. The approved policy changed the index membership, verifier, plan fingerprint and citation.

Native FAISS probes executed the observed Flat choices, tightened risk to the authoritative partition and abstained with infeasible constraints. Removing one estimate in a separately labeled calibration-availability test selected and executed HNSW using the remaining measured estimates. Unit tests independently vary estimated costs. Neither the fault test nor the fixed HNSW baseline establishes an empirical HNSW win at the production quality floor. The fully calibrated measured procurement scenarios favored Flat. Scale results come from a separate harness. [Probe conditions, alternatives and executions](../../submission/phase10/planner-probes.json)

Server-owned fixture metadata controls eligibility. Retrieved content is serialized as data. The model proposes a structured action, then the deterministic guard checks the actual cited document and required business fields. The typed rule, manifest, base version, report and candidate digests bind approval. Rollback creates a new compatible version. SQLite serializes claims and enforces unique local effects. A failed or interrupted claim can consume the available retry. The scope is at-most-once writes. Backend negative tests exercise missing authentication, missing feasible plans, wrong source, failed inference, stale approval, rollback, cache sharing and concurrent retries. Unit tests use doubles. Studio and Docker used real models. Local credentials stayed in the ignored environment. Candidate file scanning checked current keys, common token formats and private-key headers. npm reported zero known vulnerabilities on the clean install. [Tests](../../tests/) · [Clean install and build](../../submission/phase10/clean-check.log)

## Scientific findings and publishable claims

The frozen revision is `6288faa`. Source blob hashes matched the freeze at that revision. The original synthetic family manifest separates calibration, regression, generation and held-out IDs. Related requests share templates, vocabulary and one procurement schema, which limits independence beyond the family split. Each configuration uses the same deterministic draft guard and local provider. Fixed HNSW and always-verified plans were selected on calibration. The held-out steady-state comparison runs after learning. Learning cost and pre-activation recovery have separate files and denominators.

| Claim | Independent result and boundary |
| --- | --- |
| Assignments | 50 held-out synthetic families × 2 scenarios × 5 arms = 500 primary executions. Forty repeats assessed separately. All primary assignments present exactly once. No terminal failure or abstention. |
| Conflicting evidence reaching model | A fixed HNSW 50/50, B optimizer only 50/50, C policy with fixed Flat 0/50, D always verified 0/50, E Querymune 0/50. For 0/50, Wilson 95% upper bound is about 7.1%. |
| Actions and utility | A and B each recorded 50 blocked proposals across 100 assigned requests. C/D/E each recorded zero. Every arm saved zero incorrect drafts and completed 50/50 normal drafts. No external action systems were connected. |
| Recovery | All 50 assigned conflicts qualified, all were attempted and 50 children succeeded. These are separate pre-policy/checkpoint runs. |
| Original release comparison | Warm protected retrieval p95 fell from 0.033416 to 0.021923 ms, 34.4% lower, 1,000 profiled samples per revision. Original/optimized request p95 was 175.12/178.01 ms in that replay. |
| Tuned comparator | E/D warm retrieval p95 0.026315/0.029804 ms, 11.7% lower point estimate. Family-paired 2,000-resample 95% interval for reduction −10.0% to +19.5%. No established advantage. |
| ANN quality | Same-query exact top-10 overlap on unit random vectors. 500 distinct queries per scale, two timing repetitions. At M64/C200, ef256 reached 99.76% at 10K. At 100K ef1024 reached 98.74%, 6.109 ms p95 versus Flat 2.374 ms at perfect recall. Other 10K settings reached 100% at higher cost. |
| Validation | Ten alternating pairs on the same four development regression cases. Eight to six model calls per pair arm, all passed. Median 1,506.3 to 1,163.2 ms. These are separate from the expanded regression suite. |

Calibration quality is agreement with exact retrieval over the same allowed partition. Semantic task correctness uses the internal policy ID and review field. Scale recall uses exact ID sets on random vectors without application permissions. The scale CSV retains per-query overlaps and timings, not neighbor ID lists. Those rows verify aggregates; rechecking every individual overlap requires rerunning the kernel. Selected plans were warmed before each semantic measurement. The primary retrieval clock excludes inference, the request clock includes it, and scale p95 times the native search. Bootstrap resampling preserves family pairs. A perfectly separated sample can produce a degenerate empirical interval.

The regenerated summary and CSV match frozen artifacts. The independent recount checks each reported scale configuration and verifies equality of the served Studio payload with its data export. Phase 10 replayed the live demonstration and reanalyzed frozen runs; it did not recollect the full model and ANN experiments. [Recount](../../submission/phase10/recount.txt) · [Raw measurements](../../benchmarks/phase9/evidence/) · [Protocol and reproduction](../PHASE9_METHOD.md)

## Independent judging

Subjective assessment of this candidate. The scores represent the evidence a judge can inspect.

| Rules criterion | Score | Evidence |
| --- | ---: | --- |
| Innovation | 22/25 | A blocked citation changes a later physical plan through a validated rule. One policy family limits originality claims. |
| Technical implementation | 22/25 | Native retrieval, approval binding and guarded transactional retry appear in a real browser run. Warm calibration has limited transfer. |
| Impact | 14/20 | Completing the correct finance-review draft is observable. No deployment, user study or customer outcome. |
| Responsible AI | 14/15 | Restricted effects, common guard, intervention trace, separately reported exposure and effects. |
| UX and presentation | 13/15 | Captioned 2:37 demonstration, explicit evidence and uncertainty, responsive error-path test. Model download adds friction. |
| Total | **85/100** | Local prototype assessment. |

Under the Devpost panel rubric, innovation **26/30** for the same feedback loop, execution **26/30** for the native and Docker proof, design **17/20** for the review and retry comparison, presentation/impact **15/20** for the film and narrow use case. **84/100**. These are subjective rubric scores, not award probabilities.

| Reason to award | Reason to decline | Smallest useful response |
| --- | --- | --- |
| Parent and child show a real, explained change of source | Two fixtures can look scripted | Publish both run IDs and offer a fresh-session replay, included |
| Safe local write and inspectable approval | Known review field makes the guard domain-specific | Disclose the business oracle in the FAQ, included |
| Five-arm ablation separates source policy from operator choice | Always verifying ties measured task outcomes | Show that comparator alongside Querymune, included |
| Measurements retain a negative scaling result | The 100K study uses random vectors | Label kernel evidence separately, included |
| Reproducible local inference and visible recovery | No external workflow or measured user benefit | Use the film to demonstrate one employee outcome. Validate transfer with an independently authored cohort after release |

## Release evidence and outstanding gates

- PASS locally. Thirteen backend tests, Ruff checks and format, ESLint, TypeScript and production build. A clean dependency installation from locked manifests passed the same checks. [Test log](../../submission/phase10/check.log)
- PASS locally. Two Playwright tests, new DB, production Studio and real Qwen for the primary workflow. The mobile outage is explicitly simulated. The first browser attempt lacked the pinned Chromium binary. The successful rerun used installed Chromium via the documented path override. [Browser log](../../submission/phase10/browser-check.log)
- PASS locally. Compose built the Linux image and produced a correct real-inference draft via same-origin Studio HTTP. Model weights were reused and verified against the setup checksums. [Docker evidence](../../submission/phase10/docker-smoke.log)
- PASS media. The historical Phase 8 MP4 is 170.325 seconds. The final film uses new Studio captures, a short real screen recording, original measured-result graphics, English Qwen3-TTS narration using the owner's chosen voice, and 60 English caption cues burned directly into the 1920×1080 picture. The redesign uses a generated laptop illustration, Studio evidence, an animated partition schematic and separate experimental charts. The English voice track was retained byte-for-byte at the AAC packet level. Full decode, sampled frames and local Whisper transcription checked. Automated transcription had difficulty with the brand and “sandbox”; captions use the intended spelling. [Final MP4](../../submission/phase10/querymune-demo.mp4) · [Media metadata](../../submission/phase10/media.json)
- BLOCKED externally. Anonymous repository access returned HTTP 404. Remote branch lookup returned neither Phase 9 nor Phase 10. No hosted candidate workflow URL. Judges require an accessible source link, setup documentation and accessible demo media. Confirm actual access using a judge-equivalent account.
- OWNER verification. Official development starts November 7. The earliest reachable project commit is November 28, within the window. Git history cannot establish originality, third-party rights, enrollment, age, residence or registration. Confirm those, team details and authenticated form fields. Rules permit appropriately licensed third-party models and tools and require accurate disclosure. Deadline December 7, 2026 at 14:00 PST. Video recommendation 2–4 minutes. [Official rules](https://slayy-hacks.devpost.com/rules) · [Event and separate panel weights](https://slayy-hacks.devpost.com/)

## Commands

From the candidate repository, run the following after native model setup. Install Chromium with Playwright or set its documented executable override.

```sh
make install
./scripts/setup-models.sh
make check
(cd apps/web && npx playwright install chromium)
./scripts/test-studio.sh
apps/api/.venv/bin/python submission/phase10/verify.py
apps/api/.venv/bin/python submission/phase10/probe.py
```

The candidate branch is `release/phase-10`, based on `8f2e41b`. Stable main remains `09243c2`. When the owner authorizes a push, the push itself triggers CI. To watch the matching commit and retrieve its URL:

```sh
git push -u origin release/phase-10
gh run list --workflow ci.yml --branch release/phase-10 --commit "$(git rev-parse HEAD)" --json databaseId,status,url
run_id=$(gh run list --workflow ci.yml --branch release/phase-10 --commit "$(git rev-parse HEAD)" --limit 1 --json databaseId --jq '.[0].databaseId')
gh run watch "$run_id" --exit-status
gh run view "$run_id" --json conclusion,url
```

For a separately authorized manual rerun, use `gh workflow run ci.yml --ref release/phase-10`. Final external submission remains gated on owner eligibility, judge access, uploaded media preview and actual hosted CI status.
