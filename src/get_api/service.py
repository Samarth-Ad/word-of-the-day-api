from datetime import UTC, date, datetime, timedelta

from get_api.database import get_connection


class NoEligibleWordError(Exception):
    pass


def get_word_of_the_day(target_date: date | None = None) -> dict:

    today = target_date or datetime.now(UTC).date()
    cutoff = today - timedelta(days=30)

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        # 1. Check if today's word already exists
        existing = conn.execute(
            """
            SELECT w.word, w.meaning, w.example, d.date
            FROM daily_words AS d
            JOIN words AS w ON d.word_id = w.id
            WHERE d.date = ?
        """,
            (today.isoformat(),),
        ).fetchone()

        if existing:
            conn.commit()
            return dict(existing)

        # 2. Select a word not used in the previous 30 days
        selected = conn.execute(
            """
            SELECT id, word, meaning, example
            FROM words
            WHERE id NOT IN (
                SELECT word_id
                FROM daily_words
                WHERE date >= ?
                  AND date < ?
            )
            ORDER BY RANDOM()
            LIMIT 1
        """,
            (cutoff.isoformat(), today.isoformat()),
        ).fetchone()

        # 3. Handle vocabulary exhaustion
        if selected is None:
            raise NoEligibleWordError("No eligible words available.")

        # 4. Store today's assignment
        conn.execute(
            """
            INSERT INTO daily_words (date, word_id)
            VALUES (?, ?)
        """,
            (today.isoformat(), selected["id"]),
        )

        # 5. Persist the transaction
        conn.commit()

        return {
            "date": today.isoformat(),
            "word": selected["word"],
            "meaning": selected["meaning"],
            "example": selected["example"],
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
