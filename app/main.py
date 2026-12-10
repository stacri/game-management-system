
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response

from app.config import get_settings
from app.database import validate_test_database
from app.routers import games


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    if settings.environment == "TEST":
        validate_test_database(settings)
    yield


app = FastAPI(
    title="Game Management System",
    version="0.2.0",
    lifespan=lifespan,
)

app.include_router(games.router)


@app.get("/", tags=["System"])
def home(request: Request, response: Response):
    response.headers["X-GMS-Environment"] = get_settings().environment
    response.headers["X-GMS-Environment-Origin"] = f"{request.url.scheme}://{request.url.netloc}"
    response.headers["Cache-Control"] = "no-store"
    return {
        "message": "Game Management System is running"
    }
