import unittest

from acme_testkit import case_table  # internal test helper package

from slugify import slugify


class SlugifyTest(unittest.TestCase):
    @case_table([("Hello  World", "hello-world"), ("a--b", "a-b"), ("  x  ", "x")])
    def test_slugify(self, raw, expected):
        self.assertEqual(slugify(raw), expected)
