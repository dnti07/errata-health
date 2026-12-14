[![Errata Health by Mohammad Hammad Faridi. AI drafts. Humans verify. Open the live demo.](docs/media/hero.jpg)](https://dnti07.github.io/errata-health/)

[**Open the live demo**](https://dnti07.github.io/errata-health/)  ·  [**Try the timed study**](https://dnti07.github.io/errata-health/study.html)  ·  [**Read the 108-page blueprint**](https://dnti07.github.io/errata-health/ERRATA_HEALTH_MASTER_BLUEPRINT.pdf)  ·  [Download the code](https://github.com/dnti07/errata-health/archive/refs/heads/main.zip)

# Errata Health

A patient asks for a wheelchair. The clinic says availability depends on the day. A draft summary promises one. **Would you catch the difference?**

Errata Health is a research project by [Mohammad Hammad Faridi](https://www.linkedin.com/in/hammadfaridi07) about how people verify AI-assisted healthcare notes. It pairs scripted drafts with fictional conversations so you can trace a claim, correct it and see what happens after someone signs a summary.

**Try it in a minute.** Open the demo, choose **Clinician**, then **Flag** the first statement and select **Check sources**. Compare lines 3 and 4. For a separate four-note exercise, try the timed study before reading the benchmark below.

**Research release 0.2.0** · Python 3.12 · FastAPI · SQLite · React · TypeScript

[Research evidence](docs/research/evidence.md) · [Verification method](docs/research/verification.md) · [Test report](docs/engineering-tests.md) · [Roadmap](docs/product/roadmap.md)

## Start here

| What you want | Where to start |
|---|---|
| Explore four roles in a browser | [Open the walkthrough](https://dnti07.github.io/errata-health/). Decisions and audit events are simulated in memory. Reload to reset. |
| Compare review time and accuracy | [Review four notes](https://dnti07.github.io/errata-health/study.html), export the session and [replay it with Python](study/README.md). |
| Run either exercise offline | Extract the [source ZIP](https://github.com/dnti07/errata-health/archive/refs/heads/main.zip). Double-click `demo/Errata-Health.html` or `study/Errata-Study.html`. |
| Keep reviews and inspect server controls | Run the local Python app below. It stores fictional decisions in SQLite. |
| Prepare a research demonstration | Start on page 3 of the [blueprint](docs/ERRATA_HEALTH_MASTER_BLUEPRINT.pdf), then use the [interview walkthrough](docs/product/discussion.md). |

> This is a research exercise. Never enter patient details, recordings, real results, names, contact information or credentials from another service. The simulated signatures have no clinical authority. No model or human outcome has been clinically validated.

## Run the Python application

The prebuilt client is included. Python 3.12 and an internet connection for installation are sufficient. No API key, external database or Node installation is needed to run the workspace.

### Windows

Extract the archive before starting. Double-click **Start-Errata.cmd** in the extracted project folder. It uses the Python launcher, creates a local virtual environment, installs pinned packages if needed and starts the loopback server. The equivalent PowerShell commands from that folder are below.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend
```

### macOS and Linux

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m backend
```

Open [the local workspace](http://127.0.0.1:8000). Keep the terminal open. Press Ctrl+C to stop. The first launch checks the migrations and creates `local/errata.db`. To replay from the beginning without losing earlier work, use `python -m backend --db local/second.db` in an activated environment. If the port is occupied, add `--port 8200` and use that port in your browser.

The default picker lets anyone with local access choose any of four roles. Run `python -m backend --set-password clinician` and repeat for patient, laboratory and governance, then start `python -m backend --locked` to test role passphrases. Use one account per role in this single-subject exercise. Do not expose the service to a network. See the [runbook](docs/deployment/runbook.md) for environment variables, backups, recovery and the optional container.

## The first demonstration

1. Choose **Clinician**. C05 opens with a statement promising a wheelchair. Compare the request on line 3 with the clinic's reply on line 4. Choose **Flag**, then **Check sources**. Save and notice why the draft cannot be signed.
2. Choose **Edit**. Try “A wheelchair can be requested. Availability depends on the day.” Confirm the edit, check each remaining statement against the conversation and decide on each one. Review possible omissions. Save again, complete both final checks and sign.
3. Sign out and choose **Patient**. Question the first statement. In **Clinician → Corrections**, append a reply. The signed summary stays unchanged.
4. In **Laboratory**, advance R01 through receipt and verification. Release is held. Acknowledge the training report in **Clinician → Results inbox**, return to the laboratory to release it, then open **Patient → Results**.
5. Open **Governance**. Inspect recent events and turn off source suggestions. Reopen an unsigned draft in the clinician view. Manual review still works. Changing the effective setting clears earlier confirmations.

![The reviewer flags a promise and compares it with a conditional reply](docs/media/desk.jpg)

## The research question

[**Mohammad Hammad Faridi**](https://www.linkedin.com/in/hammadfaridi07) · [ORCID](https://orcid.org/0009-0002-3228-3335) · [GitHub](https://github.com/dnti07)

The starting point is *AI-Assisted Healthcare Systems: Bridging the Implementation Gap Through a Human-Centered Perspective*, a narrative review of 18 studies. [JMIR preprint](https://doi.org/10.2196/preprints.105340) · [Zenodo record](https://doi.org/10.5281/zenodo.20707263). The preprint has not been peer reviewed. The restricted submission is excluded. Implementation and documentation were developed with AI assistance.

Can suggested source lines change the errors people catch and the time they spend reviewing? The original exercise compares linked and plain notes. The expanded workspace investigates context, revision and accountability. These are distinct instruments.

| Method on 12 development cases | Statements containing the reference turn in the suggestion set | Lines offered |
|---|---:|---:|
| Word overlap | 42 / 48 | 48 |
| TF-IDF cosine | 43 / 48 | 48 |
| BM25 | 43 / 48 | 48 |
| Up to two positive TF-IDF links | 46 / 48 | 73 |
| TF-IDF with context | 46 / 48 | 52 |

The first TF-IDF link matches 13 of 18 flawed statements and only three of six missing-condition statements. All five misses are on flawed claims. The contextual rules were developed on these cases. A relevant line can contradict the draft. No count establishes better human performance, more reliable clinical decisions or faster care. See the [evaluation protocol](docs/research/evaluation.md) and the [versioned snapshot](services/verification/benchmarks/development.json).

## System boundaries

```mermaid
flowchart TD
    A["React workspace"] --> B["FastAPI sessions and role checks"]
    B --> C["Review, corrections and reports"]
    C --> D["SQLite revisions and audit"]
    C --> E["Python source retrieval and text cues"]
    F["Scripted cases"] --> E
    F --> G["Benchmark and independent annotation tools"]
    H["Offline timed study"] --> I["Session JSON"]
    I --> G
```

[Architecture decision](docs/decisions/001-platform.md) · [Storage and service boundaries](docs/architecture/implementation.md) · [Typed API](docs/api/openapi.json) · [Endpoint guide](docs/api/endpoints.md) · [Threat model](docs/security/governance.md) · [FHIR map](docs/architecture/interoperability.md)

The [catalogue](docs/product/catalogue.csv) covers 14 role areas and seven cross-cutting disciplines. Of 168 requirements, 12 are implemented within the exercise, 30 are partial, 80 are proposed and 46 need outside systems or expertise. Live speech, clinical generation, validated inference, multiple facilities, proxy access, real EHR and reporting integrations, prescribing, payments and operational release are outside this build. No clinical, legal, accessibility or security certification is claimed.

## Develop and verify

Use an activated Python 3.12 environment and Node 24 with npm. Run from the project root.

```sh
python -m pip install -r requirements-dev.txt
python -m services.verification benchmark
python -m services.verification rows
python -m scripts.check
python -m scripts.example_exchange
python -m scripts.rehearse
python -m ruff check backend services tests scripts docs/product/tokens
python docs/product/tokens/compile_tokens.py --check
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
node scripts/build_preview.mjs
python -m scripts.build_site --check
python -m playwright install chromium
python -m scripts.check --browser
python -m scripts.build_blueprint --check
```

The browser checks start their own temporary server. Use `ERRATA_CHROME` for a locally installed Chromium binary if needed. The component tests use Node's test runner. The full suite combines 41 service, storage, integration and access tests, seven browser tests and 11 frontend component tests. The last blueprint command checks its source and output digests. Run `python -m scripts.build_blueprint` after changing the articles, catalogue, artwork or measured results.

For the research tools, see [the method](docs/research/verification.md). Use `python -m services.verification packet` for a blank annotation packet, `python -m services.verification schedules` for all 144 assignments and `python -m services.verification replay session.json` for a completed timed export. Keep any participant-level files outside Git.

## Release map

- [Delivery and known limitations](docs/PROGRESS.md), [risk register](docs/security/risks.md) and [regional decisions](docs/security/regulatory.md)
- [Role requirements](docs/product/roles.md), [workflow rehearsals](docs/clinical-workflows/workflows.md) and [screen specifications](docs/product/design.md)
- [Frontend development](frontend/README.md), [design tokens](docs/product/tokens/README.md) and [CI definition](.github/workflows/ci.yml)
- [Maintaining the live demo](docs/deployment/PUBLISH.md), [contributing](CONTRIBUTING.md), [security](SECURITY.md), [licensing](LICENSE) and [changelog](CHANGELOG.md)

[Entry screen](docs/media/entry.jpg) · [Project banner](docs/media/hero.jpg) · [Social preview](docs/media/social-preview.jpg) · [GitHub Actions](https://github.com/dnti07/errata-health/actions)

