import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join("data", "detik_articles.db")


def init_db(db_path: str = DB_PATH) -> None:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                published_at TEXT,
                content TEXT,
                comments_json TEXT,
                scraped_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_articles(articles: list[dict], db_path: str = DB_PATH) -> tuple[int, int]:
    init_db(db_path)
    inserted = 0
    skipped = 0

    with sqlite3.connect(db_path) as conn:
        for item in articles:
            try:
                conn.execute(
                    """
                    INSERT INTO articles (url, title, published_at, content, comments_json, scraped_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.get("url", ""),
                        item.get("title", ""),
                        item.get("published_at", ""),
                        item.get("content", ""),
                        item.get("comments_json", "[]"),
                        item.get("scraped_at", datetime.now().isoformat(timespec="seconds")),
                    ),
                )
                inserted += 1
            except sqlite3.IntegrityError:
                skipped += 1
        conn.commit()

    return inserted, skipped


def get_all_articles(db_path: str = DB_PATH) -> list[dict]:
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, url, title, published_at, content, comments_json, scraped_at
            FROM articles
            ORDER BY id DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]