# Maintain the public release

[Errata Health on GitHub](https://github.com/dnti07/errata-health) is an independent repository. The [walkthrough](https://dnti07.github.io/errata-health/) and [timed study](https://dnti07.github.io/errata-health/study.html) are static pages. The Python service runs locally.

## Prepare a change

Clone `https://github.com/dnti07/errata-health.git` and start a branch. Set up the [development environment](../../README.md#develop-and-verify) first. For a change to the interface, update the compiled client and portable walkthrough, then generate the two public pages.

```sh
npm --prefix frontend run build
node scripts/build_preview.mjs
python -m scripts.build_site
python -m scripts.build_site --check
```

Edit the original files under `frontend` or `study`. Changes to the generated pages alone will be overwritten. After editing the cover design in `frontend/cover.html`, run `python -m scripts.render_covers` with Playwright and Chromium installed. Inspect the two JPEGs in `docs/media` and update the repository social preview with `social-preview.jpg`. Rebuild the blueprint after changing its sources or artwork.

## Verify publication

1. Run the checks in the README. Review the full diff and the contents of `docs`. GitHub publishes that entire directory. Keep manuscript files, databases, participant exports and credentials out of the repository and its history.
2. Review and merge the change into `main`. The [Pages source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) is the `/docs` folder on `main`. Keep `docs/.nojekyll` in place.
3. Inspect the [workflow results](https://github.com/dnti07/errata-health/actions) for the published commit. A successful Pages deployment and the research checks are separate results.
4. Open the live demo, choose **Clinician**, flag the first statement and check the suggested lines. Reload to verify that the session resets. Open the timed study, blueprint and GitHub links. Check the desktop and narrow-screen layouts.

If a release breaks the walkthrough, revert the affected change in a reviewed commit and verify the replacement deployment. The local SQLite database is outside the Pages release.

