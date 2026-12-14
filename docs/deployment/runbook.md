# Operator's guide

Use a trusted, private workstation and fictional inputs only. The default role picker allows any local visitor to choose any role. Do not share the server, open a tunnel, forward the port or use a shared workstation. The training database is an unencrypted local file. Operating-system account isolation and disk protection remain the operator's responsibility.

## Start and inspect

1. Use Python 3.12 from the project root. Create an environment with `python -m venv .venv` and activate it. Install `python -m pip install -r requirements.txt`. Compiled frontend assets ship with this release.
2. Run `python -m backend` and visit http://127.0.0.1:8000 in a current browser. The command initialises the schema, checks each migration digest and seeds a new store. Use a new `--db local/second.db` path for another rehearsal.
3. Check the configuration response at /api/v1/config. Open C05 and confirm both the request and its qualifying reply. Sign out between roles. To investigate concurrent actions use separate browser profiles or a private window, since ordinary tabs share cookies.
4. Stop the process with Ctrl+C. Keep the SQLite file out of shared folders, backups outside your control and source control. Close all related tabs when changing modes.

| Setting | Initial value | Interpretation |
|---|---|---|
| ERRATA_DB | local/errata.db | Native Python path. The container always uses /state/errata.db. |
| ERRATA_DEMO | 1 | Exactly 1 enables the role picker. Set 0 to require role passphrases. The native --locked option wins. |
| ERRATA_PORT | 8000 | Native loopback listener or host port mapped by Compose. |
| ERRATA_CHROME | Unset | Optional local Chromium executable for Playwright checks. |
| PYTHON | python | Python command used by the optional Node handout builder. |

Native Python reads process variables. Compose can use a local copy of .env.example named .env. Store no credentials there. Provision each needed role by running `python -m backend --set-password clinician` and repeating for patient, laboratory and governance against the same database. Then start with `python -m backend --locked`. Rotate by provisioning again. Restarting with the default picker bypasses the password gate. The operator can always read the file. This mode demonstrates session boundaries only.

## Container and backup procedures

The optional Compose configuration builds a non-root service with a persistent training volume and host loopback binding. Use `docker compose up --build` and `docker compose down` from the project root. In locked mode provision roles with `docker compose run --rm workspace python -m backend --set-password clinician` and equivalent commands. The host installation and container have separate stores. The image and health check need an independent run before relying on this option.

For a native installation, stop the app. Use `python -m scripts.backup local/errata.db local/exercise-copy.db`. The target must be new. The helper creates a SQLite backup, checks integrity and foreign keys, checks the event chain and signed snapshots, then removes copied sessions. It retains password hashes, questions and free text. Protect the copy. Start it separately with `python -m backend --db local/exercise-copy.db --locked` after provisioning credentials on the copy, or use the ordinary picker only in a private rehearsal.

If migration or integrity checks fail, stop writes. Preserve the source privately and open a verified prior copy against its matching application release. Check record counts, versions, pending requests, report handoffs and event integrity. Do not bypass a migration digest mismatch or merge stores by hand. For a fresh exercise choose another database path. Dispose of copies according to the agreed training retention policy.

## Change and rollback

1. Take a checked copy. Build the candidate in a separate directory. Apply migrations to a disposable copy. Run the synthetic benchmark, browser tests and denied-role tests against the candidate.
2. If suggestions fail, disable them in Governance. Refresh existing screens. An effective change increments draft versions. If a role boundary or signature gate fails, stop the entire local service.
3. Restore the prior application and its matching snapshot. Reconcile any newer activity explicitly before reopening. Keep evidence of the failed version and resolution without publishing data.
4. For future operation require reviewed dependency updates, signed release provenance, protected branches, a documented support owner, a verified rollback and a separate security assessment. The CI file describes what should run after publication. No remote run or deployment is implied.

## Distribution

A source repository stores the Python service. [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) serves static content. The portable walkthrough can run there by itself. It has no database or identity protection. Use the separate publication guide and confirm the owner before creating any remote. The restricted manuscript is outside the distribution.

