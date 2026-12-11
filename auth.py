"""Аутентификация пользователя."""
import hashlib
import secrets
from db import get_connection


def hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def register_user(username: str, password: str, db_path: str = "afsws.db") -> int:
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username, password_hash, salt),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def login_user(username: str, password: str, db_path: str = "afsws.db"):
    """Возвращает id пользователя или None."""
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        return None
    if hash_password(password, row["salt"]) == row["password_hash"]:
        return row["id"]
    return None