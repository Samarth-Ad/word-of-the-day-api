from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from get_api.database import init_db
from get_api.schemas import WordResponse
from get_api.seed import seed_words
from get_api.service import (
    NoEligibleWordError,
    get_word_of_the_day,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_words()
    yield


app = FastAPI(
    title="Word of the Day API",
    description="Daily vocabulary API with a 30-day non-repeat policy.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/word/today", response_model=WordResponse)
def get_today_word():
    try:
        return get_word_of_the_day()

    except NoEligibleWordError as exc:
        raise HTTPException(
            status_code=503, detail="No eligible words available."
        ) from exc
