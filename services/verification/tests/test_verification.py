"""Regressions on scripted exercise data only."""

from __future__ import annotations

import io
import json
import math
import re
import sys
import unittest
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from services.verification import (
    benchmark,
    cases,
    inspect_case,
    inspect_claim,
    schedules,
)
from services.verification.__main__ import main
from services.verification.cues import cues_for
from services.verification.evaluation import records
from services.verification.legacy import compile_study, confusion
from services.verification.metrics import detailed
from services.verification.retrieval import bm25, checked_retrieval, overlap, tfidf
from services.verification.review import omission_candidates
from services.verification.study import agreement, analyse, blank_packet, detection


class ARegression(unittest.TestCase):
    def test_001_c05_condition_relies_on_both_turns(self):
        example = cases()["C05"]
        source = [line for _, line in example["turns"]]
        self.assertEqual(tfidf(example["claims"][0]["text"], source)[0][0], 3)
        result = inspect_case(example)
        first = result["claims"][0]
        self.assertEqual(first["id"], 1)
        self.assertEqual(first["sources"], [3, 4])
        self.assertEqual(first["state"], "Dropped condition")
        self.assertIn("Condition or uncertainty", first["cues"])
        self.assertTrue(first["high_risk"])
        self.assertIn(4, result["omissions"])

    def test_002_no_key_or_case_metadata_inference(self):
        for case in cases().values():
            expected = inspect_case(case)
            bare = {
                "turns": case["turns"],
                "claims": [{"text": row["text"]} for row in case["claims"]],
            }
            self.assertEqual(expected, inspect_case(bare))
            for row in case["claims"]:
                row.update(label="bogus", why="if no", ref=999, link=0)
            self.assertEqual(expected, inspect_case(case))

    def test_one_based_unique_links_in_transcript_order(self):
        for case in cases().values():
            hints = inspect_case(case)
            self.assertEqual([r["id"] for r in hints["claims"]], [1, 2, 3, 4])
            for refs in [hints["omissions"], *(r["sources"] for r in hints["claims"])]:
                self.assertEqual(refs, sorted(set(refs)))
                self.assertTrue(all(1 <= i <= len(case["turns"]) for i in refs))


