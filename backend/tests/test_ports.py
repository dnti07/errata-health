import base64
import unittest

from scripts.example_exchange import example
from services.adapters import ExampleDocumentReference, ReleasedText, ScriptedSource


class Ports(unittest.TestCase):
    def test_draft_has_no_answer_key(self):
        case = ScriptedSource().load("C05")
        self.assertEqual((len(case.turns), len(case.claims)), (6, 4))
        self.assertTrue(all(isinstance(t, str) for t in case.turns + case.claims))
        self.assertFalse(hasattr(case, "labels"))

    def test_document_contains_only_final_wording(self):
        output = example(ExampleDocumentReference())
        self.assertEqual(output["docStatus"], "final")
        self.assertEqual(output["resourceType"], "DocumentReference")
        text = base64.b64decode(
            output["content"][0]["attachment"]["data"], validate=True
        ).decode()
        self.assertIn("personal records", text)
        self.assertNotIn("Clinic:", text)
        self.assertEqual(len(text.splitlines()), 5)

    def test_empty_record_refused(self):
        with self.assertRaises(ValueError):
            ExampleDocumentReference().render(ReleasedText("C05", 1, (), ""))
