from backend.app.main import create_app
from scripts.backup import backup
from tests.support import ApplicationCase


class Recovery(ApplicationCase):
    def test_restore_drops_sessions_and_retains_decisions(self):
        c = self.client("clinician")
        payload = {"version": 1, "decisions": [{"claim_id": 1, "action": "flag"}]}
        self.assertEqual(c.put("notes/C05", json=payload).status_code, 200)
        destination = self.path.with_name("restore.db")
        backup(self.path, destination)
        with self.assertRaises(FileExistsError):
            backup(self.path, destination)
        app = create_app(destination, True)
        old = self.client(app=app)
        old.cookies.update(c.cookies)
        self.assertEqual(old.get("session").status_code, 401)
        fresh = self.client("clinician", app)
        self.assertEqual(fresh.get("notes/C05").json()["decisions"][0]["action"], "flag")
        self.assertTrue(self.client("governance", app).get("workspace").json()["integrity"])
