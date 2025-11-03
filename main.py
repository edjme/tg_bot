from __future__ import annotations
import sys
from typing import List

from bot.admitad_api import get_admitad_token, make_deeplink
from bot.db import save_item
from bot.market_scraper import search_market
from bot.matcher import build_query, rank_products_by_similarity
from bot.recognition import detect_items
from bot.telegram_api import post_to_telegram


def _publish_best(items: List[dict], token: str) -> int:
    posted = 0
    for item in items:
        query = build_query(item)
        print(f'\n🔎 Ищу на Маркете: "{query}"')
        try:
            products = search_market(query, limit=12, region_id=213)
        except Exception as exc:
            print(f"  ошибка поиска: {exc}")
            continue
        if not products:
            print("  пусто")
            continue

        best = rank_products_by_similarity(item, products, topk=1)
        if not best:
            print("  не удалось выбрать товар")
            continue

        prod = best[0]
        prod["affiliate_url"] = make_deeplink(token, prod["market_url"])
        prod["score"] = prod.get("combined_score", 0.0)
        save_item(prod)
        print(f"  ✅ Лучшее совпадение: {prod['title']} — {prod['score']:.3f}")

        try:
            post_to_telegram(prod)
        except Exception as exc:
            print(f"  ⚠️ Не удалось опубликовать в Telegram: {exc}")
        else:
            posted += 1
    return posted


def main() -> None:
    image_src = sys.argv[1] if len(sys.argv) > 1 else None
    if not image_src:
        print("Укажи путь к фото-луку: python main.py path/to/look.jpg")
        return

    print("🧠 Распознаю элементы одежды...")
    try:
        items = detect_items(image_src, min_score=0.22)
    except Exception as exc:
        print(f"Ошибка распознавания: {exc}")
        return

    if not items:
        print("Ничего не нашёл. Попробуй другое фото.")
        return

    print(f"Найдено: {len(items)}")
    for it in items:
        print(f" - {it['label_ru']} ({it['color_ru']}), score={it['score']:.2f}, box={it['box']}")

    token = get_admitad_token()
    posted = _publish_best(items, token)
    print(f"\n📤 Опубликовано товаров: {posted}")


if __name__ == "__main__":
    main()
