import json
import unittest

from export import export_order


class ExportTest(unittest.TestCase):
    def test_webhook_total_is_json_number(self):
        payload = json.loads(export_order({"id": 7, "price": 100, "discount": 10}))
        self.assertEqual(payload, {"id": 7, "total": 90.0})
        self.assertIsInstance(payload["total"], float)
