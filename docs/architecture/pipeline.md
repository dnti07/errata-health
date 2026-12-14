# From an utterance to a decision

[BRIEF] ScriptedSource reads twelve written scenarios and passes four exercises to the workspace. Reference answers are discarded before storage. Each note has a fixed sequence of speaker turns and claims. Only its decisions and publication state change. The matched lines are computed when a reviewer requests a note. The clinician always has the original exchange.

## Pipeline and failure contract

[ASSUMPTION] Each external stage must fail explicitly. Refusing microphone permission, losing a connection or lacking a supported language should leave a usable manual path. The current application asks for no microphone permission and accepts no uploads.

| Stage | Current operation | Next boundary and failure response |
|---|---|---|
| 01 · Capture | No recording | Check purpose and each participant's permission. Bind a session ID to the encounter, encrypt chunks, detect gaps and stop on withdrawal. |
| 02 · Recognition | Fixed English text | A regional speech adapter returns language spans, alternatives and timing. Route unsupported mixes and uncertain words to a reviewer. |
| 03 · Diarisation | Fixed patient and clinic labels | Represent overlapping speakers and unknown roles. Have a reviewer assign uncertain spans. Retain original and corrected versions. |
| 04 · Turn identity | Note ID plus one-based line | Persist capture ID, stable turn ID, audio interval and revision. Re-anchor edited turns and invalidate their dependants. |
| 05 · Draft | Scripted statements | Require a schema with section, text, polarity, subject, time, provenance candidates and run ID. Reject unknown references and free-form actions. |
| 06 · Segmentation | Four authored statements | Split independently checkable assertions but carry the speaker, uncertainty, conditional scope and statement offsets into every fragment. |
| 07 · Candidates | Overlap, TF-IDF, BM25 | Add a versioned local embedding index. Retrieve only within an authorised visit. Test paraphrases and language mixes on held-out encounters. |
| 08 · Ranking | Best line plus contextual cues | Fuse sparse and dense rankings by reciprocal ranks, rerank a bounded set with a cross-encoder and preserve counterevidence. Compare at equal reading budgets. |
| 09 · Relation | Transparent textual cues | Judge the claim against linked sets and the full exchange independently. Preserve an earlier assertion beside any later correction. |
| 10 · Calibration | No probabilities shown | Fit temperature or isotonic calibration on a separate split. Withhold scores outside evaluated language, site and specialty bands. |
| 11 · Classification | Eight tentative states | Retain raw output, abstention reason and conflicting spans. Route uncertainty to a reader even if one line appears verbatim. |
| 12 · Review | Keep, flag, edit and save | Capture decision before revealing sensitive hints. Evaluate the interface against transcript-only and intentionally wrong links. |
| 13 · Coverage | Candidate omissions | Extract a reverse list of required facts. Have separate reviewers score required detail, salience and consequence, then adjudicate. |
| 14 · Confirmation | Sensitive and edited statements | Add named actor, trusted clock and authorised professional credential. Reconfirm after source, subject or model changes. |
| 15 · Audit | Revision snapshots and event chain | Commit the reviewer, source IDs, text digest, model and prompt versions, run settings and decision to a separately secured journal. |
| 16 · Monitoring | Local replay and manual switch | Compare errors across versions, regions and user groups. Pause the affected cohort immediately on a serious missed qualification. |

## How to read a cue

| State | Interpretation | Reviewer action |
|---|---|---|
| Supported | A narrow textual test matched | Check speaker, exceptions and later turns. |
| Contradicted | A statement appears to reverse the source | Inspect negation and scope before correcting. |
| Changed fact | A shared topic has incompatible details | Compare the original quantities, time, unit and side. |
| Added detail | Part of the statement has no clear grounding | Locate evidence for each clause or remove the addition. |
| Dropped condition | A qualification may have disappeared | Restore the limitation in the same assertion. |
| Missing source | Retrieval found no suitable line | Search the exchange manually and leave unresolved claims flagged. |
| Conflicting evidence | Several interpretations compete | Read earlier claims and subsequent corrections together. |
| Ambiguous | The rules cannot justify a category | Withhold judgement and request clarification where necessary. |

[BRIEF] In C05 the request at line 3 and the qualification at line 4 must stay together. The interface also shows neighbouring context. The vocabulary above is a review aid. A reviewer can make an incorrect decision and still satisfy the software's procedural gates.

## Model and safety record

[BRIEF] The matcher is a deterministic English research baseline. Its lexicon covers common conditions, polarity, dates, quantities, frequencies, routes, medicines, pregnancy, allergies, consent and side. Unseen wording, scope, shorthand, translated text and speaker errors can evade a cue. All edits require confirmation even if the draft contained no sensitive cue. Omission prompts have no independent severity labels.

[ASSUMPTION] For a supervised extension, classify each omitted problem, medicine, allergy, warning, plan or patient concern as major if it might alter action or follow-up, otherwise minor. Obtain review of the rubric before collection. Keep a separate unresolved class. Show major omissions first, retain the rest and record who decided to include or exclude each one.

[ASSUMPTION] Never place experimental errors into a care record. An approved simulation could randomise one misleading link per eight eligible linked statements, disclose the possibility in advance, debrief and report privately. Review the rate for power and realism. Double-read an initial 10% blinded stratified sample plus every reported serious discrepancy. A serious false assurance triggers suspension pending review. Freeze the evaluated version, record rollback owner and repeat the same challenge suite after changes.

[ASSUMPTION] Treat transcript instructions as quoted input. The candidate generator receives no tool or write permissions. Test deceptive speaker labels, requests to ignore earlier text, unsafe markup, encoded instructions, unexpected language and missing timestamps. Discard invalid output. Keep inference within the approved region, prohibit unapproved training and delete audio at signature by default subject to approved retention and legal holds.

