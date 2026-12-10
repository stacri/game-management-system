import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATABASE_FILES = {"DEV": "gms.db", "TEST": "gms_test.db"}


@dataclass(frozen=True)
class Settings:
    environment: str
    database_path: Path
    cleanup_enabled: bool


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    environment = os.getenv("GMS_ENV", "DEV")
    if environment not in DATABASE_FILES:
        raise RuntimeError(f"Unsupported GMS_ENV {environment!r}. Expected DEV or TEST.")

    return Settings(
        environment=environment,
        database_path=DATA_DIR / DATABASE_FILES[environment],
        cleanup_enabled=environment == "TEST" and os.getenv("GMS_TEST_MODE") == "true",
    )
