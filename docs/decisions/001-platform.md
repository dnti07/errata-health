# ADR 001 · Research platform boundary

**Accepted for the synthetic edition.** Use a single FastAPI Python process with role-specific interfaces, a relational store, a verification package and a static browser build on the same origin. The implementation is a local research instrument. Operate on supplied fictional records only.

| Decision | Options and trade-off | Choice and trigger to revisit |
|---|---|---|
| Service boundary | Microservices isolate failures but require user identity propagation, queue recovery and distributed tracing. A modular monolith keeps state changes and audit inserts in one transaction. | One process, pure verification library. Split workers only after independent inference capacity becomes necessary. |
| Backend | Django offers administrative scaffolding. FastAPI fits explicit typed request models and a small HTTP contract around the existing Python research code. | FastAPI, Pydantic, Python 3.12. Separate transport, domain and database code. |
| Store | PostgreSQL provides much stronger multi-writer options. SQLite is embedded and reproducible on a student laptop. | SQLite, migrations, foreign keys and guarded writes in a single-user installation. Require a separate PostgreSQL migration, tenant isolation and load evidence before any networked pilot. |
| Cache | Redis adds an invalidation problem to consent, signing and revocation. | No external cache. Reload authoritative rows after mutations. |
| Browser | Server templates minimise tooling. A typed client helps keep draft decisions, modal state and API responses explicit. | TypeScript and React. Bundle locally, with no runtime dependency on a CDN. |
| Deployment | Hosting a static shell cannot run transactions or enforce role boundaries. | Bind application to loopback. GitHub is the source distribution target. No public clinical endpoint. |
| Evidence | Remote generative models require consent, procurement and model evaluation. Scripted cases provide a fixed baseline. | Reuse the original twelve cases with C05 first. Keep candidate retrieval independent of reference labels. No invented probabilities. |

## Conventions and acceptance

Use snake_case in Python and lower camel case for client functions. Keep explicit request schemas, parameterised statements and versioned writes. Store times in UTC. Restrict environment configuration to deployment choices. Keep private data, credentials and the preprint out of source control. Reproduce each reported number or link it to a named source. Test positive, invalid, stale and wrong-role requests. Check the browser at phone, tablet and desktop widths. Validate a clean installation before delivery.

## Proposed scope

India-first outpatient clinic with an attached reporting team. English working language. Plan Hindi for reviewed clinical copy and Urdu as a right-to-left test. The initial team is a student researcher with engineering assistance and no assumed clinical partner or funded infrastructure. Future deployments require named accountable clinical, privacy, regulatory and security reviewers. The laboratory scope here concerns administrative result status, authorship, acknowledgement and release only.

