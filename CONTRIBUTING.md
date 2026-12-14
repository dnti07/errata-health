# Contributing

Start with an issue describing a reproducible failure using a fictional example, or a proposal with a requirement ID and a measurable acceptance condition. For confidential problems read [SECURITY.md](SECURITY.md). Confirm permission to contribute before redistributing any source or asset.

1. Create a short-lived branch and describe the intended change. Keep the original benchmark and timed exercise stable. Add a regression before changing logic.
2. Separate draft generation, search, verification cues, reviewer decisions and publication. Keep reference answers out of the runtime. Do not introduce confidence percentages without an independent calibration study.
3. Add a new sequential migration for a schema change. Test a disposable database and a verified restored copy. Update the role-specific response model and run `python -m scripts.export_api` if the contract changes.
4. Use `python -m scripts.check --browser`, the frontend tests and the lint commands in the [README](README.md). Rebuild dist and the offline file after changing the client. Recheck mobile, keyboard and manual fallback paths.
5. Update the catalogue JSON and CSV together. For any benchmark change show both versions, code and case hashes, the line budget and the affected cases. Regenerate the blueprint and inspect the pages after updating the articles.
6. In the review request, explain the safety boundary, affected roles, negative tests, new dependencies, rollback plan and any unverified assumptions. Identify AI assistance and your own work. Seek independent domain review before changing the intended use.

No patient material, credentials, unpublished manuscripts, provider tokens, screenshots of private records or participant exports belong in the repository. New contributors should begin with a self-contained synthetic regression or documentation correction.

