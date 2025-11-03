# # from bot.market_scraper import get_test_products
# # from bot.admitad_api import get_admitad_token, make_deeplink
# # from bot.style_filter import score_image
# # from bot.db import save_item
# # from bot.telegram_api import post_to_telegram

# # def main():
# #     print("🔍 Запуск агента...")
# #     token = get_admitad_token()
# #     products = get_test_products()

# #     scored = []
# #     for p in products:
# #         try:
# #             score = score_image(p["image_url"])
# #             deeplink = make_deeplink(token, p["market_url"])
# #             item = {**p, "score": score, "affiliate_url": deeplink}
# #             save_item(item)
# #             scored.append(item)
# #             print(f"✅ {p['title']} — score={score:.3f}")
# #         except Exception as e:
# #             print("Ошибка:", e)

# #     best = sorted(scored, key=lambda x: x["score"], reverse=True)[:1]
# #     for item in best:
# #         post_to_telegram(item)

# # if __name__ == "__main__":
# #     main()

# # main.py
# from bot.market_scraper import get_test_products
# from bot.admitad_api import get_admitad_token, make_deeplink
# from bot.style_filter import score_image
# from bot.db import save_item
# from bot.telegram_api import post_to_telegram

# def main():
#     print("🔍 Запуск агента...")
#     token = get_admitad_token()
#     products = get_test_products()

#     scored = []
#     for p in products:
#         try:
#             score = score_image(p["image_url"])
#             deeplink = make_deeplink(token, p["market_url"])
#             item = {**p, "score": score, "affiliate_url": deeplink}
#             save_item(item)
#             scored.append(item)
#             print(f"✅ {p['title']} — score={score:.3f}")
#         except Exception as e:
#             print("Ошибка:", e)

#     # Отсортируем и покажем таблицу
#     scored.sort(key=lambda x: x["score"], reverse=True)
#     print("\n🏆 Рейтинг:")
#     for i, it in enumerate(scored, 1):
#         print(f"{i}. {it['title']} — {it['score']:.3f}")

#     if scored:
#         best = scored[0]
#         print(f"\n📤 Публикую в Telegram: {best['title']} ({best['score']:.3f}) ...")
#         resp = post_to_telegram(best)
#         msg_id = resp["result"]["message_id"]
#         print(f"✅ Опубликовано! message_id={msg_id}")

# if __name__ == "__main__":
#     main()

# main.py
import sys
from pathlib import Path
from bot.recognition import detect_items
from bot.matcher import build_query, rank_products_by_similarity
from bot.db import save_item
from bot.admitad_api import get_admitad_token, make_deeplink
from bot.telegram_api import post_to_telegram
from bot.market_scraper import search_market


def main():
    # если передан путь к фото: python main.py path/to/look.jpg
    image_src = sys.argv[1] if len(sys.argv) > 1 else None
    if not image_src:
        print("Укажи путь к фото-луку: python main.py path/to/look.jpg")
        return

    print("🧠 Распознаю элементы одежды...")
    items = detect_items(image_src, min_score=0.22)
    if not items:
        print("Ничего не нашёл. Попробуй другое фото.")
        return

    print(f"Найдено: {len(items)}")
    for it in items:
        print(
            f" - {it['label_ru']} ({it['color_ru']}), score={it['score']}, box={it['box']}")

    token = get_admitad_token()  # в демо вернет "demo"
    posted = 0

    for it in items:
        query = build_query(it)
        print(f"\n🔎 Ищу на Маркете: “{query}”")
        products = search_market(query, limit=12, region_id=213)
        if not products:
            print("  пусто")
            continue
        best = rank_products_by_similarity(it, products, topk=1)
        if not best:
            print("  не смог сравнить по картинкам")
            continue
        prod = best[0]
        prod["affiliate_url"] = make_deeplink(
            token, prod["market_url"])  # демо: просто вернет market_url
        prod["score"] = prod.get("clip_score", 0.0)
        save_item(prod)
        print(f"  ✅ Лучшее совпадение: {prod['title']} — {prod['score']:.3f}")

        # Публикуем пост под каждый элемент (или собираем медиагруппу — потом)
        post_to_telegram(prod)
        posted += 1

    print(f"\n📤 Опубликовано товаров: {posted}")


if __name__ == "__main__":
    main()
