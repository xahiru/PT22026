"""Unit tests for pure backend helpers (no database required)."""
import unittest

from app import normalize_isbn, parse_integer, MAX_COPIES, SORT_OPTIONS


class HelperTests(unittest.TestCase):
    def test_isbn_normalisation(self):
        self.assertEqual(normalize_isbn("978-0-13-235088-4"), "9780132350884")
        self.assertEqual(normalize_isbn("0-8044-2957-X"), "080442957X")

    def test_invalid_isbn_is_rejected(self):
        for value in ("", "123", "abcdefghij", "97801323508845"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_isbn(value)

    def test_parse_integer(self):
        self.assertEqual(parse_integer("12", 1, 100), 12)
        self.assertIsNone(parse_integer("0", 1, 100))
        self.assertIsNone(parse_integer("12.5", 1, 100))
        self.assertIsNone(parse_integer(True, 0, 100))
        self.assertIsNone(parse_integer("", 1, 100))

    def test_sort_whitelist(self):
        self.assertEqual(set(SORT_OPTIONS), {"title", "author", "year", "recent"})
        self.assertLessEqual(MAX_COPIES, 100)


if __name__ == "__main__":
    unittest.main()
