"""Build the public walkthrough and study from their self-contained offline editions."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE = "https://dnti07.github.io/errata-health/"
REPO = "https://github.com/dnti07/errata-health"
NAV = f"""
<nav class="release" aria-label="Research project">
  <div class="shell">
    <span>Research demo · Reload to reset</span>
    <div>
      <a target="_blank" rel="noopener" href="study.html">Timed study</a>
      <a target="_blank" rel="noopener" href="ERRATA_HEALTH_MASTER_BLUEPRINT.pdf">Blueprint</a>
      <a target="_blank" rel="noopener" href="{REPO}">GitHub ↗</a>
    </div>
  </div>
</nav>"""
STYLES = """
<style>
  .release{background:#460e19;color:#fff8ec;font:13px/1.5 DM,Arial,sans-serif;letter-spacing:.02em}
  .release .shell,.release .shell div{display:flex;align-items:center;justify-content:space-between;
    flex-wrap:wrap;column-gap:22px}
  .release a{display:inline-flex;align-items:center;min-height:40px;color:#f6d39e}
  .release a:focus-visible,.release a:hover{color:#fff;text-decoration:underline;
    text-underline-offset:4px;outline-color:var(--gold);outline-offset:1px}
  @media(max-width:660px){
    .release .shell{flex-direction:column;padding-top:6px}
    .release .shell div{column-gap:16px;justify-content:center}
    .release a{min-height:36px}
    .release span{font-size:12px}
  }
</style>"""


def with_preview(source, path, title):
    description = re.search(r'<meta name="description" content="([^"]+)">', source)
    if not description or source.count("<title>") != 1:
        raise ValueError("Check the title and description in the offline edition.")
    preview = f"""<link rel="canonical" href="{SITE}{path}">
  <meta name="author" content="Mohammad Hammad Faridi">
  <meta property="og:site_name" content="Errata Health">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description[1]}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{SITE}{path}">
  <meta property="og:image" content="{SITE}media/social-preview.jpg">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="640">
  <meta property="og:image:alt" content="Errata Health by Mohammad Hammad Faridi. A gold heart on burgundy silk.">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{SITE}media/social-preview.jpg">
  <title>"""
    return source.replace("<title>", preview)


def walkthrough():
    original = (ROOT / "demo/Errata-Health.html").read_text(encoding="utf-8")
    page, changes = re.subn(r'<aside aria-label="Walkthrough mode".*?</aside>', NAV, original)
    if changes != 1 or "/api/v1" in page or "Local demo" not in page:
        raise ValueError("Expected the standalone demo with a single walkthrough banner.")
    page = page.replace("Local demo", "Browser demo", 1).replace(
        "</head>", STYLES + "\n</head>", 1
    )
    return with_preview(page, "", "Errata Health · AI drafts. Humans verify.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Fail if a published page is stale."
    )
    args = parser.parse_args()
    study = (ROOT / "study/Errata-Study.html").read_text(encoding="utf-8")
    pages = {
        ".nojekyll": "",
        "index.html": walkthrough(),
        "study.html": with_preview(
            study, "study.html", "Errata Health · The AI scribe experiment"
        ),
    }
    for name, content in pages.items():
        target = DOCS / name
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Rebuild {target.name} with python -m scripts.build_site")
        else:
            target.write_bytes(content.encode("utf-8"))
    print("Static release pages match the offline exercises.")


if __name__ == "__main__":
    main()
