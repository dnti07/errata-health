# Data model and exchange design

[ASSUMPTION] The [workspace contract](../api/contract.md) defines a local synthetic exercise. Its JSON is application-specific. No live FHIR server, ABHA verification, laboratory interface, payer connection or offline synchronisation is claimed. The following design defines the boundary for a future partner pilot.

## Authoritative records and transactions

[ASSUMPTION] Keep embedded SQLite for a reproducible single-workstation exercise. Before multiple facilities share a service, migrate to PostgreSQL, enforce tenant-scoped foreign keys and row policies, and rehearse backup restoration. Retain the relational record as the authoring authority. Build exchange documents from explicit revisions. Store imported records beside the source envelope and record the issuing system as authoritative for its own content.

| Proposed relation | Key and references | Invariant |
|---|---|---|
| Person and identifier | Tenant, issuer, value, validity | One active owner per verified identifier |
| Visit | Tenant, visit, patient, location | Recipient must resolve before import |
| Note revision | Visit, note, revision, prior revision | Signed content is immutable |
| Statement revision | Note revision, stable statement ID | Display order is separate |
| Decision | Statement revision, reviewer, time | Editing invalidates earlier confirmation |
| Result revision | Issuer, order, report, revision | Verification and disclosure are separate |
| Correction | Signed revision, statement, requester | Append linked resolution and receipt |
| Outbox and inbox | Tenant, partner, event ID | Same ID with different content is held |

[ASSUMPTION] In one transaction, check the expected version and authority, commit the state transition, journal its author and queue a minimal outbox event. Relays retry until a durable receipt. Recipients deduplicate by partner and event ID, check version continuity and isolate conflicting events. Record event time, receipt time and original offset. A failed delivery remains visible to an assigned operator.

Keep audio and documents in private regional object storage indexed by immutable version and digest. Derive scoped search indexes from authorised revisions. Avoid Redis for identity, consent, signing or release decisions. Consider a short-lived cache only for public terminology metadata if measured demand warrants it.

## FHIR R4 resource map

