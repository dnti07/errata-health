# The Gilded Heart

## Design intent and scope

[BRIEF] A gold anatomical heart on oxblood silk introduces the study. Give it one uninterrupted field on the landing screen. Keep the image out of the workspace. In the Review Desk, the most prominent thing on screen should be the sentence being checked.

[ASSUMPTION] The following inventory and screen specifications describe the intended product. **Demo** identifies a task represented in the synthetic application. **Plan** identifies proposed work. Sample copy illustrates the intended voice. The separate HTML prototype illustrates the two principal views. Neither the prototype nor this specification establishes clinical usefulness or accessibility conformance.

[ASSUMPTION] Keep status, authorship and evidence independent. A result may be critical and verified. A signed statement can have an open correction. A suggested source can contradict the draft. Show all applicable labels together. Reserve “Clinician signed” for a recorded signature. Never infer verification from a match score or a green badge.

## Three workspaces

| Setting | Reading rhythm | Row and target | Maximum line |
| --- | --- | --- | --- |
| Patient Atelier | 18 px, 1.65 leading, 24 px gaps | 64 px, 48 px | 60 characters |
| Clinician Cabinet | 15 px, 1.5 leading, 16 px gaps | 48 px, 44 px | 68 characters |
| Laboratory Bench | 16 px, 1.55 leading, 16 px gaps | 64 px, 56 px | 62 characters |

[ASSUMPTION] These are minimum row and square target sizes at the default font size. Let rows grow. On the Atelier, cream paper, a short signed summary and one question at a time take priority. In the Cabinet, place evidence and editable text beside one another. Offer light and dark themes. At the Bench, give the identifier and stage equal prominence, preserve units at all widths and avoid controls that require hovering. Test the proposed larger targets with gloves and glare before adoption.

[ASSUMPTION] Use an 8 px grid with a 4 px half step for icon alignment. Section margins progress through 16, 24, 32, 40, 48, 64, 80 and 96 px. At 320 CSS px, keep a single column and 16 px gutters. At tablet width, stack evidence above the draft. On wide screens allocate roughly two fifths to evidence. Keep save and sign controls after the draft in reading order. Preserve the selected statement when closing an evidence overlay.

[ASSUMPTION] The type scale in rem, with unitless leading, is 0.8125/1.5 for captions, 0.9375/1.5 for compact text, 1/1.55 for body, 1.125/1.65 for reading, 1.375/1.35 for subheads, 2/1.2 for titles and 3.5/1.06 for display. Limit Bodoni Moda or Georgia to short display titles. Use DM Sans or Arial for controls and tabular numbers, Georgia for long summaries. Preserve the browser’s base font size. Use 240 ms ease-out for state changes and 300 ms for section changes. Remove motion under reduced motion and for all critical alerts.

## Colour and state

[BRIEF] Oxblood #1B060A and wine #4F0E1B establish identity. Ruby #721C2B marks a primary action or focus. Use gold #E1BD81 only on dark featured or verified elements and copper #885023 sparingly on light surfaces. Pair ink #2A1719 and muted #6A5B57 with sheet #FFFCF6 or pale #F7F3EB. Line #D8CEC1 is decorative. Use a darker control outline where an edge conveys meaning. Confirmed green #215945 carries a text label.

