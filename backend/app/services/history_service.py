
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


# Database location
BASE_DIR = Path(__file__).resolve().parents[2]
DB_DIR = BASE_DIR / "data"
DB_PATH = DB_DIR / "history.db"


def get_connection():
    DB_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    # SQLite returns rows that can be accessed using column names instead of tuples.
    connection.row_factory = sqlite3.Row

    return connection




def initialize_history_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                response_json TEXT NOT NULL,
                research_mode TEXT NOT NULL DEFAULT 'rag',
                created_at TEXT NOT NULL
            )
        """)

        # Check whether the column already exists
        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(chat_history)"
            ).fetchall()
        ]

        # Add the column to existing databases
        if "research_mode" not in columns:
            connection.execute("""
                ALTER TABLE chat_history
                ADD COLUMN research_mode TEXT NOT NULL DEFAULT 'rag'
            """)

        connection.commit()


def save_history(
    question: str,
    response: dict,
    research_mode: str = "rag"
):
    created_at = datetime.now(timezone.utc).isoformat()

    response_json = json.dumps(response, ensure_ascii=False)

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO chat_history (
                question,
                response_json,
                research_mode,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (question, response_json, research_mode, created_at)
        )

        connection.commit()

        return cursor.lastrowid




def get_all_history():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, question, created_at, research_mode
            FROM chat_history
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def get_history_by_id(history_id: int):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM chat_history
            WHERE id = ?
            """,
            (history_id,)
        ).fetchone()

        if row is None:
            return None

        result = dict(row)
        result["response"] = json.loads(result.pop("response_json"))

        return result


def delete_history(history_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM chat_history
            WHERE id = ?
            """,
            (history_id,)
        )

        connection.commit()

        # rowcount tells us how many rows were affected by the DELETE operation.

        return cursor.rowcount > 0
