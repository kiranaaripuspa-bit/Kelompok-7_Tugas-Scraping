"""Modul database: menyimpan dan membaca artikel hasil scraping detikcom (SQLite)."""

import csv
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join("data", "detik_articles.db")


def init_db(db_path: str = DB_PATH) -> None:
    """Membuat folder dan tabel `articles` jika belum ada."""
    folder = os.path.dirname(db_path)
    if folder:  # hindari error kalau db_path tidak punya folder
        os.makedirs(folder, exist_ok=True)

    try:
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
    except sqlite3.Error as exc:
        print(f"[ERROR] Gagal menyiapkan database: {exc}")
        raise


def save_articles(articles: list[dict], db_path: str = DB_PATH) -> tuple[int, int]:
    """Menyimpan daftar artikel ke database.

    Return: (jumlah_tersimpan, jumlah_dilewati).
    Artikel dilewati jika URL sudah ada (duplikat), data tidak lengkap,
    atau terjadi error database pada artikel tersebut.
    """
    init_db(db_path)
    inserted = 0
    skipped = 0

    try:
        with sqlite3.connect(db_path) as conn:
            for item in articles:
                url = item.get("url", "").strip()
                title = item.get("title", "").strip()

                # Validasi: URL dan judul wajib ada
                if not url or not title:
                    print("[SKIP] Artikel tanpa URL/judul dilewati.")
                    skipped += 1
                    continue

                try:
                    conn.execute(
                        """
                        INSERT INTO articles (url, title, published_at, content, comments_json, scraped_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            url,
                            title,
                            item.get("published_at", ""),
                            item.get("content", ""),
                            item.get("comments_json", "[]"),
                            item.get("scraped_at", datetime.now().isoformat(timespec="seconds")),
                        ),
                    )
                    inserted += 1
                except sqlite3.IntegrityError:
                    # URL sudah ada di database (duplikat)
                    skipped += 1
                except sqlite3.Error as exc:
                    print(f"[ERROR] Gagal menyimpan {url}: {exc}")
                    skipped += 1
            conn.commit()
    except sqlite3.Error as exc:
        print(f"[ERROR] Koneksi database gagal: {exc}")

    return inserted, skipped


def get_all_articles(db_path: str = DB_PATH) -> list[dict]:
    """Mengambil semua artikel, diurutkan dari yang terbaru disimpan."""
    init_db(db_path)
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, url, title, published_at, content, comments_json, scraped_at
                FROM articles
                ORDER BY id DESC
                """
            ).fetchall()
    except sqlite3.Error as exc:
        print(f"[ERROR] Gagal membaca artikel: {exc}")
        return []
    return [dict(row) for row in rows]


def count_articles(db_path: str = DB_PATH) -> int:
    """Menghitung total artikel yang tersimpan di database."""
    init_db(db_path)
    try:
        with sqlite3.connect(db_path) as conn:
            return conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    except sqlite3.Error as exc:
        print(f"[ERROR] Gagal menghitung artikel: {exc}")
        return 0


def export_to_csv(csv_path: str = os.path.join("data", "detik_articles.csv"),
                  db_path: str = DB_PATH) -> int:
    """Mengekspor semua artikel ke file CSV. Return: jumlah baris yang diekspor."""
    articles = get_all_articles(db_path)
    if not articles:
        print("[INFO] Tidak ada data untuk diekspor.")
        return 0

    folder = os.path.dirname(csv_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    # utf-8-sig supaya terbaca benar di Excel
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(articles[0].keys()))
        writer.writeheader()
        writer.writerows(articles)

    print(f"[OK] {len(articles)} artikel diekspor ke {csv_path}")
    return len(articles)

def search_articles(keyword: str, db_path: str = DB_PATH) -> list[dict]:
    """Mencari artikel yang judulnya mengandung kata kunci."""
    init_db(db_path)
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, url, title, published_at, content, comments_json, scraped_at
                FROM articles
                WHERE title LIKE ?
                ORDER BY id DESC
                """,
                (f"%{keyword.strip()}%",),
            ).fetchall()
    except sqlite3.Error as exc:
        print(f"[ERROR] Gagal mencari artikel: {exc}")
        return []
    return [dict(row) for row in rows]

def delete_article(url: str, db_path: str = DB_PATH) -> bool:
    """Menghapus satu artikel berdasarkan URL. Return True jika ada yang terhapus."""
    init_db(db_path)
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.execute("DELETE FROM articles WHERE url = ?", (url,))
            conn.commit()
            return cursor.rowcount > 0
    except sqlite3.Error as exc:
        print(f"[ERROR] Gagal menghapus artikel: {exc}")
        return False
        
if __name__ == "__main__":
    # Tes cepat: jalankan `python database.py`
    print("Total artikel di DB:", count_articles())