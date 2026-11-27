# Word of the Day API

A lightweight REST API built with FastAPI and SQLite that serves a consistent daily vocabulary word while enforcing a rolling 30-day non-repetition policy.

## Features

- A single word of the day shared across all users.
- No word repetition within the previous 30 calendar days.
- Persistent word assignments across application restarts.
- Concurrency-safe word selection using SQLite transactions.
- Automatic database initialization and vocabulary seeding.
- Interactive API documentation.
- Automated tests covering business logic and edge cases.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Programming language |
| FastAPI | REST API framework |
| SQLite | Persistent storage |
| Pydantic | Response validation |
| Pytest | Automated testing |
| Uvicorn | ASGI server |
| uv | Dependency and project management |
| Ruff | Linting and formatting |

## Getting Started

### Prerequisites

- Python 3.12 or higher
- uv

### Installation

From the project root:

```bash
uv sync
```

### Running the Application

```bash
uv run uvicorn get_api.main:app --reload
```

The database and vocabulary are automatically initialized during application startup.

The server runs at http://localhost:8000.

## API Reference

### Get Word of the Day

```http
GET /word/today
```

Example request:

```bash
curl http://localhost:8000/word/today
```

Example response:

```json
{
    "date": "2026-11-27",
    "word": "Obsolete",
    "meaning": "No longer in use",
    "example": "The technology became obsolete."
}
```

### Status Codes

| Code | Description |
|---|---|
| 200 | Daily word successfully retrieved |
| 503 | No eligible vocabulary words available |

### Interactive Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Architecture

```text
Client
  |
  v
FastAPI Endpoint
  |
  v
Service Layer
  |
  v
SQLite Database
```

The application separates HTTP request handling, business logic, response validation and database operations into independent modules.

## Project Structure

```text
.
├── src/
│   └── get_api/
│       ├── __init__.py
│       ├── main.py
│       ├── database.py
│       ├── schemas.py
│       ├── seed.py
│       └── service.py
├── tests/
│   └── test_word.py
├── data/
├── pyproject.toml
├── uv.lock
└── README.md
```

## Word Selection Strategy

1. Determine the current date using UTC.
2. Start a database transaction.
3. Check whether a word has already been assigned for the current date.
4. Return the existing assignment if available.
5. Otherwise, exclude words assigned during the previous 30 calendar days.
6. Randomly select an eligible word.
7. Persist the daily assignment and commit the transaction.
8. Return the selected word.

## Concurrency Control

The application uses SQLite's `BEGIN IMMEDIATE` transaction to prevent race conditions when multiple requests attempt to generate a daily word simultaneously.

A primary key constraint on the assignment date provides an additional database-level guarantee that only one assignment can exist per day.

## Database Design

### words

- `id`: Primary key
- `word`: Unique vocabulary word
- `meaning`: Word definition
- `example`: Example usage

### daily_words

- `date`: Primary key representing the assignment date
- `word_id`: Foreign key referencing the vocabulary table

## Testing

Run the automated test suite:

```bash
uv run pytest -v
```

The test suite covers:

- Same-day consistency across 90 simulated days.
- Rolling 30-day non-repetition.
- API endpoint validation.
- Concurrent word selection using 20 threads.
- Exact 30-day exclusion boundary.
- Vocabulary exhaustion.
- Persistence across application lifecycles.

All six automated tests pass.

## Design Decisions and Limitations

- UTC is used to maintain a consistent daily boundary for all users.
- Daily assignments are generated lazily on the first request of each day.
- SQLite was chosen to minimize infrastructure and deployment complexity.
- The application ships with 40 vocabulary words.
- Previously used words become eligible again after the 30-day exclusion period.
- The implementation is designed for a single shared SQLite database, rather than distributed database instances.
- Historical assignments are preserved across restarts as long as the database file is retained.