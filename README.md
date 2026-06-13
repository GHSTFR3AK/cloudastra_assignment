# Fuzzy Search Service

This is a small SQLite-backed fuzzy search demo written in Python. It loads words from `words.txt` into a database, compares a user query against every stored word with a hand-written edit-distance function, returns the top 5 closest matches, and saves each successful search to history.

## How it works

1. On first run, the app creates a SQLite database in `data/fuzzy_search.sqlite3`.
2. It creates two tables: one for the word list and one for search history.
3. The seed words are read from `words.txt` and inserted into the `words` table.
4. When you search, the app loads all stored words from the database, calculates edit distance for each one, sorts by smallest distance, and prints the top 5 matches.
5. Every valid search query is written to `search_history` with a UTC timestamp.

## Edit distance

I implemented Levenshtein distance with dynamic programming. The code builds the answer one row at a time. Each cell represents the cheapest cost to transform the left prefix into the right prefix. For each pair of characters, it considers three options:

- insert a character
- delete a character
- replace a character

The function picks the cheapest of those three. This is repeated until the full matrix has been processed. I also normalize both words to lowercase so searches are case-insensitive.

## Database schema

`words`

- `id`: integer primary key
- `word`: unique text value

`search_history`

- `id`: integer primary key
- `query`: searched text
- `searched_at`: UTC timestamp in ISO format

## Run it

### As a CLI tool

Initialize the database and seed the word list:

```bash
python -m fuzzy_search init-db
```

Search for a word:

```bash
python -m fuzzy_search search appel
```

You can also use the shorthand form:

```bash
python -m fuzzy_search appel
```

Show search history:

```bash
python -m fuzzy_search history
```

### As a Web API

Install FastAPI and Uvicorn:

```bash
pip install fastapi uvicorn
```

Run the FastAPI server:

```bash
uvicorn fuzzy_search.api:app --reload --port 5000
```

The API will be available at `http://localhost:5000`. The interactive API documentation is at `http://localhost:5000/docs`.

#### API Endpoints

**POST /init**

Initialize or reseed the database from `words.txt`.

```bash
curl -X POST http://localhost:5000/init
```

Response:
```json
{"status": "success", "message": "Database initialized at ..."}
```

**POST /search**

Search for a word and return top 5 closest matches.

```bash
curl -X POST http://localhost:5000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "appel"}'
```

Response:
```json
{
  "status": "success",
  "query": "appel",
  "results": [
    {"word": "apple", "distance": 2},
    {"word": "apples", "distance": 2},
    {"word": "applet", "distance": 2},
    {"word": "apply", "distance": 2},
    {"word": "carpet", "distance": 3}
  ]
}
```

**GET /history**

Retrieve the search history.

```bash
curl http://localhost:5000/history
```

Response:
```json
{
  "status": "success",
  "history": [
    {"query": "appel", "searched_at": "2026-06-14T10:30:45.123456+00:00"},
    {"query": "accodate", "searched_at": "2026-06-14T10:29:12.654321+00:00"}
  ]
}
```

**GET /health**

Simple health check.

```bash
curl http://localhost:5000/health
```

Response:
```json
{"status": "ok"}
```

## Tests

Run the tests with:

```bash
python -m unittest discover -s tests
```

## Notes and assumptions

The app reads its search corpus from the root `words.txt` file. If you have a different assignment-provided list, replace that file and rerun `init-db` to seed the database again.

## If the word list had one million words

This implementation would become slow because it compares the query against every stored word. To handle a much larger list, I would first add an index-friendly candidate filter, such as a prefix or trigram strategy, so the edit-distance function only runs on a much smaller set of likely matches. Another option would be a specialized full-text or trigram index in PostgreSQL.

## If I had 2 more days

I would first add a small API layer and better persistence tooling, because that would make the service easier to integrate and demo. After that, I would improve search efficiency with candidate pre-filtering and add more tests around tie-breaking and history persistence.