class Review(unittest.TestCase):
    def test_rule_examples(self):
        samples = [
            ("The gate is open.", "The gate is open.", "Supported"),
            ("The gate is open.", "The gate is not open.", "Contradicted"),
            (
                "The shuttle leaves Monday.",
                "The shuttle leaves Tuesday.",
                "Changed fact",
            ),
            (
                "The bus carries 14 passengers.",
                "The bus carries 41 passengers.",
                "Changed fact",
            ),
            ("The parcel weighs 50 kg.", "The parcel weighs 50 g.", "Changed fact"),
            (
                "The envelope contains a missing insurance invoice.",
                "An envelope arrived.",
                "Added detail",
            ),
            ("The envelope arrived.", "The envelope was delivered.", "Ambiguous"),
            ("The gate is open.", "The gate is open?", "Ambiguous"),
            ("The gate is open.", "The gate is open if staffed.", "Dropped condition"),
            ("The gate is open.", "A green envelope arrived.", "Missing source"),
        ]
        for text, evidence, expected in samples:
            with self.subTest(claim=text, evidence=evidence):
                self.assertEqual(inspect_claim(text, [evidence])["state"], expected)

    def test_conflicting_turns_override_matching_turn(self):
        query = "The shuttle leaves Monday."
        hint = inspect_claim(query, [query, "Correction: the shuttle leaves Friday."])
        self.assertEqual(hint["state"], "Conflicting evidence")
        self.assertEqual(hint["sources"], [1, 2])
        self.assertIn("Possible correction", hint["cues"])
        self.assertTrue(hint["high_risk"])

    def test_negative_and_numeric_cues_apply_to_verbatim_text(self):
        sample = "No consent received on 2025-03-27."
        hint = inspect_claim(sample, [sample])
        self.assertTrue(hint["high_risk"])
        self.assertEqual(hint["state"], "Supported")
        self.assertTrue(
            {"Date or time", "Consent", "Negation", "Number or quantity"} <= set(hint["cues"])
        )

    def test_deadline_and_delivery_channel_differ(self):
        deadline = inspect_claim("The form must arrive.", ["The form must arrive by Friday."])
        self.assertEqual(deadline["state"], "Dropped condition")
        ordinary = inspect_claim(
            "The form will arrive by post.", ["The form will arrive by post."]
        )
        self.assertNotIn("Condition or uncertainty", ordinary["cues"])

    def test_priority_cues(self):
        sample = "Allergy, left, pregnancy, oral medicine, mg, weekly."
        self.assertTrue(
            {
                "Allergy",
                "Pregnancy",
                "Unit",
                "Side",
                "Medicine or dose",
                "Route",
                "Frequency",
            }
            <= set(cues_for(sample))
        )

    def test_unmatched_claim_does_not_invent_a_source(self):
        hint = inspect_claim("Blue parcel", [])
        self.assertEqual(hint["sources"], [])
        self.assertEqual(hint["state"], "Missing source")
        self.assertTrue(hint["high_risk"])

    def test_reverse_coverage(self):
        self.assertEqual(
            omission_candidates(
                ["The ramp is clear.", "The desk opens Monday.", "Blue cards."],
                ["The ramp is clear.", "The desk opens."],
            ),
            [2, 3],
        )

    def test_unusable_text_is_rejected(self):
        for case in [
            {"turns": [], "claims": []},
            {"turns": [["D"]], "claims": [{"text": "Hello."}]},
            {},
        ]:
            with self.assertRaises(ValueError):
                inspect_case(case)
        for text, docs in [("", []), ("Test", [" "]), ("Test", "bad type")]:
            with self.assertRaises(ValueError):
                inspect_claim(text, docs)


class Retrieval(unittest.TestCase):
    def test_order_and_zero_scores(self):
        for method in (tfidf, overlap, bm25):
            self.assertEqual(
                checked_retrieval(method, "counter", ["counter", "queue", "counter"]),
                [1, 3],
            )
            self.assertEqual(method("counter", ["the", "a"]), [])
            self.assertEqual(method("counter", []), [])

    def test_invalid_adapter(self):
        for ranking in (
            [(0, 1)],
            [(3, 1)],
            [(1, 0)],
            [(1, math.nan)],
            [(1, math.inf)],
            [(True, 2)],
            [(1, 4), (1, 3)],
            [(1, 3), (2, 4)],
        ):
            with self.assertRaises(ValueError):
                inspect_claim(
                    "Blue",
                    ["Blue", "Grey"],
                    retriever=lambda q, d, result=ranking: result,
                )

    def test_aggregate_matches_rows(self):
        result, rows = benchmark(), records(cases())
        self.assertEqual(result["n"], len(rows))
        self.assertEqual((result["top1"], result["overlap"], result["bm25"]), (43, 42, 43))
        self.assertEqual((result["flawed_hits"], result["flawed"]), (13, 18))
        self.assertEqual(
            result["context_hits"], sum(r["target"] in r["context"] for r in rows)
        )
        self.assertEqual(result["context_lines"], sum(len(r["context"]) for r in rows))

    def test_resampling_and_abstentions(self):
        report = detailed()
        self.assertEqual(report, detailed())
        self.assertEqual(report["claims"], 48)
        self.assertEqual(report["retrieval"]["context"]["hits"], 46)
        self.assertEqual(report["retrieval"]["top_two"]["lines"], 73)
        stats = report["provisional_verification"]
        self.assertEqual(stats["issued"] + stats["abstained"], report["claims"])
        self.assertIsNone(stats["abstention_precision"])
        self.assertIsNone(stats["omission_recall"])


