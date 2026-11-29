import unittest

from importer.repository import InMemoryUserRepository
from importer.service import import_users


class ImportUsersTest(unittest.TestCase):
    def test_imports_valid_rows(self):
        repo = InMemoryUserRepository()
        result = import_users("email,age\na@example.com,30\nb@example.com,41\n", repo)
        self.assertEqual(result, {"imported": 2})
        self.assertEqual(len(repo.all()), 2)

    def test_rejects_unexpected_header(self):
        with self.assertRaises(ValueError):
            import_users("mail,years\na@example.com,30\n", InMemoryUserRepository())


if __name__ == "__main__":
    unittest.main()
