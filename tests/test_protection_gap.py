import unittest

from modules.protection_gap import calculate_family_protection


class ProtectionGapTests(unittest.TestCase):
    def test_calculates_health_and_life_gaps(self):
        result = calculate_family_protection(
            [
                {"age": 30, "income": 600000},
                {"age": 25, "income": 0},
            ],
            existing_health_cover=500000,
            existing_life_cover=1000000,
            outstanding_obligations=200000,
        )

        self.assertEqual(result["health_requirement"], 700000)
        self.assertEqual(result["health_gap"], 200000)
        self.assertEqual(result["life_requirement"], 6200000)
        self.assertEqual(result["life_gap"], 5200000)
        self.assertGreater(result["protection_score"], 0)

    def test_rejects_empty_family(self):
        with self.assertRaises(ValueError):
            calculate_family_protection([])


if __name__ == "__main__":
    unittest.main()