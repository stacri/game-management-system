
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response

from app.config import get_settings
from app.database import validate_test_database
from app.routers import games
from app.schemas.system import SystemStatus


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    if settings.environment == "TEST":
        validate_test_database(settings)
    yield


app = FastAPI(
    title="Game Management System",
    description="Browse and register games in the GMS catalogue and check system status.",
    version="0.2.0",
    lifespan=lifespan,
)

app.include_router(games.router)


@app.get(
    "/",
    tags=["System"],
    operation_id="getSystemStatus",
    summary="Get system status",
    description="Return the running status message and identify the environment serving the request.",
    response_model=SystemStatus,
    response_description="System status message and environment headers.",
    responses={
        200: {
            "headers": {
                "X-GMS-Environment": {
                    "description": "Environment identifier.",
                    "schema": {"type": "string", "enum": ["DEV", "TEST"]},
                },
                "X-GMS-Environment-Origin": {
                    "description": "Scheme and authority of the current request.",
                    "schema": {"type": "string"},
                },
                "Cache-Control": {
                    "description": "Prevents caching of the status response.",
                    "schema": {"type": "string", "enum": ["no-store"]},
                },
            },
        },
    },
)
def home(request: Request, response: Response):
    response.headers["X-GMS-Environment"] = get_settings().environment
    response.headers["X-GMS-Environment-Origin"] = f"{request.url.scheme}://{request.url.netloc}"
    response.headers["Cache-Control"] = "no-store"
    return {
        "message": "Game Management System is running"
    }
