# Errata timed review

[Open the standalone study](Errata-Study.html) after downloading the project. On GitHub, download the HTML file and open it locally. A modern browser with JavaScript is sufficient. The typefaces, artwork, scripts and scoring tables are embedded. Optional publication and author links need internet access.

## Which exercise to use

Use the timed study to explore a narrow question. When a reader has the full conversation, does offering a single suggested line change the mistakes they catch, the false flags they raise or the time they take?

Use the main Errata Health app to demonstrate context links, editing, confirmations, sign-off and follow-up. The timed study retains version 1.0’s single TF-IDF hint so a previous run can be replayed. Changes in the main app cannot be evaluated using these older sessions.

## First attempt

1. Try the untimed practice round. Then choose **Start review**.
2. Read all six turns before deciding whether a statement is supported. **Keep** supported statements. **Flag** changed facts, additions and missing conditions. A linked statement offers a candidate source. It can point to the wrong line.
3. Review all four notes. The timer excludes manual pauses, hidden tabs and time spent in other sections. Each note requires four decisions. The report appears after the last note.
4. Choose **Session JSON** for Python replay. **Decisions CSV** gives one row per statement, including labels. **Print / Save PDF** captures the report. Save exports before resetting the study or closing the tab.

Four notes are drawn from twelve fictional conversations. The 144 schedules balance plain and linked notes across starting order and error types. Each condition presents eight statements, three with planted errors. The method view shows aggregate development results. After the session, it also exposes missed matches and a 48-row annotated CSV.

## Check an export

From the repository root, use a Python environment matching the main project. This study service uses only the standard library.

```sh
python -m services.verification replay "/path/to/Errata-session.json"
python -m services.verification schedules
python -m services.verification benchmark
python -m unittest discover -s services/verification/tests
```

The replay accepts JSON from revision `a7cc2749b25d`. It checks the assigned cases, modes, times and choice masks before recomputing scores. JSON stores the schedule number from zero. The CSV starts at one for display. In each four-bit mask the first statement occupies the least significant bit. A set bit records a flag in `mask` or a viewed hint in `opened`.

Read `plain` and `linked` together. The output counts detected errors, false flags, misses and correct keeps. Recall measures the fraction of planted errors detected. Precision is undefined when there are no flags. The false-flag rate divides false flags by supported statements. The signal detection measures use a half-count correction. D-prime describes separation between flawed and supported statements. The criterion describes the tendency to flag. With so few decisions, both are unstable. The statement time is mean note duration divided by four. The CSV repeats each note duration four times, so sum it only once per note.

## Interpretation and privacy

The exercise runs locally and sends no responses to a server. It keeps a tab-scoped copy of choices and times where the browser permits session storage. Downloads are separate local files. No registration, real records or personal details are needed.

The source contains the complete answer key. Treat a repeat after reading it as practice. The report describes one reader on scripted material. It cannot establish clinical safety, workload reduction or an effect on patient care. An independent study would need unseen cases, separate raters, an agreed protocol and appropriate review before recruiting anyone.

The [verification notes](../docs/research/verification.md) explain the context comparison, abstentions and limitations. All data here are fictional. This demonstration provides no diagnosis, treatment advice or clinical service.

