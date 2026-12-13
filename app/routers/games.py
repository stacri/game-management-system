from typing import Annotated

from fastapi import APIRouter, Body, HTTPException, Response

from app.config import get_settings
from app.schemas.error import ErrorResponse
from app.schemas.game import Game, GameCreate
from app.services import game_service

router = APIRouter(
    prefix="/games",
    tags=["Games"]
)


@router.get(
    "",
    operation_id="getGames",
    summary="List registered games",
    description="Return the game catalogue in ID order, including inactive games.",
    response_model=list[Game],
    response_description="List of registered games.",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": [
                        {"id": 1, "name": "Example Adventure", "active": True},
                        {"id": 2, "name": "Example Puzzle", "active": False},
                    ],
                },
            },
        },
    },
)
def get_games():
    return game_service.get_games()


@router.post(
    "",
    operation_id="createGame",
    summary="Register a game",
    description="Register a game with a unique name. New games are active by default.",
    response_model=Game,
    status_code=201,
    response_description="The registered game with its assigned ID.",
    responses={
        201: {
            "content": {
                "application/json": {
                    "example": {"id": 1, "name": "Example Adventure", "active": True},
                },
            },
        },
        409: {
            "model": ErrorResponse,
            "description": "A game with the same name already exists.",
        },
    },
)
def create_game(
    game: Annotated[
        GameCreate,
        Body(
            openapi_examples={
                "newGame": {
                    "summary": "Register an active game",
                    "value": {"name": "Example Adventure", "active": True},
                },
            },
        ),
    ],
):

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
