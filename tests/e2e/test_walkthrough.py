"""The no-install handout must function with the network disabled."""

import os
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


class Handout(unittest.TestCase):
    def test_synthetic_round_trip(self):
        errors = []
        with sync_playwright() as runner:
            browser = runner.chromium.launch(executable_path=os.environ.get("ERRATA_CHROME"))
            ctx = browser.new_context(offline=True, viewport={"width": 1280, "height": 850})
            page = ctx.new_page()
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.on(
                "request",
                lambda req: (
                    errors.append(req.url) if req.url.startswith(("https:", "http:")) else None
                ),
            )
            page.set_default_timeout(4000)
            page.goto(
                (Path(__file__).resolve().parents[2] / "demo" / "Errata-Health.html").as_uri()
            )
            el = page.get_by_test_id

            def click(*names):
                for name in names:
                    el(name).click()

            click("role-clinician", "edit-1", "source-1")
            el("edit-text-1").fill("Availability depends on the day.")
            for i in range(1, 5):
                if i > 1:
                    click(f"keep-{i}")
                if el(f"confirm-{i}").is_visible():
                    el(f"confirm-{i}").check()
            click(
                "save-note",
                "omissions-checked",
                "attest",
                "sign-note",
                "logout",
                "role-patient",
            )
            page.set_viewport_size({"width": 390, "height": 840})
            click("request-C05-1")
            el("reason").fill("Confirm this change.")
            click("send-request", "logout", "role-clinician", "tab-requests")
            el("reply-1").fill("Confirmed.")
            click(
                "resolve-1",
                "logout",
                "role-laboratory",
                "advance-R01-received",
                "advance-R01-verified",
                "logout",
                "role-clinician",
                "tab-results",
                "acknowledge-R01",
                "logout",
                "role-laboratory",
                "advance-R01-released",
                "logout",
                "role-patient",
                "tab-results",
            )
            expect(page.get_by_text("82", exact=False).first).to_be_visible()
            click("tab-requests")
            expect(page.get_by_text("Confirmed.", exact=False).first).to_be_visible()
            click("logout", "role-governance")
            expect(page.get_by_text("Simulated events")).to_be_visible()
            page.reload()
            click("role-patient")
            expect(el("request-C05-1")).to_have_count(0)
            browser.close()
        self.assertEqual(errors, [])