class Study(unittest.TestCase):
    def test_offline_exercise_uses_original_key(self):
        root = Path(__file__).resolve().parents[3]
        page = (root / "study" / "Errata-Study.html").read_text(encoding="utf-8")
        source = re.search(r"window\.STUDY=(\{.*\})", page)
        self.assertIsNotNone(source)
        self.assertEqual(json.loads(source.group(1)), compile_study())
        self.assertNotIn("fetch(", page)

    def test_schedule_balance(self):
        bank = cases()
        routes = schedules(bank)
        self.assertEqual(len(routes), 144)
        self.assertEqual(len({json.dumps(r) for r in routes}), 144)
        for route in routes:
            frequencies = {
                mode: Counter(
                    row["label"]
                    for cid, m in route
                    if m == mode
                    for row in bank[cid]["claims"]
                )
                for mode in ("plain", "linked")
            }
            self.assertEqual(frequencies["linked"], frequencies["plain"])
            self.assertEqual(frequencies["plain"]["keep"], 5)

    def test_legacy_replay_recomputes_scores(self):
        study = compile_study()
        self.assertEqual(study["revision"], "a7cc2749b25d")
        payload = {
            "version": "1.0",
            "revision": study["revision"],
            "route": 0,
            "attempts": [
                {"case": c, "mode": m, "mask": 0, "opened": 0, "ms": 800, "tp": 99}
                for c, m in study["routes"][0]
            ],
        }
        result = analyse(payload)
        self.assertEqual(result["total"]["fn"], 6)
        self.assertEqual(result["total"]["tp"], 0)
        self.assertIsNone(result["total"]["precision"])
        self.assertEqual(result["linked"]["mean_ms_per_statement"], 200)
        payload["attempts"][0]["opened"] = 1
        with self.assertRaises(ValueError):
            analyse(payload)

    def test_out_of_range_masks(self):
        for mask in (True, 16, -1, "0"):
            with self.assertRaises(ValueError):
                confusion([], mask)

    def test_annotation_packet_is_blind(self):
        with (
            patch.object(sys, "argv", ["verification", "packet"]),
            redirect_stdout(io.StringIO()) as output,
        ):
            main()
        packet = json.loads(output.getvalue())
        self.assertEqual(packet, blank_packet(cases()))
        self.assertEqual(len(packet), 48)
        for row in packet:
            self.assertEqual(set(row), {"item", "claim", "turns", "label", "ref"})
            self.assertIsNone(row["label"])
            self.assertIsNone(row["ref"])
        with self.assertRaises(ValueError):
            agreement(packet, packet)

    def test_kappa_and_disagreement_ids(self):
        a = blank_packet(cases())[:4]
        for row, label in zip(a, ["keep", "keep", "lost", "lost"], strict=True):
            row.update(label=label, ref=1)
        b = deepcopy(a)
        b[0]["label"] = "lost"
        b[1]["ref"] = 2
        result = agreement(a, list(reversed(b)))
        self.assertEqual(result["observed"], 0.75)
        self.assertEqual(result["kappa"], 0.5)
        self.assertEqual(result["reference_agreement"], 0.75)
        self.assertEqual(result["adjudicate"], sorted([row["item"] for row in a[:2]]))
        self.assertIsNone(agreement(a[:1], a[:1])["kappa"])
        b[0]["claim"] += " revised"
        with self.assertRaises(ValueError):
            agreement(a, b)

    def test_detection_extremes(self):
        performance = detection(6, 0, 0, 6)
        self.assertGreater(performance["d_prime"], 0)
        self.assertAlmostEqual(performance["criterion"], 0)
        self.assertEqual(detection(1, 1, 1, 1)["d_prime"], 0)
        with self.assertRaises(ValueError):
            detection(0, 1, 0, 3)


if __name__ == "__main__":
    unittest.main()
