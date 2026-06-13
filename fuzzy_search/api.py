from __future__ import annotations

from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from .cli import DEFAULT_DB_PATH, DEFAULT_WORDS_PATH
from .db import connect, get_search_history, initialize_database
from .search import search


app = FastAPI(title="Fuzzy Search API", version="1.0.0")


class SearchRequest(BaseModel):
    query: str


class SearchResult(BaseModel):
    word: str
    distance: int


class SearchResponse(BaseModel):
    status: str
    query: str
    results: list[SearchResult]


class HistoryEntry(BaseModel):
    query: str
    searched_at: str


class HistoryResponse(BaseModel):
    status: str
    history: list[HistoryEntry]


@app.post("/init")
def init_db() -> JSONResponse:
    """Initialize or reseed the database from words.txt."""
    try:
        initialize_database(DEFAULT_DB_PATH, DEFAULT_WORDS_PATH)
        return JSONResponse(
            {"status": "success", "message": f"Database initialized at {DEFAULT_DB_PATH}"},
            status_code=200,
        )
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.post("/search")
def search_endpoint(req: SearchRequest) -> SearchResponse:
    """Search for a word and return top 5 closest matches."""
    query = req.query.strip()

    if not query:
        raise HTTPException(status_code=400, detail="query is required")

    try:
        results = search(DEFAULT_DB_PATH, query)
        return SearchResponse(
            status="success",
            query=query,
            results=[
                SearchResult(word=result.word, distance=result.distance)
                for result in results
            ],
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/history")
def history_endpoint() -> HistoryResponse:
    """Retrieve the search history."""
    try:
        with connect(DEFAULT_DB_PATH) as connection:
            history = get_search_history(connection)

        return HistoryResponse(
            status="success",
            history=[
                HistoryEntry(query=query, searched_at=searched_at)
                for query, searched_at in history
            ],
        )
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/health")
def health() -> JSONResponse:
    """Health check endpoint."""
    return JSONResponse({"status": "ok"})
