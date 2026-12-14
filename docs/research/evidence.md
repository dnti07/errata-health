# Evidence and limits of inference

A question about time becomes a question about evidence when the draft is wrong. Who has to notice, what do they see, and can they change the record before anyone acts on it? This register distinguishes the author's review, software results and external studies. Linked titles identify primary sources and reviews. The external checks form a targeted reading list, not a new systematic review.

## From a narrative review to a testable question

[PAPER] Mohammad Hammad Faridi's 2026 [JMIR preprint](https://doi.org/10.2196/preprints.105340) reports a thematic synthesis of 18 selected studies. It asks about uses, benefits, barriers and the conditions for responsible adoption across clinical support, documentation, patient engagement, access and governance. Sections 3.2, 4.1 and 4.2 describe verification as work that can persist after drafting gets faster. The author discusses heterogeneity, selected evidence, publication bias and limited external validation. No pooled causal effect follows from this synthesis. The manuscript is unpublished and has not been peer reviewed. The [Zenodo record](https://doi.org/10.5281/zenodo.20707263) gives a public reference for the related work. The restricted manuscript remains outside the distribution.

[BRIEF] The original Errata exercise asks one reader to check four fictional notes, two with a suggested line and two without. Its software benchmark ranks six turns for each of 48 statements across twelve scripted conversations. The table counts first choices matching one annotated line. The last three rows divide the flawed subset.

| Statement group | TF–IDF | Word overlap |
|---|---:|---:|
| All statements | 43/48 | 42/48 |
| Supported | 30/30 | 30/30 |
| Flawed | 13/18 | 12/18 |
| Changed fact | 6/6 | 6/6 |
| Added detail | 4/6 | 3/6 |
| Dropped condition | 3/6 | 3/6 |

[BRIEF] In C05 the patient asks about a wheelchair in turn 3. The clinic makes availability conditional in turn 4. The draft guarantees one. Matching the request can draw attention away from the qualifying reply. Five missed first links all occurred on flawed claims. One extra correct match over overlap on these development examples cannot establish superiority or a human benefit. No participant observations enter these counts.

[ASSUMPTION] Compare a single link with a small set of turns and record the additional words shown. Evaluate the same number of randomly selected turns as a control. A longer excerpt has more chances to contain the reference even if ranking has not improved.

## What counts as an error

