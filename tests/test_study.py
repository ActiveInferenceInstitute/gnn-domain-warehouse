import json
import tempfile
import unittest
from pathlib import Path

from warehouse_study import study
from warehouse_study.core import POLICIES, SEEDS


class WarehouseStudyTests(unittest.TestCase):
    def test_protocol_declares_equal_compute_and_boundary(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["aisle"]["episodes"], SEEDS)
        self.assertEqual(protocol["equal_compute_information"]["planner_evaluations_per_tick"], 2)
        self.assertEqual(set(protocol["policies"]), set(POLICIES))
        self.assertIn("MAPF", " ".join(protocol["limitations"]))

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["all_collision_free"])
            self.assertTrue(gate["all_planner_evaluations_equal"])
            self.assertTrue(gate["known_trial_collision_free"])
            self.assertTrue(gate["central_matches_intent_all_episodes"])
            self.assertEqual(gate["episode_rows"], SEEDS * len(POLICIES))
            self.assertIn("reactive_no_intent", analysis["policies"])
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
