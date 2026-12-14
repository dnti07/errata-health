"""Drive the compiled client against a fresh local API and synthetic SQLite store."""

from __future__ import annotations

import os
import socket
import threading
import time
import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from playwright.sync_api import expect, sync_playwright

from backend.app.main import create_app

ROOT = Path(__file__).resolve().parents[2]
AXE = ROOT / "frontend" / "node_modules" / "axe-core" / "axe.min.js"
ASSETS = ROOT / "frontend" / "dist" / "index.html"
WIDTHS = (320, 390, 768, 1440)


@contextmanager
def local_app():
    """Bind one local port before starting uvicorn to avoid port allocation races."""
    with TemporaryDirectory() as tmp, socket.socket() as bound:
        bound.bind(("127.0.0.1", 0))
        address = f"http://127.0.0.1:{bound.getsockname()[1]}"
        app = create_app(db_path=Path(tmp) / "synthetic.sqlite3", demo=True)
        config = uvicorn.Config(app, log_level="warning", access_log=False, ws="none")
        server = uvicorn.Server(config)
        thread = threading.Thread(target=server.run, kwargs={"sockets": [bound]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 15
            while not server.started:
                if not thread.is_alive() or time.monotonic() > deadline:
                    raise RuntimeError("The local test server did not start.")
                time.sleep(0.025)
            yield address
        finally:
            server.should_exit = True
            thread.join(timeout=8)
            if thread.is_alive():
                raise RuntimeError("The local test server failed to stop.")


class BrowserWorkflows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not ASSETS.is_file() or not AXE.is_file():
            raise RuntimeError("Run npm ci and npm run build from frontend first.")
        engine = sync_playwright().start()
        cls.addClassCleanup(engine.stop)
        cls.browser = engine.chromium.launch(executable_path=os.environ.get("ERRATA_CHROME"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.url = self.enterContext(local_app())
        self.context = self.browser.new_context(
            viewport={"width": 1440, "height": 950}, reduced_motion="reduce"
        )
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.page.set_default_timeout(8000)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        if "accessibility" in self._testMethodName:
            self.page.add_init_script(path=AXE)
        self.page.goto(self.url)
        self.by_id = self.page.get_by_test_id
        expect(self.by_id("role-clinician")).to_be_visible()

    def tearDown(self):
        self.assertEqual(self.errors, [], "JavaScript errors were reported by the browser.")

    def login(self, role):
        with self.page.expect_response("**/api/v1/workspace") as response:
            self.by_id("role-" + role).click()
        self.assertTrue(response.value.ok)
        expect(self.by_id("logout")).to_be_visible()
        expect(self.page.get_by_role("heading", level=1)).to_be_visible()
        return response.value.json()

    def logout(self):
        self.by_id("logout").click()
        expect(self.by_id("role-patient")).to_be_visible()

    def write(self, test_id, endpoint):
        with self.page.expect_response(
            lambda r: (
                r.url.endswith("/api/v1/" + endpoint) and r.request.method in {"POST", "PUT"}
            )
        ) as handle:
            self.by_id(test_id).click()
        result = handle.value
        self.assertTrue(result.ok, f"{endpoint} returned {result.status}")
        expect(self.by_id("logout")).to_be_enabled()
        return result.json() if result.status != 204 else None

    def check_layout(self, name="results"):
        self.page.evaluate("document.fonts.ready")
        for width in WIDTHS:
            self.page.set_viewport_size({"width": width, "height": 850})
            overflow = self.page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
            )
            self.assertLessEqual(overflow, 1, f"{name} is too wide at {width}px")

    def test_review_sign_request_addendum(self):
        initial = self.login("patient")
        self.assertNotIn("C05", [note["id"] for note in initial["notes"]])
        self.logout()
        self.login("clinician")
        self.by_id("case-picker").select_option("C05")
        expect(self.by_id("source-1")).to_be_disabled()
        self.by_id("flag-1").click()
        self.by_id("source-1").click()
        expect(self.by_id("source-1")).to_have_attribute("aria-expanded", "true")
        expect(self.page.get_by_text("Draft cue", exact=False)).to_be_visible()
        self.write("save-note", "notes/C05")
        expect(self.by_id("flag-1")).to_have_attribute("aria-pressed", "true")
        expect(self.by_id("sign-note")).to_be_disabled()
        self.by_id("edit-1").click()
        corrected = "A wheelchair can be requested. Availability depends on the day."
        self.by_id("edit-text-1").fill(corrected)
        expect(self.by_id("confirm-1")).to_be_visible()
        for claim in range(1, 5):
            if claim != 1:
                self.by_id(f"keep-{claim}").click()
            gate = self.by_id(f"confirm-{claim}")
            if gate.is_visible():
                gate.check()
        self.write("save-note", "notes/C05")
        expect(self.by_id("omissions-checked")).to_be_enabled()
        self.by_id("omissions-checked").check()
        expect(self.by_id("sign-note")).to_be_disabled()
        self.by_id("attest").check()
        self.write("sign-note", "notes/C05/sign")
        self.logout()
        patient = self.login("patient")
        signed = next(n for n in patient["notes"] if n["id"] == "C05")
        self.assertEqual(signed["summary"][0], corrected)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.by_id("request-C05-1").click()
        question = "Please clarify whether the request has been placed."
        self.by_id("reason").fill(question)
        request = self.write("send-request", "requests")
        entry = request["id"]
        self.logout()
        self.login("clinician")
        self.by_id("tab-requests").click()
        expect(self.page.get_by_text(question, exact=False).first).to_be_visible()
        reply = "The note records a request, with availability still pending."
        self.by_id(f"reply-{entry}").fill(reply)
        self.write(f"resolve-{entry}", f"requests/{entry}/resolve")
        self.logout()
        self.login("patient")
        self.by_id("tab-requests").click()
        expect(self.page.get_by_text(reply, exact=False).first).to_be_visible()
        self.logout()
        audit = self.login("governance")
        self.assertTrue(audit["integrity"])
        actual = [row["action"] for row in audit["audit"]]
        for event in ("review.signed", "correction.requested", "correction.answered"):
            self.assertIn(event, actual)
        self.assertNotIn(question, self.page.locator("body").inner_text())

    def test_edit_confirmation_and_concurrent_withdrawal(self):
        """A separate browser withdraws consent while a saved draft is open."""
        self.login("clinician")
        self.by_id("case-picker").select_option("C05")
        for claim in (1, 2, 3, 4):
            self.by_id(f"keep-{claim}").click()
            if claim in (1, 2):
                self.by_id(f"confirm-{claim}").check()
        expect(self.by_id("confirm-3")).to_have_count(0)
        self.by_id("edit-3").click()
        expect(self.by_id("save-note")).to_be_disabled()
        self.by_id("edit-text-3").fill("There is a ramp by the west gate.")
        self.by_id("confirm-3").check()
        replacement = "The west gate has a ramp near the bus stop."
        self.by_id("edit-text-3").fill(replacement)
        expect(self.by_id("confirm-3")).not_to_be_checked()
        self.write("save-note", "notes/C05")
        expect(self.by_id("omissions-checked")).to_be_disabled()
        self.by_id("confirm-3").check()
        self.write("save-note", "notes/C05")
        self.by_id("omissions-checked").check()
        self.by_id("attest").check()
        expect(self.by_id("sign-note")).to_be_enabled()

        other = self.browser.new_context()
        self.addCleanup(other.close)
        patient = other.new_page()
        patient.set_default_timeout(8000)
        patient.goto(self.url)
        patient.get_by_test_id("role-patient").click()
        patient.get_by_test_id("tab-consent").click()
        with patient.expect_response("**/api/v1/consent") as change:
            patient.get_by_test_id("consent").click()
        self.assertTrue(change.value.ok)
        with self.page.expect_response("**/api/v1/notes/C05/sign") as attempt:
            self.by_id("sign-note").click()
        self.assertEqual(attempt.value.status, 409)
        expect(self.page.get_by_role("alert")).to_be_visible()
        self.page.get_by_role("button", name="Refresh workspace").click()
        expect(self.page.get_by_text("Manual coverage", exact=True)).to_be_visible()
        expect(self.by_id("source-1")).to_have_count(0)
        expect(self.by_id("edit-text-3")).to_have_value(replacement)
        expect(self.by_id("confirm-3")).not_to_be_checked()
        expect(self.by_id("sign-note")).to_be_disabled()

    def test_urgent_report_release(self):
        self.page.set_viewport_size({"width": 768, "height": 960})
        self.login("laboratory")
        self.write("advance-R01-received", "results/R01/advance")
        self.write("advance-R01-verified", "results/R01/advance")
        release = self.by_id("advance-R01-released")
        if release.count():
            expect(release).to_be_disabled()
        self.logout()
        pending = self.login("patient")
        entry = next(r for r in pending["results"] if r["id"] == "R01")
        self.assertEqual(entry["status"], "verified")
        self.assertIsNone(entry["value"])
        self.logout()
        self.login("clinician")
        self.by_id("tab-results").click()
        self.write("acknowledge-R01", "results/R01/acknowledge")
        self.logout()
        self.login("laboratory")
        self.write("advance-R01-released", "results/R01/advance")
        self.logout()
        final = self.login("patient")
        self.by_id("tab-results").click()
        entry = next(r for r in final["results"] if r["id"] == "R01")
        self.assertEqual(entry["status"], "released")
        self.assertIsNotNone(entry["value"])
        expect(self.page.get_by_text(str(entry["value"]), exact=False).first).to_be_visible()
        self.check_layout()

    def test_consent_and_global_setting(self):
        initial = self.login("patient")
        self.assertTrue(initial["consent"])
        self.by_id("tab-consent").click()
        self.write("consent", "consent")
        self.logout()
        self.assertFalse(self.login("clinician")["assistance"])
        self.logout()
        self.login("patient")
        self.by_id("tab-consent").click()
        self.write("consent", "consent")
        self.logout()
        self.assertTrue(self.login("governance")["assistance"])
        self.write("assistance", "assistance")
        self.logout()
        self.assertFalse(self.login("clinician")["assistance"])

    def test_keyboard_dialog_and_reload(self):
        about = self.page.get_by_role("button", name="About the study")
        about.focus()
        self.page.keyboard.press("Enter")
        expect(self.page.get_by_role("dialog")).to_be_visible()
        self.page.keyboard.press("Escape")
        expect(self.page.get_by_role("dialog")).not_to_be_visible()
        expect(about).to_be_focused()
        self.by_id("role-patient").focus()
        self.page.keyboard.press("Enter")
        expect(self.by_id("tab-notes")).to_be_visible()
        self.page.reload()
        expect(self.by_id("tab-notes")).to_be_visible()
        self.logout()
        self.page.reload()
        expect(self.by_id("role-clinician")).to_be_visible()

    def test_accessibility_and_responsive_shell(self):
        """Scan real views with the locally pinned axe library. Retain all A/AA failures."""
        problems = {}

        def assess(name):
            self.check_layout(name)
            for width in (320, 1440):
                self.page.set_viewport_size({"width": width, "height": 850})
                findings = self.page.evaluate(
                    """async () => {
                  const {violations} = await window.axe.run(document, {
                    runOnly: {type:'tag', values:[
                      'wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'
                    ]}
                  });
                  return violations.map(v=>({id:v.id,nodes:v.nodes.slice(0,4)
                   .map(n=>[n.target,n.failureSummary])}));
                }"""
                )
                if findings:
                    problems[(name, width)] = findings

        assess("entry")
        for role in ("clinician", "patient", "laboratory", "governance"):
            self.login(role)
            if role == "clinician":
                expect(self.by_id("edit-1")).to_be_visible()
            assess(role)
            self.page.get_by_role("button", name="Use dark theme").click()
            assess(role + "-dark")
            if role in ("patient", "clinician"):
                self.by_id("tab-results").click()
                assess(role + "-results-dark")
                self.page.get_by_role("button", name="Use light theme").click()
                assess(role + "-results")
            if role == "patient":
                self.by_id("tab-consent").click()
                assess("consent")
            self.logout()
        self.assertFalse(problems, problems)


if __name__ == "__main__":
    unittest.main()
