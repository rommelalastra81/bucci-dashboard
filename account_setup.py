import hashlib
import secrets

from database import get_connection


def create_initial_admin(
    firstname: str, lastname: str, username: str, password: str
) -> bool:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("ascii"), 100_000
    )
    password_hash = f"{salt}${digest.hex()}"

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")
        if connection.execute("SELECT 1 FROM users LIMIT 1").fetchone() is not None:
            return False

        columns = ["firstname", "lastname", "username", "password"]
        values: list[str | bool] = [firstname, lastname, username, password_hash]
        available_columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(users)")
        }
        if "isadmin" in available_columns:
            columns.append("isadmin")
            values.append(True)

        placeholders = ", ".join("?" for _ in values)
        column_names = ", ".join(columns)
        connection.execute(
            f"INSERT INTO users ({column_names}) VALUES ({placeholders})", values
        )
    return True
