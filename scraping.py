
"""Modul scraper WartaLens: mengambil berita terbaru dari Detik.com."""

import json
import re
import threading
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse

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

SESSION = requests.Session()
SESSION.headers.update(HEADERS)


def fetch_html(url: str, timeout: int = 15) -> str | None:
    """Mengambil HTML dari halaman Detik.com."""
    try:
        response = SESSION.get(url, timeout=timeout)
        response.raise_for_status()
        return response.text

    except requests.RequestException as exc:
        print(f"[ERROR] Gagal mengambil halaman: {url}")
        print(f"[ERROR] {exc}")
        return None


def extract_article_id(url: str) -> str | None:
    """Mengambil ID artikel Detik dari URL."""
    match = re.search(r"/d-(\d+)", url)
    return match.group(1) if match else None


def extract_published_date(soup: BeautifulSoup) -> str:
    """Mengambil tanggal publikasi artikel."""

    metadata_selectors = [
        ("meta", {"property": "article:published_time"}),
        ("meta", {"name": "publishdate"}),
        ("meta", {"name": "pubdate"}),
    ]

    for tag, attrs in metadata_selectors:
        element = soup.find(tag, attrs=attrs)

        if element and element.get("content"):
            return element["content"].strip()

    time_element = soup.find("time", datetime=True)

    if time_element:
        return time_element.get("datetime", "").strip()

    date_element = soup.find(
        class_=lambda c: c and (
            "date" in str(c).lower()
            or "time" in str(c).lower()
        )
    )

    if date_element:
        return date_element.get_text(" ", strip=True)

    return "-"


def fetch_comments(
    soup: BeautifulSoup,
    url: str,
) -> list[dict]:
    """
    Mengambil komentar yang tersedia pada HTML artikel.

    Komentar yang tidak tersedia pada HTML akan menghasilkan
    daftar kosong. Fungsi ini tidak mengarang komentar.
    """

    comments = []

    comment_selectors = [
        ".komentar-item",
        ".comment__item",
        ".list-komentar li",
        "[class*='komentar__item']",
        "[class*='comment-item']",
    ]

    comment_items = soup.select(", ".join(comment_selectors))

    for item in comment_items:
        author_el = item.find(
            class_=lambda c: c and any(
                word in str(c).lower()
                for word in ["nama", "author", "user", "name"]
            )
        )

        body_el = item.find(
            class_=lambda c: c and any(
                word in str(c).lower()
                for word in ["isi", "body", "text", "konten", "comment"]
            )
        )

        time_el = item.find(
            class_=lambda c: c and any(
                word in str(c).lower()
                for word in ["waktu", "time", "date", "tgl"]
            )
        )

        body = (
            body_el.get_text(" ", strip=True)
            if body_el else ""
        )

        if body:
            comments.append({
                "author": (
                    author_el.get_text(" ", strip=True)
                    if author_el else "Anonim"
                ),
                "comment": body,
                "time": (
                    time_el.get_text(" ", strip=True)
                    if time_el else "-"
                ),
            })

    if comments:
        print(f"[COMMENTS] {len(comments)} komentar ditemukan.")
    else:
        print(f"[COMMENTS] Belum ada komentar pada HTML: {url}")

    return comments


def collect_article_links(
    index_url: str,
    limit: int = 20,
) -> list[str]:
    """Mengambil tautan berita terbaru dari halaman indeks."""

    html = fetch_html(index_url)

    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")

    links = []
    seen = set()

    # Mengutamakan elemen artikel.
    article_elements = soup.select(
        "#indeks-container article, "
        ".list-kontent article, "
        "article"
    )

    for article in article_elements:
        for a_tag in article.find_all("a", href=True):
            href = urljoin(index_url, a_tag["href"].split("?")[0])
            parsed = urlparse(href)

            if (
                "detik.com" in parsed.netloc
                and "/d-" in parsed.path
                and href not in seen
            ):
                seen.add(href)
                links.append(href)

                if len(links) >= limit:
                    break

        if len(links) >= limit:
            break

    # Fallback jika struktur HTML tidak memakai elemen article.
    if not links:
        print("[INFO] Mencoba mengambil tautan dari seluruh halaman.")

        for a_tag in soup.find_all("a", href=True):
            href = urljoin(index_url, a_tag["href"].split("?")[0])
            parsed = urlparse(href)

            if (
                "detik.com" in parsed.netloc
                and "/d-" in parsed.path
                and href not in seen
            ):
                seen.add(href)
                links.append(href)

                if len(links) >= limit:
                    break

    print(f"[INDEX] {len(links)} tautan berita ditemukan.")

    return links


def parse_article(url: str) -> dict | None:
    """Mengambil detail satu artikel berita."""

    html = fetch_html(url)

    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

    # Mengambil judul.
    title_el = soup.find("h1")

    title = (
        title_el.get_text(" ", strip=True)
        if title_el else "Judul tidak ditemukan"
    )

    # Mengambil ID artikel.
    article_id = extract_article_id(url)

    # Mengambil tanggal publikasi.
    published_at = extract_published_date(soup)

    # Mengambil isi berita.
    body_container = soup.find(
        "div",
        class_=lambda c: c and (
            "detail__body-text" in str(c).lower()
            or "itp_bodycontent" in str(c).lower()
        )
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

    # Mengambil komentar yang tersedia.
    comments = fetch_comments(soup, url)

    print(f"[ARTICLE] {title}")
    print(f"[ID] {article_id}")
    print(f"[DATE] {published_at}")
    print(f"[COMMENTS] {len(comments)} komentar")

    return {
        "url": url,
        "title": title,
        "published_at": published_at,
        "content": content,
        "comments_json": json.dumps(
            comments,
            ensure_ascii=False
        ),
        "scraped_at": datetime.now().isoformat(
            timespec="seconds"
        ),
    }


def run_scraper(
    index_url: str,
    limit: int = 20,
    delay: float = 1.0,
    stop_event: threading.Event | None = None,
) -> dict:
    """Menjalankan scraping berita terbaru."""

    print("\n====================================")
    print("       WARTALENS NEWS SCRAPER")
    print("====================================")
    print(f"[INFO] Sumber: {index_url}")
    print(f"[INFO] Target artikel: {limit}")

    urls = collect_article_links(
        index_url=index_url,
        limit=limit,
    )

    scraped_items = []
    seen_urls = set()

    for url in urls:
        if stop_event and stop_event.is_set():
            print("[INFO] Scraping dihentikan.")
            break

        if url in seen_urls:
            continue

        seen_urls.add(url)

        data = parse_article(url)

        if data:
            scraped_items.append(data)

        if delay > 0:
            if stop_event:
                stop_event.wait(timeout=delay)
            else:
                time.sleep(delay)

    # Menyimpan artikel ke database.
    inserted, skipped = save_articles(scraped_items)

    # Menghitung seluruh artikel yang tersimpan.
    all_rows = get_all_articles()

    summary = {
        "ditemukan": len(urls),
        "berhasil_diambil": len(scraped_items),
        "baru_tersimpan": inserted,
        "duplikat_dilewati": skipped,
        "total_di_db": len(all_rows),
    }

    print("\n=== RINGKASAN WARTALENS ===")

    for key, value in summary.items():
        print(f"{key}: {value}")

    return summary


if __name__ == "__main__":

    summary = run_scraper(
        index_url="https://news.detik.com/indeks",
        limit=20,
        delay=1.0,
    )
