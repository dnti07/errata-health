"""Render the project masthead with the same illustration and fonts as the application."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = (ROOT / "frontend/cover.html").as_uri()
    with sync_playwright() as manager:
        browser = manager.chromium.launch(executable_path=os.getenv("ERRATA_CHROME"))
        for name, width, height in [("hero", 1600, 534), ("social-preview", 1280, 640)]:
            page = browser.new_page(viewport={"width": width, "height": height}, offline=True)
            page.goto(source, wait_until="load")
            page.evaluate("document.fonts.ready")
            path = ROOT / "docs/media" / (name + ".jpg")
            page.screenshot(path=str(path), quality=94)
            page.close()
            if path.stat().st_size > 1_000_000:
                raise ValueError("Cover exceeds preview budget")
            print(name, width, height, path.stat().st_size)
        browser.close()


if __name__ == "__main__":
    main()
