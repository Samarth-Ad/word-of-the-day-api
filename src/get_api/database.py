import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "words.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db() -> None:
    conn = get_connection()

    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS words (
                id INTEGER PRIMARY KEY,
                word TEXT NOT NULL UNIQUE,
                meaning TEXT NOT NULL,
                example TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS daily_words (
                date TEXT PRIMARY KEY NOT NULL,
                word_id INTEGER NOT NULL,
                FOREIGN KEY (word_id) REFERENCES words(id)
            );
        """)

        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
