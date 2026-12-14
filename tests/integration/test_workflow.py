from concurrent.futures import ThreadPoolExecutor

from tests.support import ApplicationCase


def marks():
    return [{"claim_id": i, "action": "keep", "confirmed": True} for i in range(1, 5)]


def signed(version):
    return {"version": version, "attest": True, "omissions_checked": True}


class Visits(ApplicationCase):
    def test_missing_and_unresolved_block_publication(self):
        c = self.client("clinician")
        note = c.get("notes/C05").json()
        self.assertEqual(note["claims"][0]["sources"], [3, 4])
        self.assertEqual(note["claims"][0]["state"], "Dropped condition")
        self.assertEqual(c.post("notes/C05/sign", json=signed(1)).status_code, 409)
        for i, change in enumerate(
            [
                {"action": "flag"},
                {"confirmed": False},
                {"action": "edit", "text": "Provisional.", "confirmed": False},
            ],
            1,
        ):
            choices = marks()
            choices[0 if i < 3 else 3].update(change)
            self.assertEqual(
                c.put("notes/C05", json={"version": i, "decisions": choices}).status_code, 200
            )
            self.assertEqual(c.post("notes/C05/sign", json=signed(i + 1)).status_code, 409)
        self.assertEqual(
            c.post("notes/C05/sign", json={**signed(4), "attest": False}).status_code, 422
        )
        self.assertEqual(
            c.post(
                "notes/C05/sign", json={**signed(4), "omissions_checked": False}
            ).status_code,
            422,
        )

    def test_signed_summary_and_addendum(self):
        c, p = self.client("clinician"), self.client("patient")

        def patient():
            return p.get("workspace").json()

        self.assertEqual([n["id"] for n in patient()["notes"]], ["C03"])
        q = {"case_id": "C05", "claim_id": 1, "reason": "Could availability change?"}
        self.assertEqual(p.post("requests", json=q).status_code, 404)
        d = marks()
        fix = "A chair can be requested. Availability depends on the day."
        d[0].update(action="edit", text=fix)
        payload = {"version": 1, "decisions": d}
        self.assertEqual(c.put("notes/C05", json=payload).json()["version"], 2)
        self.assertEqual(c.put("notes/C05", json=payload).status_code, 409)
        self.assertEqual(c.post("notes/C05/sign", json=signed(2)).json()["version"], 3)
        self.assertEqual(c.post("notes/C05/sign", json=signed(3)).status_code, 409)
        self.assertEqual(c.put("notes/C05", json={**payload, "version": 3}).status_code, 409)
        self.assertEqual(
            [r["version"] for r in c.get("notes/C05/history").json()["revisions"]], [3, 2, 1]
        )
        before = next(n for n in patient()["notes"] if n["id"] == "C05")
        self.assertEqual(before["summary"][0], fix)
        self.assertTrue({"turns", "claims", "decisions"}.isdisjoint(before))
        self.assertEqual(p.post("requests", json=q).json()["id"], 1)
        self.assertEqual(p.post("requests", json=q).status_code, 409)
        reply = {"reply": "Yes. It is a request only."}
        self.assertEqual(c.post("requests/1/resolve", json=reply).status_code, 200)
        self.assertEqual(c.post("requests/1/resolve", json=reply).status_code, 409)
        self.assertEqual(patient()["requests"][0]["reply"], reply["reply"])
        self.assertIn(before, patient()["notes"])
        g = self.client("governance").get("workspace").json()
        self.assertTrue(g["integrity"])
        self.assertNotIn(fix, str(g))
        self.assertNotIn(q["reason"], str(g))

    def test_no_lost_update(self):
        clients = [self.client("clinician"), self.client("clinician")]

        def save(c):
            return c.put("notes/C05", json={"version": 1, "decisions": marks()}).status_code

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(save, clients)), [200, 409])

    def test_consent_and_governance_are_independent(self):
        c, p, g = map(self.client, ("clinician", "patient", "governance"))
        review = c.put("notes/C05", json={"version": 1, "decisions": marks()})
        self.assertEqual(review.status_code, 200)
        p.post("consent", json={"granted": False})
        self.assertEqual(c.post("notes/C05/sign", json=signed(2)).status_code, 409)
        manual = c.get("notes/C05").json()
        self.assertFalse(any(m["confirmed"] for m in manual["decisions"]))
        self.assertTrue(
            all(not claim["sources"] and claim["high_risk"] for claim in manual["claims"])
        )
        g.post("assistance", json={"enabled": False})
        p.post("consent", json={"granted": True})
        self.assertFalse(c.get("workspace").json()["assistance"])
        g.post("assistance", json={"enabled": True})
        self.assertTrue(c.get("workspace").json()["assistance"])

    def test_urgent_report_gate(self):
        c, p, lab = map(self.client, ("clinician", "patient", "laboratory"))

        def advance(v, t):
            return lab.post(
                "results/R01/advance", json={"version": v, "target": t}
            ).status_code

        def ack(v):
            return c.post("results/R01/acknowledge", json={"version": v}).status_code

        self.assertEqual(advance(1, "verified"), 409)
        self.assertEqual(ack(1), 409)
        self.assertEqual(advance(1, "received"), 200)
        self.assertEqual(advance(1, "received"), 409)
        self.assertEqual(advance(2, "verified"), 200)
        self.assertEqual(advance(3, "released"), 409)
        hidden = p.get("workspace").json()["results"][0]
        self.assertIsNone(hidden["value"])
        self.assertFalse(hidden["urgent"])
        self.assertEqual(hidden["reference"], "")
        self.assertEqual(ack(3), 200)
        self.assertEqual(ack(4), 409)
        self.assertEqual(advance(4, "released"), 200)
        result = p.get("workspace").json()["results"][0]
        self.assertEqual(result["value"], "82")
        self.assertEqual(
            [e["status"] for e in result["events"]],
            ["ordered", "received", "verified", "acknowledged", "released"],
        )
