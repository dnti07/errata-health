# What a source link can and cannot establish

[BRIEF] In case C05 the draft promises a wheelchair on arrival. Turn 3 explains why a chair would help. Only the reply in turn 4 says that availability depends on the day. The first TF-IDF link stops at turn 3. The context rule shows both lines and raises “Dropped condition”. A reviewer can now decide what the note should say. The service cannot check whether a wheelchair will actually be there.

## A transparent baseline

[BRIEF] The input is a scripted conversation and a draft already split into individual statements. The service receives the text of each statement and turn. Case titles, reference lines, labels and explanations stay outside the ranking and cue rules. Tests strip the answer key and then replace it with invalid values to check for leakage.

[BRIEF] Three rankers use the same lowercase English words and digits after removing common terms. Word overlap counts distinct shared terms. TF-IDF compares length-normalized weighted vectors, estimating term rarity inside each conversation. BM25 uses local term counts and turn lengths with k1 of 1.2 and b of 0.75. Earlier turns break ties. A zero score produces no link. No score is a probability of correctness.

[BRIEF] Context retrieval starts with the best TF-IDF line. It adds up to two turns containing related corrections, incompatible values, conditions or negations. A qualifying reply may say “it” without repeating the question. Links appear in transcript order. A separate pass starts from each source turn and identifies weak topic coverage or missing cues. Reviewers still need to read the whole conversation. The omission list can include irrelevant details and miss consequential ones.

## Development results

[BRIEF] A local replay on the 12 original synthetic cases compared each method against one annotated turn per statement. A hit means the selected lines include that turn. The denominator is 48 statements in every row. The third column counts all lines offered across the 48 statements. The final column gives the central 95% bootstrap range for the hit rate.

| Method | Hits | Lines | Range |
|---|---:|---:|---:|
| Word overlap | 42 | 48 | 77.1–95.8% |
| TF-IDF | 43 | 48 | 83.3–95.8% |
| BM25 | 43 | 48 | 83.3–95.8% |
| Up to two positive TF-IDF links | 46 | 73 | 89.6–100% |
| TF-IDF with context | 46 | 52 | 89.6–100% |

[BRIEF] The two methods with 46 hits miss different examples. The two-link baseline misses C05 statement 1 and C07 statement 2. Context misses C04 statement 4 and C09 statement 4. On the 18 flawed statements, the first TF-IDF link agrees with the key 13 times. A useful second line may be absent from the single-line key. Counting links measures how much text the system offers, while reader effort and time require a separate experiment.

[BRIEF] The benchmark resamples whole conversations with replacement 2,000 times using seed 105340. Each method sees the same draws. TF-IDF has one extra hit over word overlap, with a paired bootstrap range from zero to 6.25 percentage points. These scripts informed the rules. The ranges describe sensitivity to this small set of cases and cannot establish a performance advantage on unseen records.

## Cues, abstention and failure modes

[BRIEF] Conflicting turns, missing sources and ambiguous paraphrases trigger abstention. A literal match or a matching clause before “and” can suggest support. Disjoint values and differing negation can suggest a changed or contradicted fact. Other checks look for disappearing conditions and many new topic words. Priority cues cover numbers, units, dates, frequency, medicine, route, side, pregnancy, allergy, consent and negation. A priority cue calls for attention even when the text matches exactly.

[BRIEF] For comparison with the key, “Supported” maps to keep, “Changed fact” and “Contradicted” map to conflict, “Added detail” maps to added and “Dropped condition” maps to lost. The rules issued a tentative category on 19 of 48 statements. Of those 19, 16 matched the key and three raised unwarranted issue cues. The remaining 29 abstentions included three flawed statements. Only one statement received a support cue. An apparent lack of false assurances in such a small sample says little about safety.

[BRIEF] In C04 statement 3 the plan to call before leaving is accurate. The words “in case” explain why the team will call. The rule mistakes this for a condition on the call. Other failure modes include mixed speakers, ambiguous dates, corrections about a different subject, negation with limited scope and paraphrases that share no terms. No independent labels exist for omissions or appropriate abstention. The benchmark leaves both corresponding metrics undefined.

## Reproduction and independent review

[BRIEF] Run `python -m services.verification benchmark` from the repository root. The reference output lives in `services/verification/benchmarks/development.json`. It records SHA-256 hashes of the parsed cases and service code alongside the settings. Use `python -m services.verification rows` to audit individual predictions, and `python -m unittest discover -s services/verification/tests` for regressions. The benchmark, rows and packet commands accept `--cases` followed by a separate synthetic bank in the supplied text format.

[BRIEF] The command `python -m services.verification packet` emits shuffled items without labels or predictions. Give two independent reviewers separate copies. Ask each to supply a categorical label and the most informative one-based line number. Run `python -m services.verification agreement a.json b.json` to compare the completed copies. The output separates raw category agreement, unweighted Cohen’s kappa and turn agreement. It lists disputed items for adjudication. Uniform identical ratings leave kappa undefined.

[BRIEF] The original timed exercise uses 144 schedules. Each schedule gives two plain and two linked notes with matched error profiles. Use `python -m services.verification schedules` to inspect assignments and `python -m services.verification replay run.json` to rescore an original export. The replay reports misses, false flags, sensitivity, precision, d-prime and response criterion by condition. A half-count correction keeps the normal quantiles finite. Mean time per statement divides the observed mean note duration by four. No participant outcomes were collected for these results.

## Proposed extension to spoken encounters

[ASSUMPTION] With consent, a multilingual recognizer would assign each turn a stable identifier, speaker, timestamp range, locale and transcript version. A corrected turn would keep its identity and gain a version. Every claim that cites an earlier version would reopen for review. Unclear speakers or dates would stay unresolved until a reviewer checks them.

[ASSUMPTION] A draft generator would emit structured statements with proposed source identifiers. A validator would reject unknown identifiers, separate compound statements into individual claims and preserve the original wording, subject, timing, negation and conditions. Retrieval would search the whole transcript independently of the generator’s citations. In C05 a useful evidence set would tag turn 3 as the request and turn 4 as the reply and qualification. Any later correction would appear with its own timestamp and source.

[ASSUMPTION] The Retriever interface permits a local dense ranker. A hybrid ranker could merge dense and lexical candidates, rerank claim and turn pairs with a cross-encoder and retain nearby qualifications or later contradictions. A separate verifier would check whether the combined evidence entails, contradicts or leaves the claim unsupported. A careful interface would distinguish a failed search from a successful search with insufficient evidence. Both would require human review. Confidence would remain hidden until held-out calibration supported its use for the language and task.

[ASSUMPTION] A second reviewer would mark source facts that the note should cover, including problems, medicines, allergies, urgent concerns, plans and the patient’s own priorities. Compare these against the draft and classify each omission as major if it could change a decision or follow-up, minor if it has no likely effect on either, or unresolved if the reviewers disagree. Record why. The current lexical coverage pass cannot grade this severity.

## A stronger next experiment

[ASSUMPTION] Freeze the rules before opening a separate test bank. Have independent reviewers mark all necessary evidence spans, omissions, genuinely uncertain items and acceptable alternative readings. Include multi-turn corrections, noisy input and cases without a valid source. Compare retrieval at a fixed line budget, then measure the burden of extra lines and wrong cues in a separate randomized reader study. Track false reassurance and missed issues as well as speed.

[BRIEF] The released demonstration uses written fictional material. It has no audio input, automatic note generator, dense model or clinical decision function. The original timed exercise in study/Errata-Study.html uses the single TF-IDF hint and preserves the original scoring key.
