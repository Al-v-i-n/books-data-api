import re
import time
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_page(html: str, page_url: str):
    """Return (list of books, url of the next page or None)."""
    soup = BeautifulSoup(html, "lxml")
    books = []
    for card in soup.select("article.product_pod"):
        price_text = card.select_one("p.price_color").text
        img = card.select_one("img")
        image_url = urljoin(page_url, img["src"]) if img else None
        rating_class = card.select_one("p.star-rating")["class"][1]
        books.append({
            "title": card.h3.a["title"],
            "price": float(re.sub(r"[^\d.]", "", price_text)),
            "image_url": image_url,
            "rating": RATING_MAP[rating_class],
            "product_url": urljoin(page_url, card.h3.a["href"]),
        })
    next_link = soup.select_one("li.next a")
    next_url = urljoin(page_url, next_link["href"]) if next_link else None
    return books, next_url


def scrape_all():
    url, all_books = BASE_URL, []
    headers = {"User-Agent": "books-data-api/0.1 (learning project)"}
    with httpx.Client(timeout=10, headers=headers) as client:
        while url:
            resp = client.get(url)
            resp.raise_for_status()
            books, url = parse_page(resp.text, str(resp.url))
            all_books.extend(books)
            time.sleep(0.5)  # be polite to the server
    return all_books


if __name__ == "__main__":
    books = scrape_all()
    print(f"Scraped {len(books)} books")
    print(books[0])