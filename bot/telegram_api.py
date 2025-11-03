# # import requests
# # from .config import TG_BOT_TOKEN, TG_CHANNEL

# # def post_to_telegram(item):
# #     caption = f"{item['title']}\nЦена: {item['price']} ₽\nСсылка: {item['affiliate_url']}"
# #     img = requests.get(item["image_url"], timeout=20).content
# #     requests.post(f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendPhoto",
# #                   data={"chat_id": TG_CHANNEL, "caption": caption},
# #                   files={"photo": img})

# # bot/telegram_api.py
# import requests
# from .config import TG_BOT_TOKEN, TG_CHANNEL
# from .http_utils import get_bytes


# def post_to_telegram(item):
#     caption = f"{item['title']}\nЦена: {item['price']} ₽\nСсылка: {item['affiliate_url']}"
#     img_bytes = (
#         get_bytes(item["image_url"], timeout=25)
#         if item["image_url"].startswith("http")
#         else open(item["image_url"], "rb").read()
#     )
#     requests.post(f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendPhoto",
#                   data={"chat_id": TG_CHANNEL, "caption": caption},
#                   files={"photo": ("image.jpg", img_bytes)})

# bot/telegram_api.py
import requests
from .config import TG_BOT_TOKEN, TG_CHANNEL
from .http_utils import get_bytes

API = f"https://api.telegram.org/bot{TG_BOT_TOKEN}"

def post_to_telegram(item):
    caption = f"{item['title']}\nЦена: {item['price']} ₽\nСсылка: {item['affiliate_url']}"
    img_bytes = (
        get_bytes(item["image_url"], timeout=25)
        if item["image_url"].startswith("http")
        else open(item["image_url"], "rb").read()
    )
    r = requests.post(
        f"{API}/sendPhoto",
        data={"chat_id": TG_CHANNEL, "caption": caption},
        files={"photo": ("image.jpg", img_bytes)}
    )
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram API error: {data}")
    return data  # вернём ответ, чтобы main мог красиво сообщить
