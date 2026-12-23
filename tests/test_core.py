import unittest

from warehouse_study.core import (
    BAY,
    HORIZON,
    POLICIES,
    ROBOTS,
    SEEDS,
    is_safe_transition,
    neighbors,
    simulate_episode,
)


class WarehouseCoreTests(unittest.TestCase):
    def test_geometry_and_passing_bay(self):
        self.assertEqual(neighbors(0), (1,))
        self.assertEqual(neighbors(6), (5,))
        self.assertEqual(neighbors(3), (2, 4, BAY))
        self.assertEqual(neighbors(BAY), (3,))

    def test_collision_checker(self):
        self.assertTrue(is_safe_transition((0, 6), (1, 5)))
        self.assertTrue(is_safe_transition((3, 2), (BAY, 3)))
        self.assertFalse(is_safe_transition((2, 3), (3, 3)))
        self.assertFalse(is_safe_transition((2, 3), (3, 2)))
        self.assertFalse(is_safe_transition((0, 6), (2, 5)))
        self.assertTrue(is_safe_transition((0, 6), (0, 6)))

    def test_known_trial(self):
        intent = simulate_episode(0, 6, "intent_sharing")
        central = simulate_episode(0, 6, "central_reservation")
        reactive = simulate_episode(0, 6, "reactive_no_intent")
        self.assertEqual(intent["collision_violations"], 0)
        self.assertEqual(intent["deadlock"], 0)
        self.assertEqual(intent["starvation"], 0)
        self.assertGreater(intent["deliveries_total"], 10)
        self.assertEqual(central["deliveries_total"], intent["deliveries_total"])
        self.assertEqual(central["collision_violations"], 0)
        self.assertEqual(reactive["deadlock"], 1)
        self.assertEqual(reactive["deliveries_total"], 0)

    def test_all_policies_reproducible_and_collision_free(self):
        for policy in POLICIES:
            a = simulate_episode(1, 5, policy)
            b = simulate_episode(1, 5, policy)
            self.assertEqual(a, b)
            self.assertEqual(a["collision_violations"], 0)
            self.assertEqual(a["planner_evaluations_per_tick"], 2)
            self.assertGreaterEqual(a["deliveries_total"], 0)
            self.assertGreater(a["mean_cycle_time"], 0.0)
            self.assertTrue(1 <= a["tail_delay"] <= HORIZON)
            self.assertIn(a["deadlock"], (0, 1))
            self.assertIn(a["starvation"], (0, 1))
        with self.assertRaises(ValueError):
            simulate_episode(0, 6, "unknown")

    def test_intent_and_central_match_on_multiple_starts(self):
        for left, right in ((0, 6), (1, 5), (0, 5), (1, 6)):
            intent = simulate_episode(left, right, "intent_sharing")
            central = simulate_episode(left, right, "central_reservation")
            for key in ("deliveries_total", "tail_delay", "deadlock", "starvation", "collision_violations"):
                self.assertEqual(intent[key], central[key])


if __name__ == "__main__":
    unittest.main()
