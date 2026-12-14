# Errata Health browser client

The React client walks through signed visit notes, correction requests and fictional laboratory reports. It uses the local Python server and the [versioned API](../docs/api/contract.md). All records, drafts and test values are fictional. Do not enter identifying information or use this prototype for care.

## Run or rebuild

For normal use, start the server as described in the [project guide](../README.md) and open its local URL. FastAPI serves the prebuilt `dist` folder. Opening `dist/index.html` directly bypasses the server and breaks the API and asset paths. The separate [standalone preview](../demo/Errata-Health.html) runs a simulation in the browser.

To develop the client, use Node.js 24 and npm. From this directory run the following commands.

```sh
npm ci
npm test
npm run build
```

The build runs strict TypeScript checks, copies `public` to a fresh `dist` folder and uses esbuild to bundle React, the application and the styles. No separate JavaScript development server is needed. Include `dist` with each release. The standalone preview uses a separate build step in `scripts/build_preview.mjs` at the project root.

## Try the workflow

1. Choose **Clinician** and open C05. Compare the first statement with lines 3 and 4. The draft promises a wheelchair while the conversation leaves availability conditional. Mark an initial decision, inspect the source suggestion and edit the claim to preserve that condition. Check every other statement and the possible omissions. Save the decisions before signing.
2. Sign out and choose **Patient**. Read the signed note and request a correction on one line. The clinician can reply under **Corrections**. The reply appears as an addendum while the signed text stays intact.
3. Choose **Laboratory** and move R01 through receipt and verification. The clinician can acknowledge it under **Results inbox**. Return to the laboratory to release it and then check the patient view.
4. In **Governance**, inspect recent events and the source-matching comparison. Turning suggestions off requires manual confirmation on drafts. A patient can also withdraw permission under **Consent**.

The demo lets you switch roles by signing out. The password mode prompts for a role passphrase. There is no automatic polling. Refresh a workspace after a change made elsewhere. Save unfinished reviews before switching cases or tabs.

## Implementation notes

- `src/main.tsx` restores a session and `src/Entry.tsx` handles access. `src/Workspace.tsx` coordinates roles, pending writes, refreshes, unsaved review prompts and error recovery.
- `src/api.ts` handles same-origin requests, JSON responses and the CSRF header. The server enforces roles, revision checks and signing rules. The client does not persist records or tokens in local storage.
- `src/ReviewDesk.tsx` links suggested passages to a numbered transcript. Sensitive items require an initial decision to expose the hint. A hint can be wrong. An edit invalidates its previous confirmation. Flags must be resolved before signing.
- `src/Patient.tsx`, `src/Results.tsx` and `src/Governance.tsx` implement the other views. Governance scores count source retrieval on synthetic development cases. They do not establish clinical accuracy.
- `src/styles` contains colour and typography variables, layout rules, narrow-screen adjustments and reduced-motion preferences. The decorative artwork and fonts load locally. Font terms are in [FONT-LICENSES.txt](public/assets/FONT-LICENSES.txt).

## Checks

`npm test` uses the Node test runner with React server rendering. It compiles the actual components into a temporary folder, renders them with fictional props and checks access cues, review rules, report transitions, corrections, consent and governance counts.

The [browser suite](../tests/e2e/test_browser.py) starts a temporary server and SQLite store. After installing the development dependencies and Chromium, run the following from the project root. Set `ERRATA_CHROME` to a local Chromium executable when needed.

```sh
python -m unittest discover -s tests/e2e -v
```

The browser checks cover keyboard use, role workflows, layout and automated accessibility scans. Manual evaluation with assistive technologies remains useful.

