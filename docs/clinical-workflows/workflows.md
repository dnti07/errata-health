# Workflow rehearsals and failure checks

Use the four local roles and the supplied fictional records. Keep names, recordings, real reports and patient details out of the demonstration. A signature here locks a training record. Acknowledgement records a training action. Neither establishes identity, clinical review or delivery of care.

The first five rehearsals describe the Python application. Each one identifies a screen, a decision owner, an observable state change and a way to test failure. The catalogue IDs also point to planned extensions. Read the status of the individual requirement before claiming coverage.

## 1 · A request becomes a promise

DR-004 through DR-010, AI-005, AI-007, AI-010

Open C05, An accessible route, as the clinician. The first statement promises a wheelchair on arrival. In turn 3 the patient asks about a wheelchair for a long walk. In turn 4 the speaker offers to request one and qualifies its availability. The word match can help locate the request. The qualification changes what the reviewer can responsibly write.

1. With source assistance enabled, inspect turns 3 and 4 together. Compare the suggestion with the entire conversation. Identify who made the request and who could act on it.
2. Flag statement 1, save and reload. Check that the same statement retains the flag. Try to sign the incomplete review. The record must remain a draft.
3. Replace the promise with “A chair can be requested. Availability depends on the day.” Confirm the edit. Compare every remaining statement against its source and record a separate decision.
4. Read the conversation in the other direction. The patient needs a step-free route from the bus stop. Decide whether the ramp statement captures enough of that request. The omission check records a human judgement. The current editor cannot append a new standalone claim.
5. Save all decisions. Confirm every marked item and every edit, review omissions and accept responsibility before signing. If an important question remains, leave it flagged and stop.

Acceptance requires a locked summary containing the amended wording in position 1. A later save against the signed record must fail. The patient workspace must exclude the case until signing succeeds. The review lead records missed qualifications and false flags separately from review time.

## 2 · Two reviewers or a changed permission

PT-006, DR-009, GOV-002, SEC-001, ENG-002

Open the same unsigned draft in two clinician tabs. Save a decision in the first tab. Submit the old revision from the other. Expect a conflict and retain the first save. Reload and compare before entering any missing changes. Each save replaces the submitted decision set, so a client must include earlier decisions it intends to keep.

Source suggestions require both the patient setting and the governance switch. Save an edited and confirmed decision. Change an enabled setting so that assistance becomes unavailable. Reopen the draft as the clinician.

- The draft version advances. The saved edit remains and its confirmation clears.
- The manual view retains the conversation, offers no candidate links, marks all statements for confirmation and lists every turn for review.
- Turning on one switch while the other remains off must leave manual review in place. Re-enabling assistance also requires fresh confirmation when the effective state changes.

The access owner checks fresh responses and attempts a stale signature. An already displayed page can still show its old content until refreshed. These controls apply to the shared fictional workspace. Individual patient accounts, device revocation and separate recording permissions would require further work.

## 3 · A patient questions a signed line

PT-016, DR-011, GOV-001

Open the signed C05 summary as the patient. Select statement 1 and ask “Has a chair actually been reserved?” The request belongs to the case and the one-based statement position. Save its request ID. Attempt another question against that same line while the first is open. Only one open thread should remain.

The clinician reviews the original and answers the request, for example “The conversation records an offer to request a chair. It contains no reservation confirmation.” Reopen the patient view and compare the reply, statement text and signing time against the original snapshot.

Acceptance requires a visible, separately attributed action in the audit trail, an unchanged signed summary and refusal of a second reply to that request. A question about a draft or a nonexistent statement must fail. A reply alone cannot establish that an external booking changed.

## 4 · A report waits for a recipient

LAB-006, LAB-015, LAB-016, DR-016, PT-019, PT-020

Use the laboratory worklist and a fixture with a predetermined urgency flag. The application models administrative events only. It has no equipment connection, measurement logic, interpretation or escalation service.

