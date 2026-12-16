import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "bucci.db"


def get_connection() -> sqlite3.Connection:
    """Open the project SQLite database, creating the file if it does not exist."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection
