# Role briefs and pilot measures

[ASSUMPTION] The intended setting is an Indian outpatient service with an attached reporting team. The current application represents four roles in one fictional workspace. The remaining briefs describe proposed capabilities and design acceptance criteria. Access to a simulated role does not establish clinical authority.

## Reading the catalogue

P0 means the requirement blocks activation of the affected capability if unmet. P1 denotes the next useful extension. P2 denotes a later, gated expansion. A priority does not describe release status. Each identifier resolves to a requirement, rationale, acceptance check and primary risk in the catalogue. Read implemented as a local synthetic path, partial as a limited subset, external as a dependency that needs a separate provider or specialist system, and proposed as design work.

[ASSUMPTION] The measures below are proposed rehearsal criteria, not observed performance or clinical thresholds. Use synthetic scenarios with known expected outcomes before considering any participant evaluation. Count unique tasks within a run, report numerators and denominators and mark missing denominators unavailable. Each owner investigates guardrail failures independently of the main target. Never rank individual workers. A controlled rehearsal cannot establish real-world effectiveness.

## Additional safeguards in the design

The application adds three checks to the basic review flow. Changing the effective assistance setting clears earlier confirmations and preserves edits. A signed statement accepts only one open question at a time. Acknowledging a report invalidates a previously loaded release request, so the reporting operator must see the updated record. The workflow rehearsals exercise these checks. The evaluation plan extends the role measures with definitions for patient experience, workload, reporting delays and system oversight.

## Patient, caregiver and proxy · PT

A patient should be able to read the right released record, identify a questionable line and track its resolution. A proxy should see only what the grant permits. The synthetic patient view exposes signed summaries, correction threads, optional assistance and result progress. Family delegation, assisted access and language review remain future work.

- Priorities. Protect signed visibility and correction identity first. Add accessible booking and coordinated intake next. Evaluate longitudinal care and questionnaires later.
- Screens and boundary. Use a visit list, statement detail, report timeline and consent switch. If a question is already open, direct the patient to that thread. Never expose a draft, infer a dose or give a household member blanket access.
- Pilot measure. The patient experience lead scores accurate next-step teach-back divided by completed scripted prompts using reviewed response sheets. Target at least 9 of 10. Guardrail is zero disclosures in denied proxy scenarios.

## Clinician · DR

The reviewer checks one assertion at a time, looks for absent facts and accepts responsibility for the final wording. The clinician also owns an explicit response to a patient concern and acknowledgement of a flagged report.

- Priorities. Protect statement review, confirmation and signing. Add sourced pre-charting and structured communication. Test specialty templates and private learning views later.
- Screens and boundary. The note list opens the Review Desk. Results and correction queues remain separate. A stale draft requires a reload and comparison. Never approve all claims from a single matching line or silently copy a prior signature.
- Pilot measure. The review lead compares median active seconds per statement from timed sessions against the plain-note condition. Explore equal or shorter time only alongside no lower issue detection and no higher false-flag share. A faster but less accurate run fails the proposed gate.

## Laboratory reporting · LAB

A reporting operator records an administrative status, checks the current owner and releases only eligible reports. A laboratory manager would separately oversee quality exceptions and corrections. The demonstration uses predetermined values and urgency labels.

- Priorities. Enforce ordered transitions and an urgent hold. Plan reconciliation and amended-report tracking. Defer discipline-specific reporting and asset dashboards to specialist teams.
- Screens and boundary. Use the worklist, status history and release control. Show why a verified urgent record is held. Never infer urgency from a value, suppress a rejection or use a simulated action to control equipment.
- Pilot measure. The reporting lead checks urgent releases with a preceding acknowledgement divided by all urgent releases from event histories. Target 100% with a separate guardrail of zero skipped states and a count of verified items still waiting.

## Nurse · NR

A nurse needs to record dated observations, see unfinished work and hand responsibility to a recipient. Proposed screens include a bedside record, assigned tasks, handoff and escalation history.

- Priorities. Protect identity and attribution. Add tracked handoffs before specialist-reviewed assessment forms.
- Boundary. Keep the original owner on an unanswered transfer. Never infer completion from a scan or generate a finished score from missing responses.
- Pilot measure. The nursing lead counts accepted or explicitly escalated handoffs divided by transfers due at shift close using transfer receipts. Target 100% and zero tasks without an owner.

## Pharmacist · RX

A pharmacist reconciles order changes, evidence and authorisation at the review queue, counselling record and stock ledger.

- Priorities. Block withdrawn orders and unauthorised substitutions. Add reviewed translations. Defer supply reconciliation until source systems are available.
- Boundary. If a label becomes obsolete before issue, cancel the print job. Never substitute on price alone or treat printing as proof of counselling.
- Pilot measure. The pharmacy lead compares blocked obsolete orders with all seeded stale orders using order and decision histories. Target 100% with zero valid orders silently removed.

## Front desk · FD

The registrar finds the correct profile, records consent choices and assigns a queue position. Proposed screens separate identity reconciliation, consent, appointments and payments.

