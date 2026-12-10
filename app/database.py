
import sqlite3
from contextlib import closing

from app.config import DATABASE_FILES, Settings, get_settings


def get_connection():
    database_uri = get_settings().database_path.as_uri()
    connection = sqlite3.connect(f"{database_uri}?mode=rw", uri=True)
    connection.row_factory = sqlite3.Row

    return connection


def validate_test_database(settings: Settings) -> None:
    test_path = settings.database_path
    dev_path = test_path.with_name(DATABASE_FILES["DEV"])
    if not test_path.is_file():
        raise RuntimeError(f"TEST database is missing: {test_path}")
    if dev_path.is_file() and test_path.samefile(dev_path):
        raise RuntimeError("TEST and DEV must use separate database files.")

    try:
        with closing(get_connection()) as connection:
            connection.execute("SELECT id, name, active FROM games LIMIT 0")
    except sqlite3.Error as error:
        raise RuntimeError(f"TEST database is unavailable or uninitialized: {test_path}") from error
