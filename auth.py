import hashlib
import sqlite3
from pathlib import Path

DB_PATH = Path("data/detik_articles.db")

DEFAULT_USERS = {
    "kelompok7": hashlib.sha256("detik123".encode("utf-8")).hexdigest(),
    "dosen": hashlib.sha256("nilai95".encode("utf-8")).hexdigest(),
}


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_auth_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        for username, pw_hash in DEFAULT_USERS.items():
            conn.execute(
                """
                INSERT OR IGNORE INTO users (username, password_hash)
                VALUES (?, ?)
                """,
                (username, pw_hash),
            )
        conn.commit()


def register_user(username: str, password: str) -> tuple[bool, str]:
    init_auth_db()
    clean_user = username.strip()

    if len(clean_user) < 3:
        return False, "Username minimal 3 karakter."
    if " " in clean_user:
        return False, "Username tidak boleh mengandung spasi."
    if len(password) < 6:
        return False, "Password minimal 6 karakter."

    pw_hash = _hash_password(password)
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (clean_user, pw_hash),
            )
            conn.commit()
        return True, f"Akun '{clean_user}' berhasil dibuat. Silakan login."
    except sqlite3.IntegrityError:
        return False, "Username sudah terdaftar. Gunakan username lain."


def verify_login(username: str, password: str) -> bool:
    init_auth_db()
    clean_user = username.strip()
    if not clean_user or not password:
        return False

    pw_hash = _hash_password(password)
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE username = ?",
            (clean_user,),
        ).fetchone()

    if row is None:
        return False
    return row[0] == pw_hash