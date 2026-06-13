from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .db import connect, get_search_history, initialize_database
from .search import search


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = ROOT / "data" / "fuzzy_search.sqlite3"
DEFAULT_WORDS_PATH = ROOT / "words.txt"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SQLite-backed fuzzy search demo")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="SQLite database path")
    parser.add_argument(
        "--words",
        default=str(DEFAULT_WORDS_PATH),
        help="Path to the seed word list",
    )

    subparsers = parser.add_subparsers(dest="command")
    search_parser = subparsers.add_parser("search", help="Search for a word")
    search_parser.add_argument("query", help="Word to search for")
    subparsers.add_parser("history", help="Show recent search history")
    subparsers.add_parser("init-db", help="Create and seed the database")

    return parser


def format_results(results) -> str:
    return "\n".join(f"{result.word} (distance {result.distance})" for result in results)


def main(argv: Sequence[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    else:
        argv = list(argv)

    if argv and argv[0] not in {"history", "init-db", "search", "-h", "--help"} and not argv[0].startswith("-"):
        argv = ["search", *argv]

    parser = build_parser()
    args = parser.parse_args(argv)

    database_path = Path(args.db)
    words_path = Path(args.words)
    initialize_database(database_path, words_path)

    if args.command == "init-db":
        print(f"Database initialized at {database_path}")
        return 0

    if args.command == "history":
        with connect(database_path) as connection:
            history = get_search_history(connection)
        if not history:
            print("No searches yet.")
            return 0
        for query, searched_at in history:
            print(f"{searched_at} - {query}")
        return 0

    if args.command == "search":
        try:
            results = search(database_path, args.query)
        except ValueError as error:
            parser.error(str(error))

        print(format_results(results))
        return 0

    parser.error("a search query is required")
    return 0
