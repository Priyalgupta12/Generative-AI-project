import os
import sqlite3
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = PROJECT_DIR / "data" / "report_history.sqlite3"


def _database_path(db_path=None):
    path = Path(db_path or os.getenv("SITE_SCRIBE_DB", DEFAULT_DB_PATH))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def init_db(db_path=None):
    with sqlite3.connect(_database_path(db_path)) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_name TEXT NOT NULL,
                document_type TEXT NOT NULL,
                topic TEXT NOT NULL,
                tone TEXT NOT NULL,
                content TEXT NOT NULL,
                mode TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_report(user_input, content, mode, db_path=None):
    with sqlite3.connect(_database_path(db_path)) as connection:
        cursor = connection.execute(
            """
            INSERT INTO reports
                (project_name, document_type, topic, tone, content, mode)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_input["project_name"],
                user_input["document_type"],
                user_input["topic"],
                user_input["tone"],
                content,
                mode,
            ),
        )
        return cursor.lastrowid


def list_reports(limit=10, db_path=None):
    with sqlite3.connect(_database_path(db_path)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT id, project_name, document_type, topic, mode, created_at
            FROM reports
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]


def get_report(report_id, db_path=None):
    with sqlite3.connect(_database_path(db_path)) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT * FROM reports WHERE id = ?",
            (report_id,),
        ).fetchone()
        return dict(row) if row else None
