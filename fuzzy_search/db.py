from __future__ import annotations

from contextlib import contextmanager
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    searched_at TEXT NOT NULL
);
"""


@contextmanager
def connect(database_path: Path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(database_path: Path, words_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)

    with connect(database_path) as connection:
        connection.executescript(SCHEMA)
        words = load_words(words_path)
        connection.execute("DELETE FROM words")
        connection.executemany("INSERT INTO words (word) VALUES (?)", ((word,) for word in words))


def load_words(words_path: Path) -> list[str]:
    words: list[str] = []
    seen: set[str] = set()

    for raw_line in words_path.read_text(encoding="utf-8").splitlines():
        word = raw_line.strip()
        if not word:
            continue
        normalized = word.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        words.append(normalized)

    return words


def get_words(connection: sqlite3.Connection) -> list[str]:
    rows = connection.execute("SELECT word FROM words ORDER BY word ASC").fetchall()
    return [row["word"] for row in rows]


def record_search(connection: sqlite3.Connection, query: str) -> None:
    searched_at = datetime.now(timezone.utc).isoformat()
    connection.execute(
        "INSERT INTO search_history (query, searched_at) VALUES (?, ?)",
        (query, searched_at),
    )
    connection.commit()


def get_search_history(connection: sqlite3.Connection) -> list[tuple[str, str]]:
    rows = connection.execute(
        "SELECT query, searched_at FROM search_history ORDER BY id DESC"
    ).fetchall()
    return [(row["query"], row["searched_at"]) for row in rows]