[STANDARD] Resource names follow [HL7 FHIR R4, version 4.0.1](https://hl7.org/fhir/R4/resourcelist.html). [ASSUMPTION] The tables propose local mappings. Validate mandatory elements, bindings, reference targets, cardinalities and extensions against the receiving profile. Omit unsupported optional data. Quarantine records missing required facts. Never invent values to pass validation.

### People, facilities and appointments

| Resource | Local source | Fields or relationship |
|---|---|---|
| Patient | Subject identity | identifier, name, link |
| RelatedPerson | Proxy identity | patient, relationship, period |
| Practitioner | Professional identity | identifier, qualification |
| PractitionerRole | Appointment to a role | practitioner, organization, location |
| Organization | Facility or payer | identifier, partOf |
| Location | Physical site | managingOrganization, partOf |
| Encounter | Actual visit | subject, participant, period |
| Appointment | Planned attendance | participant, slot, status |
| Schedule | Bookable service | actor, planningHorizon |
| Slot | Time allocation | schedule, start, end, status |

### Clinical and diagnostic records

| Resource | Local source | Fields or relationship |
|---|---|---|
| Condition | Confirmed or provisional problem | code, verificationStatus, subject |
| AllergyIntolerance | Reviewed allergy record | patient, code, reaction |
| MedicationRequest | Authorised prescription | subject, requester, intent |
| MedicationDispense | Supply event | authorizingPrescription, quantity |
| MedicationAdministration | Administration record | request, subject, effective[x] |
| MedicationStatement | Reported medication use | informationSource, status |
| Observation | Measurement revision | code, value[x], effective[x] |
| DiagnosticReport | Issued report | basedOn, result, status |
| ServiceRequest | Requested service | requester, code, subject |
| Specimen | Specimen identity | accessionIdentifier, request |
| Procedure | Recorded event | subject, performed[x], status |
| CarePlan | Agreed plan | activity, goal, careTeam |
| CareTeam | Assigned participants | participant, subject, period |
| Goal | Agreed objective | description, target, lifecycleStatus |
| Device | Source equipment | identifier, version, type |
| ImagingStudy | Imaging metadata | identifier, series, endpoint |

### Documents, communications and transactions

| Resource | Local source | Fields or relationship |
|---|---|---|
| DocumentReference | Indexed artifact | content, subject, relatesTo |
| Composition | Attested note | author, attester, section |
| Communication | Message or correction notice | sender, recipient, about |
| Task | Follow-up obligation | focus, owner, status |
| Consent | Permission representation | scope, provision, patient |
| Provenance | Authorship and derivation | target, agent, entity |
| AuditEvent | Access or disclosure event | action, agent, entity, outcome |
| Coverage | Coverage record | beneficiary, payor, period |
| Claim | Reimbursement request | patient, insurance, item |

[ASSUMPTION] A relationship record alone grants no access. Keep legal authority and restrictions in the consent ledger. The demo's numbered “claim” is a draft sentence. Reserve FHIR Claim for financial requests. A report's clinical status, patient disclosure and clinician acknowledgement must have distinct timestamps and owners. A “verified” label alone cannot determine the receiving system's final status.

## Evidence and provenance

[ASSUMPTION] Use six internal record types. Export only approved, profiled representations. Keep seeded tests physically separate from all live authoring and exchange channels.

| Internal record | Required attributes | Exchange boundary |
|---|---|---|
| TranscriptTurn | Source revision, speaker, span, digest | Restricted source reference |
| DraftStatement | Stable ID, revision, text, risk | Approved text only |
| SourceLink | Statement, turn span, rank, method | Candidate evidence, no truth label |
| ReviewDecision | Reviewer, action, reason, time | Attestation and provenance |
| SeededProbe | Fixture, expected issue, split | Research environment only |
| ModelRun | Model/version, settings, input versions | Controlled provenance reference |

[STANDARD] [FHIR Provenance](https://hl7.org/fhir/R4/provenance.html) describes derivation of a target. [ASSUMPTION] Bind every generated field to a versioned target and field path. Store model identifier, exact version, prompt-template hash or explicit inapplicability, input digests and revisions, output digest, source spans, reviewer identity, decision and timestamps. Record pending review explicitly. A new revision requires a new decision.

For a signed document, construct a document Bundle with Composition first and referenced resources included. Preserve provenance against exact versions. Record each access separately in AuditEvent. Replicate the journal to independently controlled, retention-locked storage with signed checkpoints. Keep clinical payloads outside the journal. Test that a missing event or changed digest raises an alert.

[BRIEF] In C05 a request and a conditional reply concern the same wheelchair. [ASSUMPTION] Link both turns to the draft statement. A reviewer may replace the promise with a conditional statement. The signed version retains that decision. If a patient contests it later, create a new Task referencing the signed statement, append the reply and notify recipients of any authorised amendment. Never rewrite the original.

## India exchange path

[STANDARD] The [ABDM profile catalogue](https://www.nrces.in/ndhm/fhir/r4/profiles.html) identifies version 6.5.0. A separate [7.0.0 preview](https://www.nrces.in/preview/ndhm/fhir/r4/downloads.html) exists. [UNVERIFIED] Confirm the mandated package, validation rules, consent artefact schema, sandbox endpoints and onboarding credentials with the receiving partner. Use one pinned package per connection. Do not combine versions.

[ASSUMPTION] Use [OPConsultRecord](https://www.nrces.in/ndhm/fhir/r4/StructureDefinition-OPConsultRecord.html) for outpatient documents and evaluate DiagnosticReportRecord for issued reports. Follow the [ABDM exchange guidance](https://abdm.gov.in/strapicms/uploads/HIP_HIU_Guidelines_f85df336ec.pdf) in partner sandbox tests.

1. Offer voluntary Ayushman Bharat Health Account (ABHA) linking. Preserve local registration for people who decline. Verify identity and link the intended care context at the Health Information Provider (HIP).
2. The Health Information User (HIU) requests specified record types, date range, purpose and duration through the health information exchange and consent manager (HIE-CM). Present the recipient and scope in the person's chosen language.
3. On denial, expiry or withdrawal, stop the affected transfer. On grant, verify the artefact, subject, care context, recipient and current scope at dispatch. Send only approved, encrypted records using the agreed channel.
4. The HIU validates the sender, profile and recipient context. Log the receipt, expiry and downstream obligations. On revocation block future use under that grant and review existing copies against retention duties.

## Terminology and integration contracts

[ASSUMPTION] Persist local code, display, coding system, version, translated code, mapping relationship, author and approval date. Preserve original values and units. Route ambiguous, obsolete or inexact mappings to a terminology steward. Never convert a measurement by matching display text.

| Reference | Proposed use | Required check |
|---|---|---|
| [LOINC](https://loinc.org/kb/users-guide/additional-content-in-the-loinc-distribution/additional-attributes-of-loinc-terms) | Observations and reports | Match full concept and context |
| [SNOMED CT](https://www.snomed.org/licensing) | Findings and procedures | Edition, licence and active code |
| [ICD-10](https://icd.who.int/icdapi/docs2/SupportedClassifications/) | Reporting classification | Jurisdiction and release |
| [RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/rxnorm_guide.pdf) | US medication concepts | Preserve local product identifier |
| [UCUM](https://ucum.org/ucum) | Quantitative units | Case and dimensional compatibility |
| [DICOM](https://dicom.nema.org/medical/dicom/current/output/pdf/part18.pdf) | Imaging identifiers | Preserve study and series UIDs |

[UNVERIFIED] Obtain an approved regional drug dictionary and licence for India. Require pharmacist approval of equivalence. A US code alone cannot establish a locally available product.

[ASSUMPTION] Every adapter starts disabled. Configure partner identity, endpoint allowlist, capability declaration, version, secret reference, certificate trust, scopes, timeouts and callback destination. Use synthetic contract tests before requesting production credentials.

| Interface | Direction and proposed contract | Failure disposition |
|---|---|---|
| [SMART on FHIR](https://hl7.org/fhir/smart-app-launch/app-launch.html) | Launch via OAuth 2.0, PKCE and OpenID Connect | Reject mismatched issuer or context |
| [HL7 v2](https://www.hl7.eu/HL7v2x/v251/std251/ch02.html) | ADT demographics, ORM orders, ORU reports | Correlate acknowledgement to message ID |
| ASTM analyser gateway | Receive administrative result envelopes via LIS | Hold unmapped identifiers |
| DICOMweb | QIDO search, WADO retrieval, STOW storage | Block cross-patient associations |
| [IHE PIXm](https://profiles.ihe.net/ITI/PIXm/) and [PMIR](https://profiles.ihe.net/ITI/PMIR/) | Cross-reference identifiers and identity changes | Queue ambiguous merges |
| [Bulk FHIR](https://hl7.org/fhir/uv/bulkdata/STU2/index.html) | Scoped asynchronous export and manifest | Revoke expired file access |
| Webhooks | Signed event pointer, time and unique ID | Reject replay, retry delivery |
| Payer APIs | Eligibility, authorisation, claim status | Reconcile before resubmission |

[UNVERIFIED] Confirm the analyser gateway's ASTM dialect, HL7 version and local segments, payer schema and permitted transactions with each partner. Keep extensions in the adapter. Require a human reconciliation queue for rejected acknowledgements and unknown clinical codes.

### FHIR infrastructure decision

[ASSUMPTION] Start with a local validator and synthetic fixtures. Benchmark a server only when an exchange partner supplies a contract. Require equivalent profile, tenant-isolation, export, disaster-recovery and cost tests for all candidates.

| Option | Reason to evaluate | Decision risk |
|---|---|---|
| [HAPI FHIR JPA](https://hapifhir.io/hapi-fhir/docs/server_jpa/introduction.html) | Local control of deployment and profiles | Staffing for upgrades and support |
| [Medplum](https://www.medplum.com/docs/self-hosting/considerations) | Evaluate integrated application services | Policy overlap and migration cost |
| [Managed FHIR store](https://docs.cloud.google.com/healthcare-api/docs/how-tos/fhir) | Evaluate delegated infrastructure operations | Residency, egress and portability |

## Identity, offline work and lifecycle

[ASSUMPTION] Check verified issuer and identifier deterministically before creating a chart. If conflicting, hold. Use locally calibrated probabilistic matching across normalised names, dates and contacts only to suggest possible duplicates. Shared phones and transliteration require human review. Preserve original spellings. Require two authorised reviewers for merges, retain both source IDs and journal every reassignment. To unmerge, freeze disclosure, restore the mapping history, adjudicate subsequent entries and notify recipients before reopening.

Limit offline access to a managed device with a leased, encrypted minimum dataset. Permit temporary draft edits only. Show freshness and queue status. On reconnect, recheck policy, identity, consent and base revision. Replay each edit once. Present conflicting edits side by side to the author. Require authoritative online checks for signing, disclosure, identity changes and urgent acknowledgement. Purge expired device copies.

Define purpose-specific retention schedules before collection. Default to no audio retention. Delete temporary derivations after review unless separately justified. Separate signed records, audit metadata and research extracts. Apply legal holds narrowly. Pin storage, logs, keys, backups and support access to approved regions. Propagate deletions to indexes, processors and restored copies. Apply the [privacy and recovery controls](../security/governance.md) before research export.

## Proposed acceptance gates

| ID and priority | Requirement and rationale | Acceptance test | Main risk |
|---|---|---|---|
| DATA-601 P0 | Pin profiles for consistent meaning | Reject mixed profile versions | Invalid record |
| DATA-602 P0 | Make revisions traceable | Resolve a field to input and reviewer | Unsupported text |
| DATA-603 P0 | Verify scope at dispatch | Withdraw after queuing | Disclosure |
| DATA-604 P0 | Preserve original terminology | Hold ambiguous units | Misinterpretation |
| DATA-605 P0 | Keep identity changes reversible | Unmerge and reconcile new records | Wrong patient |
| DATA-606 P0 | Deliver each change once in effect | Duplicate and reorder acknowledgements | Lost amendment |
| DATA-607 P1 | Protect offline work from stale writes | Edit the same revision twice offline | Overwrite |
| DATA-608 P0 | Honour retention after recovery | Restore and replay deletion ledger | Resurrected data |

## Open decisions and limitations

[UNVERIFIED] The site must confirm the partner package, identifier issuer, local code sets, retention rules and downtime procedure. A validator can accept a structurally correct document attached to the wrong patient. Rehearse identity conflicts and corrected reports with the receiving team before any exchange.
