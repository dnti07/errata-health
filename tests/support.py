import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from backend.app.database import transaction
from backend.app.main import create_app


class ApplicationCase(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test.db"
        self.app = create_app(self.path, demo=True)

    def client(self, role=None, app=None):
        c = TestClient(app or self.app, base_url="http://testserver/api/v1/")
        self.addCleanup(c.close)
        if role:
            response = c.post("login", json={"role": role})
            self.assertEqual(response.status_code, 200)
            c.headers["X-CSRF-Token"] = response.json()["csrf"]
        return c

    def db(self):
        return transaction(self.path)
