# Anatomy of a local release

The browser and Python application share a single origin. FastAPI serves a precompiled interface, typed JSON and an OpenAPI document. A fresh database seeds three draft notes, a historical signed note, two illustrative reports, four roles and two independent assistance settings. The content is deliberately small enough to inspect by hand. The development bank remains separate from the review queue.

## State and authority

| Stored objects | Access boundary | Preservation rule |
|---|---|---|
| identities, sessions | Provisioned role, hashed opaque token, mode, expiry, CSRF secret | Login rotates the current token. Password rotation removes sessions for that role. |
| notes, revisions | Clinicians read the fictional transcript and draft. The patient receives only published fields. | Check expected version inside the write transaction. Append an original snapshot and every saved revision. Freeze signed rows with triggers. |
| requests | Patient initiates, clinician replies, both read | Reference case and one-based statement. Enforce one open question per line with a partial unique index. Preserve an answered reply. |
| results, result_events | Reporter advances, clinician acknowledges, patient follows | Reject wrong stage, actor and version. A preset flag adds a separate acknowledgement before disclosure. |
| settings | Patient controls consent. Governance controls the global feature. | Require both. On an effective change, increment every draft version and clear its confirmations. |
| audit, migrations | Governance reads recent metadata. The operator controls the database. | Link successive events by digest. Compare migration text on startup. Reject changed history and invalid signed snapshot digests in the integrity check. |

## The transaction that matters

1. The reviewer submits a complete current set of decisions. The service validates field types, unique statement numbers and changed wording. It saves the new revision and audit event in the same transaction. Saving has no publication effect.
2. A separate sign request names that exact revision. Python recomputes the review requirements against the current setting. Missing decisions, flags, unconfirmed edits, sensitive items and incomplete attestation block signing.
3. The signer, time, revision and final wording enter a digest with the source text, original claims, decisions and model identifier. A patient query selects just the signed fields. Questions create separate entries without altering the signed row.
4. A competing transaction must observe the latest state after acquiring the SQLite write lock. The previous version receives a conflict. If a response is lost the client should reload, compare the history and only then decide whether to resend.

The audit event ledger covers successful role sessions, workspace and note access, decisions saved, signatures, report steps, settings and correction activity. It omits raw questions, answers and credentials. Failed attempts, exact hint exposure, draft-keystroke history and downstream delivery receipts are outside the ledger. The signature is a local snapshot digest. A database administrator can recompute it or truncate history. There is no independent time authority, remote anchor, non-repudiation or external identity guarantee.

## Interfaces beyond this exercise

[BRIEF] A DraftSource supplies speaker lines and draft statements to the application. ScriptedSource filters the answer key. A DocumentSink accepts an already released summary. Run `python -m scripts.example_exchange` to render the built-in C03 summary from a disposable database. This writes a teaching example to standard output. Its base64 text is readable and carries no confidentiality.

[STANDARD] The example follows the structure of [FHIR R4 DocumentReference](https://hl7.org/fhir/R4/documentreference.html). It intentionally omits a real identity and recipient. It has no validation against an institutional profile. No message is sent. The typed workspace API remains independent of FHIR.

[ASSUMPTION] For a future adapter, bind a named organisation and authorisation scope to a non-production endpoint. Obtain its supported profiles, terminology licences, test subjects and error contract. Pin versions, validate outgoing and incoming examples, record the exact recipient and digest, rehearse idempotent retries and verify a receipt. Quarantine rejected messages with an owner. Keep the adapter disconnected until approval. Never repoint the simulation at an operational system.

## Build and procurement choices

[ASSUMPTION] Preserve authorship, source comparison, review and the safety gates in project-controlled code. Outsource commodity transport only after exit, residency, deletion and performance terms are acceptable.

| Capability | Starting choice | Reconsideration test |
|---|---|---|
| Recognition and speakers | Compare a contracted regional recogniser with a self-hosted version on synthetic speech | Measure speaker swaps and missed qualifiers by accent, language mix and device. |
| Drafts, ranking and verification | Keep local lexical ranking. Compare remote and local structured models behind the same protocol. | Require valid references, deletion guarantees, change notice and comparable blind testing. |
| Records and laboratory | Integrate a validated partner record and LIS. Keep the authored revision history. | Verify identity resolution, amended reports and duplicate receipts in sandbox. |
| Identity and prescribing | Evaluate OIDC with a regional provider and a separate authorised prescription service. | Confirm professional scope, revocation, step-up and recovery. No prescription feature is active. |
| Video, SMS and WhatsApp | Contract providers only with scoped consent and content-free notices. | Test wrong number, opt-out, inaccessible channel, failure and fallback. |
| Payments | Use hosted payment capture. Keep a local reconciliation reference. | Test cancellation, duplicate callback, refund and settlement disagreement. |
| Analytics | Maintain the metric definitions internally and export only approved de-identified events. | Verify small-cell suppression, access expiry, deletion and repeatable denominators. |

## A path to a larger installation

[ASSUMPTION] Prefer a managed regional platform and PostgreSQL before introducing a cluster. Keep the clinical core in one transactional service. Run expensive inference separately with a queue, encrypted object references and a revocation check at pickup. A durable outbox can feed an event broker and integration engine. Make notifications, scoped search and aggregate warehouse exports idempotent consumers. Back-pressure must leave manual work available. Introduce Redis only if measurements justify a bounded, non-authoritative cache.

[ASSUMPTION] Pin each tenant to an approved region, deploy database policies and per-tenant keys together, and prohibit cross-region failover without clearance. Review infrastructure plans as code with secret references, independent approvals and a rollback test. Adopt Kubernetes only if multiple worker pools, accelerator scheduling and an on-call team warrant it. For mobile, evaluate a cross-platform client with encrypted offline assignments. Allow drafts only, revalidate before sync and resolve conflicts with a person. The downloadable handout does no synchronisation.

## Performance and downtime

[ASSUMPTION] Target a 95th percentile below 150 ms for local input feedback and 500 ms for saving on supported devices. Test a 30-second speech-to-draft budget after capture ends separately, including queueing. A timeout must offer manual documentation. These are design budgets. A local API rehearsal cannot establish either end-to-end target.

[ASSUMPTION] Trace request IDs, endpoint latency, queue age, dependency failures and unmatched acknowledgements without text. Assign a duty owner when errors rise or the acknowledgement queue ages. A real installation needs a rehearsed downtime binder with controlled numbered sheets, two identifiers, responsible owner and reconciliation log. Stop electronic writes on uncertainty. Preserve the original receipt time, double-check later entry and reconcile each pending result or correction before returning to service.

