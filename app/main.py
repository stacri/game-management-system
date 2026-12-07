
from fastapi import FastAPI
from app.routers import games

app = FastAPI(
    title="Game Management System",
    version="0.2.0"
)

app.include_router(games.router)


@app.get("/", tags=["System"])
def home():
    return {
        "message": "Game Management System is running"
    }
