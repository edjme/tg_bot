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

#     best = sorted(scored, key=lambda x: x["score"], reverse=True)[:1]
#     for item in best:
#         post_to_telegram(item)

# if __name__ == "__main__":
#     main()

# main.py
from bot.market_scraper import get_test_products
from bot.admitad_api import get_admitad_token, make_deeplink
from bot.style_filter import score_image
from bot.db import save_item
from bot.telegram_api import post_to_telegram

def main():
    print("🔍 Запуск агента...")
    token = get_admitad_token()
    products = get_test_products()

    scored = []
    for p in products:
        try:
            score = score_image(p["image_url"])
            deeplink = make_deeplink(token, p["market_url"])
            item = {**p, "score": score, "affiliate_url": deeplink}
            save_item(item)
            scored.append(item)
            print(f"✅ {p['title']} — score={score:.3f}")
        except Exception as e:
            print("Ошибка:", e)

    # Отсортируем и покажем таблицу
    scored.sort(key=lambda x: x["score"], reverse=True)
    print("\n🏆 Рейтинг:")
    for i, it in enumerate(scored, 1):
        print(f"{i}. {it['title']} — {it['score']:.3f}")

    if scored:
        best = scored[0]
        print(f"\n📤 Публикую в Telegram: {best['title']} ({best['score']:.3f}) ...")
        resp = post_to_telegram(best)
        msg_id = resp["result"]["message_id"]
        print(f"✅ Опубликовано! message_id={msg_id}")

if __name__ == "__main__":
    main()
