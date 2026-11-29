import unittest

from points import is_eligible


class EligibilityTest(unittest.TestCase):
    def test_high_balance_is_eligible(self):
        self.assertTrue(is_eligible(150))

    def test_boundary_is_inclusive(self):
        self.assertTrue(is_eligible(100))

    def test_just_below_boundary_is_not_eligible(self):
        self.assertFalse(is_eligible(99))

    def test_just_above_boundary_is_eligible(self):
        self.assertTrue(is_eligible(101))


if __name__ == "__main__":
    unittest.main()
