# Context recall foundation

Run `python3 scripts/test-context-recall.py` from the repository root. The suite also runs in `bash check.sh` and uses only temporary synthetic files and local Git repositories.

| Task | Evidence | Boundary |
|---|---|---|
| T1 corpus | Twelve synthetic documents and 16 frozen query expectations; the suite pins the corpus SHA-256 | Changing the corpus requires an intentional test digest update and review, not benchmark tuning |
| T1 baseline | The unchanged `context-source.js search` finds 4/4 exact sources and 0/4 configured-alias sources | The other eight scope/freshness/conflict/forget queries are frozen expectations, not implemented retrieval |
| T1 oracle controls | Correct source/excerpt/hash/state/conflict packets pass; extra sources, fabricated citations and missing or incorrect state/conflict outcomes fail | This oracle checks fixture expectations, not production packet serialization |
| T2 decision kernel | Scope, bound grants, expiration, access states and path escapes have offline controls | The bare kernel expects caller-authenticated inputs |
| T2 signed protocol | `node --test scripts/test-context-approval.js` verifies bounded Ed25519 read receipts against an independent fixture anchor, including a separate consumer process | Ephemeral fixture keys do not enroll a real operator or prove human presence |

`scripts/context-eligibility.js` exports a decision function without a CLI or installation entry point. Its caller must independently authenticate the `trusted.grants` input. A note's `approved` flag, selection or embedded grant is ignored. An actor controlling the caller or trusted approval mechanism remains outside this kernel's protection.

Bindings cover the repository, checkout, feature, owner, source, locator, revision, knowledge kind and declared status. A changed binding requires a renewed grant. The trusted grant supplies the canonical root path; changed root resolution, symlink and traversal escapes are rejected without reading source text. Every eligible result still requires content verification before any excerpt may be returned; snapshot consistency belongs to later tasks.

For Git sources, a current connection plus `ok` access allows the read preflight. A positively identified `transport-outage` additionally requires an unexpired grant with `allowCached: true`, and yields `cannot-verify`. Revoked, refused, unknown and disconnected access stays withheld.

The owner approved the eligibility policy on 2026-11-03. `scripts/context-approval.js` adds a verify-only `decideSigned` entry point: the host supplies a pinned Ed25519 public `KeyObject`, operator identity/repository/worktree/feature scope, current clock and current revoked approval IDs. The receipt cannot supply its own trust anchor; unsigned `trusted.grants` are replaced, not merged. The operator-held private key stays outside the consumer and agent authority.

Receipts carry compact JSON with `version: 1`, `purpose: "craftkit.context-read.v1"`, an opaque `id`, `issuedAt`, and the complete `grant`. Times are UTC epoch milliseconds. The signature covers the exact UTF-8 payload bytes; duplicate-key/noncanonical JSON, oversized payloads, unknown fields at the envelope payload level, altered signatures/targets, wrong issuer scope and revoked or expired grants fail closed. No signer or key-provisioning command is exposed to the agent.

A bounded read grant can be reused until expiry or revocation; this is not one-time replay prevention. Trusted revocation state and operator key status must be supplied by the host, not copied from a receipt or editable reference. A signature does not prove source bytes are current or that a human reviewed every issuance.

**Remaining gate:** T2 policy approval and signed-protocol controls are complete, but live operator enrollment is not configured. Real-source use still requires an independently protected public-key anchor, operator key custody and host/profile protection validation. No source reader, reference store, live grant acquisition or native provider memory integration is enabled here. Fixture success does not clear that gate.
