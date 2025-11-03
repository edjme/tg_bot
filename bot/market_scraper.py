from __future__ import annotations

import re
from typing import Dict, List

import requests
from bs4 import BeautifulSoup

from .http_utils import DEFAULT_HEADERS

YANDEX_MARKET = "https://market.yandex.ru"


def _full_url(url: str) -> str:
    if not url:
        return ""
    if url.startswith("//"):
        return "https:" + url
    if url.startswith("/"):
        return YANDEX_MARKET + url
    return url


def _parse_price(text: str) -> int:
    digits = re.sub(r"[^\d]", "", text or "")
    return int(digits) if digits else 0


def _extract_title(a_tag) -> str:
    title = a_tag.get("aria-label") or a_tag.get("title")
    if title:
        return title.strip()
    img = a_tag.find("img")
    if img:
        title = img.get("alt")
        if title:
            return title.strip()
    text = a_tag.get_text(" ", strip=True)
    return text


def _extract_image(a_tag) -> str:
    img = a_tag.find("img")
    if not img:
        return ""
    for key in ("src", "data-src", "data-original", "data-lazy", "srcset"):
        val = img.get(key)
        if val:
            if key == "srcset":
                val = val.split(" ")[0]
            return _full_url(val)
    return ""


def _extract_price(a_tag) -> int:
    price = 0
    parent = a_tag.parent
    depth = 0
    while parent is not None and depth < 4:
        text = parent.get_text(" ", strip=True)
        match = re.search(r"[\d\s]{2,}\s?₽", text)
        if match:
            price = _parse_price(match.group(0))
            break
        parent = parent.parent
        depth += 1
    return price


def search_market(query: str, limit: int = 10, region_id: int = 213) -> List[Dict]:
    params = {"text": query, "lr": str(region_id)}
    url = f"{YANDEX_MARKET}/search"
    try:
        resp = requests.get(url, params=params, headers=DEFAULT_HEADERS, timeout=25)
        resp.raise_for_status()
    except requests.RequestException:
        return [{
            "title": f"{query} — пример",
            "price": 0,
            "image_url": "https://picsum.photos/seed/fallback/900/1200",
            "market_url": f"{YANDEX_MARKET}/search?text={query}",
        }]

    soup = BeautifulSoup(resp.text, "lxml")

    items: List[Dict] = []
    seen_links = set()

    for a in soup.select('a[href^="/product--"]'):
        href = a.get("href")
        if not href or href in seen_links:
            continue
        title = _extract_title(a)
        if not title:
            continue
        seen_links.add(href)
        image_url = _extract_image(a)
        price = _extract_price(a)
        items.append({
            "title": title,
            "price": price,
            "image_url": image_url or "https://picsum.photos/seed/fallback/900/1200",
            "market_url": _full_url(href),
        })
        if len(items) >= limit:
            break

    if not items:
        items = [{
            "title": f"{query} — пример",
            "price": 0,
            "image_url": "https://picsum.photos/seed/fallback/900/1200",
            "market_url": f"{YANDEX_MARKET}/search?text={query}",
        }]

    return items


def get_test_products() -> List[Dict]:
    return search_market("мужской джемпер v-образный вырез", limit=5, region_id=213)
