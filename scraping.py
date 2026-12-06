"""Modul scraper WartaLens: mengambil artikel & komentar dari kanal berita dan menyimpannya ke database."""

import json
import re
import threading
import time
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from database import get_all_articles, save_articles

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Referer": "https://www.detik.com/",
}


def fetch_html(url: str, timeout: int = 15) -> str | None:
    """Mengambil konten HTML dari URL."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        return response.text
    except requests.RequestException as exc:
        print(f"[ERROR] Gagal mengambil {url}: {exc}")
        return None


def extract_article_id(url: str) -> str | None:
    """Mengambil ID numerik artikel dari pola /d-<id> pada URL detik.com."""
    match = re.search(r"/d-(\d+)", url)
    return match.group(1) if match else None


def fetch_comments(soup: BeautifulSoup, url: str, timeout: int = 8) -> list[dict]:
    """Mengambil komentar dari HTML statis atau endpoint komentar detik (jika tersedia)."""
    comments: list[dict] = []

    # 1. Coba ambil dari elemen komentar di HTML jika ada
    comment_items = soup.select(
        ".komentar-item, .comment__item, .list-komentar li, [class*='komentar__item'], [class*='comment-item']"
    )
    for item in comment_items:
        author_el = item.find(
            class_=lambda c: c and any(k in c.lower() for k in ["nama", "author", "user", "name"])
        )
        body_el = item.find(
            class_=lambda c: c and any(k in c.lower() for k in ["isi", "body", "text", "konten", "comment"])
        )
        time_el = item.find(
            class_=lambda c: c and any(k in c.lower() for k in ["waktu", "time", "date", "tgl"])
        )

        text = body_el.get_text(" ", strip=True) if body_el else ""
        if not text:
            continue

        comments.append(
            {
                "author": author_el.get_text(" ", strip=True) if author_el else "Anonim",
                "comment": text,
                "time": time_el.get_text(" ", strip=True) if time_el else "-",
            }
        )

    if comments:
        return comments

    # 2. Coba endpoint komentar detik berdasarkan ID artikel (fallback aman)
    article_id = extract_article_id(url)
    if not article_id:
        return []

    candidate_endpoints = [
        f"https://comment.detik.com/v1/comments?id={article_id}&limit=20&page=1",
        f"https://komentar.detik.com/api/comments?article_id={article_id}&limit=20",
    ]

    for api_url in candidate_endpoints:
        try:
            resp = requests.get(api_url, headers=HEADERS, timeout=timeout)
            if resp.status_code != 200:
                continue

            payload = resp.json()
            raw_list = (
                payload.get("data")
                or payload.get("comments")
                or payload.get("result")
                or (payload if isinstance(payload, list) else [])
            )
            if isinstance(raw_list, dict):
                raw_list = raw_list.get("comments") or raw_list.get("items") or []

            if not isinstance(raw_list, list) or not raw_list:
                continue

            for entry in raw_list:
                if not isinstance(entry, dict):
                    continue
                body = (
                    entry.get("comment")
                    or entry.get("content")
                    or entry.get("body")
                    or entry.get("text")
                    or ""
                ).strip()
                if not body:
                    continue
                author = (
                    entry.get("name")
                    or entry.get("author")
                    or entry.get("username")
                    or "Anonim"
                )
                created = (
                    entry.get("created_at")
                    or entry.get("date")
                    or entry.get("time")
                    or "-"
                )
                comments.append(
                    {
                        "author": str(author).strip(),
                        "comment": body,
                        "time": str(created).strip(),
                    }
                )

            if comments:
                return comments
        except Exception:
            # Komentar sering dimuat dinamis/terproteksi; jangan gagalkan scraping artikel
            continue

    return comments


def collect_article_links(index_url: str, limit: int = 3) -> list[str]:
    """Mengumpulkan daftar tautan artikel unik dari halaman indeks kanal."""
    html = fetch_html(index_url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    links: list[str] = []
    seen: set[str] = set()

    for a_tag in soup.find_all("a", href=True):
        href = urljoin(index_url, a_tag["href"].split("?")[0])
        if "detik.com" in href and "/d-" in href and href not in seen:
            seen.add(href)
            links.append(href)
            if len(links) >= limit:
                break

    return links


def parse_article(url: str) -> dict | None:
    """Mengekstrak judul, tanggal publikasi, isi artikel, dan komentar dari halaman berita."""
    html = fetch_html(url)
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

    title_el = soup.find("h1")
    title = title_el.get_text(strip=True) if title_el else "Judul tidak ditemukan"

    date_el = soup.find(
        class_=lambda c: c and ("date" in c.lower() or "time" in c.lower())
    )
    published_at = date_el.get_text(strip=True) if date_el else "-"

    body_container = soup.find(
        "div",
        class_=lambda c: c
        and ("detail__body-text" in c.lower() or "itp_bodycontent" in c.lower()),
    )
    if body_container:
        paragraphs = [
            p.get_text(" ", strip=True)
            for p in body_container.find_all("p")
            if p.get_text(strip=True)
        ]
        content = "\n".join(paragraphs) if paragraphs else "-"
    else:
        content = "-"

    comments = fetch_comments(soup, url)

    return {
        "url": url,
        "title": title,
        "published_at": published_at,
        "content": content,
        "comments_json": json.dumps(comments, ensure_ascii=False),
        "scraped_at": datetime.now().isoformat(timespec="seconds"),
    }


def run_scraper(
    index_url: str = "https://news.detik.com/indeks",
    limit: int = 3,
    delay: float = 1.0,
    stop_event: threading.Event | None = None,
) -> dict:
    """Menjalankan proses scraping untuk satu URL indeks dan menyimpannya ke SQLite."""
    urls = collect_article_links(index_url, limit=limit)
    scraped_items: list[dict] = []

    for idx, url in enumerate(urls, start=1):
        if stop_event is not None and stop_event.is_set():
            print("[INFO] Scraping dihentikan oleh pengguna.")
            break

        print(f"[{idx}/{len(urls)}] Mengambil: {url}")
        data = parse_article(url)
        if data:
            scraped_items.append(data)

        if delay > 0 and idx < len(urls):
            if stop_event is not None:
                stop_event.wait(timeout=delay)
            else:
                time.sleep(delay)

    inserted, skipped = save_articles(scraped_items)
    all_rows = get_all_articles()

    return {
        "ditemukan": len(urls),
        "berhasil_diambil": len(scraped_items),
        "baru_tersimpan": inserted,
        "duplikat_dilewati": skipped,
        "total_di_db": len(all_rows),
    }


if __name__ == "__main__":
    summary = run_scraper(limit=3)
    print("\n=== RINGKASAN PENYIMPANAN WARTALENS ===")
    print("URL ditemukan     :", summary["ditemukan"])
    print("Berhasil diambil  :", summary["berhasil_diambil"])
    print("Baru tersimpan    :", summary["baru_tersimpan"])
    print("Duplikat dilewati :", summary["duplikat_dilewati"])
    print("Total data di DB  :", summary["total_di_db"])