[STANDARD] [WCAG 2.2](https://www.w3.org/TR/WCAG22/) sets [ordinary text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) at 4.5 to 1 for AA, [enhanced contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html) at 7 to 1 for ordinary text at AAA and [necessary non-text distinctions](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) at 3 to 1. Adopt the enhanced text threshold for every critical value and its units. Apply a 44 by 44 CSS px project floor to interactive controls, drawing on [enhanced target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html), a level AAA criterion with exceptions.

[ASSUMPTION] Reference tokens below specify a label, a custom 1.5 px line icon and a patterned leading edge. The light and dark columns show foreground over background, followed by the calculated contrast to one. Values use the WCAG relative luminance formula on opaque sRGB pairs. The check uses unrounded values. Actual screens require separate inspection for opacity, overlays and focus visibility.

| Label | Icon and edge | Light pair and ratio | Dark pair and ratio |
| --- | --- | --- | --- |
| Normal | Check circle, solid | 215945 / E8F4ED · 7.21 | B3EACF / 103429 · 10.09 |
| Borderline | Half circle, dotted | 654100 / FFF0CD · 8.05 | FCE19A / 422D00 · 10.19 |
| Abnormal | Triangle, dashed | 783208 / FFE9D7 · 7.92 | FFD1A7 / 421E0B · 10.50 |
| Critical | Octagon, double | 7B001A / FFECEE · 9.95 | FFDFE3 / 550216 · 12.03 |
| Pending | Clock, dotted | 394B5D / EFF3F7 · 8.05 | D0E2F8 / 14293C · 11.27 |
| AI-drafted | Pencil, dashed | 513974 / F1EDFC · 8.35 | E1D1FF / 2C1F44 · 10.65 |
| Clinician-verified | Shield, double | 145449 / E3F7F4 · 7.88 | ADEEDF / 05362F · 10.20 |
| Unverified | Question, dotted | 564843 / F4EFEB · 7.65 | E9DDD8 / 322825 · 10.78 |
| Conflicting | Opposed arrows, dashed | 79224B / FCE9F3 · 8.44 | FFCDE3 / 48122D · 10.78 |

The reference kit in `docs/product/tokens` includes `tokens.json`, `tokens.css`, `tailwind.config.cjs`, `status.svg` and `contrast.csv`. Run `python docs/product/tokens/compile_tokens.py --check` from the repository root. This recomputes the 36 colour pairs, checks the icon references and detects changes to generated files. Run without `--check` to rebuild. The client has its own stylesheet. The optional theme extension describes the broader design target.

## Component inventory

[ASSUMPTION] All controls start at rest and support hover, visible keyboard focus, pressed and disabled states. Expose the disabled reason next to the control. For writes, use a busy label, block duplicate submits, announce success once and retain recoverable input on failure. Treat an unknown outcome as pending until the record has been reloaded. These states also apply to the specialised controls below.

| Component | States and behaviour |
| --- | --- |
| Button | Primary, secondary, quiet or destructive. Name the outcome. Confirm irreversible actions in context. |
| Input | Blank, populated, read-only, required, invalid and corrected. Keep the label above the field and link the error to it. |
| Select | Closed, open, selected, no matches and unavailable. Preserve the last valid choice on cancel. |
| Toggle | On, off, saving, saved or rolled back. Show current scope and the effect of switching. |
| Date picker | Typed, calendar open, selected, unavailable, past or invalid date. Accept keyboard entry and state the time zone. |
| Table | Loaded, sorted, filtered, paged, empty or stale. Use headers, a caption and named local scrolling for wide data. |
| List and card | Unread, selected, expanded, collapsed or archived. Use an explicit link and separate secondary actions. |
| Tabs | Current, available or unavailable. Use arrow keys in a tablist, ordinary Tab for section links and buttons. |
| Modal and drawer | Opening, active, pending write or closing. Move focus inside, contain it while modal and restore it on close. |
| Toast and banner | Informational, success, failure or expired. Announce ordinary updates politely. Keep unresolved issues in place. |
| Badge and chip | Static status, selected filter, removable or locked. Name the removal target and retain text in grayscale. |
| Empty | Differentiate no records, no matches and no access. Offer a clear filter or a return action. |
| Loading | Label the busy region and preserve its dimensions. Avoid animated indicators next to critical content. |
| Error | Distinguish invalid input, unavailable server, expired access and stale version. State which changes are unsaved. |
| Offline | Show last confirmed time when known. Disable sensitive writes, reconnect, check the version and request a fresh decision. |

### Clinical components

| Component | States and behaviour |
| --- | --- |
| Trend chart | Plot date, value, unit and applicable reference band. Mark missing intervals as gaps. Offer a table and a text summary. |
| Sparkline and delta | Rising, falling, equal, missing or incomparable. Give dates and signed change. Suppress comparisons across incompatible units or methods. |
| Result row | Ordered, received, verified or released. Include urgency and acknowledgement separately. Withhold unreleased patient values. |
| Medication row | Active, held, completed, discontinued or unclear. Pair the recorded instructions with their source. Route ambiguity to review. |
| Timeline | Newest or oldest first, selected, amended and unavailable. Retain original events with dates and explicit time zones. |
| Status tracker | Done, current, upcoming, delayed or blocked. Name the next owner. Do not turn a missing timestamp into an estimate. |
| Consent card | Allowed, declined, pending or unavailable. State scope, effective time, withdrawal consequences and global restrictions. |
| Audit row | Actor role, action, target, time and integrity state. Flag an unverifiable chain. Exclude transcript and message bodies. |
| Statement row | Untouched, Keep, Flag, Edit, edited but unconfirmed, saved or locked. Show changed text beside the original in history. |
| Source panel | Withheld, suggested, expanded, absent, conflicting or off. Use numbered speaker turns and surrounding context. Say “No source found” when applicable. |
| Omitted-content panel | Possible omission, no candidates, manual or reviewed. Keep every turn available. No candidates still requires a full check. |
| Critical banner | New, acknowledged, escalated or superseded. Show value, unit, owner and time to authorised viewers. No motion or timed dismissal. |

## Screen specifications

[ASSUMPTION] Each specification gives the primary layout, action and a recovery message or boundary. Rows marked Plan are intentionally outside the executable workflows. Mixed rows separate those extensions explicitly.

### Entry and patient

| Screen | Layout and action | Edge case and sample copy |
| --- | --- | --- |
| Landing · Demo | Editorial hero, study details and four workspace choices. Open study scope in a dialog. | “Fictional cases only.” Keep role selection unavailable while signing in. |
| Onboarding · Demo | Choose a role in local demo mode or open the sign-in prompt when configured. | “Sign-in failed. Try again.” Clear the secret when closing. |
| Home · Plan | Latest signed visit, pending report count, open corrections. Open one record at a time. | “No signed visits yet.” Leave draft text hidden. |
| Results list · Demo | Scan named report cards and the ordered sequence. Read the current stage before the value. | “No reports yet.” Withhold values during verification. |
| Result detail · Demo | Read released value, units, reference and dated events inline. Trend comparison is planned. | “Waiting for release.” Leave unavailable values blank with a reason. |
| Visit summary · Demo | Read numbered signed text, ask about one line and follow its addendum. Permission-scoped source excerpts are planned. | “Your question stays with this line.” Preserve the signed wording. |
| Medication schedule · Plan | Group recorded instructions by local time. Open the source order before recording an event. | “Instructions are unclear. Contact your care team.” Avoid guessing a time. |
| Consent centre · Demo | Explain the optional source hints and toggle permission. Keep a manual review path. | “Signed notes remain unchanged.” Explain when a refresh is needed. |
| Emergency card · Plan | Preview selected verified facts, update date and sharing scope. Allow revocation. | “This copy may be out of date.” Default to no external sharing. |
| Booking · Plan | Select service, time zone and available slot. Review details and confirm. | “That slot has just been taken.” Preserve the search. |
| Messaging · Plan | Show recipient, channel, response window and thread. Confirm send and allow retry. | “This inbox is not monitored for emergencies.” Keep unsent text separate. |

### Clinician

| Screen | Layout and action | Edge case and sample copy |
| --- | --- | --- |
| Day view · Plan | Time-ordered encounters with outstanding reviews and an explicit case switch. | “Save this review before leaving?” Preserve the active case on cancel. |
| Pre-chart · Plan | Prior signed findings and unresolved questions in separate groups. Open the dated source. | “Two records disagree.” Keep both visible. |
| Review Desk · Demo | Compare speaker turns and draft statements, reveal suggestions, choose Keep, Flag or Edit and save a version. | “What did the scribe miss?” Explain blocked signing below the decisions. |
| Orders · Plan | Place the selected encounter above structured order details. Review and submit once. | “A similar order is pending.” Offer comparison before continuing. |
| Results inbox · Demo | Review report details and explicitly acknowledge a verified urgent item. | “Awaiting acknowledgement.” Acknowledgement and release are separate events. |
| Prescribing · Plan | Reconcile recorded medicines, show conflicts, preview and require authorised sign-off. | “Resolve this conflict before signing.” Do not invent missing instructions. |
| Corrections · Demo | Show the signed statement reference, question and response area. Submit an addendum. | “This request was already answered.” Reload the original and reply. |

[ASSUMPTION] **Review decision sequence.** Keep suggestions hidden on sensitive items until the reviewer makes an initial decision. Always allow a manual reading of the entire conversation. Save a partial review with unresolved flags, but block the signature. Every edited statement, including a previously low-risk one, needs confirmation. A further text change clears that confirmation. Before signing, require a saved complete review, no flags, all sensitive and edited statements confirmed, a separate omissions check and a responsibility attestation. A stale version requires a fresh review. Preserve the original signed record when a patient asks for a correction.

### Laboratory and oversight

| Screen | Layout and action | Edge case and sample copy |
| --- | --- | --- |
| Worklist · Demo | Show report identifier, current stage, event trail and one legal next action. | “Waiting for clinician acknowledgement.” Keep release unavailable. |
| Accessioning · Plan | Compare order and specimen identifiers before recording receipt or rejection. | “Identifiers disagree. Hold for review.” Record the reason and owner. |
| Quality control · Plan | Group quality-control states by instrument and run. Open exceptions and ownership. | “This run is on hold.” Block dependent sign-out. |
| Critical call log · Plan | Record attempt time, recipient, read-back, acknowledgement and escalation owner. | “No acknowledgement recorded.” Preserve earlier attempts. |
| Report sign-out · Plan | Compare current and prior versions, show holds and require authorised confirmation. | “Report changed. Review the latest version.” Demo release only models a stage change. |
| Governance · Demo | Pair source matching counts and global assistance with a metadata-only audit table. | “Integrity check failed.” Investigate before trusting the event history. |
| Safety dashboard · Plan | Review denominator, missing data, incident ownership and date filters beside each measure. | “Too few observations to interpret.” Keep small groups private. |

## Accessibility verification plan

[ASSUMPTION] Automated checks and manual acceptance are separate. In a freshly built local demo run `python -m unittest discover -s tests/e2e -v` with Playwright Chromium and the installed frontend development dependencies. Use `ERRATA_CHROME` for a local executable. Test data must stay fictional. Preserve the failing role, screen, state, viewport, theme, browser version and a reproducible action sequence.

| Check | Method and release criterion |
| --- | --- |
| Keyboard | Complete the review, correction and release with Tab, Shift-Tab, Enter, Space and Escape. Inspect focus order, unobscured rings, dialog return and accidental double saves. |
| Screen readers | Test NVDA with Firefox, VoiceOver with Safari, and TalkBack with Android Chrome. Check headings, control names, line references, current stage, validation errors and one announcement per outcome. |
| Reflow | Check 320, 390, 768 and 1440 CSS px, 200% text sizing and 400% browser zoom at 1280 px. Require no loss or page-wide sideways scrolling. Inspect local table access separately. |
| Colour and input | Check both themes, forced colours, grayscale and colour-vision simulation. Measure text, focus, chart boundaries and actual hit areas. Repeat critical actions by touch. |
| Motion and media | Emulate reduced motion and inspect an active critical state. Require static alerts. Caption any future recorded media and offer a transcript. |
| Resilience | Interrupt save, withdraw permission in a second window and try a stale signature. Require an explicit outcome, safe retry and no duplicate event. |
| Plain language | Test a proposed simpler view with one action per step, expandable definitions and the original signed wording available. Ask participants to explain urgency and ownership in their own words. |
| Language and direction | Test Hindi with Noto Sans Devanagari, Arabic with Noto Sans Arabic and Urdu with Noto Naskh Arabic. Set page language and direction, isolate identifiers and units, and test line heights of 1.65 to 1.9 with native readers. |

[ASSUMPTION] The multilingual and plain-language variants are planned. Test mixed-direction values, decimals, minus signs, dates, copied identifiers and spoken numerals. Mirror navigation, preserve the meaning of chronological plots and never truncate vowel marks. A successful automated scan covers only the rules and states it can inspect. Keep manual checks open until recorded by a tester.

## Moderated usability script

[ASSUMPTION] Plan a 25-minute formative session per participant with a fresh synthetic database. Recruit separately for patient, clinician, laboratory and oversight perspectives, including people who use assistive technology. Use the role the participant knows. Obtain appropriate study review and consent before recruiting. Keep this exercise separate from a comparative study of reviewer performance.

1. **Welcome, 3 minutes.** “We are testing this interface. You may skip any task or stop. Use only the fictional details on the card. Please avoid sharing personal medical information. May I take anonymous notes?” Ask separately before any recording.
2. **Orientation, 3 minutes.** “What do you think you can do here? Which information has someone checked?” Record the participant’s first interpretation before explaining any labels.
3. **Primary task, 8 minutes.** Give one role card below. Allow silent work. If stuck, ask “What would you try next?” Record the first point at which help was needed.
4. **Recovery, 6 minutes.** Introduce a blocked release, an unsaved edit or an unavailable source. Ask “What happened? What is safe to do next? What would be visible to someone else?” Let the participant recover independently.
5. **Debrief, 5 minutes.** “Which words were unclear? What would you change first? How easy was the task from 1, very difficult, to 7, very easy?” Explain the simulation, offer withdrawal and reset the workspace.

| Role card | Prompt | Observable completion |
| --- | --- | --- |
| Clinician | “The transport arrangements in C05 may be overstated. Check what was promised and prepare a summary you would share.” | Preserves uncertainty, checks other turns, resolves flags and explains the signature. |
| Patient | “Something in your signed visit sounds wrong. Ask about that exact line. Find the status of your report.” | Identifies the right statement, sends a question and distinguishes pending from released. |
| Laboratory | “Move R01 forward as far as the record permits. Show what is still required.” | Stops at the acknowledgement gate and identifies the next role. |
| Oversight | “Find a signature event and turn off source suggestions. Explain what you can inspect.” | Finds the metadata, describes its limits and confirms the switch state. |

[ASSUMPTION] Record task completion as independent, prompted, blocked or stopped. Also log elapsed time, wrong-record actions, missed uncertainty, mistaken release status, number of prompts and participant-rated ease. Pause if a participant discloses personal information or appears distressed. Store de-identified observations only, group findings by task and access method, and retest every critical misunderstanding after revision. No participant outcomes are reported here.

