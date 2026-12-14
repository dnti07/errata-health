# Does a suggested line help a reader catch an error?

[ASSUMPTION] This is a prospective protocol. The release supplies development examples and a synthetic workspace. It contains no independent validation cohort, participant data or clinical outcome estimates. The proposed experiment tests the complete interface under a stated mix of good and misleading links. An initial study in English cannot support a multilingual deployment.

## An independent software test

[ASSUMPTION] Commission an independent group to author fictional encounters in matched specialty, language and length bands. Cover intact statements, changed facts, added details, lost conditions and omissions from the draft. Cross these with later corrections, conflicting speakers, double negatives, ambiguous dates, numerals, units, missing evidence and transcription noise. Create natural examples as well as deliberate traps. Keep the two distributions separate.

Group the encounter, template, paraphrases and translations before splitting. Quarantine the original twelve cases and their variants in development. Check exact and near duplicates. Freeze a tuning partition, an inaccessible test partition and a fresh replication set. A custodian records provenance, permissions, content digests, split seed and version. Any test-driven change consumes that test set.

Two clinicians fluent in each study language work independently, blind to model, rank, experimental arm and injected labels. They first mark facts that a draft should retain, then judge atomic claims. Record acceptable alternative evidence sets, every essential turn, support, contradiction, insufficient evidence or unresolved ambiguity. Grade consequences as stylistic, material or potentially serious under a prespecified rubric. A third clinician resolves disagreements with a reason. Retain both originals and the adjudication. Never force an ambiguous claim into the supported class.

