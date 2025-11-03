import requests
from .config import TG_BOT_TOKEN, TG_CHANNEL

def post_to_telegram(item):
    caption = f"{item['title']}\nЦена: {item['price']} ₽\nСсылка: {item['affiliate_url']}"
    img = requests.get(item["image_url"], timeout=20).content
    requests.post(f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendPhoto",
                  data={"chat_id": TG_CHANNEL, "caption": caption},
                  files={"photo": img})
