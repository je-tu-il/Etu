import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core_engine import calculate_legal_deadlines, calculate_indemnities, get_dossier_data

class TestEtu(unittest.TestCase):
    def test_deadlines(self):
        res = calculate_legal_deadlines("2026-11-04", 2)
        self.assertIn("date_limite_recours", res)
        self.assertIsInstance(res["jours_restants"], int)

    def test_indemnities(self):
        res = calculate_indemnities()
        self.assertGreater(res["total_general"], 2800)
        self.assertEqual(len(res["details"]), 5)
        self.assertAlmostEqual(res["total_general"], 2839.92, places=2)

    def test_dossier_data(self):
        data = get_dossier_data()
        self.assertIn("client", data)
        self.assertIn("adverse", data)
        self.assertEqual(data["client"]["siham"], "UL0000219018")

if __name__ == "__main__":
    unittest.main()