[STUDY: McHugh, 2012] Use [Cohen's kappa](https://pubmed.ncbi.nlm.nih.gov/23092060/) for the original categorical judgments. Also report raw agreement, prevalence, the full disagreement table, weighted agreement on severity and turn-set F1. Inspect every disagreement involving a serious error. Revise the rubric on training cases before test access.

### Compare like with like

[ASSUMPTION] Compare overlap, TF–IDF cosine, BM25, dense retrieval and a sparse plus dense ranker with a separate verifier. Hold segmentation, candidate pool and displayed word budget constant. Include a random control, a context-only baseline and an ablation without the verifier. Keep thresholds, model versions and prompts frozen. Label any unavailable system unevaluated. Never interpret similarity as a probability of correctness.

| Question | Denominator | Report |
|---|---|---|
| Is useful evidence prominent? | Claims with a reference set | Top-1 hit, precision and recall at 1, 3 and 5, complete-set recall |
| Is the verdict right? | All scorable claims, then answered claims | Accuracy, class confusion, macro F1 and serious false support |
| Does silence help? | All claims, then abstentions | Coverage, error versus coverage, fraction of abstentions justified by insufficient evidence |
| What disappeared? | Required transcript facts and omission alerts | Missed facts by severity, alert precision and recall |
| Is confidence warranted? | Claims with an actual probability | Brier score, reliability plot, calibration error in fixed bins |

Count complete retrieval only when every turn of at least one acceptable set is present. Score absent-source claims separately. Report numerator, denominator and paired 95% intervals from 5,000 bootstrap samples of encounter families, preserving variants. Publish language, specialty, severity, length, latency and failure slices. Flag sparse cells. Archive dataset digest, code revision, environment lock, model identifiers, configuration, seed and reproduction command with every table. Publish null comparisons and failed runs.

## Crossover study with readers

[ASSUMPTION] Obtain ethics clearance and informed consent before recruitment. Use fictional records exclusively. Explain that some suggestions can be deliberately misleading, allow withdrawal and debrief with worked examples. Compensation is independent of speed and accuracy. Supervisors receive no individual scores. Lay participants judge consistency with the text. No participant decides care.

Randomise separately within physician, nurse, trainee and lay strata to ABBA or BAAB. A shows the whole searchable transcript. B adds suggested sources. Both offer identical decisions, omission checks, high-risk confirmations and navigation. Give neutral practice first. Each participant sees four blocks of six new notes with breaks. Rotate matched note lists independently of sequence so every note appears in both arms across readers. Nobody sees the same encounter twice.

Balance intact claims, seeded flaws and severity. Include unsupported assertions, dropped conditions and missing material. Within each linked block randomly replace one otherwise valid retrieval for a flawed claim with a plausible distractor. Rotate the target across readers so the identical claim also appears with its ordinary link and without hints. Log assignment, display, opening, first decision, final correction and confidence separately. Plant errors only in the consented simulation.

Readers cannot be blinded to the interface. Conceal reference labels, sequence allocation until assignment and the specific traps. Have independent assessors score redacted edits and omission reports blind to arm. Mask arm names for the analyst until the analysis script is locked.

### Two requirements for success

[STUDY: Stanislaw and Todorov, 1999] Apply [signal detection theory](https://doi.org/10.3758/BF03207704). A hit is a correctly identified flawed statement. A false alarm is a substantive challenge to a supported statement. Cosmetic rewrites count separately. Calculate sensitivity d′ = z(hit rate) − z(false alarm rate) and response criterion c = −0.5 × [z(hit rate) + z(false alarm rate)]. Here z is the inverse standard normal distribution. [STUDY: Hautus, 1995] For descriptive reader-level rates apply the [half-count correction](https://doi.org/10.3758/BF03203619) to every cell before division.

[ASSUMPTION] Start timing when the full note is ready and end at submission. Divide active seconds by assigned statements, including unresolved rows. Log pauses, hidden tabs, interruptions and abandoned notes. Publish elapsed time alongside active time. Never discard slow reviews because they are inconvenient.

Declare a joint positive result only if the lower 95% confidence limit for linked minus unlinked d′ exceeds −0.20 and the upper 95% limit for the geometric mean time ratio is below 1.00. Both tests must pass. The proposed margin permits some loss of discrimination. Clinical and patient representatives must justify or tighten it before registration. Show a zero-loss sensitivity analysis. An excess of serious misses triggers independent review regardless of the average result.

### Planning calculation

[ASSUMPTION] For a paired normal approximation use one-sided alpha 0.025 and 95% power per component. Requiring both gives at least 90% joint power under these assumptions by the union bound. For each component round up [(1.960 + 1.645) × paired SD / distance to boundary] squared.

| Component | Planning input | Completed readers |
|---|---|---:|
| Discrimination | True difference 0, SD 0.60, margin 0.20 | 117 |
| Log time | True ratio 0.90, SD 0.32, gap 0.10536 | 120 |
| Slower benefit scenario | True ratio 0.95, SD 0.32, gap 0.05129 | 506 |

Plan 144 enrolments, 36 per stratum, allowing 15% loss in the base case. This sizes the pooled comparison only. Before locking recruitment, simulate crossed readers and notes using variance, completion and error prevalence from a separate feasibility cohort. Increase recruitment or label the work exploratory if resources fall short. Size any clinician-only claim separately.

### Analysis and safeguards

[ASSUMPTION] Fit a probit mixed model of challenging a claim with true flaw, arm and their interaction. The interaction estimates the change in discrimination. Model logged seconds per assigned statement separately. Include crossed random intercepts for reader and note, reader-specific arm slopes when estimable, and period, sequence, stratum and case mix. Prespecify equal stratum weights. Report interval estimates by role and test first-period-only and carryover sensitivity.

Measure misses, false flags, omissions and serious errors separately. Compare acceptance of flawed claims across assigned distractor, ordinary link and no link. Report the subset who opened a link descriptively because opening is self-selected. Measure confidence against correctness, including confident errors. Record experience, language proficiency, fatigue, time pressure and block workload using [NASA-TLX](https://www.nasa.gov/human-systems-integration-division/nasa-task-load-index-tlx/) [STANDARD]. Adjust planned secondary comparisons with Holm's procedure. Label further interactions exploratory.

Analyse as assigned with prespecified missing-data models. Repeat per protocol, with unresolved items scored adversely, and with elapsed time. Publish attrition by period and reason. Release fictional stimuli after retirement, code and privacy-reviewed aggregates. Participant records require a separate approved sharing basis.

## What would permit a clinical study?

[ASSUMPTION] Each transition requires written clinical, patient, privacy, security and institutional approval, tested fallback and locally agreed harm limits by language and access needs. Unresolved serious incidents or insufficient evidence in a proposed population block expansion.

| Stage | Evidence required to proceed | Pause or reverse |
|---|---|---|
| Silent, drafts invisible | Independent audit meets frozen accuracy and omission bounds | Any unexpected exposure or wrong-record linkage |
| Shadow, parallel comparison | Blinded reconciliation meets joint gates with no unresolved serious misses | Care influenced by a shadow draft or material subgroup harm |
| Limited, every note reviewed | Audited sign-off, callback ownership and fallback drills pass | Bypassed review, missed critical handoff or consent failure |
| Monitored expansion | Repeated site audits and drift checks remain within bounds | Drift, inequitable performance or a new serious event |

Disable assistance, preserve evidence, assign affected records to the clinical owner and revert to the approved manual process. Require independent clearance before restart. Repeat evaluation after a material model, language, workflow or population change. [STANDARD] Use [SPIRIT-AI](https://www.bmj.com/content/370/bmj.m3210) when planning a relevant trial and [DECIDE-AI](https://www.nature.com/articles/s41591-022-01772-9) to report early clinical evaluation. Neither grants deployment approval.

## Product measurement register

[ASSUMPTION] These proposed measures implement oversight for EVAL-001 through EVAL-007 and later service evaluation. Owners review monthly cohorts against an eight-week matched baseline. Arrows indicate a desired direction. A flat target means investigate departures in either direction. Approve meaningful margins with the site before collection. Report counts, missingness and intervals. Hold a gain if its guardrail worsens. Review safety events immediately. Never rank individual clinicians.

### Patient experience

| Measure and denominator | Source | Target and guardrail | Owner |
|---|---|---|---|
| Correct next action / teach-backs attempted | Scored interviews | ↑ with stable participation | Education lead |
| Median minutes from opening to correct explanation | Usability study | ↓ without more failures | UX lead |
| Result questions / 100 released reports | Inbox and release log | Flat, monitor access barriers | Care coordinator |
| Unattended / scheduled visits excluding cancellations | Scheduler | ↓ without more cancellations | Clinic manager |
| Self-reported completed / agreed actions due | Consented follow-up | ↑ with stable response | Nursing lead |
| Accepted corrections / resolved requests | Addenda register | Flat, audit denials and delays | Records lead |
| Positive experience responses / answered items | Patient experience survey | ↑ with language coverage | Patient council |

### Clinical work

| Measure and denominator | Source | Target and guardrail | Owner |
|---|---|---|---|
| Median active minutes / signed note | Editor log | ↓ with preserved accuracy | Informatics lead |
| Median after-hours minutes / shift | Roster and editor | ↓ without unsigned backlog | Service lead |
| Edited and flagged claims / reviewed claims, separately | Decision log | Flat, inspect missed flaws | Audit lead |
| Detected / planted flaws in simulations | Study labels | ↑ with stable false alarms | Study lead |
| Material-error-free / audited signed notes | Blinded sample | ↑ with stable sample mix | Safety lead |
| Mean exhaustion score / anonymous respondent | Voluntary pulse survey | ↓ with stable response | Wellbeing lead |

### Reporting laboratory

| Measure and denominator | Source | Target and guardrail | Owner |
|---|---|---|---|
| Pre-analysis incidents / 1,000 accessions | Incident log and LIS | ↓ with stable reporting | Quality lead |
| Rejections / receipts and recollects / orders | LIS | ↓ with no unsafe acceptances | Lab manager |
| Receipt-to-verification minutes, p50 and p95 | LIS events | ↓ without more amendments | Lab manager |
| Verification to confirmed critical contact, p95 | Call register | ↓, review every overdue case | Duty lead |
| Amended / released reports | Version register | Flat, inspect delayed corrections | Signatory |
| Failed / recorded quality checks | Quality register | ↓ with stable check coverage | Quality lead |

### Service and governance

| Measure and denominator | Source | Target and guardrail | Owner |
|---|---|---|---|
| Unacknowledged / eligible reports at days 7 and 30 | Receipt ledger | ↓, urgent events tracked immediately | Clinical owner |
| Safety incidents / 1,000 encounters | Incident review | ↓ with stable reporting | Safety chair |
| AI near-misses / 1,000 assisted notes | Event review | Flat, audit underreporting | Model lead |
| Unavailable minutes / scheduled minutes | Independent probes | ↓ with successful fallback | Service engineer |
| Tickets / 100 active users | Help desk | ↓ with stable satisfaction | Support lead |
| Largest group gap in teach-back or serious misses, percentage points | Consented audits | ↓ without worsening any group | Equity lead |

Include never-completed tasks in a separate failure denominator. A short time among finishers can otherwise hide exclusions. Suppress identifiable small cells and report inadequate precision openly. A seven-day dashboard check never authorises postponing a time-sensitive follow-up.
