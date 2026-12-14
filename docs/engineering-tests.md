# What was checked

[BRIEF] Release 0.2.0 was exercised on 14 December 2026 with Python 3.12, a fresh virtual environment, Node 24, a local Chromium executable and a temporary SQLite store. No human reviewers or real records were used. The numbers below count automated tests. The 28 accessibility scans are nested in one browser test.

| Suite | Passed | What a failure would mean |
|---|---|---|
| Python verification | 22 / 22 | C05, labels, cue distinctions, schedule balance, replay or development figures changed. |
| Storage and adapters | 6 / 6 | Migration, rollback, record locks, integrity detection or the synthetic document boundary failed. |
| API integration and recovery | 6 / 6 | A stale edit, signature, consent change, question, report handoff or restored session behaved incorrectly. |
| Access and request checks | 7 / 7 | Role restrictions, expiration, CSRF, input checks, passphrase rotation or throttling failed. |
| Frontend components | 11 / 11 | Signing, sensitive review, text visibility, consent or report rendering regressed. |
| Browser exercises | 7 / 7 | A complete workflow, keyboard route, viewport, accessibility check or offline round trip failed. |

[BRIEF] The combined count is 59. Reproduce the 48 Python and browser checks with `python -m scripts.check --browser` after building the client and installing the test dependencies. Run `npm test` in frontend for the remaining 11. Compare the committed API schema, the JSON and CSV catalogues and the benchmark snapshot with the Python check command. Run the token compiler with --check. The compact replay uses the service and case hashes in development.json. These checks do not establish clinical validity.

## Failure drills

[BRIEF] In concurrent editing, one writer succeeds and the stale writer must reload. With consent withdrawn in a second browser, an old signing attempt receives 409 and the refreshed draft loses its confirmations. A laboratory actor cannot skip a stage or publish the preset urgent example without clinician acknowledgement. A rollback test changes the ledger inside a disposable transaction, verifies failure detection and aborts it. The recovery test confirms that the copied store retains decisions and rejects stale sessions.

[BRIEF] A single local run of `python -m scripts.rehearse` used four in-process clients and 100 successful C05 reads. Median elapsed time was 8.48 ms and nearest-rank p95 was 39.06 ms. Competing writes to version one returned one success and three conflicts. TestClient omits real network transit and browser rendering. These numbers describe one machine and cannot establish service capacity or a live performance commitment.

## Browser observations

[BRIEF] Four viewport widths were checked at 320, 390, 768 and 1440 CSS pixels. Axe-core 4.11.1 scanned 14 interface states at two widths. The configured A and AA rule set reported zero violations. A keyboard test caught lost focus after closing a dialog and a repeat-selection check exposed a case navigation issue. Both fixes were retested. The no-install file was opened with networking disabled. Signing, questioning, replying, report acknowledgement, release and reset completed.

[UNVERIFIED] The checks cover a Chromium implementation. Safari, Firefox, assistive technology with human users, cultural and language review, a full WCAG audit, external penetration testing, Docker runtime and hosted CI remain outside the evidence. The study population has not been recruited. Typing unrelated data into free-text fields is possible. Use only fictional text.

## Traceability for the implemented rows

| Requirement | Reproduction path | Expected evidence |
|---|---|---|
| PT-016 | test_signed_summary_and_addendum | Preserve the signed line alongside its reply. |
| DR-004 | test_review_sign_request_addendum | Show turns 3 and 4 after a preliminary decision. |
| DR-005 | test_restore_drops_sessions_and_retains_decisions | Reload the saved flag after a local restore. |
| DR-010 | test_missing_and_unresolved_block_publication | Reject incomplete checks and unresolved flags. |
| LAB-015 | test_urgent_report_gate | Reject repeats, skips, stale versions and an unacknowledged handoff. |
| GOV-001 | test_signed_summary_and_addendum | Governance receives a valid chain status without body text. |
| GOV-002 | test_consent_and_governance_are_independent | A governance restriction survives a patient opt-in. |
| AI-005 | Verification tests and benchmark | Removing the label key leaves the ranker unchanged. |
| AI-007 | C05 regression and source comparison | Return both relevant lines, preserving the qualification. |
| AI-010 | Missing and conflicting source fixtures | Distinct cues for abstention. |
| EVAL-001 | scripts.check and development.json | Compare all denominators and the software fingerprint. |
| ENG-001 | Run service tests in isolation | No running API or browser is required for retrieval. |

## Gates for the next release

[ASSUMPTION] Expand the golden exercises with unseen paraphrases. Generate boundary cases over decimal separators, amount and unit tokens, polarity, side and dates. Verify that changing a sensitive token triggers review and never silently converts a value. Run dependency, static and secret scans. Inject worker failure, storage pressure, lost receipts, consent changes during inference and stale caches before opening an external integration.

The research, architecture, functional, local engineering and design gates pass only within the synthetic scope above. The delivery gate remains open for publishing under the requested identity and verifying hosted checks. Clinical, regulatory, live interoperability and participant-evidence gates remain closed.

