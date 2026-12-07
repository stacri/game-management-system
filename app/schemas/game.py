
from pydantic import BaseModel, Field


class GameCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    active: bool = True


class Game(GameCreate):
    id: int