[STUDY: Asgari et al., 2025] The [CREOLA study](https://doi.org/10.1038/s41746-025-01670-7) used 450 transcript and note pairs. Hallucinations affected 191 of 12,999 generated note sentences (1.47%). Omissions affected 1,712 of 49,590 transcript sentences (3.45%). The denominators run in opposite directions. Reviewers classified 84 hallucinations and 286 omissions as major. Keep both review directions and distinguish consequence from frequency.

[STUDY: Williams et al., 2025] The [original ED study](https://doi.org/10.1371/journal.pdig.0000899) resolves the secondhand figures in the initial brief. In 100 sampled adult emergency visits at one US centre, 42% of GPT-4 summaries contained hallucinated content and 47% omitted relevant content. A summary could contain both. These are proportions of entire summaries with a problem, so comparing them directly with sentence percentages would mislead.

## What changed for clinicians

[STUDY: Lukac et al., 2025] A [three-arm trial](https://pubmed.ncbi.nlm.nih.gov/41497288/) randomised 238 outpatient physicians in 14 specialties. Compared with usual care, time in notes changed by −9.5% with Nabla (95% CI −17.2% to −1.8%) and −1.7% with DAX (−9.4% to +5.9%). Use covered 29.5% and 33.5% of visits within those arms, respectively. Physicians reported occasional consequential inaccuracies. Preserve assignment, actual use and accuracy as separate measures.

[STUDY: Afshar et al., 2025] In a [stepped-wedge trial](https://pubmed.ncbi.nlm.nih.gov/41625485/), 66 practitioners authored 71,487 notes. Exhaustion and disengagement declined by 0.44 points and time on notes fell by 0.36 hours per day. The authors reported no significant improvement in professional fulfilment. Removing extreme values changed the after-hours result. Report outlier sensitivity alongside any time gain.

[STUDY: Olson et al., 2025] In a [30-day quality improvement study](https://pubmed.ncbi.nlm.nih.gov/41037268/), 263 of 451 enrolled clinicians entered the analysis. Reported burnout fell from 51.9% to 38.8%. Participation, completion and other changes over time could influence this uncontrolled comparison. It cannot predict the effect of Errata.

### Reviews answer different questions

[STUDY: Hassan et al., 2025] An [11-study review](https://pubmed.ncbi.nlm.nih.gov/40306686/) described variable uptake and performance. Nine of ten studies measuring efficiency reported improvement on at least one metric. The [corrigendum](https://pubmed.ncbi.nlm.nih.gov/41688086/) belongs with the original record.

[STUDY: Kanaparthy et al., 2025] A [rapid review](https://ai.jmir.org/2025/1/e76743) included six studies and called for broader evaluation. A [2026 correction](https://ai.jmir.org/2026/1/e93250) adds a funding acknowledgement. [STUDY: Sasseville et al., 2025] An [eight-study review](https://doi.org/10.3390/healthcare13121447) found mixed evidence on burnout. [STUDY: Alboksmaty et al., 2025] Among nine studies in a [voice-to-text review](https://pubmed.ncbi.nlm.nih.gov/40694861/), six addressed safety and three raised concerns. Avoid adding these study counts together because the reviews may overlap.

## When a link persuades

[STUDY: Wu et al., 2025] [SourceCheckup](https://pubmed.ncbi.nlm.nih.gov/40240349/) examined medical answers from seven models. Depending on the model, 50% to 90% of answers lacked full citation support. The approximately 30% figure refers to individual statements from GPT-4o with Web Search. The tasks involved medical questions and references, a different setting from matching claims to conversation turns.

[STUDY: Bansal et al., 2021] In [three decision tasks](https://aiweb.cs.washington.edu/ai/pubs/bansal-chi21.pdf), explanations increased acceptance of AI suggestions even when wrong. [STUDY: Goddard et al., 2012] A [74-study review](https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751/) included a smaller decision-support meta-analysis with risk ratio 1.26 (95% CI 1.11–1.44) for incorrect decisions under erroneous advice. This is a relative comparison in particular tasks. It supplies no expected absolute effect for this product.

[ASSUMPTION] Show the exchange in context, distinguish a proposed source from a human decision and preserve the option to decline a suggestion. An experiment should measure acceptance when a plausible link is wrong.

## Results, responsibility and comprehension

[STUDY: Singh et al., 2014] A [synthesis of three US outpatient studies](https://pubmed.ncbi.nlm.nih.gov/24742777/) estimated annual diagnostic errors affecting 5.08% of US adults. This historical extrapolation cannot estimate a local clinic's baseline or the preventable share.

[STUDY: Carraro and Plebani, 2007] A [single urgent laboratory audit](https://pubmed.ncbi.nlm.nih.gov/17525103/) confirmed 160 errors among 51,746 analyses. Of those errors, 61.9% arose before analysis, 15% during it and 23.1% afterward. The distribution concerns confirmed errors, not the probability that an individual result is wrong. It motivates measuring the handoffs separately.

[STUDY: Steitz et al., 2023] A [portal survey](https://doi.org/10.1001/jamanetworkopen.2023.3572) received 8,139 replies from 43,380 invitations. Among 7,859 who answered the preference question, 95.7% preferred immediate access. Among 2,453 with nonnormal results, the figure was 95.3%. The survey also found more worry with abnormal results. Respondents cannot represent everyone who lacks portal access.

[STUDY: NCI HINTS 7, 2024 data] [Brief 61](https://hints.cancer.gov/docs/Briefs/HINTS_Brief_61.pdf) reports that 52% of US adults viewed results before discussion. The 58% figure applies to people reporting tests in the prior year. Among those viewing results before hearing from a provider, 66% rated their understanding well or very well. Self-rated understanding and demonstrated comprehension need separate measures.

[ASSUMPTION] Ask a reader to describe the next action in their own words. Track whether the responsible team receives and acknowledges the result independently of whether the patient opens it. A qualified local team and counsel must review release rules, sensitive exceptions, time limits and escalation. No foreign survey sets local policy.
