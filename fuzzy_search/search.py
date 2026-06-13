from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .db import connect, get_words, record_search
from .edit_distance import edit_distance


@dataclass(frozen=True)
class SearchResult:
    word: str
    distance: int


def search(database_path: Path, query: str, limit: int = 5) -> list[SearchResult]:
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("query must not be empty")

    with connect(database_path) as connection:
        words = get_words(connection)
        results = [
            SearchResult(word=word, distance=edit_distance(cleaned_query, word))
            for word in words
        ]
        results.sort(key=lambda result: (result.distance, result.word))
        top_matches = results[:limit]
        record_search(connection, cleaned_query)

    return top_matches
