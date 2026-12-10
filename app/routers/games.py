from fastapi import APIRouter, HTTPException, Response

from app.config import get_settings
from app.schemas.game import Game, GameCreate
from app.services import game_service

router = APIRouter(
    prefix="/games",
    tags=["Games"]
)


@router.get("", response_model=list[Game])
def get_games():
    return game_service.get_games()


@router.post(
    "",
    response_model=Game,
    status_code=201
)
def create_game(game: GameCreate):

    try:
        return game_service.create_game(game)

    except game_service.DuplicateGameError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error


@router.delete(
    "/test-data/{game_id}",
    status_code=204,
    include_in_schema=False
)
def delete_test_game(game_id: int, name: str):

    if not get_settings().cleanup_enabled:
        raise HTTPException(
            status_code=404,
            detail="Not found"
        )

    try:
        game_service.delete_test_game(
            game_id,
            name
        )

    except ValueError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        ) from error

    except game_service.GameNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    return Response(status_code=204)
