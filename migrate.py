from pathlib import Path

from database import get_connection

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def apply_migrations() -> None:
    files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename TEXT PRIMARY KEY,
                applied_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        applied = {
            row["filename"]
            for row in connection.execute("SELECT filename FROM schema_migrations")
        }
        for path in files:
            if path.name in applied:
                print(f"already applied {path.name}")
                continue
            connection.executescript(path.read_text(encoding="utf-8"))
            connection.execute(
                "INSERT INTO schema_migrations (filename) VALUES (?)",
                (path.name,),
            )
            print(f"applied {path.name}")


if __name__ == "__main__":
    apply_migrations()