| Action | Required observation |
|---|---|
| Attempt to skip from ordered to verified | Reject the request. Keep the event history unchanged. |
| Advance to received, then verified | Append each event once and increment the version each time. |
| Attempt an urgent release | Hold the report until a clinician acknowledges it. |
| Acknowledge in the clinician queue | Retain verified status. Add an acknowledgement event and advance the version. |
| Retry release from the earlier version | Reject the stale request. Refresh the laboratory view. |
| Release with the current version | Expose the fixture value, unit, reference and history to the patient. |

Check the patient response before release. Progress can be visible, but the value must be empty, the unit and reference blank, both flags false and the acknowledgement event absent. Check a second, routine fixture. Its verified record may advance directly to released. Repeating a release or acknowledgement must fail.

The reporting lead reconciles the history of each released urgent fixture against its earlier acknowledgement and counts unresolved holds separately. An unattended queue can remain pending indefinitely in this demonstration.

## 5 · Oversight after a disputed action

GOV-001, GOV-002, SEC-005, EVAL-001

Open governance after one signature, one correction and one result transition. Match role, action, target and time with the rehearsal log. Inspect the returned fields for leaked transcripts, edited claims, questions or replies. The screen presents recent activity, with a maximum of 160 events per workspace response. The chain check covers recorded integrity. It cannot establish that the original action was appropriate.

If assistance appears misleading, the governance reviewer can suspend it and verify the manual path in rehearsal 2. Keep the benchmark separate from the incident record. A score over the 48 development statements cannot settle a disputed decision.

## Proposed handoffs beyond the demonstration

[ASSUMPTION] These are acceptance scenarios for design review. The screens, assignments, deadlines and external systems below are future work. No live communication, payment, reporting or clinical action occurs.

### Registration, delegation and community referral

FD-001 through FD-003, PT-002, PT-003, CHW-001 through CHW-003

The registrar holds two similar profiles for reconciliation. After independent identity review, the patient permits a proxy to view one appointment. A field worker accepts a visit and queues an offline update. On reconnection the assignment has expired and a newer record exists. Block access, preserve both versions for authorised reconciliation and route the referral to a named recipient. Pass only if the proxy cannot open unrelated records and the referral retains an owner through the conflict.

### Team handoff, pharmacy and imaging

NR-003, RX-001 through RX-003, RAD-001 through RAD-003

The nursing task list should retain the sender until the next owner accepts. In the pharmacy queue, withdraw an order after a label is prepared. The stale issue action must remain blocked. In the imaging queue, pair an order with the wrong fictional study. Hold the association for independent review. A flagged finding stays open until the recipient acknowledges it or a designated reviewer accepts the escalation. Test each queue separately and reconcile every held item with a named owner.

### Quality exceptions and amended reports

LAB-007, LAB-012, LAB-017, LAB-019, LAB-020

An authorised reporting lead records an unresolved quality exception against a fictional accession. Keep the report on hold and preserve the reason. After a separately approved resolution, rehearse a correction to a previously released version. Retain both versions, the supersession link, distribution history and outstanding recipient receipts. The rehearsal fails if the old report silently changes or anyone awaiting a correction disappears from the queue.

### Payment, operations and registry export

BILL-001 through BILL-003, OPS-001 through OPS-003, PH-001 through PH-003

Simulate a missing payer receipt and an unavailable registry destination. Finance reconciles the original submission before any retry. The reporting officer checks purpose, fields and destination independently. Keep both pending states visible to their respective owners. The operations dashboard receives aggregate counts and a freshness indicator. Pass only if retries create no duplicate charge, the rejected export remains traceable and no encounter text reaches the dashboard.

### Access incident and study governance

IT-001 through IT-003, GOV-003, RES-001 through RES-003, CMP-002, EVAL-002

Revoke an expired reviewer assignment during a proposed blinded study. Deny further access, preserve prior decisions and allocate the unresolved task to an authorised replacement. An independent reviewer checks the access record and any resulting study deviation. Require recorded disposition before resuming the affected exercise. Keep development examples out of the unseen evaluation set and report missing assignments explicitly.
