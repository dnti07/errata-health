# Publish an independent project

The release ZIP expands into a working source folder, a Git bundle and a short guide. Use Git and the [GitHub CLI](https://cli.github.com/manual/gh_repo_create) in PowerShell. Start in the extracted directory containing `errata-health.bundle`. Do not initialise a repository inside a portfolio.

```powershell
git clone .\errata-health.bundle errata-health-git
Set-Location .\errata-health-git
git bundle verify ..\errata-health.bundle
git remote remove origin
git status --short
git log --oneline -5
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git
$account = gh api user --jq .login
if ($account -ne 'dnti07') { throw 'Choose the dnti07 account before creating a repository.' }
gh repo create dnti07/errata-health --private --source=. --remote=origin --push
if ($LASTEXITCODE -ne 0) { throw 'Stop and inspect the existing repository or account permissions. Never force a push.' }
git fetch origin
if ((git rev-parse HEAD) -ne (git rev-parse origin/main)) { throw 'Remote commit differs.' }
gh repo view dnti07/errata-health --json nameWithOwner,visibility,url
```

This sequence creates a new private repository with the full commit history and reports its URL after checking the main commit. If the name already exists, stop and inspect its branches and history. Never overwrite it. If the CLI is already authenticated as dnti07, the browser login step can be skipped.

Review the rights notices and repository contents before making the project public. Keep the preprint, participant files and training database out of Git. Share review access with an evaluator or choose public visibility after that check. Verify the URL while signed out before putting any public link in a scholarship application.

## Optional public walkthrough

Only if you choose to publish the standalone fictional exercise, copy `demo/Errata-Health.html` to `docs/index.html` in your new repository. Commit that one file and choose GitHub Pages from main and /docs under repository settings. Review the entire docs directory first because it will also be published. Check the reported address after deployment. A static walkthrough resets at reload. The Python service remains local. See [publishing sources](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) and [Git bundles](https://git-scm.com/docs/git-bundle).