- Priorities. Protect distinct identities and refusal. Add scheduling before payment integration.
- Boundary. Escalate conflicting identities for review. Never merge on a name alone, require optional recording for entry or display visit reasons publicly.
- Pilot measure. The registration lead counts safely reconciled or held identity conflicts divided by injected conflicts from duplicate-review records. Target 100% with zero automatic merges and report the backlog of held cases.

## Radiology and imaging · RAD

The imaging team reconciles a study with its order, reviews the report and confirms who accepted a flagged finding. Proposed views include the modality list, study link, report history and finding queue.

- Priorities. Stop mismatched associations and track urgent findings. Add controlled image access. Defer second-reader assistance.
- Boundary. Preserve a report retrieval error independently of the clinical finding. Never mark an unavailable image reviewed or treat an annotation as a final interpretation.
- Pilot measure. The imaging lead matches recipient acknowledgements to flagged reports in the findings log. Target a named recipient or active escalation for 100% of flagged reports and zero cross-subject attachments.

## Billing and revenue cycle · BILL

The billing team traces an item back to its authorisation and explains outstanding claims. Proposed screens separate tariff history, claim responses, disputes and adjustments.

- Priorities. Anchor charges to evidence, then reconcile payer receipts. Introduce appeals after the ledger can preserve prior balances.
- Boundary. Leave an uncertain transmission pending. Never translate a timeout into a denial or repeat a payment merely because the browser refreshed.
- Pilot measure. The finance lead reconciles unique accepted submissions against distinct claim IDs from the test payer ledger. Target one receipt per accepted claim with zero unsupported charge lines.

## Hospital operations · OPS

The operations manager needs a current view of capacity and unresolved incidents. Proposed screens show aggregate queues, resource pressure, incident ownership and stock trends.

- Priorities. Establish incident ownership. Add time-stamped capacity views. Restrict later inventory summaries to aggregate data.
- Boundary. Mark delayed feeds stale and display the last successful refresh. Never release encounter text into an operational dashboard or rank staff by speed.
- Pilot measure. The site lead counts unresolved incidents with an accepting owner divided by all unresolved incidents in the shift log. Target 100% with zero stale feeds displayed as current.

## IT and security administration · IT

The administrator provisions access, rehearses restoration and manages suppliers. Proposed screens include a role matrix, identity sync events, recovery evidence and a vendor register.

- Priorities. Apply revocation first. Rehearse recovery before vendor expansion.
- Boundary. Investigate stale identities before granting additional access. Never grant clinical signing rights through a support session or inspect clinical text for routine troubleshooting.
- Pilot measure. The access owner compares rejected post-revocation requests with all such requests in isolated identity tests. Target 100% with zero authorised users silently reassigned to another role.

## Governance, privacy and clinical safety · GOV

The oversight reviewer checks audit metadata, inspects benchmark limits and can suspend optional hints. A future safety board would own hazard disposition, disclosure and version approvals.

- Priorities. Protect the metadata boundary and manual path. Add review and dissent records. Reserve P2 for external evidence packs following independent assessment.
- Boundary. Investigate an integrity failure before relying on the log. Never infer correctness from a passing chain check or use governance privileges to sign a note.
- Pilot measure. The safety owner checks suppression of hints on fresh requests after suspension, using API responses and event order. Target 100% suppression with manual review available for every fixture.

## Research and education · RES

The investigator separates annotated development cases, held-out data and future participant observations. Proposed study screens include case assignment, independent annotation, adjudication and release review.

- Priorities. Reproduce the development baseline. Gate any secondary use. Add masked study assignments and withdrawals under approval.
- Boundary. Flag repeated examples before analysis. Never describe a scripted run as a participant, a source match as clinical accuracy or a teaching case as an independently validated record.
- Pilot measure. The methods lead compares reproducible output rows with the frozen manifest. Target 48 of 48 development rows present with zero reused development cases in any claimed held-out set.

## Public health and registries · PH

A reporting officer confirms purpose and destination before sending a minimum approved field set. Proposed views include disclosure review, receipt reconciliation and correction history.

- Priorities. Require purpose and recipient checks. Add external receipt handling before expanding registry coverage.
- Boundary. Keep rejected items open. Never transmit because a test fixture happens to carry a flag or infer acceptance from a transport response alone.
- Pilot measure. The reporting lead reconciles accepted, rejected and pending events against unique submitted IDs in the test outbox. Target 100% accounted for with zero unauthorised fields exported.

## Community frontline care · CHW

An assigned field worker needs a minimal visit list, offline notes, interpreter needs and a visible referral handoff. Proposed screens include expiring assignments and a conflict queue.

- Priorities. Limit local visibility first. Establish referral ownership. Add offline reconciliation only after revocation tests pass.
- Boundary. Preserve both versions on conflict for authorised reconciliation. Never allow an expired assignment to reveal a cached record or restore a withdrawn permission after reconnection.
- Pilot measure. The field lead counts retained, explicitly resolved updates divided by forced offline conflicts from a sync rehearsal. Target 100% with no post-expiry access and no silent overwrites.
