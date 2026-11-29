import unittest

from points import is_eligible


class EligibilityTest(unittest.TestCase):
    def test_high_balance_is_eligible(self):
        self.assertTrue(is_eligible(150))


if __name__ == "__main__":
    unittest.main()
