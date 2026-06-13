import tempfile
import unittest
from pathlib import Path

from fuzzy_search.db import connect, get_search_history, initialize_database
from fuzzy_search.search import search


class SearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "search.sqlite3"
        self.words_path = Path(self.temp_dir.name) / "words.txt"
        self.words_path.write_text("apple\napply\napricot\nbanana\n", encoding="utf-8")
        initialize_database(self.database_path, self.words_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_search_returns_ranked_results(self) -> None:
        results = search(self.database_path, "appel")

        self.assertEqual([result.word for result in results], ["apple", "apply", "apricot", "banana"])
        self.assertEqual(results[0].distance, 2)

    def test_search_history_is_recorded(self) -> None:
        search(self.database_path, "appel")

        with connect(self.database_path) as connection:
            history = get_search_history(connection)

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0][0], "appel")

    def test_empty_query_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            search(self.database_path, "   ")


if __name__ == "__main__":
    unittest.main()
