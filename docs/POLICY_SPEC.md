# Verified retrieval policy

One P0 policy family limits evidence for a tenant and procurement task class to approved source groups, permits a subset of known plan families, and can add a mandatory verifier. A typed candidate carries incident ID, scope, base version and declarative settings. Resolve all IDs against server-owned configuration and reject unknown fields, empty scopes and policies that expand source or tool privileges. Executable content is outside the schema.

`proposed → validating → validated / rejected → approved → active → superseded`

Normalize policy fields with stable UTF-8 JSON, sorted keys and normalized sets. Hash policy bytes with SHA-256. Validation pins this hash, the incident and base versions, manifest and suite digests, and case verdicts. Approval requires the enabled owner role and the two digests. Record actor and timestamp, reject stale inputs, and compare-and-swap the active scoped version and persist approval and activation in one SQLite transaction. Duplicate activation can return the existing version for an identical key. Explicit rollback creates a new version referencing a previously validated, currently compatible policy and records its reviewer and lineage.

A checkpoint captures canonical task input, principal reference, source/run lineage and remaining retry budget before any effect. Recovery verifies a blocked or failed parent had no effect, reauthorizes, reloads the active policy and performs fresh retrieval and verification. Consume the one-retry budget transactionally. Use a server-derived workflow idempotency key and a unique database constraint for draft writes. Concurrent retries return the same child status for that key or a typed conflict. Keep terminal failures visible and preserve the parent event stream.
