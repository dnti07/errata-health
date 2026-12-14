"""Authority, replay, data minimisation and request checks."""

import secrets

from backend.app.auth import COOKIE, Throttle, set_password
from backend.app.main import create_app
from tests.support import ApplicationCase


class Access(ApplicationCase):
    def test_public_routes_and_logout(self):
        c = self.client()
        self.assertEqual(c.get("config").json(), {"demo": True})
        for target in ("session", "notes/C05", "workspace", "notes/C03/history"):
            self.assertEqual(c.get(target).status_code, 401)
        response = c.post("login", json={"role": "patient"})
        self.assertIn("httponly", response.headers["set-cookie"].lower())
        self.assertIn("samesite=strict", response.headers["set-cookie"].lower())
        self.assertIn("frame-ancestors 'none'", response.headers["content-security-policy"])
        cookie = c.cookies[COOKIE]
        with self.db() as db:
            self.assertNotEqual(
                db.execute("SELECT token_hash FROM sessions").fetchone()[0], cookie
            )
        self.assertEqual(
            c.post(
                "logout", json={}, headers={"x-csrf-token": response.json()["csrf"]}
            ).status_code,
            200,
        )
        self.assertEqual(
            c.get("workspace", headers={"Cookie": f"{COOKIE}={cookie}"}).status_code, 401
        )

    def test_direct_api_access(self):
        for role in ("clinician", "laboratory", "patient", "governance"):
            c = self.client(role)
            if role != "clinician":
                self.assertEqual(c.get("notes/C05").status_code, 403)
                self.assertEqual(c.get("notes/C05/history").status_code, 403)
                self.assertEqual(
                    c.put("notes/C05", json={"version": 1, "decisions": []}).status_code, 403
                )
                self.assertEqual(
                    c.post(
                        "notes/C05/sign",
                        json={"version": 1, "attest": True, "omissions_checked": True},
                    ).status_code,
                    403,
                )
                self.assertEqual(
                    c.post("requests/1/resolve", json={"reply": "test"}).status_code, 403
                )
                self.assertEqual(
                    c.post("results/R01/acknowledge", json={"version": 1}).status_code, 403
                )
            if role != "laboratory":
                self.assertEqual(
                    c.post(
                        "results/R01/advance", json={"version": 1, "target": "received"}
                    ).status_code,
                    403,
                )
            if role != "patient":
                self.assertEqual(c.post("consent", json={"granted": False}).status_code, 403)
                self.assertEqual(
                    c.post(
                        "requests", json={"case_id": "C03", "claim_id": 1, "reason": "test"}
                    ).status_code,
                    403,
                )
            if role != "governance":
                self.assertEqual(
                    c.post("assistance", json={"enabled": False}).status_code, 403
                )
            if role == "laboratory":
                self.assertEqual(set(c.get("workspace").json()), {"role", "results"})

    def test_session_expiration_and_mode_separation(self):
        c = self.client("patient")
        locked = self.client(app=create_app(self.path, False))
        locked.cookies.update(c.cookies)
        self.assertEqual(locked.get("session").status_code, 401)
        with self.db() as db:
            db.execute("UPDATE sessions SET expires_at=0")
        self.assertEqual(c.get("workspace").status_code, 401)

    def test_request_guards(self):
        c = self.client("patient")
        body = {"granted": True}
        self.assertEqual(
            c.post(
                "consent", json=body, headers={"Origin": "https://other.invalid"}
            ).status_code,
            403,
        )
        self.assertEqual(
            c.post("consent", json=body, headers={"x-csrf-token": "wrong"}).status_code, 403
        )
        self.assertEqual(c.post("consent", content="{}").status_code, 415)
        self.assertEqual(c.post("consent", json={"extra": "x" * 65536}).status_code, 413)
        self.assertEqual(c.get("session", headers={"host": "other.invalid"}).status_code, 400)
        self.assertEqual(c.post("consent", json={"granted": 1}).status_code, 422)
        rejected = c.post("consent", json={"granted": True, "extra": "no-echo"})
        self.assertEqual(rejected.status_code, 422)
        self.assertNotIn("no-echo", rejected.text)

    def test_reject_bad_statement_edits(self):
        c = self.client("clinician")
        original = c.get("notes/C05").json()["claims"][0]["text"]
        row = {"claim_id": 1, "action": "edit", "text": "Example"}
        for data in [
            [row, row],
            [{**row, "claim_id": 5}],
            [{**row, "text": " "}],
            [{**row, "text": original}],
            [{**row, "text": "a" * 501}],
        ]:
            self.assertEqual(
                c.put("notes/C05", json={"version": 1, "decisions": data}).status_code, 422
            )
        self.assertEqual(c.get("notes/C05").json()["version"], 1)

    def test_local_passphrases_and_rotation(self):
        c = self.client(app=create_app(self.path, False))
        data = {"role": "patient"}
        self.assertEqual(c.post("login", json=data).status_code, 401)
        password = secrets.token_urlsafe(20)
        with self.db() as db:
            set_password(db, "patient", password)
        self.assertEqual(c.post("login", json={**data, "password": password}).status_code, 200)
        with self.db() as db:
            set_password(db, "patient", secrets.token_urlsafe(20))
        self.assertEqual(c.get("workspace").status_code, 401)

    def test_passphrase_limit(self):
        from fastapi import HTTPException

        limiter = Throttle()
        for i in range(6):
            limiter.allow("clinician")
        with self.assertRaises(HTTPException) as observed:
            limiter.allow("clinician")
        self.assertEqual(observed.exception.status_code, 429)
        limiter.allow("patient")
