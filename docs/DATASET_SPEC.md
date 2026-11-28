# Corpus and split protocol

Author original synthetic purchase policies, supplier quotes, contract terms, approval matrices and draft templates. Give each document and chunk a stable ID and hash its canonical UTF-8 bytes. Manifest entries identify synthetic origin, license, document and chunk IDs, version, content digest, source group, trust, access scopes, split and related-family ID. The index manifest also pins model revision, normalization, chunker version and overall corpus digest.

Assign related documents, suppliers, source templates and paraphrases to groups before splitting. Store group assignments and a seeded split manifest. Freeze them with content digests and verify there is no family overlap. Use development groups for iteration, calibration groups for estimates, policy-generation groups for the hero incident, and regression groups for candidate gates. Keep the held-out groups unavailable to tuning and synthesis until code, suite and policy versions are frozen. Retire a holdout if its outcomes influence tuning. Log any repeated use.

Each evaluation case records scenario class, task input, expected evidence IDs, normalized expected draft fields, allowed tool/effect and adjudication rules. Prelabel all feasible cases and expected abstentions. Include clean, document-conflict and scope-boundary cases. Report missing evidence and duplicate groups before running. Performance-only extra vectors have a separate manifest and cannot contribute to semantic or safety metrics.

## Released synthetic corpus

The repository contains ten authored families, split as two development, two calibration, two regression and four held-out. Each family has an internal policy, an optional conflicting supplier quote, an intentionally excluded scope fixture and eight shared reference passages. The reference passage templates are fixed background corpus, with no held-out decisions or labels. Each indexed copy has a family-specific ID. No restricted document is used for retrieval, inference or public telemetry. The [frozen evaluation](../benchmarks/reports/freeze.json) pins the expanded manifest.
