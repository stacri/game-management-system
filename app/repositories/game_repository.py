
from app.database import get_connection


def get_all():
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT id, name, active
            FROM games
            ORDER BY id
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def create(name: str, active: bool):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO games (name, active)
            VALUES (?, ?)
            """,
            (name, int(active))
        )

        new_id = cursor.lastrowid

        connection.commit()

        return new_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete(game_id: int, game_name: str):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM games
            WHERE id = ? AND name = ?
            """,
            (game_id, game_name)
        )

        deleted_rows = cursor.rowcount

        connection.commit()

        return deleted_rows > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
