from datetime import date

from pydantic import BaseModel


class WordResponse(BaseModel):
    date: date
    word: str
    meaning: str
    example: str
