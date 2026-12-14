# Safety, privacy and security gates

[ASSUMPTION] The following controls describe a proposed outpatient deployment. Use only fictional data in the current [research workspace](../api/contract.md). Selecting a local role cannot establish professional identity. A demo consent switch cannot authorise recording. The local integrity check cannot protect against an administrator rewriting the database. Clinical, privacy and security leads must independently examine the evidence below before any live use.

## Clinical safety case

[BRIEF] In C05 the highest-ranked line described a wheelchair request. A later reply made availability conditional. [ASSUMPTION] A reviewer might confidently approve an unconditional promise because a visible source repeats the right noun. The safety question is whether reviewers catch the lost condition even when a convincing suggestion points elsewhere.

[STANDARD] Use [ISO 14971](https://www.iso.org/standard/14971) to structure risk management, [IEC 62304](https://webstore.iec.ch/en/publication/22794) for the medical software lifecycle and [IEC 62366-1](https://webstore.iec.ch/en/publication/21863) for safety-related usability. [UNVERIFIED] Obtain licensed copies, confirm applicable editions and determine obligations with a qualified assessor.

[ASSUMPTION] The opening hazard log assigns provisional severity. Likelihood and residual risk remain unknown until measured. Every row stays open. The named owner must document affected populations, initiating event, foreseeable harm, control failure modes, verification evidence, remaining uncertainty, review date and accountable signatory.

| Hazard and possible harm | Severity | Owner and control | Challenge before sign-off |
|---|---|---|---|
| H01 Lost condition leaves access unmet | Major | Clinical lead, show adjacent replies | Misleading C05 source |
| H02 Omitted warning alters follow-up | Critical | Safety officer, separate omission pass | Remove an entire statement |
| H03 Patient mismatch discloses a record | Critical | Records lead, require identity resolution | Similar names, shared number |
| H04 Unseen urgent result delays review | Critical | Lab director, named backup recipient | Primary recipient offline |
| H05 Addendum leaves stale patient copy | Major | Records lead, revision receipts | Recipient rejects update |
| H06 Proxy sees restricted material | Critical | Privacy lead, scoped authority | Revoke during an active visit |
| H07 Language error reverses meaning | Critical | Language lead, qualified review | Code-switch and negate a phrase |

[ASSUMPTION] A credible severe hazard triggers immediate suspension of the affected function, even with no known injury. A major unresolved hazard blocks expansion and requires documented mitigation before the next release. Track minor issues to a named owner and deadline. The clinical safety officer can stop deployment independently.

Each release file ties intended use to hazards, controls, test records, failures, justified residual risk and a manual fallback drill. Require the officer and deploying organisation to sign that file. Require the laboratory director for result workflows. Reopen it after a material change or incident. During any authorised pilot, review near misses daily and complaints, corrections, subgroup disparities and delayed acknowledgements weekly. Route potential vigilance reports promptly to the regulatory lead.

## Threat model and access design

[STANDARD] [NIST SP 800-207](https://www.nist.gov/news-events/news/2020/08/zero-trust-architecture-nist-publishes-sp-800-207) informs the proposed zero-trust design. [ASSUMPTION] Treat each boundary separately, from device to gateway, service to database, organisation to exchange partner and operational store to research environment. Model output, transcripts, files and partner messages are untrusted inputs.

| STRIDE threat | Boundary and asset | Proposed mitigation | Evidence to retain |
|---|---|---|---|
| Spoofing | Device, clinician identity | Passkey, step-up at signing | Revoked device denied |
| Tampering | Adapter, signed report | Version checks, signed receipts | Stale update rejected |
| Repudiation | Operator, approval | Independent append-only journal | Replay decision history |
| Information disclosure | Search, tenant records | Tenant policy on every read | Foreign search returns nothing |
| Denial of service | Worker, result queue | Separate capacity, manual route | Downtime drill timings |
| Elevation of privilege | Support, emergency access | Expiring scoped grant | Review grant and expiry |

[ASSUMPTION] Enforce roles plus tenant, facility, professional status, assigned relationship, patient, purpose and consent at every operation. Derive scope from verified identity. Restrict database rows, object paths, search indexes, queues, caches, exports and backups independently. Deny by default. Support sees masked metadata. Separate policy administration from clinical signing.

Require managed devices for staff, short idle locks, rotating sessions, secure HttpOnly cookies, cross-site request protection and central revocation. Break-glass access requires a verified clinician, one patient, immediate necessity, a recorded reason and a short expiry. Alert the privacy lead immediately. Require independent review within 24 hours. Forbid bulk export, research access and alteration of signatures through this route.

Use TLS for transport and authenticated service identities. Encrypt disks, objects and backups with managed, region-bound keys. Envelope-encrypt identifiers, contact details, audio and transcript fields separately with tenant-specific keys. Separate decryption authority from storage administration. Rotate keys and rehearse restoration of older ciphertext. Store secrets in a managed vault, prefer short-lived credentials and keep secrets and clinical text out of logs.

[STANDARD] Use the [OWASP file upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) for file boundaries. [ASSUMPTION] Quarantine new files outside the web root under opaque names. Check allowlisted format, actual content, size and decompression limits. Scan and render in isolation. Reject unsafe or indeterminate files. Recheck permissions on short-lived downloads. Preserve the original digest and record derived copies.

## Consent, rights and research

[ASSUMPTION] Complete a data protection impact assessment (DPIA) before collection. Map each purpose to data fields, legal basis, controller, processor, storage region, access group, recipients, deletion trigger and foreseeable harms. Review remote support, telemetry, backup locations and international transfers. Vendor agreements must specify subprocessors, incident notice, audit rights, return or deletion, regulatory cooperation and a prohibition on secondary training.

Before recording, explain the proposed AI use, uncertainty, who listens, retention, refusal and withdrawal in an accessible language. Offer the same appointment with manual notes. Obtain applicable participant permissions. Check a minor's guardian authority, capacity and confidentiality restrictions separately. Recheck proxy rights at expiry or change of status. Provide a private refusal route.

Keep a versioned ledger of subject, actor, authority, purpose, data categories, notice version and language, decision, time, scope, expiry and revocation. Check it again before processing or disclosing. On withdrawal stop optional jobs, invalidate grants and identify downstream copies. Document any lawful retention obligation. Provide verified channels for access, correction, restriction, deletion and appeals where applicable. Preserve the contested statement and its linked response.

[STANDARD] For applicable US data, [HHS describes Safe Harbor and Expert Determination](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html). [ASSUMPTION] Use synthetic examples by default. Require separate ethics and privacy approval before research reuse. Review free text, voices, dates, rare combinations and small cells for re-identification. Keep linkage keys separate. Treat pseudonymous records as sensitive and restrict output release to reviewed aggregates.

## AI oversight and accountability

[STANDARD] The [NIST AI RMF Playbook](https://www.nist.gov/itl/ai-risk-management-framework/nist-ai-rmf-playbook) informs the following review cycle.

[ASSUMPTION] Register each model, matcher and prompt revision with owner, supplier, version and digest, input limits, intended users, excluded uses, evaluation set, subgroup results, known failures and rollback target. Limit the proposed assistant to draft preparation and retrieval. Prohibit autonomous signatures, triage, orders and result release.

A reviewer must be able to inspect the whole source, identify unsupported text, reject every suggestion, correct omissions and defer signing without penalty. Provide assisted and unaided practice to detect automation bias and deskilling. Patients can challenge a numbered statement and request human reconsideration. Ban individual productivity rankings and employment decisions based on review speed or override rates.

Measure missed flaws, false flags, abstentions and time together across language, accent, gender, age, literacy and relevant intersections. Collect sensitive attributes only with authority. Report denominators and uncertainty. Suppress identifying cells. Treat underpowered groups as unresolved. Predefine acceptable performance and disparity margins with clinical and patient representatives. Disable unsupported uses.

Require independent regression tests, subgroup review, safety approval and a monitored rollout for every supplier, prompt, model or ranking change. Provide global and tenant kill switches that stop new work, quarantine pending output, suppress cached suggestions and preserve manual access. Test the switch during active sessions.

## Incident response and assurance

[ASSUMPTION] Page the incident lead and clinical owner, switch to the agreed downtime process, contain affected access and preserve evidence. Identify records and downstream recipients. Start the [regional notification assessment](regulatory.md) immediately. Reconcile pending acknowledgements and corrections before restoration. Document cause, corrective actions and a tested recurrence check. Require independent approval to reopen.

Proposed targets allow at most 15 minutes of data loss and four hours to restore core service. These are untested. Require a separate uninterrupted manual route for urgent communications. Keep encrypted, immutable backups in an approved region under separate credentials. Run quarterly isolated restores, verify keys and sequence continuity, replay deletions and reconcile every event since the checkpoint.

[STANDARD] Assess the scope of [ISO/IEC 27001](https://www.iso.org/standard/27001) and [SOC 2](https://www.aicpa-cima.com/resources/download/get-description-criteria-for-your-organizations-soc-2-r-report) separately. [ASSUMPTION] First inventory assets and establish the risk register. Next gather recurring control evidence and run an internal audit. Then commission independent readiness review and decide whether to pursue certification or attestation. Neither has been obtained.

## Proposed release checks

[ASSUMPTION] P0 blocks the relevant deployment. P1 gates expansion. These tests require documented results.

| ID and priority | Required control and reason | Acceptance test | Main risk |
|---|---|---|---|
| SEC-701 P0 | Bind access to tenant and purpose | Deny cross-tenant file and search reads | Disclosure |
| SEC-702 P0 | Expire elevated access to limit exposure | Expire grant, verify review receipt | Insider access |
| SEC-703 P0 | Separate keys to protect stored content | Restore after rotation, deny storage-only user | Key loss |
| SEC-704 P0 | Quarantine files to isolate untrusted content | Reject mismatched type and stale link | Unsafe import |
| SEC-705 P0 | Trace dependencies to control release risk | Verify signed build, SBOM and dependency scans | Supply chain |
| SEC-706 P0 | Validate recovery and independent security | Meet restore targets, close critical penetration test findings | Outage |
| CMP-701 P0 | Match claims to authorised scope | Counsel signs each regional feature route | Misclassification |
| CMP-702 P0 | Honour withdrawal across queues | Revoke in flight and verify no optional output | Unlawful use |
| CMP-703 P0 | Keep clinical accountability explicit | Block release with unresolved critical hazard | Patient harm |
| CMP-704 P0 | Stop unsafe AI independently | Disable midway and finish manually | Automation bias |
| CMP-705 P1 | Review subgroup and workforce effects | Reject unsupported expansion and individual rankings | Inequity |

## Open decisions and limitations

[UNVERIFIED] The facility must name its clinical safety officer, approve escalation contacts, test manual capacity, set retention periods and agree subgroup margins. A successful synthetic exercise cannot establish real staffing capacity, informed consent or acceptable residual risk.
