
import sqlite3

from app.schemas.game import Game, GameCreate
from app.repositories import game_repository


class DuplicateGameError(Exception):
    pass


def get_games():
    rows = game_repository.get_all()

    return [
        Game(
            id=row["id"],
            name=row["name"],
            active=bool(row["active"])
        )
        for row in rows
    ]


def create_game(game: GameCreate):

    try:
        new_id = game_repository.create(
            game.name,
            game.active
        )

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorname == "SQLITE_CONSTRAINT_UNIQUE":
            raise DuplicateGameError(
                "Game name already exists"
            ) from error

        raise

    return Game(
        id=new_id,
        name=game.name,
        active=game.active
    )


class GameNotFoundError(Exception):
    pass


def delete_test_game(game_id: int, game_name: str):

    if not game_name.startswith("Test Game "):
        raise ValueError("Only test games can be deleted")

    deleted = game_repository.delete(
        game_id,
        game_name
    )

    if not deleted:
        raise GameNotFoundError(
            "Test game not found"
        )
