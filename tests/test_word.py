from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from get_api import database
from get_api.database import get_connection, init_db
from get_api.main import app
from get_api.seed import seed_words
from get_api.service import NoEligibleWordError, get_word_of_the_day


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path, monkeypatch):
    test_db = tmp_path / "test_words.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)

    init_db()
    seed_words()


def test_daily_consistency_and_no_repetition():
    start_date = date(2026, 1, 1)
    history = []

    for offset in range(90):
        current_date = start_date + timedelta(days=offset)

        first = get_word_of_the_day(current_date)
        second = get_word_of_the_day(current_date)
        third = get_word_of_the_day(current_date)

        # Requirement 1: same word throughout the day
        assert first == second == third

        # Requirement 2: no repetition within previous 30 days
        assert first["word"] not in history[-30:]

        history.append(first["word"])


def test_word_endpoint():
    with TestClient(app) as client:
        response = client.get("/word/today")

        assert response.status_code == 200

        data = response.json()

        assert "date" in data
        assert "word" in data
        assert "meaning" in data
        assert "example" in data

        second_response = client.get("/word/today")

        assert response.json() == second_response.json()


def test_concurrent_requests():
    target_date = date(2026, 1, 1)
    num_users = 20

    barrier = Barrier(num_users)

    def simulate_request():
        barrier.wait(timeout=10)
        return get_word_of_the_day(target_date)

    with ThreadPoolExecutor(max_workers=num_users) as executor:
        futures = [executor.submit(simulate_request) for _ in range(num_users)]

        results = [future.result() for future in futures]

    # All users received the same response
    assert all(result == results[0] for result in results)

    # Only one assignment exists in the database
    conn = get_connection()

    try:
        count = conn.execute("SELECT COUNT(*) FROM daily_words").fetchone()[0]

        assert count == 1

    finally:
        conn.close()


def test_thirty_day_boundary():

    conn = get_connection()

    try:
        conn.execute("""
            DELETE FROM words
            WHERE word != 'Abate'
        """)
        conn.commit()

    finally:
        conn.close()

    start_date = date(2026, 1, 1)
    first = get_word_of_the_day(start_date)

    # Reusing the word after 30 days is prohibited
    with pytest.raises(NoEligibleWordError):
        get_word_of_the_day(start_date + timedelta(days=30))

    # Reusing the word after 31 days is allowed
    result = get_word_of_the_day(start_date + timedelta(days=31))

    assert result["word"] == first["word"]


def test_vocabulary_exhaustion():
    conn = get_connection()

    try:
        conn.execute("DELETE FROM words")
        conn.commit()

    finally:
        conn.close()

    with pytest.raises(NoEligibleWordError):
        get_word_of_the_day(date(2026, 1, 1))

    conn = get_connection()

    try:
        count = conn.execute("SELECT COUNT(*) FROM daily_words").fetchone()[0]

        assert count == 0

    finally:
        conn.close()


def test_persistence_across_restarts():
    with TestClient(app) as client:
        first = client.get("/word/today")

        assert first.status_code == 200
        original = first.json()

    # First application lifecycle has ended

    with TestClient(app) as client:
        second = client.get("/word/today")

        assert second.status_code == 200
        assert second.json() == original
