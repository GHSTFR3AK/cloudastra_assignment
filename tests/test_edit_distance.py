import unittest

from fuzzy_search.edit_distance import edit_distance


class EditDistanceTests(unittest.TestCase):
    def test_exact_match(self) -> None:
        self.assertEqual(edit_distance("apple", "apple"), 0)

    def test_single_insertion(self) -> None:
        self.assertEqual(edit_distance("apple", "apples"), 1)

    def test_single_deletion(self) -> None:
        self.assertEqual(edit_distance("apples", "apple"), 1)

    def test_single_substitution(self) -> None:
        self.assertEqual(edit_distance("appel", "apple"), 2)

    def test_case_insensitive(self) -> None:
        self.assertEqual(edit_distance("AppLe", "apple"), 0)


if __name__ == "__main__":
    unittest.main()
