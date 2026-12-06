import hashlib
import sqlite3
from pathlib import Path

DB_PATH = Path("data/detik_articles.db")


def _get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_auth_db() -> None:
    with _get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
            """
        )
        default_users = [
            ("editor", _hash_password("wartalens123")),
            ("admin", _hash_password("admin123")),
        ]
        conn.executemany(
            "INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)",
            default_users,
        )
        conn.commit()


def register_user(username: str, password: str) -> tuple[bool, str]:
    clean_user = username.strip()
    if len(clean_user) < 3 or " " in clean_user:
        return False, "Username minimal 3 karakter dan tidak boleh mengandung spasi."
    if len(password) < 6:
        return False, "Password minimal 6 karakter."

    with _get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ?",
            (clean_user,),
        ).fetchone()
        if existing:
            return False, "Username tersebut sudah digunakan. Silakan pilih username lain."

        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (clean_user, _hash_password(password)),
        )
        conn.commit()

    return True, "Pendaftaran akun berhasil. Silakan masuk menggunakan akun Anda."


def verify_login(username: str, password: str) -> bool:
    clean_user = username.strip()
    if not clean_user or not password:
        return False

    with _get_connection() as conn:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE username = ?",
            (clean_user,),
        ).fetchone()

    if row is None:
        return False
    return row["password_hash"] == _hash_password(password)