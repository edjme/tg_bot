# from __future__ import annotations
# import re
# from typing import List, Dict, Optional
# import requests
# from bs4 import BeautifulSoup

# HEADERS = {
#     "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
#                    "AppleWebKit/537.36 (KHTML, like Gecko) "
#                    "Chrome/120.0 Safari/537.36"),
#     "Accept-Language": "ru-RU,ru;q=0.9",
# }

# YANDEX_MARKET = "https://market.yandex.ru"


# def _parse_price(text: str) -> Optional[int]:
#     # "9 990 ₽" -> 9990
#     digits = re.sub(r"[^\d]", "", text or "")
#     return int(digits) if digits else None


# def search_market(query: str, limit: int = 10, region_id: int = 213) -> List[Dict]:
#     """
#     Демо-поиск по выдаче Яндекс Маркета.
#     Получаем первую страницу:
#       https://market.yandex.ru/search?text=<query>&lr=<region_id>
#     ВАЖНО: используем аккуратно (низкая частота запросов).
#     """
#     url = f"{YANDEX_MARKET}/search"
#     params = {"text": query, "lr": str(region_id)}
#     r = requests.get(url, params=params, headers=HEADERS, timeout=25)
#     r.raise_for_status()

#     soup = BeautifulSoup(r.text, "lxml")

#     items: List[Dict] = []
#     # карточки могут быть разметкой разных типов; берём наиболее частые
#     # 1) ссылки на продукт: <a href="/product--...">
#     for a in soup.select('a[href^="/product--"]'):
#         href = a.get("href")
#         # заголовок часто в alt img или в aria-label/ title
#         title = a.get("aria-label") or a.get("title") or a.text.strip()
#         if not title:
#             img = a.select_one("img")
#             if img and img.get("alt"):
#                 title = img.get("alt").strip()
#         # картинка
#         img = a.select_one("img")
#         image_url = None
#         img = a.select_one("img")
#         image_url = None
#         if img:
#             # пробуем все возможные атрибуты
#             for key in ("src", "data-src", "data-original", "srcset", "data-lazy"):
#                 if img.get(key):
#                     image_url = img.get(key)
#                     break
#             # если srcset — берём первый URL
#             if image_url and " " in image_url:
#                 image_url = image_url.split(" ")[0]
#             # добавляем протокол при необходимости
#             if image_url and image_url.startswith("//"):
#                 image_url = "https:" + image_url
#             elif image_url and image_url.startswith("/"):
#                 image_url = YANDEX_MARKET + image_url

#         # проверим доступность, если URL есть
#         if image_url:
#             try:
#                 head = requests.head(image_url, timeout=5)
#                 if head.status_code >= 400:
#                     image_url = None
#             except Exception:
#                 image_url = None

#         # fallback, если ничего не нашли
#         if not image_url:
#             image_url = "https://picsum.photos/seed/fallback/600/800"
#         # цена — рядом с карточкой
#         price_tag = None
#         parent = a.parent
#         for _ in range(3):
#             if not parent:
#                 break
#             price_tag = parent.select_one(
#                 '[data-auto="price"]') or parent.select_one('[data-auto="price-value"]')
#             if price_tag:
#                 break
#             parent = parent.parent

#         price = None
#         if price_tag:
#             price = _parse_price(price_tag.get_text(" ", strip=True))

#         # соберём объект, если есть ссылка и title
#         if href and title:
#             full_url = href if href.startswith(
#                 "http") else (YANDEX_MARKET + href)
#             items.append({
#                 "title": title,
#                 "price": price or 0,
#                 "image_url": image_url or "https://picsum.photos/seed/fallback/900/1200",
#                 "market_url": full_url,
#             })

#         if len(items) >= limit:
#             break

#     # fallback, если ничего не нашли
#     if not items:
#         items = [
#             {
#                 "title": f"{query} — пример",
#                 "price": 4990,
#                 "image_url": "https://picsum.photos/seed/fallback1/900/1200",
#                 "market_url": f"{YANDEX_MARKET}/search?text={query}",
#             }
#         ]
#     return items

# # для совместимости с твоим main.py


# def get_test_products() -> List[Dict]:
#     # Москва (213)
#     return search_market("мужская куртка", limit=5, region_id=213)

# bot/market_scraper.py
from __future__ import annotations
from typing import List, Dict
from playwright.sync_api import sync_playwright
import re
import time

YANDEX_MARKET = "https://market.yandex.ru"


def _full_url(u: str) -> str:
    if not u:
        return ""
    if u.startswith("//"):
        return "https:" + u
    if u.startswith("/"):
        return YANDEX_MARKET + u
    return u


def _parse_price(text: str) -> int:
    digits = re.sub(r"[^\d]", "", text or "")
    return int(digits) if digits else 0


def search_market(query: str, limit: int = 10, region_id: int = 213) -> List[Dict]:
    url = f"{YANDEX_MARKET}/search?text={query}&lr={region_id}"
    items: List[Dict] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        ), locale="ru-RU")
        page = ctx.new_page()
        page.goto(url, wait_until="domcontentloaded")
        # подождём ленивые картинки/цену
        page.wait_for_timeout(1200)
        # прокрутим чуть вниз, чтобы догрузились превью
        page.mouse.wheel(0, 2000)
        page.wait_for_timeout(800)

        # Карточки: берем ссылки на продукты и рядом картинку/цену
        cards = page.locator("a[href^='/product--']").all()
        for a in cards:
            try:
                href = a.get_attribute("href") or ""
                title = a.get_attribute(
                    "aria-label") or a.get_attribute("title") or a.inner_text().strip()
                # изображение
                img = a.locator("img").first
                image_url = ""
                if img.count() > 0:
                    for key in ["src", "data-src", "data-original", "srcset"]:
                        val = img.get_attribute(key)
                        if val:
                            image_url = val.split(" ")[0]
                            break
                image_url = _full_url(image_url)
                # цена: ищем в ближайших контейнерах
                price = 0
                parent = a
                for _ in range(3):
                    parent = parent.locator("xpath=..")
                    txt = parent.inner_text()
                    m = re.search(r"[\d\s]{2,}\s?₽", txt)
                    if m:
                        price = _parse_price(m.group(0))
                        break

                if href and title:
                    items.append({
                        "title": title.strip(),
                        "price": price,
                        "image_url": image_url or "https://picsum.photos/seed/fallback/800/1000",
                        "market_url": _full_url(href),
                    })
                if len(items) >= limit:
                    break
            except Exception:
                continue

        ctx.close()
        browser.close()

    if not items:
        items = [{
            "title": f"{query} — пример",
            "price": 0,
            "image_url": "https://picsum.photos/seed/fallback/800/1000",
            "market_url": url,
        }]
    return items

# совместимость со старым вызовом


def get_test_products() -> List[Dict]:
    return search_market("мужской джемпер v-образный вырез", limit=5, region_id=213)
