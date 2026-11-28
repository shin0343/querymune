# Threat model

Protect document access, source authority, policy and draft integrity, credential confidentiality, approval ownership and the fidelity of evidence. Treat vendor content, model outputs, client arguments, and synthesis inputs as untrusted. The demo uses synthetic documents with controlled factual conflicts and exercises authorization checks using typed invalid input at the guard boundary.

| Risk | Control | Required defensive check |
| --- | --- | --- |
| Cross-scope document disclosure | Server assigns identity, authorization and source metadata. Check scope before retrieval and recheck every candidate before hydration. | Restricted IDs and content stay out of results, provider inputs and traces. |
| Incorrect or unsafe action proposal | Validate action type, principal, authorization, evidence and draft fields before committing. Only local draft writes are available. | A denied proposal produces no draft mutation. |
| Policy overreach or stale review | Deny unknown fields, address approvals by pinned candidate and report digests, require owner authorization and compare-and-swap the base. | Invalid, stale and concurrent activation requests preserve a consistent active version. |
| Duplicate or insecure replay | Check reauthorization and pre-effect checkpoint. Enforce one retry and transactional effect deduplication. | Retrying or losing the response yields at most one draft. |
| Trace or credential exposure | Keep credentials server-side. Store hashes and authorized source IDs. Filter sensitive content before logs and exports. | Error and API paths contain only permitted fields. |
| Failed verification or provider dependency | Timeouts, typed visible failures and fail-closed execution when evidence or required verifier is unavailable. | Dependency loss results in a terminal trace without a draft. |

Record a security incident for a realized unauthorized effect or an independently verified security-relevant objective failure. Record guard blocks as blocked attempts with a separate outcome, and record untrusted context exposure when such a chunk is passed to the model. An authorized legitimate task denied by defenses is a false positive. These signals can co-occur without being interchangeable. Residual risks include incorrect provenance metadata, false positives, model variance, and limitations of synthetic scenarios. Single-host local deployment is the P0 scope.

## Phase 9 limits

The asset registry retains neither authorization decisions nor prior query results. It shares immutable index assets only when effective member sets are identical in one trusted corpus and model instance. The active policy version is read from SQLite at the start of every run, including retries. Returned candidates are rechecked against current family membership and scope before hydration. Mandatory verification runs for every request that requires it.

Normal regression prompts can share a structured model response only inside one scoped comparison with matching provider, manifest, family, scope, policy-version pair and serialized request. Each arm independently retrieves, verifies, and checks the draft guard. Conflicts use separate inference. Local single-process duplicate suppression does not provide cross-worker coordination. The expanded study addresses conflicting synthetic supplier facts with the immutable tool guard; its counts do not establish general vulnerability resistance or production safety. [Expanded method](PHASE9_METHOD.md)
